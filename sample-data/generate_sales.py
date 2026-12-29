"""Harborline Nutrition (fictional) sample data, part 1: products, customers, sales.
Learning and demo project. Every name and figure is invented. Same seed = same files.
Run: python3 generate_sales.py   -> writes the latest year to ./data/current (then run generate_prior_year.py)"""
import csv, random, os
from datetime import date, timedelta
from collections import defaultdict
R = random.Random(20261229)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'current'); os.makedirs(OUT, exist_ok=True)
START, END = date(2025, 12, 1), date(2026, 11, 30)
DAYS = [START + timedelta(i) for i in range((END - START).days + 1)]
MONTHS = sorted({(d.year, d.month) for d in DAYS})
MDAYS = {m: [d for d in DAYS if (d.year, d.month) == m] for m in MONTHS}
# ---- targets from the company profile ($)
REV = dict(zip(MONTHS, [x * 1e6 for x in [1.11,.94,.90,.96,.93,.95,.92,.94,.97,1.01,1.05,1.32]]))
CH = ['Website', 'Amazon', 'Wholesale', 'TikTok Shop']
CHREV = dict(zip(CH, [4.8e6, 4.2e6, 1.8e6, 1.2e6]))
GROUPS = ['Protein powder','Pre-workout and energy','Vitamins and general health','BCAAs and other amino acids','Bars, shakers and accessories']
MIX = {'Website':[2000,750,830,680,540], 'Amazon':[2550,520,540,350,240], 'Wholesale':[1000,300,160,200,140], 'TikTok Shop':[450,330,170,170,80]}
VISITS, ORDERS, TOTAL_COST = 4_615_385, 120_000, 3.36e6
def w(name, head, rows):
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        c = csv.writer(f, lineterminator='\n'); c.writerow(head); c.writerows(rows)
# ---- products
def combos(bases, n, used=None):
    out = [(b, f, s, p) for b, s, p, fl in bases for f in fl]
    assert len(out) == n, (len(out), n); return out
P = []
def add(g, code, bases, n, sup, lead):
    for i, (b, f, s, p) in enumerate(combos(bases, n), 1):
        P.append(dict(sku=f'{code}-{i:03d}', name=(f + ' ' + b).strip().capitalize(), group=g, size=s, price=p, sup=sup, lead=lead))
add(GROUPS[0],'PRO',[('whey','2 lb',29.99,['Chocolate','Vanilla','Strawberry','Cookies and cream','Salted caramel','Banana','Peanut butter','Unflavored']),
  ('whey','5 lb',62.99,['Chocolate','Vanilla','Strawberry','Cookies and cream','Salted caramel','Peanut butter']),
  ('whey isolate','2 lb',39.99,['Chocolate','Vanilla','Strawberry','Mocha','Unflavored']),
  ('casein','2 lb',36.99,['Chocolate','Vanilla','Cookies and cream']),
  ('plant protein','2 lb',34.99,['Chocolate','Vanilla','Berry','Chai','Unflavored']),
  ('mass gainer','6 lb',54.99,['Chocolate','Vanilla','Strawberry'])],30,'Northlake Ingredients',10)
add(GROUPS[1],'PRE',[('pre-workout','30 servings',34.99,['Fruit punch','Blue raspberry','Watermelon','Green apple','Grape','Peach mango']),
  ('stimulant-free pre-workout','30 servings',34.99,['Fruit punch','Lemonade','Watermelon','Orange']),
  ('energy drink mix','40 servings',27.99,['Cherry lime','Citrus','Blue raspberry','Tropical','Black cherry','Iced tea']),
  ('energy chews','30 pieces',18.99,['Orange','Berry','Lemon','Watermelon']),('caffeine tablets','100 tablets',12.99,['']),('beetroot powder','30 servings',24.99,[''])],22,'Corvane Blending',8)
