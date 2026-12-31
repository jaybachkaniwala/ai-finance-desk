"""Task 1: builds index.html from the saved files. The AI's words are copied from ai-answer.txt without changes."""
import json, os, re
from html import escape as e
import check
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: open(os.path.join(H, n), encoding='utf-8').read()
A, R = check.check(rd('ai-answer.txt')); F = {f['id']: f for f in json.loads(rd('facts.json'))}; U = json.loads(rd('follow_up.json')); K = lambda v: f'${abs(v)/1000:,.0f}K'; MM = lambda v: f'${v/1e6:,.2f}M'
must = [r for r in R if r[0] == 'Must']; ext = [r for r in R if r[0] == 'Extra']; score = f'{sum(r[2] for r in must)} of {len(must)}', f'{sum(r[2] for r in ext)} of {len(ext)}'
src = lambda ids: '<details class="src"><summary>' + ('Source: ' if len(ids) == 1 else 'Sources: ') + ', '.join(ids) + '</summary><ul>' + ''.join(f"<li><b>{i}</b> {e(F[i]['text'])}: {e(F[i]['value'])}</li>" for i in ids) + '</ul></details>'
def find(i, f):
    g = ''.join(f'<div><dt>{n}</dt><dd>{e(f[k])}</dd></div>' for n, k in (('Effect on sales', 'effect_on_sales'), ('Effect on profit', 'effect_on_profit'), ('Confidence', 'confidence'), ('Ask', 'ask'), ('Recommendation', 'recommendation')) if f[k] != 'Not given')
    return f'<details class="find"{" open" if i == 0 else ""}><summary><span class="n">{i+1}</span><span>{e(f["title"])}</span></summary><div class="in"><p>{e(f["explanation"])}</p><dl>{g}</dl>{src(f["evidence"])}</div></details>'
