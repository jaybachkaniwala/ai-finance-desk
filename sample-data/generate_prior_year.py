"""Harborline Nutrition (fictional) sample data: the earlier year, Dec 2024 to Nov 2025, joined to the latest year.
Learning and demo project. Every name and figure is invented. Same seed = same files.
Run after generate_sales.py. Writes the finished 24-month files to ./data"""
import csv, os, random
from datetime import date, timedelta
from collections import defaultdict
R = random.Random(20251130)
HERE = os.path.dirname(os.path.abspath(__file__)); CUR = os.path.join(HERE, 'data', 'current'); OUT = os.path.join(HERE, 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(CUR, n + '.csv'))))
P, C = rd('products'), rd('wholesale_customers'); BY = {p['sku']: p for p in P}
CH = ['Website', 'Amazon', 'Wholesale', 'TikTok Shop']; PC = dict(zip(CH, ['website_price','amazon_price','wholesale_price','tiktok_price']))
price = lambda ch, s: float(BY[s][PC[ch]])
TARGET = {'Website':4.40e6, 'Amazon':3.80e6, 'Wholesale':1.75e6, 'TikTok Shop':0.65e6}
ORDERS, VISITS = 111_100, 4_357_000                         # 2.55% conversion, about $39.60 an order
START, END = date(2024, 12, 1), date(2025, 11, 30)
DAYS = [START + timedelta(i) for i in range((END - START).days + 1)]
MONTHS = sorted({(d.year, d.month) for d in DAYS}); MD = {m: [d for d in DAYS if (d.year, d.month) == m] for m in MONTHS}
SHAPE = [1.12,.95,.91,.95,.94,.94,.93,.93,.96,1.00,1.05,1.27]
# ---- latest year: how sales split by product, used as the starting point for the earlier year
L, F, V, A, T, I = (rd(n) for n in ('website_order_lines','website_refunds','website_visits','amazon_daily_sales','tiktok_daily_sales','wholesale_invoice_lines'))
cur = defaultdict(float)
for r in L: cur['Website', r['sku']] += float(r['net_sales'])
for ch, S in (('Amazon', A), ('TikTok Shop', T)):
    for r in S: cur[ch, r['sku']] += float(r['sales']) - float(r['refunds'])
for r in I: cur['Wholesale', r['sku']] += float(r['net_sales'])
share = {}
for ch in CH:
    x = {p['sku']: cur[ch, p['sku']] * (R.uniform(.97, 1.03) if p['sku'] in ('PRO-001','PRO-002') else R.lognormvariate(0, .13)) for p in P}
    for s in x: share[ch, s] = x[s] / sum(x.values())
CM = {}
for ch in CH:
    x = [SHAPE[i] * R.uniform(.98, 1.02) * (.55 + .07 * i if ch == 'TikTok Shop' else .98 + .004 * i) * (1.06 if ch == 'Website' and i == 11 else .86 if ch == 'Wholesale' and i == 11 else 1) for i in range(12)]
    for m, y in zip(MONTHS, x): CM[ch, m] = TARGET[ch] * y / sum(x)
PROMOS = [('Cyber Week', date(2024,12,2), date(2024,12,3), .20, 1.9), ('New Year', date(2025,1,2), date(2025,1,8), .10, 1.35),
          ('Summer', date(2025,7,1), date(2025,7,5), .10, 1.4), ('Black Friday', date(2025,11,24), date(2025,11,30), .20, 2.6)]
def promo(d):
    for n, a, b, disc, lift in PROMOS:
        if a <= d <= b: return n, disc, lift
    return '', 0, 1
def dayw(ch, d):
    x = R.uniform(.9, 1.1)
    if ch == 'Wholesale': return 0 if d.weekday() > 4 else x
    x *= [1.08,1.03,1,.98,.95,.93,1.05][d.weekday()]
    return x * (promo(d)[2] if ch == 'Website' else 1 + (promo(d)[2] - 1) * .5)
DW = {(ch, d): dayw(ch, d) for ch in CH for d in DAYS}
mdisc = lambda m: sum(DW['Website', d] * (1 - promo(d)[1]) for d in MD[m]) / sum(DW['Website', d] for d in MD[m])
MP = {}
for ch in CH:
    for m in MONTHS:
        x = {p['sku']: share[ch, p['sku']] * R.uniform(.9, 1.1) for p in P}; t = sum(x.values())
        for s in x: MP[ch, m, s] = CM[ch, m] * x[s] / t
REFUND = {'Website': .03, 'Amazon': .025, 'TikTok Shop': .035}; carry = defaultdict(float)
def whole(key, x):
    x += carry[key]; n = max(0, round(x)); carry[key] = x - n; return n
