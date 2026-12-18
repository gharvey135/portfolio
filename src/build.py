import json, re, html
from venues import VENUES, REPOS, AI_BUILDS, AI_GROUPS, PLATFORM_BUILDS, LOBBY_PROJECTS, VENUE_PROJECTS
from flow import flow
from diagrams_v2 import DGM, SHOTS

entries = json.load(open('content.json'))
plain   = json.load(open('plain.json'))
css     = ''.join(open(f).read() for f in ('style.css','alias.css','proto.css','feature.css'))
js      = open('portfolio.js').read() + '\n' + open('ux.js').read()

def dec(s): return html.unescape(s or '').replace('&middot;', ',')

ICON = {
 "code":'<svg viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8a8 8 0 005.47 7.59c.4.07.55-.17.55-.38l-.01-1.49c-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.4 7.4 0 014 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48l-.01 2.19c0 .21.15.46.55.38A8.01 8.01 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>',
 "demo":'<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M6 3.5v9l7-4.5z" fill="currentColor" stroke="none"/><circle cx="8" cy="8" r="7"/></svg>',
 "doc" :'<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M9 1.5H4a1 1 0 00-1 1v11a1 1 0 001 1h8a1 1 0 001-1V5.5z"/><path d="M9 1.5v4h4M5.5 8.5h5M5.5 11h3"/></svg>',
}
LI   = '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M3.6 5.3H.7V15h2.9V5.3zM2.1.9A1.7 1.7 0 100 2.6 1.7 1.7 0 002.1.9zM15 9.5c0-2.8-1.5-4.1-3.5-4.1a3 3 0 00-2.7 1.5V5.3H5.9V15h2.9V9.9c0-1.2.2-2.4 1.7-2.4s1.5 1.4 1.5 2.5V15H15z"/></svg>'
MAIL = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1.2" y="3" width="13.6" height="10" rx="1.5"/><path d="M1.5 4l6.5 4.6L14.5 4"/></svg>'

def links_row(links):
    if not links: return ''
    return '<div class="card-links">' + ''.join(
        f'<a class="clink" href="{u}" target="_blank" rel="noopener" onclick="event.stopPropagation()">{ICON[k]}{t}</a>'
        for k, u, t in links) + '</div>'

def card(*, slug, human_title, tech_body, prov, impact, live, tags,
         pain, solve, where, steps, why, proto='', links=None):
    chips  = '<span class="mchip live">personal project</span>' if live else ''
    chips += f'<span class="mchip">{dec(prov)}</span>' if prov else ''
    chips += f'<span class="mchip impact">{dec(impact)}</span>' if impact else ''
    tagshtml  = ''.join(f'<span class="tag">{dec(t)}</span>' for t in tags)
    stepshtml = ''.join(f'<li>{s}</li>' for s in steps)
    spec = DGM.get(slug)
    vis = f'<div class="card-vis">{flow(spec)}</div>' if spec else ''
    shot = ''
    if slug in SHOTS:
        src, alt, *dims = SHOTS[slug]
        w, h = dims[0] if dims else (1400, 760)
        tall = ' style="max-width:320px"' if h > w else ''
        shot = (f'<figure class="shot"{tall}><img src="{src}" alt="{alt}" loading="lazy" width="{w}" height="{h}">'
                f'<figcaption>{alt}</figcaption></figure>')
    return f'''
<article class="card" id="b-{slug}" data-rv>
  <div class="card-top" onclick="this.parentNode.classList.toggle('open')" role="button" tabindex="0"
       onkeydown="if(event.key==='Enter'||event.key===' '){{event.preventDefault();this.parentNode.classList.toggle('open')}}">
    <div class="card-meta"><span class="slug">{slug}</span>{chips}</div>
    <div class="card-body-wrap">
      <div class="card-txt">
        <h3 class="card-title">{human_title}</h3>
        <p class="card-body">{tech_body}</p>
        <div class="tags">{tagshtml}</div>
        {links_row(links)}
      </div>
      {vis}
    </div>
  </div>
  <div class="detail" onclick="event.stopPropagation()"><div class="detail-in">
    {shot}
    <div class="frame">
      <div class="fc pain"><div class="fc-l">The problem</div><p class="fc-t">{pain}</p></div>
      <div class="fc solve"><div class="fc-l">What changed</div><p class="fc-t">{solve}</p></div>
    </div>
    <div class="build" onclick="event.stopPropagation(); this.classList.toggle('open')">
      <div class="build-h"><span class="build-i">&#9656;</span><span class="build-t">How it was built</span>
        <span class="build-w">{dec(where)}</span></div>
      <div class="build-b"><div class="build-in">
        <ol class="steps">{stepshtml}</ol>
        <p class="why">{why}</p>
      </div></div>
    </div>
    {proto}
  </div></div>
</article>'''

