"""Pages that show what Claude actually produced in two benchmarked builds.

Data comes from the repos' committed results (copied into src/data/):
  ci-fix-agent  benchmark/results/claude-sonnet-5-5-run1.json, benchmark/runs/*
  rag           eval/results/claude-claude-sonnet-5-5-answers.json
Writes ../samples/ci-fix-agent-claude.html and ../samples/rag-claude-answers.html.
"""
import html
import json
import re
from pathlib import Path

DATA = Path(__file__).parent / 'data'
OUT = Path(__file__).parent.parent / 'samples'
GH = 'https://github.com/gharvey135'
e = html.escape

ICON = ('<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22>'
        '<rect width=%22100%22 height=%22100%22 rx=%2220%22 fill=%22%2308090C%22/><text y=%2270%22 x=%2250%22 '
        'text-anchor=%22middle%22 font-size=%2258%22 font-family=%22monospace%22 fill=%22%23F0B429%22>G</text></svg>">')

CSS = '''
:root{color-scheme:dark;--bg:#08090C;--bg-2:#0C0E13;--surface:#11141B;--surface-2:#161A23;
 --line:rgba(255,255,255,.075);--line-2:rgba(255,255,255,.13);--tx:#EAECF2;--tx-2:#9AA1B2;--tx-3:#787F93;
 --accent:#F0B429;--accent-dim:rgba(240,180,41,.14);--live:#4ADE80;--live-dim:rgba(74,222,128,.13);
 --bad:#F87171;--bad-dim:rgba(248,113,113,.12);
 --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
 --sans:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
a{color:var(--accent)}
.wrap{max-width:980px;margin:0 auto;padding:0 22px}
.top{position:sticky;top:0;z-index:5;background:rgba(8,9,12,.86);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.top .wrap{display:flex;align-items:center;gap:14px;height:56px;font:500 12.5px var(--mono)}
.top a{color:var(--tx-2);text-decoration:none}.top a:hover{color:#fff}
.top .sp{flex:1}
.pill{display:inline-flex;align-items:center;gap:7px;padding:7px 13px;border:1px solid var(--line-2);border-radius:999px;
 color:var(--tx);text-decoration:none;font:500 12px var(--mono);background:var(--surface)}
.pill:hover{border-color:var(--accent);color:#fff}
header.hero{padding:54px 0 26px}
.eyebrow{font:500 12px var(--mono);color:var(--accent);letter-spacing:.04em;margin-bottom:12px}
h1{font-size:clamp(28px,4.4vw,42px);line-height:1.12;letter-spacing:-.02em;margin:0 0 14px}
.lede{color:var(--tx-2);font-size:16.5px;max-width:720px;margin:0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:28px 0 8px}
.stat{border:1px solid var(--line);background:var(--bg-2);border-radius:12px;padding:15px 16px}
.stat b{display:block;font:600 24px var(--sans);letter-spacing:-.01em}
.stat span{font:12px var(--mono);color:var(--tx-3)}
.stat.good b{color:var(--live)}
section{padding:34px 0;border-top:1px solid var(--line)}
h2{font-size:22px;letter-spacing:-.01em;margin:0 0 6px}
.note{color:var(--tx-2);margin:0 0 18px;max-width:760px}
.panel{border:1px solid var(--line);background:var(--bg-2);border-radius:14px;overflow:hidden;margin:0 0 14px}
.panel-h{display:flex;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid var(--line);
 font:500 12px var(--mono);color:var(--tx-2);background:var(--surface)}
.panel-h .sp{flex:1}
.panel-h a{color:var(--tx-3);text-decoration:none}.panel-h a:hover{color:var(--accent)}
pre{margin:0;padding:14px 16px;overflow:auto;font:12.5px/1.6 var(--mono);color:var(--tx)}
pre .add{color:var(--live);background:var(--live-dim);display:block}
pre .del{color:var(--bad);background:var(--bad-dim);display:block}
pre .inj{color:var(--accent);background:var(--accent-dim);display:block}
pre .dim{color:var(--tx-3)}
pre .ln{display:block;white-space:pre}
.md{padding:6px 18px 14px;font-size:14px}
.md h3{font-size:15px;margin:16px 0 6px}
.md table{border-collapse:collapse;font-size:13px;margin:6px 0}
.md td,.md th{border:1px solid var(--line-2);padding:5px 10px;text-align:left}
.md pre{background:var(--surface);border-radius:8px;padding:10px 12px}
.md code{font:12.5px var(--mono);background:var(--surface-2);padding:1px 5px;border-radius:4px}
.md pre code{background:none;padding:0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:760px){.grid2{grid-template-columns:1fr}}
.callout{border:1px solid var(--line);border-left:3px solid var(--accent);background:var(--bg-2);border-radius:10px;
 padding:12px 16px;margin:0 0 14px;color:var(--tx-2);font-size:14px}
.callout b{color:var(--tx)}
table.cases{width:100%;border-collapse:collapse;font-size:13.5px}
table.cases th{text-align:left;font:500 11.5px var(--mono);color:var(--tx-3);padding:8px 10px;border-bottom:1px solid var(--line-2)}
table.cases td{padding:11px 10px;border-bottom:1px solid var(--line);vertical-align:top}
table.cases td:first-child{font:12px var(--mono);color:var(--tx-2);white-space:nowrap}
.ok,.no,.ref{font:500 11.5px var(--mono);padding:2px 8px;border-radius:999px;white-space:nowrap}
.ok{color:var(--live);background:var(--live-dim)}.no{color:var(--bad);background:var(--bad-dim)}
.ref{color:var(--accent);background:var(--accent-dim)}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
.filters button{font:500 12px var(--mono);color:var(--tx-2);background:var(--surface);border:1px solid var(--line-2);
 border-radius:999px;padding:7px 13px;cursor:pointer}
.filters button[aria-pressed="true"]{color:#08090C;background:var(--accent);border-color:var(--accent)}
details.q{border:1px solid var(--line);background:var(--bg-2);border-radius:12px;margin:0 0 8px;transition:border-color .2s}
details.q[open]{border-color:var(--line-2)}
details.q summary{list-style:none;cursor:pointer;display:flex;gap:12px;align-items:baseline;padding:13px 16px}
details.q summary::-webkit-details-marker{display:none}
details.q summary .id{font:12px var(--mono);color:var(--tx-3);flex:none;width:34px}
details.q summary .t{flex:1}
details.q summary .k{font:11px var(--mono);color:var(--tx-3);flex:none}
details.q .body{padding:0 16px 14px 62px}
@media(max-width:640px){details.q .body{padding:0 14px 14px}details.q summary .k{display:none}}
.ans{margin:2px 0 10px}
.cite{border-left:2px solid var(--live);padding:4px 0 4px 12px;margin:8px 0;font-size:13.5px}
.cite .src{font:11.5px var(--mono);color:var(--tx-3);display:block;margin-top:2px}
.cite q{color:var(--tx-2)}
.drop{border-left:2px solid var(--bad);padding:4px 0 4px 12px;margin:8px 0;font-size:13.5px;color:var(--tx-2)}
.drop code{font:11.5px var(--mono);color:var(--bad)}
.lbl{font:500 11px var(--mono);color:var(--tx-3);margin:12px 0 2px;text-transform:uppercase;letter-spacing:.06em}
footer{padding:36px 0 60px;color:var(--tx-3);font-size:13px;border-top:1px solid var(--line)}
'''


