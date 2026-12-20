import csv, sqlite3, random, html
from pathlib import Path
from datetime import datetime, timedelta

def sample(path):
    # Fix the seed so a policy change cannot silently change the sample.
    rng = random.Random(42)
    with path.open('w', newline='') as f:
        out = csv.writer(f)
        out.writerow(['id','route','received','approved','shipped'])
        for i in range(600):
            route = rng.choice(['Manual','Digital'])
            start = datetime(2026,1,1) + timedelta(minutes=rng.randrange(40000))
            approval = start + timedelta(hours=rng.randint(1,36 if route=='Manual' else 12))
            row = [i,route,start,approval,approval+timedelta(hours=rng.randint(4,32))]
            out.writerow(row)
            if i%100==0:
                out.writerow(row)
        out.writerow([601,'Manual',start,approval,start])

def validate(rows):
    # A set tracks prior IDs without scanning the full list for each order.
    seen, valid, errors = set(), [], []
    for line,row in enumerate(rows,2):
        try:
            key,route,*times = row
            if not key.isdecimal() or route not in ('Manual','Digital'):
                raise ValueError('invalid identifier or route')
            key = int(key)
            a,b,c = [datetime.strptime(t,'%Y-%m-%d %H:%M:%S') for t in times]
            if not a<=b<=c:
                raise ValueError('invalid time sequence')
            if key in seen:
                raise ValueError('duplicate identifier')
            seen.add(key)
            valid.append((key,route,*times))
        except ValueError as e:
            errors.append((line,str(e)))
    return valid,errors

def run(folder):
    source = folder/'orders.csv'
    if not source.exists():
        sample(source)
    with source.open(newline='') as f:
        reader = csv.reader(f)
        if next(reader,None)!=['id','route','received','approved','shipped']:
            raise ValueError('Unexpected CSV header')
        valid,errors = validate(reader)
    if not valid:
        raise ValueError('No valid orders')
    db = sqlite3.connect(folder/'orders.db')
    try:
        # Commit the refresh as one unit. A failed insert rolls back the delete.
        with db:
            db.execute('CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, route TEXT, received TEXT, approved TEXT, shipped TEXT)')
            db.execute('DELETE FROM orders')
            db.executemany('INSERT INTO orders VALUES (?,?,?,?,?)',valid)
        sql = Path(__file__).with_name('metrics.sql').read_text()
        rows = db.execute(sql).fetchall()
        backup = sqlite3.connect(folder/'backup.db')
        try:
            db.backup(backup)
            restored = sqlite3.connect(':memory:')
            try:
                # Restore into a fresh database so verification cannot read the original.
                backup.backup(restored)
                if restored.execute('PRAGMA integrity_check').fetchall()!=[('ok',)] or restored.execute('SELECT * FROM orders ORDER BY id').fetchall()!=sorted(valid):
                    raise RuntimeError('Restore verification failed')
            finally:
                restored.close()
        finally:
            backup.close()
    finally:
        db.close()
    with (folder/'rejects.csv').open('w',newline='') as f:
        csv.writer(f).writerows([('line','reason'),*errors])
    report = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Order review</title><style>
body{background:#f1f5f4;color:#14383b;max-width:860px;margin:6vh auto;padding:0 5%;font:17px/1.5 system-ui}
h1{font-size:clamp(32px,6vw,54px);letter-spacing:-.05em;margin:10px 0}
small{letter-spacing:.13em;font-weight:700;color:#116960}
section{background:white;border-radius:14px;padding:22px;margin:22px 0}
b{font-size:23px} i{display:inline-block;height:20px}p{margin:8px 0}
</style><small>OPERATIONS / SIMULATED ORDERS</small><h1>Where do orders wait?</h1>"""
    report += f'{len(valid)} accepted &ensp; / &ensp; {len(errors)} rejected &ensp; / &ensp; Restore verified'
    report += '<section><small>MEAN HOURS TO SHIP</small><p>Teal = approval &nbsp; / &nbsp; Gold = fulfilment</p>'
    scale = max([1]+[r[2]+r[3] for r in rows])
    for route,n,a,b,late in rows:
        report += f'<br><b>{html.escape(route)}</b> &nbsp; {n} orders &middot; {a+b:.1f} h average<p>'
        for value,color in [(a,'#08786f'),(b,'#e6aa43')]:
            report += f'<i style="width:{98*value/scale}%;background:{color}"></i>'
        report += f'</p>{a:.1f} h approval + {b:.1f} h fulfilment<br>{late} orders over 48 h ({late/n:.1%})'
    report += """</section><b>What to test next</b><p>Pilot digital approval for comparable orders. Track the share shipped within 48 hours alongside approval errors.</p>
<p>Simulation only. The generator assigns shorter approval times to digital orders. This comparison cannot establish a real business benefit.</p>"""
    (folder/'dashboard.html').write_text(report,encoding='utf8')
    return rows

if __name__=='__main__':
    print(run(Path(__file__).parent))