def from_entry(e):
    p = plain[e['title']]
    prov = dec(e['where'])
    if prov.startswith('Design concept'): prov = 'Design study'
    if e['status'] == 'In Build': prov = 'In active development'
    return card(slug=e['title'], human_title=p['human_title'], tech_body=e['body'],
                prov=prov, impact=p['impact'], live=False, tags=e['tags'],
                pain=e['pain'], solve=e['solve'], where=e['where'],
                steps=e['steps'], why=e['why'], proto=e['proto'])

def from_venue(v):
    return card(slug=v['slug'], human_title=v['human_title'], tech_body=v['tech_body'],
                prov=v['prov'], impact=v['impact'], live=v['live'], tags=v['tags'],
                pain=v['pain'], solve=v['solve'], where=v['where'],
                steps=v['steps'], why=v['why'], proto=v['proto'], links=v['links'])

ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4.5 11.5l7-7M5.5 4.5h6v6"/></svg>'

def project_card(p):
    """A full-width card for one live project; the whole card opens /work/<slug>."""
    w, h = p['shot_wh']
    badge = f'<span class="pj-badge">{p["badge"]}</span>' if p.get('badge') else ''
    return f'''
<a class="pj" data-rv href="/work/{p['slug']}" style="--glow:{p['glow']}">
  <div class="pj-h">
    <div class="pj-t">
      <div class="pj-k"><span class="dot{'' if p.get('kicker', 'Live') == 'Live' else ' off'}"></span><b>{p.get('kicker', 'Live')}</b><span>{p['context']} &middot; {p['built']}</span></div>
      <h3 class="pj-name">{p['name']}</h3>
      <p class="pj-line">{p['line']}</p>
    </div>
    <span class="pj-go" aria-hidden="true">{ARROW}</span>
  </div>
  <span class="pj-win">
    <span class="pj-bar"><i></i><i></i><i></i><span class="pj-url">{p['host']}</span></span>
    <span class="pj-img"><img src="{p['shot']}" alt="{p['name']}" loading="lazy" width="{w}" height="{h}"></span>
  </span>
  {badge}
</a>'''

# Trimmed to keep the page focused; the entries stay in content.json.
HIDDEN = {'ai-workflow-orchestration-pipeline', 'internal-ops-document-automation', 'vendor-renewal-radar',
          'board-update-auto-draft', 'meeting-followthrough-agent'}
# Back office is gone; its team assistant now sits with the internal tools.
for _e in entries:
    if _e['title'] == 'colleague-ai-productivity-agent': _e['cat'] = 'solutions'
entries = [e for e in entries if e['title'] not in HIDDEN]
by_cat = {}
for e in entries: by_cat.setdefault(e['cat'], []).append(e)

# Design studies are concepts, not shipped work: keep them, but below everything that shipped.
def is_study(e): return dec(e['where']).startswith('Design concept')
studies = [e for e in entries if is_study(e)]
for k in by_cat: by_cat[k] = [e for e in by_cat[k] if not is_study(e)]
# Lead client delivery with the two-way integration.
CLIENT_ORDER = ['salesforce-productboard-two-way-sync', 'spark-ai-workflow-orchestration',
                'legacy-data-migration-automation', 'geolocation-radius-validation']
by_cat['clients'].sort(key=lambda e: CLIENT_ORDER.index(e['title']) if e['title'] in CLIENT_ORDER else 99)