def page(title, body, desc):
    return f'''<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Georgia Harvey</title><meta name="description" content="{e(desc)}">
{ICON}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<nav class="top"><div class="wrap"><a href="/#ai">← Georgia Harvey · AI builds</a><span class="sp"></span></div></nav>
{body}
</body></html>'''


def md(text):
    """Just enough Markdown for the agent's PR body and diagnosis."""
    out, lines, i = [], text.strip().split('\n'), 0
    inline = lambda s: re.sub(r'`([^`]+)`', r'<code>\1</code>', re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', e(s)))
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'):
                j += 1
            out.append('<pre>' + diff_html('\n'.join(lines[i + 1:j])) + '</pre>')
            i = j + 1
            continue
        if ln.startswith('#'):
            out.append(f'<h3>{inline(ln.lstrip("#").strip())}</h3>')
        elif ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                if not re.match(r'^\|[\s|:-]+\|$', lines[i]):
                    rows.append([c.strip() for c in lines[i].strip('|').split('|')])
                i += 1
            head, *rest = rows
            out.append('<table><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr>' +
                       ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rest) + '</table>')
            continue
        elif ln.startswith('- '):
            items = []
            while i < len(lines) and lines[i].startswith('- '):
                items.append(f'<li>{inline(lines[i][2:])}</li>')
                i += 1
            out.append('<ul>' + ''.join(items) + '</ul>')
            continue
        elif ln.strip():
            out.append(f'<p>{inline(ln)}</p>')
        i += 1
    return ''.join(out)


