"""One case-study page per live project, at /work/<slug>.

Layout follows a product-portfolio project view: back button, a large centred
title, the product in a browser frame, role / stack / status beside the
overview, then highlights and the related projects.
Content comes from venues.ALL_PROJECTS; links are checked so none is dropped.
"""
from pathlib import Path
from venues import ALL_PROJECTS, FITS
from flow import flow
from diagrams_v2 import DGM

OUT = Path(__file__).parent.parent / 'work'

FAVICON = ('<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22>'
           '<rect width=%22100%22 height=%22100%22 rx=%2220%22 fill=%22%2308090C%22/><text y=%2270%22 x=%2250%22 '
           'text-anchor=%22middle%22 font-size=%2258%22 font-family=%22monospace%22 fill=%22%23F0B429%22>G</text></svg>">')

ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4.5 11.5l7-7M5.5 4.5h6v6"/></svg>'
ICONS = {
 'demo': '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="8" cy="8" r="6.3"/><path d="M1.8 8h12.4M8 1.7c1.8 1.9 2.6 4 2.6 6.3S9.8 12.4 8 14.3C6.2 12.4 5.4 10.3 5.4 8S6.2 3.6 8 1.7z"/></svg>',
 'code': '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5.5 4.5 2 8l3.5 3.5M10.5 4.5 14 8l-3.5 3.5"/></svg>',
 'doc':  '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M9.5 1.8H4.3a1 1 0 0 0-1 1v10.4a1 1 0 0 0 1 1h7.4a1 1 0 0 0 1-1V5z"/><path d="M9.5 1.8V5h3.2M5.6 8.2h4.8M5.6 10.8h4.8"/></svg>',
}

