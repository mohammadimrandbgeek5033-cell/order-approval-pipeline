import sqlite3, subprocess, time, secrets, pathlib
root=pathlib.Path(__file__).parent
name='LAB'+secrets.token_hex(3).upper()
path='/opt/oracle/oradata/FREE/FREEPDB1/'+name
log=root/(name+'.log')
def call(command,script):
    p=subprocess.run(['wsl.exe','-d','Ubuntu','--exec','podman','exec','-i','order-lab']+command,input=script+'\nexit;\n',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    with log.open('a') as f: f.write(p.stdout)
    if p.returncode or 'ORA-' in p.stdout or 'RMAN-00569' in p.stdout:
        raise RuntimeError(p.stdout[-900:])
    return p.stdout
def sql(s):
    return call(['sqlplus','-s','/','as','sysdba'],'whenever sqlerror exit failure rollback\nset heading off feedback off pagesize 0 linesize 200\nalter session set container=freepdb1;\n'+s)
def rman(s):
    return call(['rman','target','/'],s)
rows=sqlite3.connect((root/'orders.db').as_uri()+'?mode=ro',uri=True).execute('select * from orders order by id').fetchall()
from datetime import datetime
def date(t):
    return "to_date('"+datetime.fromisoformat(t).strftime('%Y%m%d%H%M%S')+"','YYYYMMDDHH24MISS')"
def insert(row):
    i,r,*ts=row
    assert r in ['Manual','Digital'] and type(i)==int
    return f"insert into {name}.orders values ({i},'{r}',{','.join(map(date,ts))});"
print(name,flush=True)
sql(f"""create tablespace {name} datafile '{path}.dbf' size 16M;
create user {name} no authentication default tablespace {name} quota 16M on {name};
create table {name}.orders (id number primary key, route varchar2(10), received date, approved date, shipped date);
begin
"""+'\n'.join(map(insert,rows[:-1]))+'\ncommit;\nend;\n/')
# Resolve the lab file from Oracle metadata instead of hardcoding a file number.
fid=int(sql(f"select file_id from dba_data_files where tablespace_name='{name}';").strip())
print('Loaded',len(rows)-1,'file',fid,flush=True)
rman(f"backup datafile {fid} format '{path}_%U.bkp' tag '{name}';")
print('Backup complete',flush=True)
sql(insert(rows[-1])+f"\ncommit;\nalter tablespace {name} offline normal;")
# Start timing after the post-backup commit and clean offline transition.
start=time.monotonic()
rman(f"""run {{
set newname for datafile {fid} to '{path}_restored.dbf';
restore datafile {fid} from tag '{name}';
switch datafile {fid};
recover datafile {fid};
}}""")
sql(f'alter tablespace {name} online;')
elapsed=time.monotonic()-start
cols="||'|'||".join("to_char("+c+",'YYYY-MM-DD HH24:MI:SS')" for c in ('received','approved','shipped'))
# Compare every field in ID order. A matching count alone can hide changed rows.
actual=sql(f"select id||'|'||route||'|'||{cols} from {name}.orders order by id;").strip().splitlines()
assert actual==['|'.join(map(str,row)) for row in rows]
late=int(sql(f'select count(*) from {name}.orders where shipped-received>2;').strip())
print('Verified',len(actual),'late',late,'restore through online seconds',round(elapsed,1))