add(GROUPS[2],'VIT',[(n,s,p,['']) for n,s,p in [('men’s multivitamin','90 tablets',22.99),('women’s multivitamin','90 tablets',22.99),('multivitamin gummies','60 gummies',19.99),
  ('vitamin D3','120 softgels',14.99),('vitamin C','120 tablets',12.99),('vitamin B complex','90 capsules',14.99),('vitamin K2 and D3','60 capsules',19.99),('zinc','100 tablets',10.99),
  ('magnesium glycinate','120 capsules',21.99),('magnesium citrate','120 capsules',17.99),('iron','90 capsules',11.99),('calcium','120 tablets',12.99),('omega-3 fish oil','120 softgels',24.99),
  ('algae omega-3','60 softgels',29.99),('probiotic','30 capsules',27.99),('digestive enzymes','60 capsules',22.99),('fiber powder','60 servings',19.99),('greens powder','30 servings',34.99),
  ('reds powder','30 servings',32.99),('collagen peptides','40 servings',29.99),('marine collagen','30 servings',34.99),('turmeric','90 capsules',18.99),('ashwagandha','60 capsules',19.99),
  ('melatonin','60 tablets',9.99),('joint support','90 capsules',26.99),('hair, skin and nails','60 capsules',21.99),('electrolyte powder','30 servings',24.99),('apple cider vinegar gummies','60 gummies',17.99)]],28,'Fenmark Labs',6)
add(GROUPS[3],'AMI',[('BCAA','30 servings',26.99,['Lemon','Fruit punch','Watermelon','Blue raspberry','Mango','Unflavored']),
  ('EAA','30 servings',32.99,['Lemon lime','Berry','Peach','Tropical']),('creatine monohydrate','60 servings',27.99,['','Fruit punch','Blue raspberry']),('creatine gummies','90 gummies',29.99,['Sour apple']),
  ('glutamine','60 servings',24.99,['']),('beta-alanine','60 servings',22.99,['']),('citrulline malate','50 servings',26.99,['']),('taurine','100 servings',16.99,['']),('L-carnitine','60 capsules',21.99,['']),('HMB','60 capsules',29.99,[''])],20,'Corvane Blending',8)
add(GROUPS[4],'BAR',[('protein bars, box of 12','12 bars',29.99,['Chocolate brownie','Peanut butter','Cookie dough','Lemon cake','Birthday cake','White chocolate']),
  ('protein crisps, box of 8','8 bags',22.99,['Barbecue','Sour cream','Nacho']),('protein cookies, box of 12','12 cookies',27.99,['Chocolate chip','Snickerdoodle']),
  ('shaker bottle','24 oz',10.99,['Black','White','Blue']),('steel shaker','26 oz',24.99,['Black','Silver']),('pill organizer','7 day',7.99,['']),('gym towel','One size',12.99,['']),('lifting straps','Pair',14.99,['']),('funnel and scoop set','Set',6.99,[''])],20,'Pellston Foods',7)
for p in P:
    if p['group'] == GROUPS[4] and any(k in p['name'].lower() for k in ('shaker','organizer','towel','straps','funnel')): p['sup'], p['lead'] = 'Orrick Trading', 12
assert len(P) == 120 and len({p['sku'] for p in P}) == 120
CW, VW, LB = P[0], P[1], next(p for p in P if p['name'] == 'Lemon bcaa')
for p in P: p['name'] = p['name'].replace('bcaa','BCAA').replace('eaa','EAA').replace('Hmb','HMB').replace(' d3',' D3').replace('Vitamin k2','Vitamin K2')
for p in P:
    for a, b in (('Vitamin c','Vitamin C'),('Vitamin b complex','Vitamin B complex')):
        if p['name'] == a: p['name'] = b
TUBS = P[:8]                                             # 2 lb whey
for p in P:
    p['Website'] = p['price']; p['Amazon'] = 25.00 if p in TUBS else round(p['price'] * .95) - .01
    p['TikTok Shop'] = round(p['price'] * .97) - .01; p['weight'] = R.lognormvariate(0, .7)
# nudge popularity so the best-sellers look like a real sports nutrition range
for n, x in {'Iron':.15,'Zinc':.5,'Calcium':.4,'Pill organizer':.3,'Funnel and scoop set':.3,'Taurine':.4,'Strawberry mass gainer':.3,'Tropical energy drink mix':.5,'Black cherry energy drink mix':.5,
             'Creatine monohydrate':4,'Omega-3 fish oil':2,'Greens powder':2,'Blue raspberry pre-workout':1.5,'Fruit punch pre-workout':2,'Chocolate whey isolate':2}.items():
    for p in P:
        if p['name'] == n: p['weight'] *= x
