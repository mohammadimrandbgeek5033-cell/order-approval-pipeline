WITH stages AS (
 SELECT route,
        unixepoch(approved)-unixepoch(received) AS approval,
        unixepoch(shipped)-unixepoch(approved) AS fulfilment
 FROM orders
)
SELECT route, COUNT(*), AVG(approval)/3600.0, AVG(fulfilment)/3600.0,
       SUM(CASE WHEN approval+fulfilment > 48*3600 THEN 1 ELSE 0 END)
FROM stages GROUP BY route ORDER BY route;
