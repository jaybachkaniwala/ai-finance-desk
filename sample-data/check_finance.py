"""Independent check of the stock, bank and accounting files. Reads only the finished CSV files."""
import csv, os
from collections import defaultdict as dd
from datetime import date, timedelta as td
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'); rd = lambda n: list(csv.DictReader(open(os.path.join(D, n + '.csv'))))
c = lambda x: round(float(x or 0) * 100); ds = date.fromisoformat; R = []
def ck(n, got, want, tol=0): R.append((abs(got - want) <= tol, n, got, want))
P = {r['sku']: r for r in rd('products')}; MV, SOH, BAT, PO, BK, GL, TB, CAL, INC = (rd(n) for n in ('stock_movements','stock_on_hand','stock_batches','purchase_orders','bank_transactions','general_ledger','trial_balance','cash_calendar','monthly_income_statement'))
UB, UI = rd('unpaid_supplier_orders'), rd('unpaid_wholesale_invoices'); ACC = {r['account']: r for r in rd('chart_of_accounts')}
# units sold and channel sales, straight from the sales files
sold = dd(int); inv = dd(int); idate = {}; idue = {}; ol = dd(list); web = dd(int)
for r in rd('website_order_lines'): sold[r['sku'], r['order_date'][:7]] += int(r['units']); ol[r['order_id']].append(r); web[r['order_date']] += c(r['net_sales'])
for r in rd('website_refunds'):
    web[r['refund_date']] -= c(r['refund_amount'])
    for x in ol[r['order_id']]: sold[x['sku'], r['refund_date'][:7]] -= int(x['units'])
for f in ('amazon_daily_sales', 'tiktok_daily_sales'):
    for r in rd(f): sold[r['sku'], r['date'][:7]] += int(r['units_sold']) - int(r['units_refunded'])
for r in rd('wholesale_invoice_lines'): sold[r['sku'], r['invoice_date'][:7]] += int(r['units']); inv[r['invoice_id']] += c(r['net_sales']); idate[r['invoice_id']] = r['invoice_date']; idue[r['invoice_id']] = r['due_date']
# ---- stock
ck('Stock | opening + received - sold = closing, rows wrong', sum(int(r['opening']) + int(r['received']) - int(r['sold']) != int(r['closing']) for r in MV), 0)
by = dd(list)
for r in MV: by[r['sku']].append(r)
ck('Stock | closing carries to next month, rows wrong', sum(a['closing'] != b['opening'] for v in by.values() for a, b in zip(v, v[1:])), 0)
ck('Stock | units sold match the sales files, rows wrong', sum(int(r['sold']) != sold[r['sku'], r['month']] for r in MV if len(r['month']) == 7), 0)
rec = dd(int)
for r in PO:
    if r['delivered'] == 'Yes': rec[r['sku'], r['delivery_date'][:7]] += int(r['units'])
ck('Stock | units received match purchase orders, rows wrong', sum(int(r['received']) != rec[r['sku'], r['month'][:7]] for r in MV), 0)
H = {r['sku']: r for r in SOH}; ck('Stock | on-hand list matches movements, rows wrong', sum(int(v[-1]['closing']) != int(H[s]['units_on_hand']) for s, v in by.items()), 0)
ck('Stock | products on the list', len(SOH), 120); ck('Stock | negative balances', sum(int(r['closing']) < 0 for r in MV), 0)
b = dd(int)
for r in BAT: b[r['sku']] += int(r['units'])
ck('Stock | batches add up to on hand, products wrong', sum(b[s] != int(H[s]['units_on_hand']) for s in H), 0)
oo = dd(int)
for r in PO:
    if r['delivered'] == 'No': oo[r['sku']] += int(r['units'])