SECTIONS = [
 ("production", "In production", "Systems I built and run",
  "Built independently for the two Austin venues I co-own, where staff use them every day. I am now developing them into a single app, so the live links here are working prototypes of that product. "
  "The code and the live pages are public.",
  [from_venue(v) for v in VENUES if v['slug'] != 'venue-integration']),
 ("clients", "Client delivery", "Shipped to enterprise customers",
  "Scoped, built, and taken to production for enterprise customers. "
  "Mock data or changed names are used throughout for privacy where necessary.",
  [from_entry(e) for e in by_cat.get('clients', [])]),
 ("solutions", "Internal tools", "Tools I built to do the job better",
  "Built between engagements, for scoping, account reviews, integration debugging, and a team assistant that answers account questions. "
  "Each one turns a task that used to need a senior engineer into something a team can run.",
  [from_entry(e) for e in by_cat.get('solutions', [])]),
 ("personal", "Side builds", "Problems I had, solved end to end",
  "Small tools for problems of my own, built properly rather than put up with.",
  [from_entry(e) for e in by_cat.get('personal', [])]),
 ("studies", "Design studies", "Concepts, not shipped",
  "Working prototypes of patterns I would bring to a team. Not deployed for a customer.",
  [from_entry(e) for e in studies]),
]

# What I bring to any customer deployment, whatever the stack. Knowledge areas, not project write-ups.
RUNIT = [
 ("Identity and access",
  "Sign-in through the customer's identity provider, so access follows the people and groups IT already manages, and leavers lose it the day they leave. Every person, service account and AI agent gets only the access its job needs.",
  ["SSO: SAML 2.0, OIDC", "SCIM provisioning", "Role-based access", "Least privilege"]),
 ("Secrets and data protection",
  "Keys live in a secrets manager and are rotated, never in code, logs or the browser. Data is encrypted in transit and at rest. I collect only the fields the job needs, mask personal data outside production, and agree retention and deletion up front.",
  ["Secrets management", "Encryption", "PII minimization", "Retention and deletion"]),
 ("Deployed in their environment",
  "Deployed where the customer needs it: their cloud account, their private network or their own servers. Infrastructure is defined as code, development, staging and production stay separate, and network access is limited to the systems the integration actually talks to.",
  ["Customer cloud or VPC", "Infrastructure as code", "Separate environments", "Network allowlists"]),
 ("Designed for their compliance review",
  "Before building, I map where the data flows and where it could leak. I design to the frameworks the customer answers to, and answer their security questionnaire and architecture review directly: where data lives, who can reach it, how access is granted and removed.",
  ["Threat modeling", "SOC 2 controls", "GDPR and CCPA", "HIPAA-aware handling", "Data residency"]),
 ("AI vendor and model risk",
  "I know what the customer's legal team will ask about an AI provider: whether prompts are kept or used for training, where requests are processed, and which subprocessors are involved. I pick deployment options to match, such as zero data retention or a model hosted in their own cloud.",
  ["Data retention terms", "No training on their data", "Regional processing", "DPAs and subprocessors"]),
 ("Controls for AI in production",
  "Anything a model reads is treated as untrusted. Agents call scoped tools rather than holding raw API keys, personal data is redacted before it reaches a model, a person approves anything that sends, pays or deletes, and evals measure quality before and after every change.",
  ["Prompt-injection defense", "Scoped tool access", "Human approval", "Evals and monitoring"]),
 ("Reliability",
  "Built against sandboxes first, with production writes switched on deliberately. Writes are idempotent so a retry cannot double-charge, calls time out and back off, and a circuit breaker stops one failing vendor from taking down the rest. Alerts fire on what the business would notice.",
  ["Idempotency", "Retries and backoff", "Circuit breakers", "Monitoring and alerting"]),
 ("Audit, change control and handoff",
  "Audit logs record who did what and cannot be quietly edited. Changes go through review and CI, reconciliation proves the numbers are complete, and every system ships with a runbook and an incident plan so the customer's team can own it.",
  ["Audit logging", "Change management", "Incident response", "Runbooks and handoff"]),
]
RUNIT_PROOF = {'Identity and access': ['enterprise-sso-rbac'], 'Secrets and data protection': ['agent-tool-gateway', 'llm-gateway'], 'Controls for AI in production': ['agent-tool-gateway', 'guest-inbox-routing-evals'], 'Reliability': ['sla-escalation-engine', 'llm-gateway', 'api-gateway-middleware'], 'Audit, change control and handoff': ['enterprise-sso-rbac', 'ci-fix-agent']}
def _runit(t, d, chips):
    c = ''.join(f'<span>{x}</span>' for x in chips)
    p = RUNIT_PROOF.get(t, [])
    pr = ('<div class="runit-p">See it in: ' + ' · '.join(
          f'<a href="https://github.com/gharvey135/{n}" target="_blank" rel="noopener">{n}</a>' for n in p) + '</div>') if p else ''
    return (f'<div class="repo runit" data-rv><div class="repo-n">{t}</div>'
            f'<p class="repo-d">{d}</p><div class="runit-c">{c}</div>{pr}</div>')