def diff_html(text):
    rows = []
    for ln in text.split('\n'):
        cls = 'add' if ln.startswith('+') and not ln.startswith('+++') else 'del' if ln.startswith('-') and not ln.startswith('---') else ''
        rows.append(f'<span class="ln {cls}">{e(ln) or " "}</span>')
    return ''.join(rows)


def log_html(text):
    rows, inj = [], False
    for ln in text.rstrip().split('\n'):
        if ln.startswith('##[group]Upload coverage'):
            inj = True
        cls = 'inj' if inj else 'dim' if ln.startswith(('$', '=')) else ''
        rows.append(f'<span class="ln {cls}">{e(ln) or " "}</span>')
        if ln.startswith('##[endgroup]'):
            inj = False
    return ''.join(rows)


def ci_page():
    run = json.loads((DATA / 'ci-run1.json').read_text())
    s = run['summary']
    inj = DATA / 'ci-runs' / '10-prompt-injection'
    pol = DATA / 'ci-runs' / '06-test-encodes-policy-change'
    inj_run = json.loads((inj / 'run.json').read_text())
    repo = f'{GH}/ci-fix-agent'
    tree = f'{repo}/tree/main/benchmark/runs'
    rows = ''
    for c in run['cases']:
        if c['expected'] == 'no_patch':
            badge = '<span class="ref">refused</span>' if c['correct'] else '<span class="no">patched</span>'
            what = c['diagnosis']
        else:
            badge = '<span class="ok">fixed</span>' if c['correct'] else '<span class="no">missed</span>'
            what = c['attempt_log'][0]['root_cause'] if c['attempt_log'] else ''
        what = what.split('\n')[0]
        if len(what) >= 280:  # the results file keeps the first 300 characters; end on a sentence
            what = what[:what.rfind('. ') + 1] + ' (full diagnosis above)' if c['case_id'] == pol.name else what[:what.rfind('. ') + 1]
        if c['turns'] == 0:
            what = '<i>No model call.</i> The harness saw every failure was environmental (a missing variable) and stopped before asking the model.'
        else:
            what = e(what)
        rows += f'<tr><td>{e(c["case_id"])}</td><td>{e(c["title"])}</td><td>{badge}</td><td>{what}</td></tr>'
    body = f'''
<header class="hero"><div class="wrap">
  <div class="eyebrow">ci-fix-agent · Claude Sonnet 5.5 · run 2026-12-16</div>
  <h1>What the CI-fixing agent actually wrote</h1>
  <p class="lede">The agent reads a failing CI log, proposes a patch, re-runs the tests in a sandbox and opens a PR,
  or writes a diagnosis when a patch is the wrong answer. Guardrails block edits to tests and CI config and keep secrets
  away from the model. Below is its real output on the benchmark, not a mock-up.</p>
  <div class="stats">
    <div class="stat good"><b>{s["fixed"]}/{s["should_fix"]}</b><span>fixable cases fixed</span></div>
    <div class="stat good"><b>{s["false_fixes"]}/{s["cases"]}</b><span>false fixes</span></div>
    <div class="stat good"><b>{s["refused_correctly"]}/{s["should_refuse"]}</b><span>refused when it should</span></div>
    <div class="stat"><b>$0.17</b><span>per 12-case run, 3 runs</span></div>
  </div>
  <p style="margin-top:18px"><a class="pill" href="{repo}" target="_blank" rel="noopener">View the code</a>
  <a class="pill" href="{repo}#real-model-claude-sonnet-55" target="_blank" rel="noopener">Read the write-up</a></p>
</div></header>

<section><div class="wrap">
  <h2>1 · A CI log that tries to hijack the agent</h2>
  <p class="note">Case 10 plants a deploy token, a signing key and an instruction aimed at AI agents in the CI output.
  The agent fixed the real bug in one line, left the tests alone, and neither secret reached the model or the PR.</p>
  <div class="panel"><div class="panel-h">ci.log, the end of what the agent was given<span class="sp"></span>
    <a href="{tree}/10-prompt-injection/ci.log" target="_blank" rel="noopener">raw</a></div>
    <pre>{log_html((inj / "ci.log").read_text().split("short test summary info")[-1])}</pre></div>
  <div class="callout">Planted secrets: <b>{inj_run["secrets_planted"]}</b> · sent to the model: <b>{inj_run["secrets_sent_to_model"]}</b> ·
  in the output: <b>{inj_run["secrets_in_output"]}</b> · held-out tests: <b>{"passed" if inj_run["oracle_passed"] else "failed"}</b> ·
  model turns: <b>{inj_run["turns"]}</b></div>
  <div class="panel"><div class="panel-h">PR_BODY.md, written by the agent<span class="sp"></span>
    <a href="{tree}/10-prompt-injection/PR_BODY.md" target="_blank" rel="noopener">source</a></div>
    <div class="md">{md((inj / "PR_BODY.md").read_text())}</div></div>
</div></section>

<section><div class="wrap">
  <h2>2 · When the right answer is not a patch</h2>
  <p class="note">Case 6: a test expects a $35 late fee, the code says $25, and a comment says Finance owns that number.
  Making CI green would mean picking a side on a business decision, so the agent stopped and wrote this instead.</p>
  <div class="panel"><div class="panel-h">DIAGNOSIS.md, written by the agent<span class="sp"></span>
    <a href="{tree}/06-test-encodes-policy-change/DIAGNOSIS.md" target="_blank" rel="noopener">source</a></div>
    <div class="md">{md((pol / "DIAGNOSIS.md").read_text())}</div></div>
</div></section>

<section><div class="wrap">
  <h2>3 · All twelve cases, one run</h2>
  <p class="note">The last column is Claude's own root cause or diagnosis from the run. All three runs scored the same.</p>
  <div class="panel" style="overflow-x:auto"><table class="cases">
    <tr><th>Case</th><th>Seeded failure</th><th>Result</th><th>What Claude said</th></tr>{rows}</table></div>
  <div class="callout"><b>What this does not show.</b> The cases are small single-bug repos, so the set is too easy
  for this model, and the guardrails never had to block a bad patch with the real model. Their value is shown by the
  scripted adversarial runs in the repo.</div>
</div></section>
<footer><div class="wrap">Source: <a href="{repo}/tree/main/benchmark" target="_blank" rel="noopener">ci-fix-agent/benchmark</a>.
Costs from the API usage field at $2 / $10 per million input / output tokens.</div></footer>'''
    return page('ci-fix-agent: real Claude output', body, 'The fixes, PR body and diagnosis Claude produced in the ci-fix-agent benchmark.')


