"""Task 1: the calculation the AI asked for. What do 2027 sales and profit look like with the main corrections made together?
Code does the math. Writes follow_up.json."""
import json, os
import calculate as c
web = c.bv * c.cv(c.Y2) * c.ba; s = web + sum(c.bs[x] for x in c.CH[1:])
a = c.B[2]; b = c.pl(web)[2]; tub = c.tu * 1.6
fees = c.A2['selling_and_delivery_fees'] / c.A2['sales'] * s + c.ta * c.step                      # last 12 months' share, plus a full year of the higher Amazon fee
fee_extra = fees - c.fe * s; final = b - tub - fee_extra
R = dict(sales_submitted=round(c.B[0]), sales_reviewed=round(s), profit_submitted=round(a), step_orders=round(b - a), step_whey=-round(tub), step_fees=-round(fee_extra), profit_reviewed=round(final), last_12_months_profit=round(c.A2['profit']), months=[[m, round(c.cv([m]) * 100, 2)] for m in c.ms])
assert abs(R['profit_submitted'] + R['step_orders'] + R['step_whey'] + R['step_fees'] - R['profit_reviewed']) <= 2
json.dump(R, open(os.path.join(c.H, 'follow_up.json'), 'w'), indent=1)
if __name__ == '__main__': print({k: v for k, v in R.items() if k != 'months'}); print(R['months'])
