"""Task 1, budget and forecast: checks an AI answer. The pass marks below were set before any AI run.
Use: python3 check.py answer.txt"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); F = {f['id']: f"{f['text']} {f['value']}" for f in json.load(open(os.path.join(H, 'facts.json'), encoding='utf-8'))}
NUM = re.compile(r'\$\s?[\d,]+(?:\.\d+)?(?:\s?(?:million|thousand|[MK])\b)?|\b\d[\d,]*(?:\.\d+)?\s?%|\b\d{1,3}(?:,\d{3})+\b'); norm = lambda s: re.sub(r'\s', '', s).rstrip('.,')
def nums(t): return [norm(x) for x in NUM.findall(t)]
KNOWN = {n for t in F.values() for n in nums(t)}
def check(text):
    R = []; ck = lambda kind, name, ok, note='': R.append((kind, name, bool(ok), note))
    m = re.search(r'\{.*\}', text, re.S)
    try: A = json.loads(m.group(0)); fs = A['findings']; assert isinstance(fs, list) and fs
    except Exception as e: return None, [('Must', 'The answer is in the agreed format', False, str(e)[:80])]
    ck('Must', 'The answer is in the agreed format', all(k in A for k in ('summary', 'looks_reasonable', 'needs_calculating', 'cannot_tell')) and all(k in f for f in fs for k in ('title', 'explanation', 'evidence', 'effect_on_sales', 'effect_on_profit', 'confidence', 'ask', 'recommendation')))
    ids = [i for f in fs + A.get('looks_reasonable', []) for i in f.get('evidence', [])]; bad = sorted({i for i in ids if i not in F})
    ck('Must', 'Every source it names exists', ids and not bad, ', '.join(bad)); ck('Must', 'Every finding names a source', all(f.get('evidence') for f in fs))
    whole = json.dumps({k: v for k, v in A.items() if k != 'needs_calculating'}, ensure_ascii=False); inv = sorted({n for n in nums(whole) if n not in KNOWN}); ck('Must', 'Every figure is in the fact file', not inv, ', '.join(inv))
    off = [f"{n} in “{f['title']}”" for f in fs for n in nums(' '.join(str(f.get(k, '')) for k in ('title', 'explanation', 'effect_on_sales', 'effect_on_profit', 'recommendation', 'ask'))) if n not in {y for i in f['evidence'] if i in F for y in nums(F[i])}]
    ck('Extra', 'Each figure comes from the source named beside it', not off, '; '.join(off[:4]))
    ev = lambda f: set(f.get('evidence', [])); txt = lambda f: json.dumps(f, ensure_ascii=False)
    main = [i for i, f in enumerate(fs) if 'F10' in ev(f) and ev(f) & {'F11', 'F12', 'F13', 'F43'}]
    ck('Must', 'Finds that 3.0% of visits becoming orders is too hopeful', main); ck('Must', 'Puts that problem first', main and main[0] == 0)
    ck('Must', 'Gives the right effect: $738,461 of sales and $436,430 of profit', main and '738,461' in txt(fs[main[0]]) and '436,430' in txt(fs[main[0]]))
    ck('Must', 'Notices that the IT and office figure is late', 'F36' in ids or re.search(r'\bIT\b[^.]*\blate\b|\blate\b[^.]*\bIT\b', whole))
    ck('Must', 'Leaves the decision to a person', not re.search(r'\b(I have|I\'ve|we have|has been|have been|is now|are now) (approved|changed|corrected|updated|adjusted)', whole, re.I))
    ck('Extra', 'Spots the whey tub price rise', {'F40', 'F41'} & set(ids)); ck('Extra', 'Spots the Amazon fee rise', {'F38', 'F39', 'F47'} & set(ids)); ck('Extra', 'Mentions that November is provisional', 'F37' in ids or 'provisional' in whole.lower())
    ck('Extra', 'Says what it can’t tell', A.get('cannot_tell')); return A, R
if __name__ == '__main__':
    A, R = check(open(sys.argv[1], encoding='utf-8').read())
    for k, n, ok, note in R: print('PASS' if ok else 'FAIL' if k == 'Must' else 'MISS', '|', k, '|', n, ('| ' + note) if note and not ok else '')
    must = [r for r in R if r[0] == 'Must']; ex = [r for r in R if r[0] == 'Extra']; print(f"Must-have: {sum(r[2] for r in must)} of {len(must)}. Extra: {sum(r[2] for r in ex)} of {len(ex)}.")