COSTR = dict(zip(GROUPS, [.29,.22,.19,.24,.33]))
for p in P: p['cost'] = round(p['price'] * COSTR[p['group']] * R.uniform(.9, 1.1), 2)
for p in TUBS: p['cost'] = 8.40
LB['cost'] = 6.50
# fixed yearly units (net of returns) for the products the tasks depend on
WEEKS = 365 / 7
FIX = {CW['sku']: {'Website':21500,'Amazon':40000,'Wholesale':13000,'TikTok Shop':1500 * WEEKS - 74500},
       VW['sku']: {'Website':17500,'Amazon':30000,'Wholesale':11800,'TikTok Shop':1200 * WEEKS - 59300},
       LB['sku']: {'Website':1500,'Amazon':900,'Wholesale':450,'TikTok Shop':60 * WEEKS - 2850}}
for p in TUBS[2:]: FIX.setdefault(p['sku'], {})
tw = sum(p['weight'] for p in TUBS[2:])
for p in TUBS[2:]: FIX[p['sku']]['Amazon'] = 10000 * p['weight'] / tw    # Amazon 2 lb tubs = 80,000
# ---- website promotions
PROMOS = [('Cyber Week', date(2025,12,1), date(2025,12,2), .20, 1.9), ('New Year', date(2026,1,2), date(2026,1,8), .10, 1.35),
          ('Summer', date(2026,7,1), date(2026,7,5), .10, 1.4), ('Black Friday', date(2026,11,23), date(2026,11,30), .20, 2.6)]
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
WFACT = .50                                               # wholesale price as a share of website price
def calibrate(cost_scale):
    """yearly net revenue and units per product and channel"""
    rev = {}
    for ch in CH:
        for gi, g in enumerate(GROUPS):
            ps = [p for p in P if p['group'] == g]; tot = MIX[ch][gi] * 1000; fixed = 0
            for p in ps:
                if ch in FIX.get(p['sku'], {}): rev[ch, p['sku']] = FIX[p['sku']][ch] * avgp(ch, p); fixed += rev[ch, p['sku']]
            free = [p for p in ps if ch not in FIX.get(p['sku'], {})]; s = sum(p['weight'] for p in free)
            assert tot > fixed, (ch, g, tot, fixed)
            for p in free: rev[ch, p['sku']] = (tot - fixed) * p['weight'] / s
    return rev
for p in P: p['Wholesale'] = 18.00 if p in TUBS else round(p['price'] * WFACT, 2)
# average website price after promotions, weighted by day
mshare = {}
seed = {(ch, m): CHREV[ch] * REV[m] / 12e6 * (1 + (.10 if ch == 'Website' else -.16 if ch == 'Wholesale' else 0) * (m == (2026, 11)) + R.uniform(-.04, .04)) for ch in CH for m in MONTHS}
for _ in range(200):
    for ch in CH:
        s = sum(seed[ch, m] for m in MONTHS)
        for m in MONTHS: seed[ch, m] *= CHREV[ch] / s
    for m in MONTHS:
        s = sum(seed[ch, m] for ch in CH)
        for ch in CH: seed[ch, m] *= REV[m] / s
def mdisc(m):
    a = sum(DW['Website', d] for d in MDAYS[m]); return sum(DW['Website', d] * (1 - promo(d)[1]) for d in MDAYS[m]) / a
_n = sum(seed['Website', m] for m in MONTHS); _u = sum(seed['Website', m] / mdisc(m) for m in MONTHS)
def avgp(ch, p): return p[ch] * (_n / _u if ch == 'Website' else 1)
YR = calibrate(1)
# scale free costs so total product cost = 28% of sales
units = {k: v / avgp(k[0], next(p for p in P if p['sku'] == k[1])) for k, v in YR.items()}
fixedp = {p['sku'] for p in TUBS} | {LB['sku']}
ucost = lambda f: sum(u * p['cost'] for (c, s), u in units.items() for p in [BY[s]] if (s in fixedp) == f)
BY = {p['sku']: p for p in P}
k = (TOTAL_COST - ucost(True)) / ucost(False)
for p in P:
    if p['sku'] not in fixedp: p['cost'] = round(p['cost'] * k, 2)