RUNIT_SEC = f'''
<section class="sec" id="runit"><div class="wrap">
  <div class="sec-head" data-rv>
    <div class="sec-tag">Security and compliance<span>{len(RUNIT)}</span></div>
    <h2>Built to pass security review</h2>
    <p class="sec-note">What I bring to every customer deployment, whatever the stack. For a forward deployed engineer the security review is part of the job: these are the controls a customer's security, legal and IT teams ask about, designed in from the first call rather than added before launch.</p>
  </div>
  <div class="repos">{''.join(_runit(*r) for r in RUNIT)}</div>
</div></section>'''
secs = ''
def _ai_card(b):
    # Builds with a project page open it; the rest open the repo.
    if b.get('page'):
        cover = f'<a class="repo-cover" href="{b["page"]}" aria-label="{b["n"]}: open the project"></a>'
        run = f'<span class="repo-run">Open the project <span aria-hidden="true">→</span></span>'
    else:
        cover = (f'<a class="repo-cover" href="https://github.com/gharvey135/{b["n"]}" target="_blank" rel="noopener" '
                 f'aria-label="{b["n"]} on GitHub"></a>')
        run = ''
    return (f'<div class="repo ai{" has-page" if b.get("page") else ""}" data-rv>'
            f'{cover}'
            f'<div class="ai-kind">{b["kind"]}</div>'
            f'<div class="repo-n">{ICON["code"]}{b["n"]}</div>'
            f'<p class="ai-what">{b["what"]}</p>'
            f'<p class="ai-how"><b>How it works.</b> {b["how"]}</p>'
            f'<div class="repo-m"><span>{b["lang"]}</span><span><b>{b["proof"]}</b></span></div>{run}</div>')

_groups = ''.join(
    f'<div class="ai-g" data-rv><h3 class="ai-gt">{t}</h3><p class="ai-gs">{sub}</p></div>'
    f'<div class="repos ai-repos">{"".join(_ai_card(b) for b in bs)}</div>'
    for t, sub, bs in AI_GROUPS)
AI_SEC = f'''
<section class="sec" id="ai"><div class="wrap">
  <div class="sec-head" data-rv>
    <div class="sec-tag">AI deployment builds<span>{len(AI_BUILDS)}</span></div>
    <h2>Agents, evals and the controls around them</h2>
    <p class="sec-note">Open-source builds that show how I take AI from a demo to production: connecting it to real systems, measuring whether it is good enough, and controlling what it is allowed to do. Every repo has tests and CI, and runs from a clean clone.</p>
    <p class="ai-gloss"><b>MCP</b> is the standard way to give an AI assistant tools it can call. An <b>eval</b> is a fixed set of test cases with known answers, used to score a model before and after a change.</p>
  </div>
  {_groups}
</div></section>'''
PLATFORM_SEC = f'''
<section class="sec" id="platform"><div class="wrap">
  <div class="sec-head" data-rv>
    <div class="sec-tag">Platform and reliability<span>{len(PLATFORM_BUILDS)}</span></div>
    <h2>The services underneath</h2>
    <p class="sec-note">Builds that keep shared systems running: company sign-in and permissions, background work that survives restarts and retries, and an API many customers can share without slowing each other down.</p>
  </div>
  <div class="repos ai-repos">{"".join(_ai_card(b) for b in PLATFORM_BUILDS)}</div>
</div></section>'''
FEATURES = ('<p class="sub-h">Live at The Lobby Social Bar. Open one for the full story.</p>'
            '<div class="pjs">' + ''.join(project_card(p) for p in LOBBY_PROJECTS) + '</div>'
            '<p class="sub-h">Reporting and compliance behind both venues</p>'
            '<div class="pjs">' + ''.join(project_card(p) for p in VENUE_PROJECTS) + '</div>')
for sid, eyebrow, title, note, cards in SECTIONS:
    if not cards and sid != "production": continue
    n_items = len(cards) + (len(LOBBY_PROJECTS) + len(VENUE_PROJECTS) if sid == "production" else 0)
    lead = FEATURES if sid == "production" else ''
    grid = f'<div class="grid">{"".join(cards)}</div>' if cards else ''
    secs += f'''
<section class="sec" id="{sid}"><div class="wrap">
  <div class="sec-head" data-rv>
    <div class="sec-tag">{eyebrow}<span>{n_items}</span></div>
    <h2>{title}</h2>
    <p class="sec-note">{note}</p>
  </div>{lead}
  {grid}
</div></section>'''
    if sid == "production": secs += AI_SEC + PLATFORM_SEC

