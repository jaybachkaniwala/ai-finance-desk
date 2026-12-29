"""Independent check: reads only the finished CSV files and compares both years with the agreed figures."""
import csv, os, sys
from collections import defaultdict, Counter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
P = {r['sku']: r for r in rd('products.csv')}; C = {r['customer_id']: r for r in rd('wholesale_customers.csv')}
FULL = (rd(n + '.csv') for n in ('website_order_lines','website_refunds','website_visits','amazon_daily_sales','tiktok_daily_sales','wholesale_invoice_lines')); FULL = list(FULL)
R = []; SUM = {}
def ck(n, got, want, tol): R.append((abs(got - want) <= tol, YEAR + ' | ' + n, got, want))
def run(START, END, G, LATEST):
    k = lambda S, f: [r for r in S if START <= r[f] <= END]
    L, F, V, A, T, I = k(FULL[0],'order_date'), k(FULL[1],'refund_date'), k(FULL[2],'date'), k(FULL[3],'date'), k(FULL[4],'date'), k(FULL[5],'invoice_date')
    net = defaultdict(float); units = defaultdict(int)      # (channel, month, sku)
    ov = defaultdict(float); ol = defaultdict(list); od = {}
    for r in L: ov[r['order_id']] += float(r['net_sales']); ol[r['order_id']].append(r); od[r['order_id']] = r['order_date']; net['Website', r['order_date'][:7], r['sku']] += float(r['net_sales']); units['Website', r['order_date'][:7], r['sku']] += int(r['units'])
    for r in F:
        for x in ol[r['order_id']]: net['Website', r['refund_date'][:7], x['sku']] -= float(x['net_sales']); units['Website', r['refund_date'][:7], x['sku']] -= int(x['units'])
    for ch, S in (('Amazon', A), ('TikTok Shop', T)):
        for r in S: net[ch, r['date'][:7], r['sku']] += float(r['sales']) - float(r['refunds']); units[ch, r['date'][:7], r['sku']] += int(r['units_sold']) - int(r['units_refunded'])
    for r in I: net['Wholesale', r['invoice_date'][:7], r['sku']] += float(r['net_sales']); units['Wholesale', r['invoice_date'][:7], r['sku']] += int(r['units'])
    def by(i, f=lambda x: x, src=net):
        o = defaultdict(float)
        for k, v in src.items(): o[f(k[i])] += v
        return o
    total = sum(net.values()); ch, mo, gr = by(0), by(1), by(2, lambda s: P[s]['group']); su = by(2, src=units)
    sku = {r['product'] + ' ' + r['size']: s for s, r in P.items()}
    cw, vw, lb = sku['Chocolate whey 2 lb'], sku['Vanilla whey 2 lb'], sku['Lemon BCAA 30 servings']; wk = 365 / 7
    cost = sum(u * float(P[k[2]]['unit_cost']) for k, u in units.items())
    tubs = [s for s, r in P.items() if r['product'].endswith('whey') and r['size'] == '2 lb']
    at = sum(u for k, u in units.items() if k[0] == 'Amazon' and k[2] in tubs); ar = sum(v for k, v in net.items() if k[0] == 'Amazon' and k[2] in tubs)
    visits = sum(int(r['visits']) for r in V); orders = len(ov); 
    ck('Total sales', total, G['total'], 15000)
    for k, v in G['ch'].items(): ck('Channel: ' + k, ch[k], v, 5000)
    if LATEST:
        for k, v in zip(sorted(mo), [1.11,.94,.90,.96,.93,.95,.92,.94,.97,1.01,1.05,1.32]):
            ck('Month: ' + k, mo[k], v * 1e6, 5000)
    if LATEST:
        for k, v in {'Protein powder':6e6,'Pre-workout and energy':1.9e6,'Vitamins and general health':1.7e6,'BCAAs and other amino acids':1.4e6,'Bars, shakers and accessories':1e6}.items():
            ck('Group: ' + k, gr[k], v, 10000)
    for k, v in {'Protein powder':30,'Pre-workout and energy':22,'Vitamins and general health':28,'BCAAs and other amino acids':20,'Bars, shakers and accessories':20}.items(): ck('Products in ' + k, sum(r['group'] == k for r in P.values()), v, 0)
    ck('Products', len(P), 120, 0); ck('Unique product names', len(sku), 120, 0); ck('Wholesale customers', len(C), 60, 0); ck('Unique customer names', len({c['customer'] for c in C.values()}), 60, 0)
    ck('Website orders', orders, G['orders'], 0); ck('Orders in visits file', sum(int(r['orders']) for r in V), orders, 0); ck('Website visits', visits, G['visits'], 5000); ck('Conversion %', orders / visits * 100, G['conv'], .01); ck('Average order $', ch['Website'] / orders, G['aov'], .05)
    if LATEST: ck('Chocolate whey a week', su[cw] / wk, 1500, 5); ck('Vanilla whey a week', su[vw] / wk, 1200, 5); ck('Lemon BCAA a week', su[lb] / wk, 60, 1)
    if LATEST: ck('Amazon whey tubs', at, 80000, 100); ck('Amazon price per tub $', ar / at, 25, 0); ck('Product cost % of sales', cost / total * 100, 28, .05)
    ck('Chocolate whey cost $', float(P[cw]['unit_cost']), 8.4, 0); ck('Lemon BCAA cost $', float(P[lb]['unit_cost']), 6.5, 0)
    ck('Sales with unknown product', sum(k[2] not in P for k in net), 0, 0); ck('Invoices with unknown customer', sum(r['customer_id'] not in C for r in I), 0, 0)
    ck('Orders refunded twice', len(F) - len({r['order_id'] for r in F}), 0, 0); ck('Refunds before the order', sum(r['refund_date'] < r['order_date'] for r in F), 0, 0)
    ck('Refunds that differ from the order', sum(abs(float(r['refund_amount']) - ov[r['order_id']]) > .005 for r in F), 0, 0)
    ck('Rows where units x price is wrong', sum(abs(int(r['units_sold']) * float(r['price']) - float(r['sales'])) > .005 for r in A + T) + sum(abs(int(r['units']) * float(r['price']) - float(r['net_sales'])) > .005 for r in I) + sum(abs(int(r['units']) * float(r['list_price']) * (1 - float(r['discount'])) - float(r['net_sales'])) > .006 for r in L), 0, 0)
    ck('Dates outside the year', sum(not START <= x <= END for x in [r['order_date'] for r in L] + [r['refund_date'] for r in F] + [r['date'] for r in A + T] + [r['invoice_date'] for r in I]), 0, 0)
    ck('Invoices sent at weekends', sum(__import__('datetime').date.fromisoformat(r['invoice_date']).weekday() > 4 for r in I), 0, 0)
    SUM[YEAR] = dict(month=mo, ch=ch, total=total, cost=cost, choc=su[cw] / wk, refund=sum(float(r['refund_amount']) for r in F), ovs=orders)
