"""Harborline Nutrition (fictional) sample data, part 2: stock, purchases, bank, accounts and the 13-week cash calendar.
Learning and demo project. Every name and figure is invented. Same seed = same files.
Run third, after generate_sales.py and generate_prior_year.py. Detail covers Dec 1, 2025 to Nov 30, 2026 (stock and bank run to Dec 6)."""
import csv, os, random
from datetime import date, timedelta as td
from collections import defaultdict
R = random.Random(20261231); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n + '.csv'))))
def w(n, rows):
    with open(os.path.join(D, n + '.csv'), 'w', newline='') as f: c = csv.DictWriter(f, rows[0].keys(), lineterminator='\n'); c.writeheader(); c.writerows(rows)
c2 = lambda x: int(round(x * 100)); m2 = lambda c: f'{c/100:.2f}'                # all money is held in whole cents
Y0, Y1, NOW, W1 = date(2025, 12, 1), date(2026, 11, 30), date(2026, 12, 6), date(2026, 12, 7)
ds = date.fromisoformat; days = lambda a, b: [a + td(i) for i in range((b - a).days + 1)]
def bd(d):
    while d.weekday() > 4: d += td(1)
    return d
P = {r['sku']: r for r in rd('products')}; COST = {s: c2(float(r['unit_cost'])) for s, r in P.items()}; INC = {r['month']: r for r in rd('monthly_income_statement')}
CW, VW = 'PRO-001', 'PRO-002'; LB = next(s for s, r in P.items() if r['product'] == 'Lemon BCAA')
TUBS = {s for s, r in P.items() if r['product'].endswith('whey') and r['size'] == '2 lb'}
# ---- daily sales by channel (net of refunds) and daily units, from the sales files
net = {c: defaultdict(int) for c in ('Website','Amazon','Wholesale','TikTok Shop')}; unit = defaultdict(int); amz = defaultdict(float); ol = defaultdict(list)
gross = {c: defaultdict(int) for c in net}; back = {c: defaultdict(int) for c in net}
for r in rd('website_order_lines'): d = ds(r['order_date']); v = c2(float(r['net_sales'])); gross['Website'][d] += v; unit[r['sku'], d] += int(r['units']); ol[r['order_id']].append(r)
for r in rd('website_refunds'):
    d = ds(r['refund_date'])
    for x in ol[r['order_id']]: back['Website'][d] += c2(float(x['net_sales'])); unit[x['sku'], d] -= int(x['units'])
aun, aov = defaultdict(int), defaultdict(int)
for ch, f in (('Amazon', 'amazon_daily_sales'), ('TikTok Shop', 'tiktok_daily_sales')):
    for r in rd(f):
        d = ds(r['date']); a, b = c2(float(r['sales'])), c2(float(r['refunds'])); u = int(r['units_sold']) - int(r['units_refunded']); gross[ch][d] += a; back[ch][d] += b; unit[r['sku'], d] += u
        if ch == 'Amazon':
            if r['sku'] in TUBS: aun[d] += u
            else: aov[d] += a - b
INV = defaultdict(int); IM = {}
for r in rd('wholesale_invoice_lines'):
    d = ds(r['invoice_date']); v = c2(float(r['net_sales'])); gross['Wholesale'][d] += v; unit[r['sku'], d] += int(r['units']); INV[r['invoice_id']] += v; IM[r['invoice_id']] = (d, ds(r['due_date']), r['customer_id'])
ALLD = days(date(2024, 12, 1), Y1)
for c in net:
    for d in ALLD: net[c][d] = gross[c][d] - back[c][d]
YD = days(Y0, Y1); tot = {c: sum(net[c][d] for d in YD) for c in net}
known = .045 * tot['Website'] + .054 * tot['Wholesale'] + .10 * tot['TikTok Shop'] + .15 * tot['Amazon'] + sum(aun[d] * (385 if d >= date(2026, 9, 1) else 310) for d in YD)
OTH = (154_800_000 - known) / sum(aov[d] for d in YD)
def fee(c, d):
    if c == 'Amazon': return round(.15 * net[c][d] + aun[d] * (385 if d >= date(2026, 9, 1) else 310) + OTH * aov[d])
    return round({'Website': .045, 'Wholesale': .054, 'TikTok Shop': .10}[c] * net[c][d])