def spread(n, ds, ws):
    c = defaultdict(int)
    for d in R.choices(ds, ws, k=n): c[d] += 1
    return c
# ---- website
lines, refunds, visits, oid, val, day, left = [], [], [], 100001, {}, {}, ORDERS
for i, m in enumerate(MONTHS):
    ds = MD[m]; ws = [DW['Website', d] for d in ds]; pool = defaultdict(list)
    for p in P:
        s = p['sku']; n = whole(('w', s), MP['Website', m, s] / (1 - REFUND['Website']) / (price('Website', s) * mdisc(m)))
        for d, c in spread(n, ds, ws).items(): pool[d] += [s] * c
    no = left if i == 11 else round(ORDERS * CM['Website', m] / TARGET['Website']); left -= no
    tot = sum(map(len, pool.values())); cum = given = 0
    for d in ds:
        R.shuffle(pool[d]); cum += len(pool[d]); n = round(no * cum / tot) - given; given += n
        bas = [[s] for s in pool[d][:n]]
        for s in pool[d][n:]: bas[R.randrange(n)].append(s)
        pn, disc, _ = promo(d)
        for b in bas:
            o = f'HN{oid}'; oid += 1; v = 0; q = defaultdict(int)
            for s in b: q[s] += 1
            for s, c in q.items():
                net = round(price('Website', s) * c * (1 - disc), 2); v += net
                lines.append(dict(order_id=o, order_date=d.isoformat(), sku=s, units=c, list_price=f"{price('Website', s):.2f}", discount=f'{disc:.2f}', net_sales=f'{net:.2f}', promotion=pn))
            val[o] = round(v, 2); day[o] = d
        visits.append((d, n))
bd = defaultdict(list)
for o, d in day.items(): bd[d].append(o)
done = set()
for m in MONTHS:
    target = sum(v for o, v in val.items() if (day[o].year, day[o].month) == m) - CM['Website', m]; got = 0
    while got < target - 15:
        x = R.choice(MD[m][3:]); od = x - timedelta(R.randint(3, 20))
        if od < START: continue
        o = R.choice(bd[od])
        if o in done or got + val[o] > target + 15: continue
        done.add(o); got += val[o]
        refunds.append(dict(order_id=o, order_date=od.isoformat(), refund_date=x.isoformat(), refund_amount=f'{val[o]:.2f}', reason=R.choice(['Changed mind','Damaged in delivery','Arrived late','Wrong item','Taste'])))
refunds.sort(key=lambda r: (r['refund_date'], r['order_id']))
vw = [n / R.uniform(.024, .027) for _, n in visits]; f = VISITS / sum(vw); vv = [round(x * f) for x in vw]; vv[-1] += VISITS - sum(vv)
vis = [dict(date=d.isoformat(), visits=v, orders=n) for (d, n), v in zip(visits, vv)]
# ---- Amazon and TikTok Shop
def market(ch):
    rows = []
    for m in MONTHS:
        ds = MD[m]; ws = [DW[ch, d] for d in ds]
        for p in P:
            s = p['sku']; pr = price(ch, s); net = whole((ch, s), MP[ch, m, s] / pr); r = whole((ch, s, 'r'), net * REFUND[ch] / (1 - REFUND[ch]))
            a, b = spread(net + r, ds, ws), spread(r, ds, ws)
            for d in sorted(set(a) | set(b)): rows.append(dict(date=d.isoformat(), sku=s, units_sold=a[d], units_refunded=b[d], price=f'{pr:.2f}', sales=f'{a[d]*pr:.2f}', refunds=f'{b[d]*pr:.2f}'))
    return sorted(rows, key=lambda r: (r['date'], r['sku']))
amz, tik = market('Amazon'), market('TikTok Shop')
# ---- wholesale: customers who joined in 2025 start buying during 2025
cw = defaultdict(float)
for r in I: cw[r['customer_id']] += float(r['net_sales'])
first = {c['customer_id']: date(2025, R.randint(1, 9), 1) if c['customer_since'] == '2025' else START for c in C}
inv, ino = [], 50001
for m in MONTHS:
    wd = [d for d in MD[m] if d.weekday() < 5]; drops = []
    for c in C:
        for _ in range(3 if c['type'] == 'Gym chain' else R.choice([1, 1, 2])):
            if date(*m, 1) >= first[c['customer_id']]: drops.append((R.choice(wd), c['customer_id']))
    drops.sort(); q = [defaultdict(int) for _ in drops]; n_of = defaultdict(int)
    for _, c in drops: n_of[c] += 1
    ws = [cw[c] / n_of[c] for _, c in drops]
    for p in P:
        n = whole(('h', p['sku']), MP['Wholesale', m, p['sku']] / price('Wholesale', p['sku']))
        while n > 0:
            k = min(6, n); q[R.choices(range(len(drops)), ws)[0]][p['sku']] += k; n -= k
    for (d, c), qq in zip(drops, q):
        if not qq: continue
        for s, n in sorted(qq.items()): pr = price('Wholesale', s); inv.append(dict(invoice_id=f'INV{ino}', invoice_date=d.isoformat(), due_date=(d + timedelta(30)).isoformat(), customer_id=c, sku=s, units=n, price=f'{pr:.2f}', net_sales=f'{n*pr:.2f}'))
        ino += 1
