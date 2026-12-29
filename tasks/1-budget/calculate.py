"""Task 1, budget and forecast: the calculations. Code does all the math here; the AI only reads the result.
Reads sample-data/company_files only (never the correct records or the answers). Writes facts.md and facts.json.
Harborline Nutrition is fictional and all of its data is invented."""
import csv, json, os
from collections import defaultdict
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, '..', '..', 'sample-data', 'company_files')
rd = lambda n: list(csv.DictReader(open(os.path.join(C, n + '.csv'), encoding='utf-8')))
M = lambda v: ('−' if v < 0 else '') + f'${abs(round(v)):,}'; pct = lambda v, d=1: f'{round(v*100, d) + 0:.{d}f}%'
S = {r['month']: r for r in rd('monthly_sales_by_channel') if r['month'] != 'Total'}; I = {r['month']: r for r in rd('monthly_income_statement')}
ms = sorted(I); Y1, Y2 = ms[:12], ms[12:]; R3 = ms[-3:]; CH = ['Website', 'Amazon', 'Wholesale', 'TikTok Shop']
tot = lambda T, k, mm: sum(float(T[m][k]) for m in mm)
vis, orders = defaultdict(int), defaultdict(int)
for r in rd('website_visits'): vis[r['date'][:7]] += int(r['visits']); orders[r['date'][:7]] += int(r['orders'])
V = lambda mm: sum(vis[m] for m in mm); O = lambda mm: sum(orders[m] for m in mm); cv = lambda mm: O(mm) / V(mm); aov = lambda mm: tot(S, 'Website', mm) / O(mm)
mk = rd('budget_2027_marketing'); od = {r['line']: r for r in rd('budget_2027_other_departments')}
bv = sum(int(r['website_visits']) for r in mk); bc = float(mk[0]['conversion_rate'].strip('%')) / 100; ba = float(mk[0]['average_order']); bw = sum(int(r['website_sales']) for r in mk); bad = sum(int(r['advertising']) for r in mk)
bs = {'Website': bw, **{c: int(od[c + ' sales']['amount']) for c in CH[1:]}}; pc, fe = (float(od[k]['amount'].strip('%')) / 100 for k in ('Product cost', 'Selling and delivery fees')); sal, oth = int(od['Salaries']['amount']), int(od['Rent, systems and other']['amount'])
def pl(website, p=pc, f=fe): s = website + sum(bs[c] for c in CH[1:]); g = s * (1 - p - f); return s, g, g - bad - sal - oth
B = pl(bw); A1, A2 = ({k: tot(I, k, y) for k in ('sales', 'product_cost', 'selling_and_delivery_fees', 'gross_profit', 'advertising', 'salaries', 'rent_systems_other', 'profit')} for y in (Y1, Y2))
F, sec = [], []
def fact(t, v): F.append(dict(id=f'F{len(F)+1}', text=t, value=v))
def head(t): sec.append((len(F), t))
head('The 2027 budget, as the departments submitted it')
fact('Total sales in the submitted budget', M(B[0])); fact('Gross profit in the submitted budget', M(B[1])); fact('Profit in the submitted budget', M(B[2])); fact('Total sales, last 12 months', M(A2['sales'])); fact('Profit, last 12 months', M(A2['profit'])); fact('Total sales, the 12 months before that', M(A1['sales'])); fact('Profit, the 12 months before that', M(A1['profit']))
head('Website sales: visits × share of visits that become orders × average order')
fact('Budgeted visits', f'{bv:,}'); fact('Visits: earlier year, last 12 months', f'{V(Y1):,} then {V(Y2):,}')
fact('Budgeted share of visits that become orders', pct(bc)); fact('Share of visits that became orders: earlier year, last 12 months', f'{pct(cv(Y1), 2)} then {pct(cv(Y2), 2)}'); fact('Highest and lowest single month in the last two years', f'{pct(max(cv([m]) for m in ms), 2)} and {pct(min(cv([m]) for m in ms), 2)}'); fact('Share of visits that became orders, latest three months', ', '.join(f'{m} {pct(cv([m]), 2)}' for m in R3))
fact('Budgeted average order', f'${ba:.2f}'); fact('Average order: earlier year, last 12 months', f'${aov(Y1):.2f} then ${aov(Y2):.2f}'); fact('Budgeted website sales', M(bw)); fact('Website sales: earlier year, last 12 months', f"{M(tot(S,'Website',Y1))} then {M(tot(S,'Website',Y2))}")
head('Other sales channels')
for c in CH[1:]: a, b = tot(S, c, Y1), tot(S, c, Y2); fact(f'{c}: earlier year, last 12 months, 2027 budget', f'{M(a)}, {M(b)}, {M(bs[c])}'); fact(f'{c}: growth last year, growth in the budget', f'{pct(b/a-1)} and {pct(bs[c]/b-1)}')
head('Costs')
sh = lambda k, mm: tot(I, k, mm) / tot(I, 'sales', mm)
fact('Product cost as a share of sales: budget, last 12 months, latest three months', f"{pct(pc)}, {pct(sh('product_cost',Y2))}, {pct(sh('product_cost',R3))}"); fact('Selling and delivery fees as a share of sales: budget, last 12 months, latest three months', f"{pct(fe)}, {pct(sh('selling_and_delivery_fees',Y2))}, {pct(sh('selling_and_delivery_fees',R3))}")
fact('Advertising: earlier year, last 12 months, 2027 budget', f"{M(A1['advertising'])}, {M(A2['advertising'])}, {M(bad)}"); fact('Salaries: earlier year, last 12 months, 2027 budget', f"{M(A1['salaries'])}, {M(A2['salaries'])}, {M(sal)}"); fact('Rent, systems and other: earlier year, last 12 months, 2027 budget', f"{M(A1['rent_systems_other'])}, {M(A2['rent_systems_other'])}, {M(oth)}")
head('What the departments sent')
for r in [dict(department='Marketing', line='Website visits, orders, average order and advertising', basis='No basis given', status='Received')] + rd('budget_2027_other_departments'): fact(f"{r['department']}, {r['line'][0].lower() + r['line'][1:] if r['line'][:6] not in ('Amazon', 'TikTok') else r['line']}", f"Status: {r['status']}. Basis: {r['basis']}")
fact('November 2026 results', 'Provisional: the month is not closed yet')
P = {r['sku']: r for r in rd('products')}; tubs = {s for s, r in P.items() if r['product'].endswith('whey') and r['size'] == '2 lb'}; mv = rd('stock_movements'); tu = sum(int(r['sold']) for r in mv if r['sku'] in tubs and '2026-04' <= r['month'] <= '2026-11') + sum(int(r['sold']) for r in mv if r['sku'] in tubs and r['month'] == '2025-12')
fr = rd('amazon_settlements_by_month'); ta = sum(int(r['units']) for r in fr if r['sku'] in tubs and r['month'] < '2026-09'); n = rd('amazon_fee_notice'); step = float(n[1]['fulfillment_fee']) - float(n[0]['fulfillment_fee'])
head('Changes already announced')
fact('Amazon delivery fee on 2 lb tubs', f"${n[0]['fulfillment_fee']} until {n[0]['to_date']}, then ${n[1]['fulfillment_fee']}"); fact('Extra cost of that fee in 2027 compared with the last 12 months, at the same units', M(ta * step)); fact('Northlake Ingredients letter: price of 2 lb whey tubs', '$8.40 until March 31, 2027, then $10.00. Orders placed before that date keep the old price'); fact('Extra cost of that price in April to December 2027, at the same units and with no stock bought early', M(tu * 1.6))
head('What happens if one budget figure is replaced by its last-12-month actual, and nothing else changes')
def swap(name, w=bw, p=pc, f=fe): s, g, q = pl(w, p, f); fact(name, f'Sales change by {M(s-B[0])} to {M(s)}. Profit changes by {M(q-B[2])} to {M(q)}')
swap('Visits', bw / bv * V(Y2)); swap('Share of visits that become orders', bv * cv(Y2) * ba); swap('Average order', bv * bc * aov(Y2)); swap('Product cost share', p=sh('product_cost', Y2)); swap('Selling and delivery fee share', f=sh('selling_and_delivery_fees', Y2)); swap('Selling and delivery fee share, using the latest three months', f=sh('selling_and_delivery_fees', R3))
out = ['# Harborline Nutrition: facts for the 2027 budget review', '', 'Harborline Nutrition is a fictional company. Every figure below was calculated by code from its records. The last 12 months are December 2025 to November 2026. The budget is for January to December 2027.', '']; heads = dict((i, t) for i, t in sec)
for i, f in enumerate(F):
    if i in heads: out += ([''] if i else []) + [f'## {heads[i]}', '', '| ID | Fact | Value |', '|---|---|---|']
    out.append(f"| {f['id']} | {f['text']} | {f['value']} |")
open(os.path.join(H, 'facts.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n'); json.dump(F, open(os.path.join(H, 'facts.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
if __name__ == '__main__': print('\n'.join(out))