ck('Stock | on order matches purchase orders, products wrong', sum(oo[s] != int(H[s]['units_on_order']) for s in H), 0)
N = {r['product'] + ' ' + r['size']: r for r in SOH}; cw, vw, lb = N['Chocolate whey 2 lb'], N['Vanilla whey 2 lb'], N['Lemon BCAA 30 servings']
ck('Stock | chocolate whey on hand', int(cw['units_on_hand']), 16500); ck('Stock | vanilla whey on hand', int(vw['units_on_hand']), 19200); ck('Stock | lemon BCAA on hand', int(lb['units_on_hand']), 2400); ck('Stock | chocolate whey weekly units', float(cw['avg_weekly_units']), 1500, 5)
spare = {r['sku']: (int(r['units_on_hand']) + int(r['units_on_order'])) / float(r['avg_weekly_units']) - int(r['lead_time_weeks']) for r in SOH}
ck('Stock | products needing an order this week', sum(v <= 1 for v in spare.values()), 1); ck('Stock | and it is chocolate whey', float(min(spare, key=spare.get) == cw['sku']), 1)
gap = [r['sku'] for r in SOH if r['next_delivery'] and int(r['units_on_hand']) / float(r['avg_weekly_units']) < ((ds(r['next_delivery']) - date(2026, 12, 6)).days / 7)]; ck('Stock | products that run out before the next delivery', len(gap), 0)
risk = {}
for s, r in H.items():
    u = float(r['avg_weekly_units']); before = 0
    for x in sorted((x for x in BAT if x['sku'] == s and x['best_by']), key=lambda x: x['best_by']):
        can = max(0, u * (ds(x['best_by']) - date(2026, 12, 7)).days / 7 - before); lost = max(0, int(x['units']) - can); before += int(x['units']) - lost
        if lost > 1: risk[s] = risk.get(s, 0) + lost
ck('Stock | products with units that will expire', len(risk), 1); ck('Stock | lemon BCAA units at risk', risk.get(lb['sku'], 0), 1200, 5); ck('Stock | value at risk $', risk.get(lb['sku'], 0) * 6.5, 7800, 30)
# ---- purchases
q = lambda a, b_: (ds(b_) - ds(a)).days
ck('Purchases | line values wrong', sum(int(r['units']) * c(r['unit_cost']) != c(r['line_value']) or r['unit_cost'] != P[r['sku']]['unit_cost'] for r in PO), 0); ck('Purchases | lead times wrong', sum(q(r['order_date'], r['delivery_date']) != 7 * int(P[r['sku']]['lead_time_weeks']) for r in PO), 0)
ck('Purchases | orders dated after today', sum(r['order_date'] > '2026-12-06' for r in PO), 0); ck('Purchases | payment terms wrong', sum((q(r['order_date'], r['payment_due']) != 42) if 'Northlake' in r['supplier'] else (q(r['delivery_date'], r['payment_due']) != 30) for r in PO), 0)
pv = dd(int); pp, pdv = {}, {}
for r in PO: pv[r['po_number']] += c(r['line_value']); pp[r['po_number']] = r['paid_date']; pdv[r['po_number']] = r['delivery_date']
# ---- bank
bal = c(BK[0]['balance']); bad = 0; low = (10**12, '')
for i, r in enumerate(BK[1:], 1):
    bal += c(r['money_in']) - c(r['money_out']); bad += bal != c(r['balance'])
    if i == len(BK) - 1 or BK[i + 1]['date'] != r['date']: low = min(low, (bal, r['date']))