YEAR = 'Year to Nov 2025'; run('2024-12-01', '2025-11-30', dict(total=10.6e6, ch={'Website':4.4e6,'Amazon':3.8e6,'Wholesale':1.75e6,'TikTok Shop':.65e6}, orders=111100, visits=4.357e6, conv=2.55, aov=39.6), False)
YEAR = 'Year to Nov 2026'; run('2025-12-01', '2026-11-30', dict(total=12e6, ch={'Website':4.8e6,'Amazon':4.2e6,'Wholesale':1.8e6,'TikTok Shop':1.2e6}, orders=120000, visits=4.62e6, conv=2.6, aov=40), True)
YEAR = 'Both years'
S = {r['month']: r for r in rd('monthly_sales_by_channel.csv')}; Q = {r['month']: r for r in rd('monthly_income_statement.csv')}
allm = {**SUM['Year to Nov 2025']['month'], **SUM['Year to Nov 2026']['month']}
ck('Months covered', len(allm), 24, 0)
ck('Biggest gap, monthly sales file', max(abs(float(S[m]['Total']) - v) for m, v in allm.items()), 0, 1)
ck('Biggest gap, income statement sales', max(abs(float(Q[m]['sales']) - v) for m, v in allm.items()), 0, 1)
N = lambda r, *c: sum(float(r[x]) for x in c)
ck('Biggest gap, income statement adds up', max(abs(N(r,'sales') - N(r,'product_cost','selling_and_delivery_fees','advertising','salaries','rent_systems_other') - N(r,'profit')) for r in Q.values()), 0, 3)
ys = lambda y, c: sum(float(r[c]) for m, r in Q.items() if (m >= '2025-12') == y)
ck('Latest year gross margin %', ys(True,'gross_profit') / ys(True,'sales') * 100, 59.1, .05); ck('Latest year profit', ys(True,'profit'), 1.08e6, 3000)
ck('Duplicate order days or gaps in order numbers', len({r['order_id'] for r in FULL[0]}) - (max(int(r['order_id'][2:]) for r in FULL[0]) - 100000), 0, 0)
ck('Orders with two dates', len({(r['order_id'], r['order_date']) for r in FULL[0]}) - len({r['order_id'] for r in FULL[0]}), 0, 0)
ck('Customers billed before they joined', sum(int(r['invoice_date'][:4]) < int(C[r['customer_id']]['customer_since']) for r in FULL[5]), 0, 0)
if __name__ == '__main__':
    for ok, n, g, w in R: print('PASS' if ok else 'FAIL', n, round(g, 2), 'expected', w)
    print(sum(r[0] for r in R), 'of', len(R), 'passed')