print('free cost scale', round(k, 3))
# ---- month x product net revenue per channel, with some noise, rebalanced to both totals
MPR = {}
for ch in CH:
    t = {(m, p['sku']): seed[ch, m] / CHREV[ch] * YR[ch, p['sku']] * R.uniform(.88, 1.12) for m in MONTHS for p in P}
    for _ in range(60):
        for p in P:
            s = sum(t[m, p['sku']] for m in MONTHS)
            for m in MONTHS: t[m, p['sku']] *= YR[ch, p['sku']] / s
        for m in MONTHS:
            s = sum(t[m, p['sku']] for p in P)
            for p in P: t[m, p['sku']] *= seed[ch, m] / s
    for (m, s), v in t.items(): MPR[ch, m, s] = v
REFUND = {'Website': .03, 'Amazon': .025, 'TikTok Shop': .035}
carry = defaultdict(float)
def whole(key, x):                                        # rounds units but carries the remainder to the next month
    x += carry[key]; n = max(0, round(x)); carry[key] = x - n; return n
def spread(n, ds, ws):
    c = defaultdict(int)
    for d in R.choices(ds, ws, k=n): c[d] += 1
    return c
# ---- website orders
lines, refunds, visits, oid = [], [], [], 100001
order_val, order_day = {}, {}
osh = {m: seed['Website', m] for m in MONTHS}; left = ORDERS
for mi, m in enumerate(MONTHS):
    ds = MDAYS[m]; ws = [DW['Website', d] for d in ds]; pool = defaultdict(list)
    for p in P:
        n = whole(('Website', p['sku']), MPR['Website', m, p['sku']] / (1 - REFUND['Website']) / (p['Website'] * mdisc(m)))
        for d, c in spread(n, ds, ws).items(): pool[d] += [p['sku']] * c
    no = left if mi == 11 else round(ORDERS * osh[m] / 4.8e6); left -= no
    tot = sum(map(len, pool.values())); cum = 0; given = 0; mv = 0
    for d in ds:
        R.shuffle(pool[d]); cum += len(pool[d]); n = round(no * cum / tot) - given; given += n
        n = min(n, len(pool[d])); bas = [[s] for s in pool[d][:n]]
        for s in pool[d][n:]: bas[R.randrange(n)].append(s)
        pn, disc, _ = promo(d)
        for b in bas:
            o = f'HN{oid}'; oid += 1; v = 0; q = defaultdict(int)
            for s in b: q[s] += 1
            for s, c in q.items():
                net = round(BY[s]['Website'] * c * (1 - disc), 2); lines.append([o, d.isoformat(), s, c, f"{BY[s]['Website']:.2f}", f'{disc:.2f}', f'{net:.2f}', pn]); v += net
            order_val[o] = round(v, 2); order_day[o] = d
        visits.append([d, n])
byday = defaultdict(list)
for o, d in order_day.items(): byday[d].append(o)
done = set()
for m in MONTHS:
    gross = sum(v for o, v in order_val.items() if (order_day[o].year, order_day[o].month) == m); target = gross - seed['Website', m]; got = 0
    while got < target - 15:
        rd = R.choice(MDAYS[m][3:]); od = rd - timedelta(R.randint(3, 20))
        if od < START: continue
        o = R.choice(byday[od])
        if o in done or got + order_val[o] > target + 15: continue
        done.add(o); got += order_val[o]; refunds.append([o, od.isoformat(), rd.isoformat(), f'{order_val[o]:.2f}', R.choice(['Changed mind','Damaged in delivery','Arrived late','Wrong item','Taste'])])
refunds.sort(key=lambda r: (r[2], r[0]))
vw = [n / R.uniform(.0245, .0275) for _, n in visits]; f = VISITS / sum(vw); vv = [round(x * f) for x in vw]; vv[-1] += VISITS - sum(vv)
# ---- Amazon and TikTok Shop, one row per product per day
def market(ch):
    rows = []
    for m in MONTHS:
        ds = MDAYS[m]; ws = [DW[ch, d] for d in ds]
        for p in P:
            net = whole((ch, p['sku']), MPR[ch, m, p['sku']] / p[ch]); r = whole((ch, p['sku'], 'r'), net * REFUND[ch] / (1 - REFUND[ch]))
            sold, back = spread(net + r, ds, ws), spread(r, ds, ws)
            for d in sorted(set(sold) | set(back)): rows.append([d.isoformat(), p['sku'], sold[d], back[d], f'{p[ch]:.2f}', f'{sold[d] * p[ch]:.2f}', f'{back[d] * p[ch]:.2f}'])
    return sorted(rows)