WKU = {s: sum(unit[s, d] for d in YD) * 7 / 365 for s in P}                         # average weekly units, last 12 months
# ---- expected sales, December 2026 to March 2027: December up 9.8% on last year, then level with last year (the 2027 budget)
G = 1.098
def expd(c, d):
    if d <= Y1: return net[c][d]
    a = [x for x in ALLD if x >= Y0 and x.month == d.month]; return round(sum(net[c][x] for x in a) / len(a) * (G if d.month == 12 else 1))
def expfee(c, d): return fee(c, d) if d <= Y1 else round(expd(c, d) * {'Website': .045, 'TikTok Shop': .10, 'Amazon': AF}[c])
AF = sum(fee('Amazon', d) for d in days(date(2026, 9, 1), Y1)) / sum(net['Amazon'][d] for d in days(date(2026, 9, 1), Y1))
TAX = .08 * .82                                                                    # 8% average rate, 82% of website sales are taxable
taxd = lambda d: round(expd('Website', d) * TAX)
# ---- money coming in
BK = []                                                                            # date, type, description, cents, account code
def payouts(a, b, sink):
    byday = defaultdict(int)
    for d in days(a - td(6), b): byday[bd(d + td(2))] += expd('Website', d) - expfee('Website', d) + taxd(d)
    for d, v in byday.items():
        if a <= d <= b: sink(d, 'Website payout', 'Shopify payout', v)
    d = date(2026, 12, 16)
    while d > a: d -= td(14)
    while d <= b:
        if d >= a: sink(d, 'Amazon payout', 'Amazon two-week settlement', sum(expd('Amazon', x) - expfee('Amazon', x) for x in days(d - td(16), d - td(3))))
        d += td(14)
    d = a
    while d.weekday() != 3: d += td(1)
    while d <= b: sink(d, 'TikTok Shop payout', 'TikTok Shop weekly payout', sum(expd('TikTok Shop', x) - expfee('TikTok Shop', x) for x in days(d - td(10), d - td(4)))); d += td(7)
payouts(Y0, NOW, lambda d, t, n, v: BK.append([d, t, n, v]))
cust = {r['customer_id']: r['customer'] for r in rd('wholesale_customers')}; slow = set(R.sample(sorted(cust), 8)); open_inv = []; PAID = {}
for i in sorted(INV):
    d, due, c = IM[i]; pay = bd(due + td(R.choice([-2, -1, 0, 0, 0, 1, 2, 3, 4]) + (R.randint(6, 14) if c in slow else 0)))
    if pay <= NOW: PAID[i] = pay
    if pay < Y0: continue
    if pay <= NOW: BK.append([pay, 'Wholesale receipt', f'{cust[c]} {i}', INV[i]])
    else: open_inv.append((i, d, due, c, INV[i]))
