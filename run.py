import duckdb, pathlib
con=duckdb.connect('zippto.duckdb')
con.execute(pathlib.Path('sql/01_clean.sql').read_text())
for q in pathlib.Path('sql/02_questions.sql').read_text().split('-- Q')[1:]:
    n,sql=q.split('\n',1); print('Q'+n); print(con.execute(sql).df().to_string(index=False))
print(con.execute("""select (select count(*) from raw) raw,(select count(*) from dedup) dedup,
(select count(*) from dedup where is_test) test,(select count(*) from dedup where not is_test and status='CANCELLED') cancelled,
(select count(*) from dedup where not is_test and status='REFUNDED') refund_rows,(select count(*) from orders) clean,
(select count(*) from raw where city not in ('Bengaluru','Mumbai','Gurugram','Hyderabad')) bad_city,
(select count(*) from typed where is_test) test_raw""").df().T)
print("refund-adjusted CM", con.execute("""select is_night, sum(net_rev-rider-packaging-0.22*refund)/count(*) margin_only, sum(net_rev-rider-packaging-refund)/count(*) full_refund,
sum(net_rev-rider-packaging)/count(*) pre_store, count(*) n, avg(net_rev) rev, avg(rider) rider, avg(discount) disc, avg(delivery_fee) fee from orders where post group by 1""").df().T)