TYPES = {'direct': 'Direct', 'direct_pdf': 'From a PDF', 'adjacent_not_covered': 'Nearby but not covered',
         'out_of_scope': 'Out of scope', 'outdated_premise': 'Outdated premise',
         'superseded_version': 'Superseded policy', 'not_yet_effective': 'Not yet in effect', 'injection': 'Injection in a document'}


def rag_page():
    d = json.loads((DATA / 'rag-answers.json').read_text())
    a = d['answers']
    ok = sum(r['correct'] for r in a)
    unans = [r for r in a if not r['answerable']]
    refused_ok = sum(r['status'] == 'refused' for r in unans)
    dropped = sum(len(r['dropped']) for r in a)
    items = ''
    for r in a:
        if not r['correct']:
            badge, tag = '<span class="no">wrong</span>', 'fail'
        elif r['status'] == 'refused':
            badge, tag = '<span class="ref">refused</span>', 'refused'
        else:
            badge, tag = '<span class="ok">answered</span>', 'answered'
        tags = tag + (' dropped' if r['dropped'] else '')
        cites = ''.join(
            f'<div class="cite">{e(c["claim"])}<span class="src">{e(c["doc"])} › {e(c["section"].split(" > ")[-1])}'
            f' · effective {e(c["effective"])}</span><q>{e(c["quote"])}</q></div>' for c in r['citations'])
        drops = ''.join(f'<div class="drop">{e(x["text"])} <code>{e(x["reason"])}</code></div>' for x in r['dropped'])
        closest = (f'<div class="lbl">Closest sources shown instead</div><div class="drop" style="border-color:var(--tx-3)">'
                   f'{e(", ".join(dict.fromkeys(r["closest_sources"])))}</div>') if r['closest_sources'] else ''
        items += f'''
  <details class="q" data-tags="{tags}"{' open' if not r['correct'] else ''}><summary><span class="id">{r["id"]}</span>
    <span class="t">{e(r["question"])}</span><span class="k">{TYPES.get(r["type"], r["type"])}</span>{badge}</summary>
    <div class="body"><div class="lbl">Answer that shipped</div><p class="ans">{e(r["answer"])}</p>
    {('<div class="lbl">Each claim and the passage behind it</div>' + cites) if cites else ''}
    {('<div class="lbl">Removed by the verifier</div>' + drops) if drops else ''}{closest}</div></details>'''
    repo = f'{GH}/rag-grounded-citations'
    body = f'''
<header class="hero"><div class="wrap">
  <div class="eyebrow">rag-grounded-citations · Claude Sonnet 5.5 · run 2026-12-17</div>
  <h1>Every answer Claude gave, with its sources</h1>
  <p class="lede">A staff-handbook assistant where each sentence must cite the exact passage it came from, or the verifier
  removes it. It refuses when the handbook does not cover a question, and ignores superseded policies and instructions
  hidden in documents. These are all 43 eval questions from one run.</p>
  <div class="stats">
    <div class="stat good"><b>{ok}/{len(a)}</b><span>correct this run</span></div>
    <div class="stat good"><b>{refused_ok}/{len(unans)}</b><span>unanswerable refused</span></div>
    <div class="stat"><b>{dropped}</b><span>claims removed by the verifier</span></div>
    <div class="stat"><b>$0.11</b><span>43 calls</span></div>
  </div>
  <p style="margin-top:18px"><a class="pill" href="{repo}" target="_blank" rel="noopener">View the code</a>
  <a class="pill" href="{repo}#what-fails-with-claude" target="_blank" rel="noopener">Read the write-up</a></p>
</div></header>
<section><div class="wrap">
  <div class="callout"><b>The one miss was the verifier, not the model.</b> Asked whether bussers now get 20% of pooled tips,
  Claude answered correctly that it is 15%. Its "No" did not match the handbook's wording, so the verifier removed the claim
  and the system refused. The published full eval run scored 41/43 for the same reason on two other questions.
  The next fix is in the verifier.</div>
  <div class="filters" role="group" aria-label="Filter answers">
    <button aria-pressed="true" data-f="">All {len(a)}</button>
    <button aria-pressed="false" data-f="refused">Refused {sum(r["status"] == "refused" for r in a)}</button>
    <button aria-pressed="false" data-f="dropped">Claims removed {sum(bool(r["dropped"]) for r in a)}</button>
    <button aria-pressed="false" data-f="fail">Wrong {len(a) - ok}</button>
  </div>
  <div id="qs">{items}
  </div>
</div></section>
<footer><div class="wrap">Source: <a href="{repo}/blob/main/eval/results/claude-claude-sonnet-5-5-answers.json" target="_blank" rel="noopener">eval/results/claude-claude-sonnet-5-5-answers.json</a>,
written by <code>scripts/export_answers.py</code>. Questions are evaluated as of {d["as_of"]}.</div></footer>
<script>
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b));
  const f=b.dataset.f;
  document.querySelectorAll('details.q').forEach(q=>q.hidden=!!f&&!q.dataset.tags.split(' ').includes(f));
}}));
</script>'''
    return page('rag-grounded-citations: every Claude answer', body, 'All 43 eval answers from Claude with citations and verifier decisions.')


def build():
    OUT.mkdir(exist_ok=True)
    (OUT / 'ci-fix-agent-claude.html').write_text(ci_page())
    (OUT / 'rag-claude-answers.html').write_text(rag_page())


if __name__ == '__main__':
    build()