def chart(W, Ht, l, r, cls, fs):
    m = U['months']; t, b, lo, hi = 24, 34, 2.4, 3.1; x = lambda i: l + i * (W - l - r) / 23; y = lambda v: t + (hi - v) * (Ht - t - b) / (hi - lo)
    s = f'<svg class="{cls}" viewBox="0 0 {W} {Ht}" role="img" aria-label="Line chart of the share of website visits that became orders, December 2024 to November 2026. It stays between 2.52% and 2.62%. The budget assumes 3.0%." font-size="{fs}" font-family="Public Sans, system-ui, sans-serif">'
    for v in (2.4, 2.6, 2.8): s += f'<line x1="{l}" x2="{W-r}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e6ebf2"/><text x="{l-8}" y="{y(v)+4:.1f}" text-anchor="end" fill="#46536a">{v}%</text>'
    s += f'<line x1="{l}" x2="{W-r}" y1="{y(3):.1f}" y2="{y(3):.1f}" stroke="#46536a" stroke-width="2" stroke-dasharray="7 5"/><text x="{l-8}" y="{y(3)+4:.1f}" text-anchor="end" fill="#46536a">3.0%</text><text x="{l+4}" y="{y(3)-9:.1f}" font-weight="600" fill="#46536a">Marketing’s 2027 budget: 3.0%</text>'
    s += f'<polyline points="{" ".join(f"{x(i):.1f},{y(v):.1f}" for i, (_, v) in enumerate(m))}" fill="none" stroke="#1d4ed8" stroke-width="3" stroke-linejoin="round"/>' + ''.join(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="8" fill="transparent"><title>{k}: {v}%</title></circle>' for i, (k, v) in enumerate(m))
    s += f'<circle cx="{x(23):.1f}" cy="{y(m[23][1]):.1f}" r="5" fill="#1d4ed8" stroke="#fff" stroke-width="2"/><text x="{x(23):.1f}" y="{y(m[23][1])-12:.1f}" text-anchor="end" font-weight="700" fill="#16202f">Best month: 2.62%</text>'
    for i, k, a in ((0, 'Dec 2024', 'start'), (12, 'Dec 2025', 'middle'), (23, 'Nov 2026', 'end')): s += f'<text x="{x(i):.1f}" y="{Ht-8}" text-anchor="{a}" fill="#46536a">{k}</text>'
    return s + '</svg>'
last = float(F['F5']['value'].replace('$', '').replace(',', '')); up, down = f"{U['profit_submitted'] / last - 1:.0%}", f"{1 - U['profit_reviewed'] / last:.0%}"
STEPS = [('Send a budget template to five departments, then chase the late ones', 'Email, Excel'), ('Copy every reply into one workbook', 'Excel'), ('Work out next year’s sales, costs and profit', 'Excel'), ('Compare each figure with past results, if there’s time', 'SAP, Shopify, Excel'), ('Ask departments about anything that looks odd', 'Email, meetings'), ('Update the workbook and send it to the finance director', 'Excel')]
row = lambda n, v, c='': f'<tr{c}><th scope="row">{n}</th><td>{v}</td></tr>'; lst = lambda a: '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in a) + '</ul>'
G = 'https://github.com/jaybachkaniwala/ai-finance-desk/tree/main/tasks/1-budget'
P = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Budget and forecast | Jay’s AI Finance Desk</title><meta name="description" content="Is next year’s sales target realistic? One budget review, done manually and with AI.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light;--ink:#16202f;--soft:#46536a;--line:#d5dce7;--page:#f4f6f9;--blue:#1d4ed8}}*{{box-sizing:border-box}}
body{{margin:0;background:var(--page);color:var(--ink);font:17px/1.55 'Public Sans',system-ui,sans-serif;font-variant-numeric:tabular-nums}}
.wrap{{max-width:1040px;margin:0 auto;padding:0 24px}}a{{color:var(--blue)}}a:focus-visible,button:focus-visible,summary:focus-visible{{outline:3px solid #93b4ff;outline-offset:2px;border-radius:4px}}
header{{background:#101a2b;color:#fff;padding:24px 0 34px}}header a{{color:#d5deeb}}header .t{{color:#aebbd0;margin:26px 0 0;font-size:16px}}h1{{font-size:clamp(32px,5vw,46px);line-height:1.1;letter-spacing:-.02em;margin:4px 0 0}}.ask{{font-size:20px;font-weight:600;color:var(--blue);margin:0 0 6px}}
.note{{background:#fff;border-bottom:1px solid var(--line);font-size:15px;color:var(--soft)}}.note .wrap{{padding-top:12px;padding-bottom:12px}}
.tog[hidden]{{display:none}}.tog{{display:inline-flex;background:#dfe5ee;border-radius:10px;padding:4px;gap:4px;margin:14px 0 0}}.tog button{{font:600 16px 'Public Sans',system-ui,sans-serif;min-height:44px;padding:0 22px;border:0;border-radius:7px;background:transparent;color:var(--ink);cursor:pointer}}.tog button[aria-pressed=true]{{background:#fff;box-shadow:0 1px 2px #16202f33}}
section{{padding:36px 0 0}}h2{{font-size:26px;line-height:1.2;letter-spacing:-.015em;margin:0 0 8px}}.lead{{max-width:42em;margin:0 0 18px;color:var(--soft)}}
.panel{{background:#fff;border:1px solid var(--line);border-radius:12px}}.pad{{padding:22px 24px}}.pad h3{{margin:0;font-size:19px}}.pad h3+p{{margin:4px 0 10px;color:var(--soft);font-size:15px}}svg{{display:block;width:100%;height:auto}}.phone{{display:none}}
table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;font-weight:400;padding:11px 0;border-top:1px solid #e6ebf2}}td{{text-align:right;white-space:nowrap;padding-left:16px}}tr:first-child>*{{border-top:0}}th small{{display:block;color:var(--soft);font-size:15px;max-width:38em}}tr.b>*{{font-weight:700}}
ol.steps{{list-style:none;margin:0;padding:0;counter-reset:s}}ol.steps li{{counter-increment:s;display:grid;grid-template-columns:30px 1fr auto;gap:14px;padding:15px 22px;border-top:1px solid #e6ebf2}}ol.steps li:first-child{{border-top:0}}ol.steps li:before{{content:counter(s);font-weight:700;color:var(--blue)}}ol.steps span+span{{color:var(--soft);font-size:15px}}
.find{{border-top:1px solid #e6ebf2}}.find:first-child{{border-top:0}}.find>summary{{display:grid;grid-template-columns:30px 1fr 20px;gap:10px;padding:16px 22px;cursor:pointer;font-weight:600;list-style:none}}.find>summary::-webkit-details-marker{{display:none}}.find>summary:after{{content:"+";color:var(--soft);font-size:20px;line-height:1.2;text-align:right}}.find[open]>summary:after{{content:"−"}}.n{{color:var(--blue)}}.in{{padding:0 22px 20px 62px}}.in p{{margin:0 0 12px;max-width:44em}}
dl{{margin:0}}dl div{{display:grid;grid-template-columns:150px 1fr;gap:14px;padding:7px 0}}dt{{color:var(--soft)}}dd{{margin:0;max-width:40em}}
.src{{margin-top:10px;font-size:15px}}.src summary{{cursor:pointer;color:var(--blue)}}ul{{margin:8px 0 0;padding-left:20px}}li{{margin:4px 0}}
.more{{border-top:1px solid #e6ebf2}}.more>summary{{padding:14px 22px;cursor:pointer;color:var(--blue)}}.more>div{{padding:0 22px 18px}}
.who{{display:grid;grid-template-columns:repeat(3,1fr);gap:28px}}.who h3{{margin:0 0 4px;font-size:18px}}.who p{{margin:0;color:var(--soft)}}
footer{{margin-top:52px;border-top:1px solid var(--line);padding:24px 0 44px;color:var(--soft);font-size:15px}}
.js.man #ai,.js:not(.man) #man{{display:none}}
@media(max-width:720px){{body{{font-size:16px}}.wide{{display:none}}.phone{{display:block}}.pad{{padding:18px 16px}}.in{{padding:0 16px 18px}}.find>summary,ol.steps li{{padding:14px 16px}}ol.steps li{{grid-template-columns:22px 1fr;gap:2px 10px}}ol.steps span+span{{grid-column:2}}dl div{{grid-template-columns:1fr;gap:0}}.who{{grid-template-columns:1fr;gap:16px}}.tog{{display:flex}}.tog button{{flex:1;padding:0 8px}}}}
</style></head><body>
<header><div class="wrap"><a href="../../">Jay’s AI Finance Desk</a><p class="t">Task 1 of 6</p><h1>Budget and forecast</h1></div></header>
<div class="note"><div class="wrap">A learning and demo project, not a product. Harborline Nutrition is fictional and all of its data is invented.</div></div>
<main class="wrap">
<section><h2>The situation</h2><p class="lead">Harborline’s financial year ends on December 31. In early December 2026, its departments sent in their numbers for the 2027 budget. Added together, they showed {MM(U['profit_submitted'])} of profit, up {up} on the last 12 months (December 2025 to November 2026, the latest full months available). The analyst’s job is to evaluate the budget and determine whether it’s accurate and realistic.</p></section>
<div class="tog" role="group" aria-label="Compare" hidden><button id="bm" aria-pressed="false">Manually</button><button id="ba" aria-pressed="true">With AI</button></div>
<div id="man">
<section><h2>How an analyst does it by hand</h2><p class="lead">Five departments send their figures. The analyst has to turn them into one budget that holds up.</p>
<ol class="steps panel">{''.join(f'<li><span>{a}</span><span>{b}</span></li>' for a, b in STEPS)}</ol></section>
<section><h2>Where it goes wrong</h2><p class="lead">A hopeful number looks the same as any other number in a spreadsheet. If nobody has time for step 4, it goes straight into the plan, and the company commits to spending based on sales it may never make.</p></section>
</div>
<div id="ai">
<section><p class="ask">Is next year’s sales target realistic?</p><h2>No. Profit would be about {K(U['profit_reviewed'])}, not {MM(U['profit_submitted'])}</h2><p class="lead">The biggest problem is one hopeful guess. Marketing expects 3.0% of website visits to become orders, and no month in two years has come close. With all three problems corrected, profit is {down} lower than the last 12 months, not {up} higher.</p>
<div class="panel pad"><h3>The share of visits that become orders has stayed near 2.6%</h3><p>By month. The scale starts at 2.4%.</p>{chart(940, 300, 52, 14, 'wide', 14)}{chart(360, 260, 44, 8, 'phone', 12)}</div></section>
<section><h2>What the corrections do to profit</h2><p class="lead">The AI found these three problems and asked for them to be worked out together. Code did the math.</p>
<div class="panel pad"><table>{row('Profit in the submitted budget', '$' + format(U['profit_submitted'], ','))}{row('Use the recent 2.60% of visits becoming orders<small>Marketing assumed 3.0% and gave no reason. The best month in two years was 2.62%.</small>', '−$' + format(-U['step_orders'], ','))}{row('Add the whey price rise from April 1<small>The supplier had already announced it: $8.40 to $10.00 a tub. The budget used the old price.</small>', '−$' + format(-U['step_whey'], ','))}{row('Add a full year of Amazon’s higher delivery fee<small>It went up in September, from $3.10 to $3.85. The budget only partly included it.</small>', '−$' + format(-U['step_fees'], ','))}{row('Profit after the corrections', '$' + format(U['profit_reviewed'], ','), ' class="b"')}</table><p style="margin:12px 0 0;color:var(--soft);font-size:15px">Profit here means profit before interest, tax and depreciation (EBITDA).</p></div></section>
<section><h2>What the AI found</h2><p class="lead">These are its own words, unedited. Open a finding to see its reasoning, and open the sources to check its figures.</p>
<div class="panel">{''.join(find(i, f) for i, f in enumerate(A['findings']))}
<details class="more"><summary>What it thought was reasonable</summary><div>{''.join(f'<p><b>{e(x["item"])}.</b> {e(x["why"])}</p>' for x in A['looks_reasonable'])}</div></details>
<details class="more"><summary>What it said it couldn’t tell</summary><div>{lst(A['cannot_tell'])}</div></details>
<details class="more"><summary>What it asked to have calculated</summary><div>{lst(A['needs_calculating'])}</div></details></div></section>
<section><h2>How AI helped</h2><p class="lead">It did the questioning that’s easy to skip when a budget is due.</p>
<div class="panel pad"><ul style="margin:0"><li><b>It questioned every department’s numbers, not just the obvious one.</b> It raised {len(A['findings'])} points, including salaries with no mention of pay rises.</li><li><b>It connected separate pieces of information.</b> It linked a supplier’s letter to a product cost that hadn’t changed.</li><li><b>It turned doubts into questions.</b> For the biggest problem, it wrote what to ask Marketing.</li><li><b>It said what it couldn’t tell,</b> instead of guessing.</li></ul><p style="margin:16px 0 0"><b>What it didn’t do:</b> calculate the corrected profit or decide what to change. Code did the first, and I did the second.</p></div></section>
<section><h2>What I decided</h2><p class="lead">The AI advises, and I decide. I’d send the finance director a budget with {MM(U['sales_reviewed'])} of sales and about {K(U['profit_reviewed'])} of profit.</p>
<div class="panel pad"><ul style="margin:0"><li><b>Changed:</b> website orders to 2.60% of visits, the whey price rise added, and a full year of Amazon’s higher fee added.</li><li><b>Kept separate:</b> 3.0% as a target for Marketing, once there’s a plan behind it.</li><li><b>Left alone:</b> TikTok Shop and Amazon sales. Growth is possible, but I wouldn’t use it to cover the gap without a forecast from Sales.</li><li><b>Still open:</b> the late IT and office figure, whether salaries include pay rises, and how much whey to buy before the price goes up.</li></ul></div></section>
<section><h2>What to take from this</h2><p class="lead">A company that believes the {MM(U['profit_submitted'])} might hire, spend or borrow against profit that won’t be there.</p>
<div class="panel pad"><ul style="margin:0"><li><b>A small number can hide a big problem.</b> 3.0% instead of 2.60% looks harmless, but it was worth {K(U['step_orders'])} of profit.</li><li><b>Ask what each number is based on.</b> The figure that mattered most came with no explanation.</li><li><b>Check what has already changed.</b> Both cost increases had been announced or were already in place.</li><li><b>Use AI to question a budget, not to approve it.</b> A person still has to make the call.</li></ul></div></section>
<section><h2>How the answer was checked</h2><p class="lead">I set the pass marks before running the AI. It met {score[0]} must-have checks and {score[1]} extra checks. That’s one run, so it shows what happened this time, not what will happen every time.</p>
<div class="who"><div><h3>Code calculated</h3><p>It worked out {len(F)} facts from Harborline’s records and gave each one an ID.</p></div><div><h3>AI investigated</h3><p>It saw only those facts. It wasn’t told that anything was wrong.</p></div><div><h3>Code checked, then I decided</h3><p>Every figure had to match a fact, and every finding needed a source.</p></div></div>
<p class="lead" style="margin-top:20px">AI results were run in Claude and saved here. This run used Claude Opus 5.6 on December 29, 2026, in a new chat with no access to the answers. <a href="{G}">See the facts, the instructions, the full answer and the checker</a>.</p></section>
</div>
</main>
<footer><div class="wrap">Designed by <a href="https://www.linkedin.com/in/jay-bachkaniwala/">Jay Bachkaniwala</a> and built with Claude.</div></footer>
<script>
(function(){{var r=document.documentElement,m=document.getElementById('bm'),a=document.getElementById('ba');r.classList.add('js');document.querySelector('.tog').hidden=false;
function s(v){{r.classList.toggle('man',v);m.setAttribute('aria-pressed',v);a.setAttribute('aria-pressed',!v)}}
m.onclick=function(){{s(true);history.replaceState(null,'','#manually')}};a.onclick=function(){{s(false);history.replaceState(null,'','#with-ai')}};s(location.hash==='#manually')}})();
</script></body></html>
'''
open(os.path.join(H, 'index.html'), 'w', encoding='utf-8').write(P)