ck('Bank | running balance wrong, rows', bad, 0); ck('Bank | closing balance $', bal / 100, 160500); ck('Bank | days below the $50K minimum', float(low[0] < 5_000_000), 0); ck('Bank | entries at weekends', sum(ds(r['date']).weekday() > 4 for r in BK[1:]), 0)
sp = {r['description'].split()[-1]: c(r['money_out']) for r in BK if r['type'] == 'Supplier payment'}
ck('Bank | supplier payments match paid orders, wrong', sum(sp.get(p) != pv[p] for p in pp if pp[p] >= '2025-12-01') + len(set(sp) - set(pp)), 0)
wr = {r['description'].split()[-1]: c(r['money_in']) for r in BK if r['type'] == 'Wholesale receipt'}; un = {r['invoice_id']: c(r['amount']) for r in UI}
ck('Bank | wholesale receipts match invoices, wrong', sum(inv[i] != v for i, v in wr.items()), 0); ck('Bank | latest-year invoices neither paid nor open', sum(i not in wr and i not in un for i in inv if idate[i] >= '2025-12-01'), 0); ck('Bank | invoices both paid and open', len(set(wr) & set(un)), 0)
ck('Purchases | unpaid list matches orders, wrong', sum(c(r['amount']) != pv[r['po_number']] or pp[r['po_number']] != '' for r in UB) + abs(len(UB) - sum(v == '' for v in pp.values())), 0)
# ---- ledger
j = dd(int); z = dd(int); mz = dd(int); IN = {a for a in ACC if ACC[a]['type'] in ('Income', 'Cost')}
for r in GL: v = c(r['debit']) - c(r['credit']); j[r['journal']] += v; z[r['account']] += v; mz[r['date'][:7], r['account']] += v
ck('Accounts | journals that do not balance', sum(v != 0 for v in j.values()), 0); tb = dd(int); tv = {}
for r in TB: v = c(r['debit']) - c(r['credit']); tb[r['month']] += v; tv[r['month'], r['account']] = v
ck('Accounts | months where the trial balance is out', sum(v != 0 for v in tb.values()), 0); ck('Accounts | trial balance differs from ledger, accounts', sum(tv['2026-11', a] != z[a] for a in ACC), 0)
bk30 = [c(r['balance']) for r in BK if r['date'] <= '2026-11-30'][-1]; ck('Accounts | bank in ledger less statement, Nov 30 $', (z['1000'] - bk30) / 100, 0)
recd = {r['description'].split()[-1]: r['date'] for r in BK if r['type'] == 'Wholesale receipt'}
ck('Accounts | customers owe us less open invoices, Nov 30 $', (z['1100'] - sum(v for i, v in inv.items() if idate[i] >= '2025-12-01' and recd.get(i, '9') > '2026-11-30') - sum(v for i, v in inv.items() if idate[i] < '2025-12-01' and recd.get(i, '0') > '2026-11-30')) / 100, 0)
nov = {s: int(next(r for r in v if r['month'] == '2026-11')['closing']) for s, v in by.items()}; ck('Accounts | stock in ledger less units x cost, Nov 30 $', (z['1200'] - sum(n * c(P[s]['unit_cost']) for s, n in nov.items())) / 100, 0)
due = lambda f: sum(v for p, v in pv.items() if f(p)); D30 = '2026-11-30'; paid = lambda p: pp[p] != '' and pp[p] <= D30
ck('Accounts | supplier bills less unpaid deliveries, Nov 30 $', (-z['2000'] - due(lambda p: pdv[p] <= D30 and not paid(p))) / 100, 0); ck('Accounts | paid in advance less undelivered orders, Nov 30 $', (z['1250'] - due(lambda p: pdv[p] > D30 and paid(p))) / 100, 0)
ck('Accounts | sales tax owed, Oct and Nov $', -z['2200'] / 100, sum(v for d, v in web.items() if '2026-10' <= d[:7] <= '2026-11') * .0656 / 100, 2)
L = {'sales':['4000','4010','4020','4030','4100','4110','4130'],'product_cost':['5000'],'selling_and_delivery_fees':['5100','5110','5120','5130'],'advertising':['6000'],'salaries':['6100'],'rent_systems_other':['6200','6210','6220','6230']}
for k, a in L.items(): ck(f'Accounts | {k}: biggest monthly gap to income statement $', max(abs(abs(sum(mz[r['month'], x] for x in a)) / 100 - float(r[k])) for r in INC if r['month'] >= '2025-12'), 0, 2)
ck('Accounts | assets less liabilities, equity and profit $', sum(z.values()) / 100, 0)
# ---- 13 weeks ahead
wkn = dd(int)
for r in CAL: wkn[int(r['week'])] += c(r['amount'])
ck('Cash | dates in the wrong week', sum((ds(r['date']) - date(2026, 12, 7)).days // 7 + 1 != int(r['week']) for r in CAL), 0); x = bal; path = []
for w in range(1, 14): x += wkn[w]; path.append(x / 100)
for w, (g, t) in enumerate(zip(path, [188,172,150,131,96,64,84,144,201,246,224,266,291]), 1): ck(f'Cash | end of week {w} $', g, t * 1000, 10)
po = [g - 126000 * (w >= 7) for w, g in enumerate(path, 1)]; ph = [g - 31500 * min(4, max(0, w - 6)) for w, g in enumerate(path, 1)]
ck('Cash | lowest with the whey order paid at once $', min(po), -42000, 10); ck('Cash | lowest with four payments $', min(ph), 52500, 10)
t7 = lambda t: sum(c(r['amount']) for r in CAL if r['week'] == '7' and r['type'] == t) / 100
ck('Cash | week 7 receipts $', sum(max(0, c(r['amount'])) for r in CAL if r['week'] == '7') / 100, 161000, 1); ck('Cash | week 7 sales tax $', t7('Sales tax'), -96000, 5); ck('Cash | week 7 advertising $', t7('Advertising'), -45000)
ck('Cash | open invoices missing from the calendar', sum(r['invoice_id'] not in ' '.join(x['description'] for x in CAL) for r in UI), 0); ck('Cash | unpaid orders missing from the calendar', sum(r['po_number'] not in ' '.join(x['description'] for x in CAL) for r in UB), 0)
R = [r for r in R if r]
if __name__ == '__main__':
    for ok, n, g, t in R: print('PASS' if ok else 'FAIL', n, round(g, 2), 'expected', round(t, 2))
    print(sum(r[0] for r in R), 'of', len(R), 'passed')