# ---- join the two years; order and invoice numbers carry on from one year to the next
for S in (L, F):
    for r in S: r['order_id'] = f"HN{int(r['order_id'][2:]) - 100001 + oid}"
for r in I: r['invoice_id'] = f"INV{int(r['invoice_id'][3:]) - 50001 + ino}"
ALL = dict(website_order_lines=lines + L, website_refunds=refunds + F, website_visits=vis + V, amazon_daily_sales=amz + A, tiktok_daily_sales=tik + T, wholesale_invoice_lines=inv + I, products=P, wholesale_customers=C)
def w(n, rows):
    with open(os.path.join(OUT, n + '.csv'), 'w', newline='') as f: c = csv.DictWriter(f, rows[0].keys(), lineterminator='\n'); c.writeheader(); c.writerows(rows)
for n, rows in ALL.items(): w(n, rows)
# ---- monthly sales and income statement, both years
net, cost, tub, amzu = (defaultdict(float) for _ in range(4))
ol = defaultdict(list)
def add(ch, d, s, u, v): net[ch, d[:7]] += v; cost[d[:7]] += u * float(BY[s]['unit_cost'])
for r in ALL['website_order_lines']: ol[r['order_id']].append(r); add('Website', r['order_date'], r['sku'], int(r['units']), float(r['net_sales']))
for r in ALL['website_refunds']:
    for x in ol[r['order_id']]: add('Website', r['refund_date'], x['sku'], -int(x['units']), -float(x['net_sales']))
TUBS = {p['sku'] for p in P if p['product'].endswith('whey') and p['size'] == '2 lb'}
for ch, k in (('Amazon', 'amazon_daily_sales'), ('TikTok Shop', 'tiktok_daily_sales')):
    for r in ALL[k]:
        u = int(r['units_sold']) - int(r['units_refunded']); v = float(r['sales']) - float(r['refunds']); add(ch, r['date'], r['sku'], u, v)
        if ch == 'Amazon': (tub if r['sku'] in TUBS else amzu)[r['date'][:7]] += u if r['sku'] in TUBS else v
for r in ALL['wholesale_invoice_lines']: add('Wholesale', r['invoice_date'], r['sku'], int(r['units']), float(r['net_sales']))
ms = sorted({k[1] for k in net}); late = ms[12:]
tubfee = lambda m: 3.85 if m >= '2026-09' else 3.10          # Amazon fulfillment fee per 2 lb tub
RATE = {'Website': .045, 'Wholesale': .054, 'TikTok Shop': .10}
known = lambda m: sum(net[c, m] * x for c, x in RATE.items()) + .15 * net['Amazon', m] + tub[m] * tubfee(m)
oth = (1.548e6 - sum(map(known, late))) / sum(amzu[m] for m in late)   # fulfillment on other Amazon items, as a share of price
print('fulfillment on other Amazon items', round(oth, 4))
OVER = {0: (1.80e6, 2.52e6, 1.12e6), 1: (2.10e6, 2.73e6, 1.182e6)}     # advertising, salaries, rent/systems/other
rows, sal = [], []
for i, m in enumerate(ms):
    y = i // 12; tot = sum(net[c, m] for c in CH); yr = sum(net[c, x] for c in CH for x in ms[y*12:y*12+12]); ad, sa, ot = OVER[y]
    fee = known(m) + oth * amzu[m]; g = tot - cost[m] - fee; ad = ad * tot / yr
    rows.append(dict(month=m, sales=round(tot), product_cost=round(cost[m]), selling_and_delivery_fees=round(fee), gross_profit=round(g), gross_margin_pct=f'{g/tot*100:.1f}', advertising=round(ad), salaries=round(sa/12), rent_systems_other=round(ot/12), profit=round(g-ad-sa/12-ot/12)))
    sal.append(dict(month=m, **{c: round(net[c, m]) for c in CH}, Total=round(tot)))
w('monthly_income_statement', rows); w('monthly_sales_by_channel', sal)