CSS = '''
.wp{position:relative;z-index:1}
.wp-top{position:sticky;top:0;z-index:20;background:rgba(8,9,12,.82);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  border-bottom:1px solid var(--line)}
.wp-top .wrap{display:flex;align-items:center;gap:12px;height:60px}
.wp-back{display:inline-flex;align-items:center;gap:8px;padding:8px 15px 8px 12px;border-radius:999px;
  border:1px solid var(--line-2);background:rgba(255,255,255,.03);color:var(--tx);text-decoration:none;
  font:500 12.5px var(--mono);transition:all .25s var(--ease)}
.wp-back:hover{border-color:var(--accent);background:var(--accent-dim)}
.wp-back span{transition:transform .25s var(--ease)}.wp-back:hover span{transform:translateX(-3px)}
.wp-who{margin-left:auto;font:500 12.5px var(--mono);color:var(--tx-3);text-decoration:none}
.wp-who:hover{color:var(--tx)}
.wp-hero{text-align:center;padding:72px 0 10px}
.wp-eye{font:500 12px var(--mono);color:rgb(var(--glow));letter-spacing:.06em;text-transform:uppercase}
.wp-hero h1{margin:14px auto 0;max-width:16ch;font-size:clamp(2.3rem,6vw,4.1rem);line-height:1.04;letter-spacing:-.04em;
  font-weight:650;color:#fff;text-shadow:0 0 40px rgba(var(--glow),.35),0 0 90px rgba(var(--glow),.18)}
.wp-sub{margin:18px auto 0;max-width:58ch;color:var(--tx-2);font-size:17px;line-height:1.55}
.wp-cta{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:28px 0 0}
.wp-btn{display:inline-flex;align-items:center;gap:8px;padding:10px 16px;border-radius:999px;text-decoration:none;
  font:500 12.5px var(--mono);border:1px solid var(--line-2);color:var(--tx);background:rgba(255,255,255,.03);
  transition:all .25s var(--ease)}
.wp-btn svg{width:14px;height:14px}
.wp-btn:hover{border-color:rgb(var(--glow));background:rgba(var(--glow),.12)}
.wp-btn.pri{background:rgb(var(--glow));color:#0b0b0d;border-color:transparent}
.wp-btn.pri:hover{filter:brightness(1.08);box-shadow:0 10px 30px -10px rgba(var(--glow),.7)}
.wp-shot{position:relative;margin:54px auto 0;max-width:1040px;border-radius:16px;overflow:hidden;
  border:1px solid var(--line-2);background:#0b0b0d;
  box-shadow:0 50px 120px -50px rgba(var(--glow),.45),0 30px 80px -40px rgba(0,0,0,.9)}
.wp-shot::before{content:"";position:absolute;left:12%;right:12%;top:0;height:1px;z-index:2;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.5),transparent)}
.wp-bar{display:flex;align-items:center;gap:6px;padding:11px 14px;background:linear-gradient(180deg,#24262c,#1a1c21);
  border-bottom:1px solid rgba(255,255,255,.06)}
.wp-bar i{width:10px;height:10px;border-radius:50%;display:block}
.wp-bar i:nth-child(1){background:#ff5f57}.wp-bar i:nth-child(2){background:#febc2e}.wp-bar i:nth-child(3){background:#28c840}
.wp-url{margin:0 auto;padding:3px 16px;border-radius:6px;background:rgba(255,255,255,.05);font:11.5px var(--mono);color:var(--tx-3);
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:70%}
.wp-shot img{display:block;width:100%;height:auto}
.wp-badge{position:absolute;right:14px;top:54px;font:500 10.5px var(--mono);letter-spacing:.06em;text-transform:uppercase;
  padding:4px 9px;border-radius:5px;color:#1a1405;background:var(--accent)}
.wp-sec{padding:84px 0 0}
.wp-two{display:grid;grid-template-columns:300px minmax(0,1fr);gap:56px;align-items:start}
.wp-facts{display:flex;flex-direction:column;gap:26px;position:sticky;top:92px}
.wp-k{font:500 11.5px var(--mono);color:var(--tx-3);letter-spacing:.06em;text-transform:uppercase;margin:0 0 8px}
.wp-v{margin:0;color:var(--tx);font-size:15px;line-height:1.55}
.wp-stack{display:flex;flex-wrap:wrap;gap:6px}
.wp-stack span{font:12px var(--mono);color:var(--tx-2);padding:4px 9px;border-radius:6px;border:1px solid var(--line-2);background:var(--bg-2)}
.wp-ov h2,.wp-h2{margin:0 0 18px;font-size:clamp(1.5rem,3vw,2rem);letter-spacing:-.03em;color:#fff;font-weight:600}
.wp-ov p{margin:0 0 16px;color:var(--tx-2);font-size:16.5px;line-height:1.7}
.wp-ov p:first-of-type{color:var(--tx)}
.wp-hl{text-align:center}
.wp-hl-k{font:500 12px var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--tx-3)}
.wp-hl-i{width:54px;height:54px;margin:22px auto 0;border-radius:16px;display:grid;place-items:center;
  border:1px solid rgba(var(--glow),.35);background:rgba(var(--glow),.1);color:rgb(var(--glow));
  box-shadow:0 0 40px -6px rgba(var(--glow),.45)}
.wp-hl-i svg{width:24px;height:24px;animation:wp-spin 6s linear infinite}
.wp-hl-i{position:relative;cursor:default;transition:transform .4s var(--ease),box-shadow .4s var(--ease)}
.wp-hl-i::before{content:"";position:absolute;inset:-1px;border-radius:inherit;padding:1.5px;
  background:conic-gradient(from var(--wp-a),transparent 0 70%,rgb(var(--glow)) 100%);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;
  animation:wp-orbit 2.8s linear infinite}
.wp-hl-i::after{content:"";position:absolute;inset:-10px;border-radius:22px;border:1px solid rgba(var(--glow),.35);
  animation:wp-pulse 2.8s var(--ease) infinite}
.wp-hl-i:hover{transform:scale(1.08);box-shadow:0 0 60px -4px rgba(var(--glow),.7)}
.wp-hl-i:hover svg{animation-duration:1.6s}
.wp-hl-i:hover::before{animation-duration:1s}
@property --wp-a{syntax:"<angle>";inherits:false;initial-value:0deg}
@keyframes wp-spin{to{transform:rotate(360deg)}}
@keyframes wp-orbit{to{--wp-a:360deg}}
@keyframes wp-pulse{0%{opacity:.7;transform:scale(.92)}70%,100%{opacity:0;transform:scale(1.18)}}
@media (prefers-reduced-motion:reduce){.wp-hl-i svg,.wp-hl-i::before,.wp-hl-i::after{animation:none}}
.wp-hl-s{margin:22px auto 0;max-width:30ch;font-size:clamp(1.4rem,3vw,2.05rem);line-height:1.25;letter-spacing:-.03em;color:#fff;font-weight:600}
.wp-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:44px;text-align:left}
.wp-card{position:relative;padding:22px 22px 20px;border-radius:16px;border:1px solid var(--line);
  background:linear-gradient(180deg,var(--surface),var(--bg-2));transition:border-color .3s var(--ease),transform .3s var(--ease)}
.wp-card:hover{border-color:rgba(var(--glow),.4);transform:translateY(-3px)}
.wp-card .n{font:500 11px var(--mono);color:rgb(var(--glow))}
.wp-card h3{margin:8px 0 8px;font-size:16.5px;letter-spacing:-.015em;color:#fff;font-weight:600}
.wp-card p{margin:0;color:var(--tx-2);font-size:14.5px;line-height:1.6}
.wp-fig{margin:56px auto 0;max-width:360px}
.wp-fig img{display:block;width:100%;height:auto;border-radius:14px;border:1px solid var(--line-2)}
.wp-fig figcaption{margin-top:12px;text-align:center;font-size:13.5px;color:var(--tx-3)}
.wp-try{margin:0;padding:18px 20px;border-radius:14px;border:1px solid var(--line);border-left:3px solid rgb(var(--glow));
  background:var(--bg-2);color:var(--tx-2);font-size:15px;line-height:1.6}
.wp-try b{color:var(--tx)}
.wp-try code{font:13px var(--mono);background:var(--surface-2);padding:1px 6px;border-radius:5px;color:var(--tx)}
.wp-lim{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.wp-lim li{position:relative;padding:14px 16px 14px 42px;border-radius:12px;border:1px solid var(--line);background:var(--bg-2);
  color:var(--tx-2);font-size:15px;line-height:1.55}
.wp-lim li::before{content:"";position:absolute;left:17px;top:21px;width:9px;height:9px;border-radius:50%;
  border:1.5px solid var(--tx-3)}
.wp-set .flow{margin-top:26px}
.wp-next{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:26px}
.wp-nx{display:flex;align-items:center;gap:14px;padding:18px 20px;border-radius:16px;border:1px solid var(--line);
  background:linear-gradient(180deg,var(--surface),var(--bg-2));text-decoration:none;color:inherit;transition:all .3s var(--ease)}
.wp-nx:hover{border-color:rgba(var(--g2),.5);transform:translateY(-3px)}
.wp-nx .t{flex:1}.wp-nx small{display:block;font:500 11px var(--mono);color:var(--tx-3);margin-bottom:4px}
.wp-nx b{color:#fff;font-weight:600;font-size:15.5px}
.wp-nx .go{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;border:1px solid var(--line-2);color:var(--tx-2);
  transition:all .3s var(--ease);flex:none}
.wp-nx .go svg{width:14px;height:14px}
.wp-nx:hover .go{background:rgb(var(--g2));color:#0b0b0d;border-color:transparent;transform:rotate(45deg)}
.wp-lead{margin:0;color:var(--tx-2);font-size:16px;line-height:1.65;max-width:70ch}
.wp-fits{display:inline-flex;align-items:center;gap:8px;margin-top:18px;font:500 12.5px var(--mono);color:var(--accent);text-decoration:none}
.wp-fits:hover{text-decoration:underline}
.wp-fits svg{width:13px;height:13px;flex:none}
.wp-res{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:40px}
.wp-res div{padding:18px 18px 16px;border-radius:14px;border:1px solid var(--line);background:var(--bg-2)}
.wp-res b{display:block;font-size:1.75rem;letter-spacing:-.03em;color:#fff;font-weight:650}
.wp-res span{display:block;margin-top:6px;font-size:13.5px;line-height:1.45;color:var(--tx-3)}
.wp-foot{margin-top:96px;padding:40px 0 56px;border-top:1px solid var(--line);text-align:center;color:var(--tx-3);font-size:14px}
.wp-foot a{color:var(--tx-2)}
@media(max-width:900px){
  .wp-two{grid-template-columns:1fr;gap:36px}.wp-facts{position:static;display:grid;grid-template-columns:1fr 1fr;gap:22px}
  .wp-grid,.wp-res{grid-template-columns:1fr 1fr}
}
@media(max-width:620px){
  .wp-hero{padding-top:46px}.wp-sub{font-size:15.5px}.wp-shot{margin-top:36px;border-radius:12px}
  .wp-sec{padding-top:60px}.wp-facts{grid-template-columns:1fr}
  .wp-grid,.wp-next{grid-template-columns:1fr}.wp-ov p{font-size:15.5px}
}
'''