WFEE = lambda d: fee('Wholesale', d)                                               # sales commission and freight on wholesale, paid monthly
# ---- money going out: everything except suppliers
def fridays(y, m): return [d for d in days(date(y, m, 1), date(y + (m == 12), m % 12 + 1, 1) - td(1)) if d.weekday() == 4]
def split(v, n):
    a = [v // n] * n; a[-1] += v - sum(a); return a
MON = [(2025, 12)] + [(2026, m) for m in range(1, 12)]; key = lambda y, m: f'{y}-{m:02d}'
OTHR = [(1, 'Rent', 3_800_000), (10, 'Packaging and supplies', 2_150_000), (15, 'Software and systems', 1_450_000), (25, 'Insurance, utilities and other', 2_450_000)]
ADS = {}
for y, m in MON + [(2026, 12)]:
    ad = int(INC[key(y, m)]['advertising']) * 100 if (y, m) != (2026, 12) else round(int(INC['2025-12']['advertising']) * 100 * G)
    ADS[y, m] = ad
    for d, v in zip(fridays(y, m), split(ad, len(fridays(y, m)))):
        if d <= NOW: BK.append([d, 'Advertising', 'Online advertising', -v])
    for dd, n, v in OTHR:
        d = bd(date(y, m, dd))
        if d <= NOW: BK.append([d, n, n, -v])
    if (y, m) != (2026, 12):
        ds_ = [x for x in YD if (x.year, x.month) == (y, m)]; d = bd(date(y, m, 28)); d = d if d.month == m else d - td(3)
        BK.append([d, 'Wholesale selling costs', 'Sales commission and freight', -sum(WFEE(x) for x in ds_)])
d = date(2026, 12, 18); PAY = 10_500_000
while d - td(14) >= Y0: d -= td(14)
while d <= NOW: BK.append([d, 'Payroll', 'Staff pay and payroll taxes', -PAY]); d += td(14)
# bank loan: $840,000 borrowed in November 2023 to fit out a larger warehouse, 84 monthly payments of $10,000 plus 7% interest, ends November 2030
LOAN0, PRIN, RATE = 60_000_000, 1_000_000, .07; bal = LOAN0; INTR = {}
for y, m in MON:
    d = bd(date(y, m, 5)); it = round(bal * RATE / 12); INTR[d] = it; BK.append([d, 'Loan repayment', 'Bank loan: $10,000 off the balance plus interest', -(PRIN + it)]); bal -= PRIN
for q, dd in (((2025, 10, 11, 12), date(2026, 1, 20)), ((2026, 1, 2, 3), date(2026, 4, 20)), ((2026, 4, 5, 6), date(2026, 7, 20)), ((2026, 7, 8, 9), date(2026, 10, 20))):
    BK.append([dd, 'Sales tax', f'Quarterly sales tax, months {q[1]} to {q[3]} of {q[0]}', -sum(taxd(x) for x in ALLD if x.year == q[0] and x.month in q[1:])])
# ---- the 13 weeks ahead: fixed items first, supplier bills fill the gap to the agreed cash path
BASE = [188,172,150,131,96,64,84,144,201,246,224,266,291]; OPEN_BANK = 16_050_000
wk = lambda d: (d - W1).days // 7 + 1; CAL = []
END = W1 + td(13 * 7 - 1)
cal = lambda d, t, n, v, basis: CAL.append([d, t, n, v, basis])
payouts(W1, END, lambda d, t, n, v: cal(d, t, n, v, 'Expected sales and payout dates'))
for i, d, due, c, v in open_inv: cal(max(bd(due), W1), 'Wholesale receipt', f'{cust[c]} {i}', v, 'Open invoice')
exw = lambda y, m: sum(expd('Wholesale', x) for x in days(date(y, m, 1), date(y + (m == 12), m % 12 + 1, 1) - td(1)))
wk7 = 16_100_000 - sum(v for d, t, n, v, b in CAL if wk(d) == 7 and v > 0); decw = exw(2026, 12)
for k in (5, 6, 8): cal(W1 + td(7*k - 4), 'Wholesale receipt', 'December invoices, expected', (decw - wk7) // 3, 'Expected sales, 30-day terms')
cal(W1 + td(45), 'Wholesale receipt', 'December invoices, expected', wk7, 'Expected sales, 30-day terms')
for k, sh in ((9, .38), (10, .25), (11, .12), (12, .25)): cal(W1 + td(7*k - 4), 'Wholesale receipt', 'January invoices, expected', round(exw(2027, 1) * sh), 'Expected sales, 30-day terms')
cal(W1 + td(87), 'Wholesale receipt', 'February invoices, expected', exw(2027, 2) // 4, 'Expected sales, 30-day terms')
ADS[2027, 1], ADS[2027, 2], ADS[2027, 3] = (int(INC[f'2026-0{m}']['advertising']) * 100 for m in (1, 2, 3))
for y, m in ((2026, 12), (2027, 1), (2027, 2), (2027, 3)):
    fr = fridays(y, m); a = split(ADS[y, m], len(fr))
    if (y, m) == (2027, 1): i7 = [wk(d) for d in fr].index(7); a = split(ADS[y, m] - 4_500_000, len(fr) - 1); a.insert(i7, 4_500_000)
    for d, v in zip(fr, a):
        if W1 <= d <= END: cal(d, 'Advertising', 'Online advertising' + (', new year campaign' if wk(d) == 7 else ''), -v, 'Marketing plan')
    for dd, n, v in OTHR:
        d = bd(date(y, m, dd))
        if W1 <= d <= END: cal(d, n, n, -v, 'Regular payment')
    d = bd(date(y, m, 28)); d = d if d.month == m else d - td(3)
    if d <= END: cal(d, 'Wholesale selling costs', 'Sales commission and freight', -round(.054 * exw(y, m)), 'Expected sales')
    d = bd(date(y, m, 5)); it = round(bal * RATE / 12)
    if W1 <= d <= END: cal(d, 'Loan repayment', 'Bank loan: $10,000 off the balance plus interest', -(PRIN + it), 'Loan agreement')
    if (y, m) == (2026, 12): INTR[d] = it
    bal -= PRIN
cal(date(2026, 12, 15), 'Income tax', 'Quarterly income tax estimate', -5_800_000, 'Tax calendar')
for i, d in enumerate((date(2026, 12, 22), date(2027, 1, 7), date(2027, 2, 18))): cal(d, 'Equipment', f'Warehouse packing system, payment {i+3} of 5', -6_000_000, 'Signed contract')
# automated warehouse packing system (conveyors, box maker, weigh-and-label machine), $600,000 under a signed contract: $150,000 deposit, $270,000 on delivery, then 3 x $60,000
BK.append([date(2026, 6, 12), 'Equipment', 'Warehouse packing system, payment 1 of 5', -15_000_000]); BK.append([date(2026, 11, 27), 'Equipment', 'Warehouse packing system, payment 2 of 5', -27_000_000])
d = date(2026, 12, 18)
while d <= END: cal(d, 'Payroll', 'Staff pay and payroll taxes', -PAY, 'Payroll calendar'); d += td(14)
cal(date(2027, 1, 20), 'Sales tax', 'Quarterly sales tax, October to December', -sum(taxd(x) for x in days(date(2026, 10, 1), date(2026, 12, 31))), 'Website sales, 8% on the 82% that is taxable')
run = OPEN_BANK; GAP = {}
for k in range(1, 14):
    f = sum(v for d, t, n, v, b in CAL if wk(d) == k); GAP[k] = run + f - BASE[k-1] * 100_000; run = BASE[k-1] * 100_000
# ---- stock and purchases
LEAD = {s: int(P[s]['lead_time_weeks']) for s in P}; SUP = {s: P[s]['supplier'] for s in P}
DEC = {s: round(WKU[s] * 6 / 7) for s in P}
def used(s, a, b):                                                                 # units sold from day a up to, not including, day b
    return sum(unit[s, d] if d <= Y1 else WKU[s] / 7 for d in days(a, b - td(1)))
S0 = date(2025, 9, 1); DEL = []                                                    # deliveries: receive date, supplier, {sku: units}
def back28(a):
    out = []
    while a >= S0: out.append(a); a -= td(28)
    return out[::-1]
short = {'Corvane Blending':'C', 'Fenmark Labs':'F', 'Pellston Foods':'P', 'Orrick Trading':'O', 'Northlake Ingredients':'N'}; full = {v: k for k, v in short.items()}
FIXED = {CW: 16500, VW: 19200, LB: 2400}
LAST = {'C': date(2026, 10, 12), 'F': date(2026, 10, 19), 'P': date(2026, 10, 26), 'O': date(2026, 11, 2), 'N': date(2026, 11, 11)}
stock0 = {}; HIST = defaultdict(dict)
for s in P:
    k = short[SUP[s]]; dates = back28(LAST[k]); cur, last, cover = used(s, S0, S0 + td(84)), S0, 91
    if s == LB: dates = [date(2026, 3, 9)]; cur = used(s, S0, date(2026, 3, 9)) + 180
    stock0[s] = round(cur); cur = stock0[s]
    for i, d in enumerate(dates):
        cur -= used(s, last, d); last = d
        if s in FIXED and i == len(dates) - 1: q = round(FIXED[s] + used(s, d, date(2026, 12, 1)) + DEC[s] - cur)
        else: q = max(0, 12 * round((used(s, d, d + td(cover)) - cur) / 12))
        assert q >= 0, (s, q)
        if q: HIST[k, d][s] = q; cur += q
for (k, d), q in sorted(HIST.items(), key=lambda x: (x[0][1], x[0][0])): DEL.append([d, k, q, None])
it = [s for s in P if short[SUP[s]] == 'N' and s not in FIXED]; base = sum(WKU[s] * COST[s] for s in it)
DEL.append([date(2026, 12, 9), 'N', {s: 12 * round(9_000_000 * WKU[s] / base / 12) or 12 for s in it}, None])     # paid in November, arrives this week
SHARE = {1:{'C':1}, 2:{'N':.39,'F':.35,'C':.26}, 3:{'P':1}, 4:{'C':.42,'O':.12,'N':.46}, 5:{'C':.57,'N':.43}, 6:{'F':.41,'N':.25,'C':.34}, 8:{'P':1}, 9:{'F':1}, 10:{'C':1}, 11:{'P':.58,'C':.42}, 12:{'C':1}, 13:{'O':1}}
run = OPEN_BANK; ACT = []
for k in range(1, 14):
    fixed = sum(v for d, t, n, v, b in CAL if wk(d) == k); target = run + fixed - BASE[k-1] * 100_000; paid = 0; due = W1 + td(7*k - 5)
    parts = list(SHARE.get(k, {}).items())
    for j, (x, sh) in enumerate(parts):
        goal = target - paid if j == len(parts) - 1 else round(target * sh); it = [s for s in P if short[SUP[s]] == x and s not in FIXED]
        base = sum(WKU[s] * COST[s] for s in it); q = {s: 12 * int(goal * WKU[s] / base / 12) for s in it}; left = goal - sum(q[s] * COST[s] for s in it)
        for s in sorted(it, key=lambda s: -COST[s]):                               # top up in single units so the bill lands on the amount
            n = left // COST[s] if s in sorted(it, key=lambda s: COST[s])[:3] else min(left // COST[s], 12); q[s] += n; left -= n * COST[s]
        q = {s: n for s, n in q.items() if n}; paid += sum(n * COST[s] for s, n in q.items())
        DEL.append([due - td(42) + td(70) if x == 'N' else due - td(30), x, q, due])
    run += fixed - paid; ACT.append(run)
PO, pn = [], 7001
for d, k, q, due in sorted(DEL, key=lambda x: (x[0] - td(7 * min(LEAD[s] for s in x[2])), x[1])):
    groups = defaultdict(dict)
    for s, n in q.items(): groups[LEAD[s]][s] = n
    for L, g in groups.items():
        od = d - td(7 * L); dd = due or (od + td(42) if k == 'N' else d + td(30)); PO.append(dict(po=f'PO{pn}', sup=full[k], ordered=od, received=d, due=dd, pay=bd(dd), lines=g, val=sum(n * COST[s] for s, n in g.items()))); pn += 1
for p in PO:
    if Y0 <= p['pay'] <= NOW: BK.append([p['pay'], 'Supplier payment', f"{p['sup']} {p['po']}", -p['val']])
    elif p['pay'] > NOW: cal(p['pay'], 'Supplier payment', f"{p['sup']} {p['po']}", -p['val'], 'Bill received' if p['received'] <= NOW and p['sup'] != full['N'] else 'Order already placed')
# ---- tax, owners and the opening balance
for d in (date(2025, 12, 15), date(2026, 4, 15), date(2026, 6, 15), date(2026, 9, 15)): BK.append([d, 'Income tax', 'Quarterly income tax estimate', -5_500_000])
OPEN0 = 24_000_000; spare = OPEN0 + sum(x[3] for x in BK) - OPEN_BANK; KEEP = 9_000_000
# owners are paid what is spare each quarter, always leaving at least $90,000 through to the end of the period
OWN = [date(2026, 3, 27), date(2026, 6, 26), date(2026, 9, 25), date(2026, 11, 27), date(2026, 12, 3)]; flow = defaultdict(int); sh = []
for x in BK: flow[x[0]] += x[3]
def path(taken):
    b, out = OPEN0, {}
    for d in days(Y0, NOW): b += flow[d] - sum(v for q, v in zip(OWN, taken) if q == d); out[d] = b
    return out
for d, part in zip(OWN[:3], (.4, .5, 1)):
    room = min(v for x, v in path(sh).items() if d <= x < OWN[4]) - KEEP; sh.append(max(0, int(room * part)) // 500_000 * 500_000)
sh += [0, spare - sum(sh)]
for d, v in zip(OWN, sh):
    if v: BK.append([d, 'Owners', 'Payment to owners', -v])
order = {'Website payout':0,'Amazon payout':1,'TikTok Shop payout':2,'Wholesale receipt':3}
BK.sort(key=lambda x: (x[0], order.get(x[1], 9), x[2])); b = OPEN0; bank = [dict(date='2025-12-01', type='Opening balance', description='Balance brought forward', money_in='', money_out='', balance=m2(OPEN0))]
for d, t, n, v in BK: b += v; bank.append(dict(date=d.isoformat(), type=t, description=n, money_in=m2(v) if v > 0 else '', money_out=m2(-v) if v < 0 else '', balance=m2(b)))
w('bank_transactions', bank)
# ---- stock files
rec = defaultdict(int)
for p in PO:
    for s, n in p['lines'].items(): rec[s, p['received']] += n
at = lambda s, d: stock0[s] + sum(n for (x, r), n in rec.items() if x == s and r <= d) - sum(unit[s, x] for x in days(S0, min(d, Y1)))
mv, soh, bat = [], [], []
NOBB = {s for s in P if P[s]['supplier'] == 'Orrick Trading'}
for s in P:
    rs = sorted((d, n) for (x, d), n in rec.items() if x == s); o = at(s, date(2025, 11, 30))
    for y, m in MON:
        dd = [x for x in YD if (x.year, x.month) == (y, m)]; r_ = sum(n for d, n in rs if dd[0] <= d <= dd[-1]); u = sum(unit[s, x] for x in dd); mv.append(dict(month=key(y, m), sku=s, opening=o, received=r_, sold=u, closing=o + r_ - u)); o += r_ - u
    r_ = sum(n for d, n in rs if date(2026, 12, 1) <= d <= NOW); now = o + r_ - DEC[s]; mv.append(dict(month='2026-12 to Dec 6', sku=s, opening=o, received=r_, sold=DEC[s], closing=now))
    coming = [(p['received'], p['lines'][s], p['po']) for p in PO if s in p['lines'] and p['received'] > NOW]
    soh.append(dict(as_of=NOW.isoformat(), sku=s, product=P[s]['product'], size=P[s]['size'], units_on_hand=now, unit_cost=m2(COST[s]), value=m2(now * COST[s]), avg_weekly_units=f'{WKU[s]:.1f}', lead_time_weeks=LEAD[s], units_on_order=sum(n for _, n, _ in coming), next_delivery=min(coming)[0].isoformat() if coming else ''))
    left = now
    for d, n in reversed([x for x in rs if x[0] <= NOW]):
        if left <= 0: break
        t = min(left, n); left -= t; bb = '' if s in NOBB else (W1 + td(140) if s == LB else d + td(R.randint(500, 560) if P[s]['group'] != 'Bars, shakers and accessories' else R.randint(270, 300))).isoformat()
        bat.append(dict(sku=s, batch=f"{s.replace('-', '')}-{d:%y%m%d}", received=d.isoformat(), units=t, best_by=bb))
    if left > 0: bat.append(dict(sku=s, batch=f"{s.replace('-', '')}-250901", received='2025-09-01', units=left, best_by='' if s in NOBB else '2027-06-30'))
w('stock_movements', mv); w('stock_on_hand', soh); w('stock_batches', bat)
SHOW_ = [p for p in PO if p['received'] >= Y0 or p['pay'] >= Y0]
w('purchase_orders', [dict(po_number=p['po'], supplier=p['sup'], sku=s, units=n, unit_cost=m2(COST[s]), line_value=m2(n * COST[s]), order_date=p['ordered'].isoformat(), delivery_date=p['received'].isoformat(), delivered='Yes' if p['received'] <= NOW else 'No', payment_due=p['due'].isoformat(), paid_date=p['pay'].isoformat() if p['pay'] <= NOW else '') for p in SHOW_ for s, n in p['lines'].items()])
w('unpaid_supplier_orders', [dict(as_of=NOW.isoformat(), po_number=p['po'], supplier=p['sup'], amount=m2(p['val']), payment_due=p['due'].isoformat(), goods_received='Yes' if p['received'] <= NOW else 'No') for p in PO if p['pay'] > NOW])
w('unpaid_wholesale_invoices', [dict(as_of=NOW.isoformat(), invoice_id=i, customer_id=c, customer=cust[c], invoice_date=d.isoformat(), due_date=due.isoformat(), amount=m2(v), days_late=max(0, (NOW - due).days)) for i, d, due, c, v in open_inv])
CAL.sort(key=lambda x: (x[0], -x[3])); w('cash_calendar', [dict(week=wk(d), week_starting=(W1 + td(7 * wk(d) - 7)).isoformat(), date=d.isoformat(), type=t, description=n, amount=m2(v), basis=b_) for d, t, n, v, b_ in CAL])
# ---- accounts: double-entry ledger to November 30
ACC = {1000:('Bank','Asset'),1100:('Wholesale customers owe us','Asset'),1110:('Shopify payouts on the way','Asset'),1120:('Amazon balance','Asset'),1130:('TikTok Shop balance','Asset'),1200:('Stock','Asset'),1250:('Paid to suppliers in advance','Asset'),1500:('Equipment','Asset'),1590:('Depreciation to date','Asset'),
 2000:('Supplier bills to pay','Liability'),2100:('Salaries owed','Liability'),2200:('Sales tax owed','Liability'),2300:('Income tax owed','Liability'),2500:('Bank loan','Liability'),3000:('Owners’ equity','Equity'),3100:('Payments to owners','Equity'),
 4000:('Website sales','Income'),4010:('Amazon sales','Income'),4020:('Wholesale sales','Income'),4030:('TikTok Shop sales','Income'),4100:('Website refunds','Income'),4110:('Amazon refunds','Income'),4130:('TikTok Shop refunds','Income'),
 5000:('Product cost','Cost'),5100:('Website fees','Cost'),5110:('Amazon fees','Cost'),5120:('Wholesale selling costs','Cost'),5130:('TikTok Shop fees','Cost'),6000:('Advertising','Cost'),6100:('Salaries','Cost'),6200:('Rent','Cost'),6210:('Packaging and supplies','Cost'),6220:('Software and systems','Cost'),6230:('Insurance, utilities and other','Cost'),7000:('Depreciation','Cost'),7100:('Loan interest','Cost'),7200:('Income tax','Cost')}
GL = []; jn = [1]
def post(d, ref, *ls):                                                             # lines: (account, + debit / - credit)
    ls = [(a, v) for a, v in ls if v]; assert sum(v for _, v in ls) == 0, (d, ref, ls)
    for a, v in ls: GL.append((d, f'J{jn[0]:05d}', ref, a, v))
    jn[0] += 1 if ls else 0
AR = {'Website':(1110,4000,4100,5100), 'Amazon':(1120,4010,4110,5110), 'TikTok Shop':(1130,4030,4130,5130)}
cogs = lambda d: sum(unit[s, d] * COST[s] for s in P); pre = date(2025, 11, 30)
recv = lambda c, d: net[c][d] - fee(c, d) + (taxd(d) if c == 'Website' else 0)
def owed(c):                                                                       # sales before Dec 1, 2025 not yet paid out
    if c == 'Website': return sum(recv(c, d) for d in days(pre - td(9), pre) if bd(d + td(2)) >= Y0)
    if c == 'TikTok Shop': f = next(x for x in days(Y0, NOW) if x.weekday() == 3); return sum(recv(c, d) for d in days(f - td(10), pre))
    f = min(x[0] for x in BK if x[1] == 'Amazon payout'); return sum(recv(c, d) for d in days(f - td(16), pre))
op = {1000: OPEN0, 1100: sum(INV[i] for i in INV if IM[i][0] < Y0 and (i not in PAID or PAID[i] >= Y0)), 1110: owed('Website'), 1120: owed('Amazon'), 1130: owed('TikTok Shop'), 1200: sum(at(s, pre) * COST[s] for s in P), 1500: 72_000_000, 1590: -24_000_000,
      1250: sum(p['val'] for p in PO if p['pay'] < Y0 and p['received'] >= Y0), 2000: -sum(p['val'] for p in PO if p['received'] < Y0 and p['pay'] >= Y0), 2100: -4_200_000, 2200: -sum(taxd(d) for d in days(date(2025, 10, 1), pre)), 2300: -3_600_000, 2500: -LOAN0}
op[3000] = -sum(op.values()); post(Y0, 'Opening balances', *op.items())
for d in YD:
    for c, (a, s4, r4, f5) in AR.items():
        t = taxd(d) if c == 'Website' else 0; post(d, f'{c} sales, refunds and fees', (a, recv(c, d)), (s4, -gross[c][d]), (r4, back[c][d]), (f5, fee(c, d)), (2200, -t))
    if gross['Wholesale'][d]: post(d, 'Wholesale invoices', (1100, gross['Wholesale'][d]), (4020, -gross['Wholesale'][d]))
    g = cogs(d); post(d, 'Cost of products sold', (5000, g), (1200, -g))
for p in PO:
    if Y0 <= p['received'] <= Y1: post(p['received'], f"Goods received {p['po']}", (1200, p['val']), (1250 if p['pay'] < p['received'] else 2000, -p['val']))
MAP = {'Website payout':1110,'Amazon payout':1120,'TikTok Shop payout':1130,'Wholesale receipt':1100,'Advertising':6000,'Rent':6200,'Packaging and supplies':6210,'Software and systems':6220,'Insurance, utilities and other':6230,'Wholesale selling costs':5120,'Payroll':2100,'Sales tax':2200,'Income tax':2300,'Owners':3100,'Equipment':1500}
prepaid = {p['po'] for p in PO if p['pay'] < p['received']}
for d, t, n, v in BK:
    if d > Y1: continue
    if t == 'Loan repayment': post(d, n, (1000, v), (2500, PRIN), (7100, INTR[d]))
    elif t == 'Supplier payment': post(d, n, (1000, v), (1250 if n.split()[-1] in prepaid else 2000, -v))
    else: post(d, n, (1000, v), (MAP[t], -v))
for y, m in MON:
    e = max(x for x in YD if (x.year, x.month) == (y, m)); post(e, 'Monthly salaries', (6100, 22_750_000), (2100, -22_750_000)); post(e, 'Monthly depreciation', (7000, 800_000), (1590, -800_000)); post(e, 'Monthly income tax estimate', (7200, 1_880_000), (2300, -1_880_000))
GL.sort(key=lambda x: (x[0], x[1])); w('general_ledger', [dict(date=d.isoformat(), journal=j, description=r, account=a, account_name=ACC[a][0], debit=m2(v) if v > 0 else '', credit=m2(-v) if v < 0 else '') for d, j, r, a, v in GL])
w('chart_of_accounts', [dict(account=a, name=n, type=t) for a, (n, t) in ACC.items()])
tb = []
for y, m in MON:
    e = max(x for x in YD if (x.year, x.month) == (y, m)); z = defaultdict(int)
    for d, j, r, a, v in GL:
        if d <= e: z[a] += v
    for a in ACC: tb.append(dict(month=key(y, m), account=a, name=ACC[a][0], type=ACC[a][1], debit=m2(z[a]) if z[a] > 0 else '', credit=m2(-z[a]) if z[a] < 0 else ''))
w('trial_balance', tb)
if __name__ == '__main__':
    print('owners', [x/100 for x in sh], 'cash path', [round(x/100) for x in ACT]); mn = min((float(r['balance']), r['date']) for r in bank); print('lowest bank', mn, [(m, next(r['balance'] for r in reversed(bank) if r['date'][:7] == m)) for m in sorted({r['date'][:7] for r in bank})])
    z = {a: 0 for a in ACC}
    for *_, a, v in GL: z[a] += v
    print({ACC[a][0]: round(v/100) for a, v in z.items()}); print('opening', {ACC[a][0]: round(v/100) for a, v in op.items()})
    lowst = min((at(s, d), s, d) for s in P for d in YD[::7]); print('lowest stock', lowst, 'stock value', sum(float(r['value']) for r in soh))
    cv = sorted(((r['units_on_hand'] / float(r['avg_weekly_units']) - r['lead_time_weeks'], (r['units_on_hand'] + r['units_on_order']) / float(r['avg_weekly_units']) - r['lead_time_weeks'], r['product'], r['size'], r['units_on_hand'], r['units_on_order'], r['next_delivery']) for r in soh), key=lambda x: x[1]); print(*cv[:12], sep='\n'); print('...', *cv[-5:], sep='\n')