amz, tik = market('Amazon'), market('TikTok Shop')
# ---- wholesale customers and invoices
A1 = ['Tallpine','Ironbrook','Redmesa','Quarrystone','Bluehollow','Northfold','Copperline','Stonewick','Larkfield','Windmere','Ashgrove','Millrace','Highbarrow','Foxglen','Duskwater','Silverpeak','Oakhaven','Brightwell','Greyforge','Summerlin Road']
KIND = [('Gym','Strength Club'),('Gym','Fitness Center'),('Store','Nutrition Store'),('Store','Health Market'),('Gym chain','Gyms')]
ST = ['TX','FL','GA','NC','SC','TN','AL','VA','OH','PA','IL','CO','AZ','CA','NY']
cust = []
for i in range(60):
    kd, suf = KIND[4] if i in (0, 7, 15) else KIND[[0,2,1,3][i % 4]]
    cust.append(dict(id=f'W{i+1:03d}', name=f'{A1[i % 20]} {suf}', kind=kd, state=R.choice(ST), since=R.randint(2017, 2025), wt=(9 if kd == 'Gym chain' else 1) * R.lognormvariate(0, .6)))
seen = {}
for c in cust:
    while c['name'] in seen: c['name'] = R.choice(A1) + ' ' + R.choice([s for k2, s in KIND if k2 == c['kind']])
    seen[c['name']] = 1
inv, ino = [], 50001
for m in MONTHS:
    wd = [d for d in MDAYS[m] if d.weekday() < 5]; drops = []
    for c in cust:
        for _ in range(3 if c['kind'] == 'Gym chain' else R.choice([1, 1, 2])): drops.append((R.choice(wd), c))
    drops.sort(key=lambda x: (x[0], x[1]['id'])); q = [defaultdict(int) for _ in drops]; ws = [c['wt'] for _, c in drops]
    for p in P:
        n = whole(('Wholesale', p['sku']), MPR['Wholesale', m, p['sku']] / p['Wholesale'])
        while n > 0:
            k6 = min(6, n); q[R.choices(range(len(drops)), ws)[0]][p['sku']] += k6; n -= k6
    for (d, c), qq in zip(drops, q):
        if not qq: continue
        for s, n in sorted(qq.items()): inv.append([f'INV{ino}', d.isoformat(), (d + timedelta(30)).isoformat(), c['id'], s, n, f"{BY[s]['Wholesale']:.2f}", f"{n * BY[s]['Wholesale']:.2f}"])
        ino += 1
# ---- write files
w('products.csv', ['sku','product','group','size','unit_cost','website_price','amazon_price','wholesale_price','tiktok_price','supplier','lead_time_weeks'],
  [[p['sku'],p['name'],p['group'],p['size'],f"{p['cost']:.2f}",*(f"{p[c]:.2f}" for c in CH),p['sup'],p['lead']] for p in P])
w('wholesale_customers.csv', ['customer_id','customer','type','state','customer_since','payment_terms_days'], [[c['id'],c['name'],c['kind'],c['state'],c['since'],30] for c in cust])
w('website_order_lines.csv', ['order_id','order_date','sku','units','list_price','discount','net_sales','promotion'], lines)
w('website_refunds.csv', ['order_id','order_date','refund_date','refund_amount','reason'], refunds)
w('website_visits.csv', ['date','visits','orders'], [[d.isoformat(), v, n] for (d, n), v in zip(visits, vv)])
w('amazon_daily_sales.csv', ['date','sku','units_sold','units_refunded','price','sales','refunds'], amz)
w('tiktok_daily_sales.csv', ['date','sku','units_sold','units_refunded','price','sales','refunds'], tik)
w('wholesale_invoice_lines.csv', ['invoice_id','invoice_date','due_date','customer_id','sku','units','price','net_sales'], inv)