FAMILY = {
 'lobby':  dict(back='/#production', label='At The Lobby'),
 'venues': dict(back='/#production', label='Behind both venues'),
 'ai':     dict(back='/#ai', label='AI build'),
}

SPARK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8"/></svg>'


def _btn(link, primary=False):
    kind, url, label = link
    ext = '' if url.startswith('/') else ' target="_blank" rel="noopener"'
    return f'<a class="wp-btn{" pri" if primary else ""}" href="{url}"{ext}>{ICONS[kind]}{label}</a>'


def page(p, others):
    glow = p['glow']
    cta = ''.join(_btn(l, i == 0) for i, l in enumerate(p['links']))
    w, h = p['shot_wh']
    badge = f'<span class="wp-badge">{p["badge"]}</span>' if p.get('badge') else ''
    stack = ''.join(f'<span>{s}</span>' for s in p['stack'])
    overview = ''.join(f'<p>{x}</p>' for x in p['overview'])
    cards = ''.join(f'<div class="wp-card"><span class="n">0{i}</span><h3>{t}</h3><p>{d}</p></div>'
                    for i, (t, d) in enumerate(p['highlights'], 1))
    gallery = ''.join(
        f'<figure class="wp-fig"><img src="{src}" alt="{cap}" loading="lazy" width="{gw}" height="{gh}">'
        f'<figcaption>{cap}</figcaption></figure>' for src, cap, (gw, gh) in p['gallery'])
    limits = ''
    if p['limits']:
        limits = ('<section class="wp-sec"><div class="wrap wp-two">\n'
                  '  <aside class="wp-facts"><div><div class="wp-k">Known limits</div><p class="wp-v">Written down so nobody finds them the hard way.</p></div></aside>\n'
                  '  <ul class="wp-lim">' + ''.join(f'<li>{x}</li>' for x in p['limits']) + '</ul>\n</div></section>')
    nxt = ''.join(
        f'<a class="wp-nx" style="--g2:{o["glow"]}" href="/work/{o["slug"]}"><span class="t"><small>{FAMILY[o["family"]]["label"]}</small>'
        f'<b>{o["name"]}</b></span><span class="go">{ARROW}</span></a>' for o in others)
    results = ''
    if p.get('results'):
        results = '<div class="wp-res">' + ''.join(f'<div><b>{n}</b><span>{t}</span></div>' for n, t in p['results']) + '</div>'
    if p['family'] == 'lobby':
        related = f'''<h2 class="wp-h2">Part of the venue's service tools</h2>
  <p class="wp-lead">Three tools I built for The Lobby, used during service. Each stands on its own; together they cover the night from booking to the final check.</p>
  {flow(DGM["lobby-service-tools"])}
  <a class="wp-fits" href="{FITS[1]}" target="_blank" rel="noopener">{FITS[2]} {ARROW}</a>'''
    else:
        related = '<h2 class="wp-h2">Related work</h2>'
    title = f'{p["name"]}, {p["context"]} | Georgia Harvey'
    desc = p['line']
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="theme-color" content="#08090C">
{FAVICON}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
<style>{CSS}</style>
</head>
<body>
<div class="wp" style="--glow:{glow}">
<div class="wp-top"><div class="wrap">
  <a class="wp-back" href="{FAMILY[p["family"]]["back"]}"><span aria-hidden="true">&larr;</span> Back</a>
  <a class="wp-who" href="/">Georgia Harvey</a>