repos = ''.join(
  f'''<a class="repo" data-rv href="https://github.com/gharvey135/{n}" target="_blank" rel="noopener">
    <div class="repo-n">{ICON["code"]}{n}</div><p class="repo-d">{d}</p>
    <div class="repo-m"><span>{lang}</span></div></a>''' for n, d, lang, t in REPOS)

secs += f'''
<section class="sec" id="code"><div class="wrap">
  <div class="sec-head" data-rv>
    <div class="sec-tag">Code<span>{len(REPOS)}</span></div>
    <h2>Open source</h2>
    <p class="sec-note">Each one runs from a clean clone with no credentials, and ships with continuous integration.</p>
  </div>
  <div class="repos">{repos}</div>
</div></section>''' + RUNIT_SEC

NAV = [("production","systems I run"),("ai","AI builds"),("platform","platform"),("clients","client delivery"),
       ("solutions","internal tools"),("personal","side builds"),
       ("code","open source"),("runit","security")]
nav = ''.join(f'<a href="#{i}">{l}</a>' for i, l in NAV)

HERO_MAP = flow({
  "zones": ["Where I plug in", "What I do", "Delivered"],
  "cols": [
    [{"label": "Systems", "icon": "cloud"},
     {"label": "Integrations", "icon": "code"},
     {"label": "Workflows and events", "icon": "sync"},
     {"label": "Cloud and data", "icon": "database"},
     {"label": "AI and agents", "icon": "robot"},
     {"label": "Security and compliance", "icon": "lock"}],
    [{"label": "Discovery and architecture", "sub": "the real problem, the right design", "icon": "search"},
     {"label": "Build and integrate", "sub": "secure, tested, documented", "icon": "gear"},
     {"label": "Deploy AI with controls", "sub": "evals, guardrails, a person in the loop", "icon": "robot"},
     {"label": "Launch and drive adoption", "sub": "rollout, training, measuring what changed", "icon": "chart"}],
    [{"label": "Systems connected", "sub": "in sync across tools, locations and teams as the business scales", "icon": "sync"},
     {"label": "Ready for security review", "sub": "access, audit and data handling built in", "icon": "alert"},
     {"label": "A team that can own it", "sub": "runbooks, monitoring, handoff", "icon": "person"},
     {"label": "Results the business can measure", "sub": "time saved, manual work removed, adoption tracked", "icon": "check"}],
  ],
  "caption": "The shape of most of my work, whatever the stack",
})

STAGES = ["Discovery", "Build", "Launch", "Run", "Improve"]
stages = ''.join(
  f'<li><span class="st-n">{i+1}</span><span class="st-t">{t}</span></li>'
  for i, t in enumerate(STAGES))

DESC = ("Georgia Harvey. Eight years of enterprise integrations and AI workflows: solutions architecture, "
        "sales engineering, and forward deployed delivery, discovery through handoff. Client delivery, "
        "systems I run, and open source, with the code.")

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Georgia Harvey, Solutions and Forward Deployed Engineering</title>
<meta name="description" content="{DESC}">
<meta property="og:title" content="Georgia Harvey, Solutions and Forward Deployed Engineering">
<meta property="og:description" content="{DESC}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#08090C">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 rx=%2220%22 fill=%22%2308090C%22/><text y=%2270%22 x=%2250%22 text-anchor=%22middle%22 font-size=%2258%22 font-family=%22monospace%22 fill=%22%23F0B429%22>G</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<div class="shell">

<div class="chrome"><div class="chrome-in">
  <div class="dots"><i></i><i></i><i></i></div>
  <span class="chrome-path"><b>georgia</b>@build-log ~ $ cat portfolio.md</span><span class="caret"></span>
</div></div>