</div></div>

<main>
<header class="wp-hero"><div class="wrap">
  <div class="wp-eye">{p["context"]} &middot; {p["built"]}</div>
  <h1>{p["name"]}</h1>
  <p class="wp-sub">{p["line"]}</p>
  <div class="wp-cta">{cta}</div>
  <div class="wp-shot">
    <div class="wp-bar"><i></i><i></i><i></i><span class="wp-url">{p["host"]}</span></div>
    <img src="{p["shot"]}" alt="{p["name"]}" width="{w}" height="{h}" fetchpriority="high">
    {badge}
  </div>
</div></header>

<section class="wp-sec"><div class="wrap wp-two">
  <aside class="wp-facts">
    <div><div class="wp-k">My role</div><p class="wp-v">{p["role"]}</p></div>
    <div><div class="wp-k">Stack</div><div class="wp-stack">{stack}</div></div>
    <div><div class="wp-k">Status</div><p class="wp-v">{p["status"]}</p></div>
  </aside>
  <div class="wp-ov"><h2>Overview</h2>{overview}{results}</div>
</div></section>

<section class="wp-sec wp-hl"><div class="wrap">
  <div class="wp-hl-k">Highlights</div>
  <div class="wp-hl-i">{SPARK}</div>
  <p class="wp-hl-s">{p["statement"]}</p>
  <div class="wp-grid">{cards}</div>
  {gallery}
</div></section>


{limits}

<section class="wp-sec wp-set"><div class="wrap">
  {related}
  <div class="wp-next">{nxt}</div>
</div></section>
</main>

<footer class="wp-foot"><div class="wrap">
  Georgia Harvey &middot; <a href="mailto:gharvey135@gmail.com">gharvey135@gmail.com</a> &middot; <a href="/">All work</a>
</div></footer>
</div>
</body>
</html>'''


def build():
    OUT.mkdir(exist_ok=True)
    by = {p['slug']: p for p in ALL_PROJECTS}
    for p in ALL_PROJECTS:
        kinds = [k for k, _, _ in p['links']]
        assert kinds in (['demo', 'code', 'doc'], ['code', 'doc']), p['slug']
        assert p['family'] in FAMILY, p['slug']
        others = [by[r] for r in p['related']]
        (OUT / f'{p["slug"]}.html').write_text(page(p, others))
    print('work pages', len(ALL_PROJECTS))


if __name__ == '__main__':
    build()