<header class="hero"><div class="wrap">
  <div class="hero-txt" data-rv>
  <div class="avi"><img src="/assets/avatar.jpg" alt="Georgia Harvey" width="240" height="240" fetchpriority="high"></div>
  <div class="eyebrow"><span class="wave" role="img" aria-label="waving hand">&#128075;</span>&nbsp;Hi y&#8217;all, I am</div>
  <h1 class="name">Georgia</h1>
  <p class="lede">I connect what the business needs with what the technology can do, <em>and deliver the solution that bridges them</em>.</p>
  <p class="sub">Eight years of integrating systems, building the pieces that make them work together, and connecting the dots on client solutions that are forward looking, not just short term. Most builds start with a working prototype you can try, and the sections beneath it show what it does and how it works.</p>
  <div class="links">
    <a class="lk primary" href="mailto:gharvey135@gmail.com">{MAIL}gharvey135@gmail.com</a>
    <a class="lk" href="https://github.com/gharvey135" target="_blank" rel="noopener">{ICON["code"]}GitHub</a>
    <a class="lk" href="https://www.linkedin.com/in/georgia-harvey/" target="_blank" rel="noopener">{LI}LinkedIn</a>
  </div>
  </div>
  <div class="hero-vis" data-rv>{HERO_MAP}</div>
</div></header>

<section class="start"><div class="wrap">
  <div class="start-h" data-rv>Short on time? Start here</div>
  <div class="start-g">
    <a class="start-c" data-rv href="/work/lobby-booking"><span class="start-k">In production</span><b>Table booking page</b><span>A live booking system guests use at a venue I co-own, synced to its reservation platform in real time.</span><i>Open the project →</i></a>
    <a class="start-c" data-rv href="/work/ci-fix-agent"><span class="start-k">AI agent</span><b>ci-fix-agent</b><span>Proposes tested fixes for failing CI builds, with guardrails on what it may touch. 10 of 10 fixable cases solved.</span><i>Open the project →</i></a>
    <a class="start-c" data-rv href="#b-geolocation-radius-validation"><span class="start-k">Client delivery</span><b>Location filter validation</b><span>Proved a news API's radius filter correct before launch to 150+ enterprise clients. Related support tickets down 24.7%.</span><i>Read the case →</i></a>
  </div>
</div></section>

<div class="bar"><div class="bar-in">
  <nav class="nav">{nav}</nav>
  <a class="bar-cta" href="mailto:gharvey135@gmail.com">{MAIL}<span>Get in touch</span></a>
</div></div>

{secs}

</div>
<footer><div class="foot">
  <div class="foot-p">$ echo $CONTACT</div>
  <h3>Happy to walk through any of it live.</h3>
  <p>Architecture, code, or the parts that went wrong first. Based in Austin, TX and open to relocation.</p>
  <div class="links">
    <a class="lk primary" href="mailto:gharvey135@gmail.com">{MAIL}gharvey135@gmail.com</a>
    <a class="lk" href="https://github.com/gharvey135" target="_blank" rel="noopener">{ICON["code"]}github.com/gharvey135</a>
    <a class="lk" href="https://www.linkedin.com/in/georgia-harvey/" target="_blank" rel="noopener">{LI}LinkedIn</a>
  </div>
  <div class="foot-b"><span>Georgia Harvey, Austin TX</span><span>Designed and built from scratch.</span></div>
</div></footer>

<script>{js}</script>
</body>
</html>'''

def _mincss(m):
    c = re.sub(r'/\*.*?\*/', '', m.group(1), flags=re.S)
    c = re.sub(r'\s*([{}:;,>])\s*', r'\1', c)
    c = re.sub(r';}', '}', c)
    return '<style>' + re.sub(r'\s+', ' ', c).strip() + '</style>'
page = re.sub(r'<style>(.*?)</style>', _mincss, page, flags=re.S)
page = re.sub(r'>\n\s+<', '><', page)
page = re.sub(r'\n{2,}', '\n', page)

import os
_css = re.search(r'<style>(.*?)</style>', page, re.S).group(1)
_scr = re.findall(r'<script>(.*?)</script>', page, re.S)
page = re.sub(r'<style>.*?</style>', '<link rel="stylesheet" href="/assets/style.css">', page, flags=re.S)
page = re.sub(r'<script>.*?</script>', '<script src="/assets/app.js" defer></script>', page, flags=re.S)
os.makedirs('../assets', exist_ok=True)
open('../assets/style.css','w').write(_css)
open('../assets/app.js','w').write(_scr[0])
if os.path.exists('../assets/toggle.js'): os.remove('../assets/toggle.js')
open('../index.html','w').write(page)
import runpages; runpages.build()
import workpages; workpages.build()
print('index.html', len(page), '| style.css', len(_css), '| app.js', len(_scr[0]))
