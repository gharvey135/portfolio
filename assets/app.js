
const jobs = [
  {company:"Northwind Robotics", role:"Field Deployment Engineer", meta:"Remote · Match 94%"},
  {company:"Halcyon Data", role:"Forward Deployed Engineer", meta:"Austin, TX · Match 91%"},
  {company:"Ferro Systems", role:"Solutions Architect", meta:"Remote · Match 88%"},
  {company:"Basecamp Labs", role:"Technical Chief of Staff", meta:"Remote · Match 97%"},
  {company:"Lumen Fraud Co.", role:"Sr. Sales Engineer", meta:"Austin, TX · Match 85%"}
];
let jobIdx = 0, likedCount = 0;
function renderSwipe(){
  if(jobIdx >= jobs.length){
    document.getElementById('swipe-company').textContent = "queue refilled";
    document.getElementById('swipe-role').textContent = "dailyJobRefresh cron just ran";
    document.getElementById('swipe-meta').textContent = "5 new matches loaded";
    document.getElementById('swipe-status').textContent = `Liked: ${likedCount} · Queue: 5 remaining`;
    jobIdx = 0;
    return;
  }
  const j = jobs[jobIdx];
  document.getElementById('swipe-company').textContent = j.company;
  document.getElementById('swipe-role').textContent = j.role;
  document.getElementById('swipe-meta').textContent = j.meta;
  document.getElementById('swipe-status').textContent = `Liked: ${likedCount} · Queue: ${jobs.length - jobIdx - 1} remaining`;
}
function swipeCard(dir){
  const card = document.getElementById('swipe-card');
  card.classList.add(dir === 'like' ? 'like-out' : 'pass-out');
  if(dir === 'like') likedCount++;
  setTimeout(()=>{
    card.classList.remove('like-out','pass-out');
    jobIdx++;
    renderSwipe();
  }, 280);
}
renderSwipe();
const pipeSteps = ["Ingest","Clean & Normalize","Classify","Summarize","Deliver"];
const pipeRow = document.getElementById('pipe-row');
if (pipeRow) pipeSteps.forEach((s,i)=>{
  const el = document.createElement('div');
  el.className = 'pipe-step';
  el.id = 'pstep-'+i;
  el.textContent = s;
  pipeRow.appendChild(el);
});
function runPipeline(){
  pipeSteps.forEach((_,i)=>document.getElementById('pstep-'+i).className='pipe-step');
  const log = document.getElementById('pipe-log');
  log.textContent = '';
  const lines = [
    "-> pulling raw feedback batch (n=214)...",
    "-> cleaning + normalizing fields...",
    "-> classifying by feature area...",
    "-> summarizing via LangChain -> GPT-4...",
    "check: digest delivered to exec inbox"
  ];
  pipeSteps.forEach((_,i)=>{
    setTimeout(()=>{
      if(i>0) document.getElementById('pstep-'+(i-1)).className='pipe-step done';
      document.getElementById('pstep-'+i).className='pipe-step active';
      log.textContent += lines[i] + "\n";
      if(i === pipeSteps.length-1){
        setTimeout(()=>document.getElementById('pstep-'+i).className='pipe-step done', 500);
      }
    }, i*650);
  });
}
function haversine(lat1,lon1,lat2,lon2){
  const R = 6371;
  const dLat = (lat2-lat1)*Math.PI/180;
  const dLon = (lon2-lon1)*Math.PI/180;
  const a = Math.sin(dLat/2)**2 + Math.cos(lat1*Math.PI/180)*Math.cos(lat2*Math.PI/180)*Math.sin(dLon/2)**2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
}
function runHaversine(){
  const [c1,c2] = document.getElementById('hv-center').value.split(',').map(s=>parseFloat(s));
  const [p1,p2] = document.getElementById('hv-point').value.split(',').map(s=>parseFloat(s));
  const radius = parseFloat(document.getElementById('hv-radius').value);
  const dist = haversine(c1,c2,p1,p2);
  const box = document.getElementById('hv-result');
  if(dist <= radius){
    box.className = 'result-box pass';
    box.textContent = `PASS: computed distance ${dist.toFixed(2)} km is inside the ${radius} km radius`;
  } else {
    box.className = 'result-box fail';
    box.textContent = `FAIL: computed distance ${dist.toFixed(2)} km is outside the ${radius} km radius`;
  }
}
function runMigration(){
  const raw = document.getElementById('mig-input').value.split('\n').filter(r=>r.trim());
  let rows = [];
  raw.forEach(line=>{
    const parts = line.split(',').map(s=>s.trim());
    const [name, email, date] = parts;
    const cleanName = name.split(' ').filter(Boolean).map(w=>w[0].toUpperCase()+w.slice(1).toLowerCase()).join(' ');
    const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    let dateOk = true, normDate = date;
    const m = date.match(/^(\d{1,4})[\/\-](\d{1,2})[\/\-](\d{1,4})$/);
    if(m){ normDate = date; } else { dateOk = false; }
    rows.push({name:cleanName, email, date:normDate, flag: !emailOk || !dateOk});
  });
  let html = '<table class="mig-table"><tr><th>Name</th><th>Email</th><th>Signup Date</th><th>Status</th></tr>';
  let flagged = 0;
  rows.forEach(r=>{
    if(r.flag) flagged++;
    html += `<tr class="${r.flag?'flag':''}"><td>${r.name}</td><td>${r.email}</td><td>${r.date}</td><td>${r.flag?'needs review':'clean'}</td></tr>`;
  });
  html += '</table>';
  if(flagged) html += `<div class="mig-flag-label">${flagged} row(s) flagged for human review: malformed email or date</div>`;
  document.getElementById('mig-output').innerHTML = html;
}
function runSync(){
  const dot = document.getElementById('sync-dot');
  const pbSub = document.getElementById('pb-sub');
  const sfSub = document.getElementById('sf-sub');
  const map = document.getElementById('sync-map');
  dot.style.left = '130px'; dot.style.background = '#E8A33D';
  pbSub.textContent = 'syncing...';
  setTimeout(()=>{
    dot.style.left = 'calc(100% - 140px)';
  }, 100);
  setTimeout(()=>{
    dot.style.background = '#5FD9A4';
    pbSub.textContent = 'Note created: "Bulk export API"';
    map.innerHTML = `<div class="row"><span>Opportunity: "Bulk export API"</span><span>-> Feature note created</span></div><div class="row"><span>Stage: Discovery</span><span>-> Priority: Medium</span></div>`;
  }, 1100);
  setTimeout(()=>{
    dot.style.left = '130px';
    sfSub.textContent = 'field updated';
  }, 1900);
  setTimeout(()=>{
    map.innerHTML += `<div class="row"><span>Roadmap: In Progress</span><span>-> Opportunity field synced</span></div>`;
  }, 2600);
}
const agentResponses = {
  "summarize my week": "This week: 3 new enterprise feature requests logged from Salesforce sync, the Nova integration moved to In Progress, and 2 client calls need follow-up (Acme, Halcyon). No blockers flagged.",
  "draft a follow-up email": "Subject: Following up from today\n\nHi [Name], great talking today. Recapping: we'll get the API sandbox credentials over by EOD Friday, and I'll loop in engineering on the webhook question you raised. Let me know if anything's missing.",
  "what changed on project nova?": "Project Nova: priority moved from Medium to High after 4 new enterprise requests synced in from Salesforce this week. Engineering estimate now targets late Q3."
};
function askAgent(q){
  event && event.stopPropagation && event.stopPropagation();
  if(!q || !q.trim()) return;
  const key = q.trim().toLowerCase();
  const out = document.getElementById('agent-text');
  out.textContent = '...';
  const resp = agentResponses[key] || "Got it - let me pull the latest context on that and draft a response. (In the live version this queries Productboard + CRM directly.)";
  let i = 0;
  const typer = setInterval(()=>{
    out.textContent = resp.slice(0, i);
    i += 3;
    if(i > resp.length) clearInterval(typer);
  }, 12);
}
function runTerminal(){
  const box = document.getElementById('term-box');
  box.textContent = '';
  const lines = [
    "$ python bot.py --check",
    "-> polling Ankara consulate...  no slots",
    "-> polling Istanbul consulate...  no slots",
    "-> polling Izmir consulate...  slot found: Jul 14, 09:40",
    "-> sending Telegram alert...",
    "check: alert delivered"
  ];
  let i = 0;
  const iv = setInterval(()=>{
    if(i < lines.length){
      box.textContent += (i>0?'\n':'') + lines[i];
      i++;
    } else clearInterval(iv);
  }, 450);
}
function renderDoc(){
  document.getElementById('dg-name-out').textContent = document.getElementById('dg-name').value;
  document.getElementById('dg-tag-out').textContent = document.getElementById('dg-tag').value;
  const color = document.getElementById('dg-color').value;
  document.getElementById('dg-name-out').style.color = color;
  document.getElementById('dg-bar-out').style.background = color;
}
if (document.getElementById('dg-name')) renderDoc();
function renderBoard(){
  const arr = parseFloat(document.getElementById('bd-arr').value) || 0;
  const churn = parseFloat(document.getElementById('bd-churn').value) || 0;
  const hc = parseInt(document.getElementById('bd-hc').value) || 0;
  document.getElementById('bd-arr-out').textContent = '$' + arr + 'k';
  document.getElementById('bd-churn-out').textContent = churn + '%';
  document.getElementById('bd-hc-out').textContent = hc;
  let note = `ARR at $${arr}k this period. `;
  note += churn > 2.5 ? `Net churn at ${churn}% is above trend, worth a line of color for the board. ` : `Net churn holding steady at ${churn}%. `;
  note += `Headcount at ${hc}, ` + (hc > 40 ? 'above plan: flag hiring pace.' : 'in line with plan.');
  document.getElementById('bd-narrative').textContent = note;
}
if (document.getElementById('bd-arr')) renderBoard();
function extractActions(){
  const text = document.getElementById('mtg-input').value;
  const sentences = text.split(/(?<=[.!?])\s+/).filter(s=>s.trim());
  const actionWords = /\b(will|should|need to|needs to|follow up|loop in|send|finalize|schedule)\b/i;
  let html = '';
  let found = 0;
  sentences.forEach(s=>{
    if(actionWords.test(s)){
      found++;
      const ownerMatch = s.match(/^([A-Z][a-z]+)\b/);
      const pronoun = /^(We|I|You|They|Someone|Everyone)$/;
      const owner = ownerMatch && !pronoun.test(ownerMatch[1]) ? ownerMatch[1] : null;
      html += `<div class="action-item"><span class="owner${owner ? '' : ' none'}">${owner || 'No owner'}</span><span>${s.trim()}</span></div>`;
    }
  });
  if(!found) html = '<div class="proto-status">No clear action items detected in this text.</div>';
  document.getElementById('mtg-output').innerHTML = html;
}
const today = new Date('2026-07-02');
const contracts = [
  {name:"AWS Enterprise Support", date:"2026-07-18"},
  {name:"Salesforce Sales Cloud", date:"2026-08-30"},
  {name:"Office lease, Austin HQ", date:"2026-09-15"},
  {name:"LoopCV API contract", date:"2027-01-10"},
  {name:"Payroll/HRIS platform", date:"2026-07-09"}
];
function renderRenewals(){
  let html = '<tr><th>Contract</th><th>Renewal date</th><th>Days out</th><th>Status</th></tr>';
  contracts.forEach(c=>{
    const d = new Date(c.date);
    const days = Math.round((d - today) / 86400000);
    let pill = 'green', label = 'On track';
    if(days <= 14){ pill='red'; label='Act now'; }
    else if(days <= 45){ pill='amber'; label='Notice window'; }
    html += `<tr><td>${c.name}</td><td>${c.date}</td><td>${days}d</td><td><span class="ren-pill ${pill}">${label}</span></td></tr>`;
  });
  document.getElementById('ren-table').innerHTML = html;
}
if (document.getElementById('ren-table')) renderRenewals();
/* Clients - delivered digest output */
function runDigest(){
  const out = document.getElementById('digest-out');
  out.innerHTML = '';
  const lines = [
    "<span class='k'>WEEKLY FEEDBACK DIGEST</span> · 1,240 items processed",
    "",
    "<span class='k'>Integrations (312 items, +18% w/w)</span>",
    "<span class='v'>  Top theme: bulk export API, 47 requests</span>",
    "<span class='v'>  Sentiment: frustrated, blocking enterprise deals</span>",
    "",
    "<span class='k'>Reporting (204 items)</span>",
    "<span class='v'>  Top theme: custom dashboard fields, 31 requests</span>",
    "",
    "<span class='k'>Mobile (156 items, NEW spike)</span>",
    "<span class='v'>  Top theme: offline mode, 22 requests</span>",
    "",
    "<span class='k'>-> Routed to 3 product teams automatically</span>"
  ];
  let i = 0;
  const iv = setInterval(()=>{
    if(i < lines.length){ out.innerHTML += (i>0?'\n':'') + lines[i]; i++; }
    else clearInterval(iv);
  }, 130);
}
/* Generic live-Claude caller - reused across every AI-generation demo.
   One live call per task per browser session; falls back gracefully on error. */
async function callLive(task, input, outId, btnId, noteId, fallbackFn){
  const key = 'liveUsed_' + task;
  const out = document.getElementById(outId);
  const btn = document.getElementById(btnId);
  const note = noteId ? document.getElementById(noteId) : null;
  out.style.display = 'block';
  if(sessionStorage.getItem(key)){
    if(note) note.textContent = 'The live call for this demo is used for this visit, so this is the instant version.';
    if(fallbackFn) fallbackFn();
    return;
  }
  if(!input || !input.trim()) return;
  const origLabel = btn.textContent;
  btn.disabled = true;
  btn.textContent = 'Calling Claude...';
  out.textContent = 'Calling Claude live, one moment...';
  try {
    const res = await fetch('/api/translate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({task, ask: input})
    });
    if(!res.ok) throw new Error('API error: ' + res.status);
    const data = await res.json();
    if(!data.spec) throw new Error('Empty response');
    out.textContent = '● LIVE CLAUDE RESPONSE\n\n' + data.spec;
    sessionStorage.setItem(key, '1');
    btn.textContent = '✓ Live call used this session';
    if(note) note.textContent = 'That was a real Claude API call, not scripted.';
  } catch(err){
    if(fallbackFn) fallbackFn();
    btn.disabled = false;
    btn.textContent = origLabel;
    if(note) note.textContent = 'The live call did not go through, so this is the instant version.';
  }
}
function runGapAgentLive(){
  const input = document.getElementById('agent-config-in').value.trim();
  callLive('gap-agent', input, 'gap-live-out', 'gap-live-btn', 'gap-live-note', null);
}
function askAgentLive(){
  const input = document.getElementById('agent-in').value.trim() || 'Summarize my week';
  callLive('colleague-agent', input, 'agent-live-out', 'agent-live-btn', 'agent-live-note', null);
}
function runBoardLive(){
  const arr = document.getElementById('bd-arr').value;
  const churn = document.getElementById('bd-churn').value;
  const hc = document.getElementById('bd-hc').value;
  const input = `ARR: $${arr}k. Net churn: ${churn}%. Headcount: ${hc}.`;
  callLive('board-narrative', input, 'board-live-out', 'board-live-btn', 'board-live-note', null);
}
function runMeetingLive(){
  const input = document.getElementById('mtg-input').value.trim();
  callLive('meeting-actions', input, 'mtg-live-out', 'mtg-live-btn', 'mtg-live-note', extractActions);
}
function runHealthLive(){
  const usage = document.getElementById('h-usage').value;
  const integ = document.getElementById('h-integ').value;
  const admin = document.getElementById('h-admin').value;
  const score = document.getElementById('h-score').textContent;
  const input = `Account: Acme Manufacturing, Enterprise tier, renews in 45 days. Active usage: ${usage}/100. Integration depth: ${integ}/100. Admin engagement: ${admin}/100. Computed health score: ${score}/100.`;
  callLive('health-summary', input, 'health-out', 'health-live-btn', 'health-note', null);
}
/* SA2 - requirements translator.
   Worked examples render instantly from specs written in advance; anything the visitor
   types goes to Claude through /api/translate, and the plain-text reply (fixed headings)
   is parsed into the same spec layout. */
const SX_EXAMPLES = [
 {label:'Closed deals to the roadmap',
  ask:'When a deal closes in Salesforce, create the matching feature request in our roadmap tool so product sees what sales promised.',
  spec:{
   'SYSTEMS TOUCHED':['Salesforce (Opportunity, Account)','Roadmap tool (feature requests, via its REST API)','A small integration service in between, which holds the credentials'],
   'TRIGGER':['Opportunity stage changes to Closed Won (Salesforce Change Data Capture event)'],
   'DATA FLOW':['Salesforce publishes the change event','The service reads the opportunity and its "features promised" field','For each promised feature, find an existing request or create one, and link the customer and deal value','Write the roadmap IDs back to the opportunity so the link is visible in Salesforce'],
   'FIELD MAPPING':[['Opportunity.Features_Promised__c','Feature request title (one per item)'],['Account.Name','Customer'],['Opportunity.Amount','Linked deal value'],['Opportunity.Id','External ID, used to avoid duplicates']],
   'EDGE CASES':['The same feature promised in two deals: link both, never create a duplicate','A deal reopened after Closed Won: flag the link, do not delete it','Roadmap API unavailable: retry with backoff, then queue for review','Free-text feature names that do not match: send to a person to map'],
   'OPEN QUESTIONS':['Who owns the mapping from sales wording to roadmap features?','Should deal value be visible to everyone in the roadmap tool?']}},
 {label:'New hire to the right GL codes',
  ask:'When HR adds a new hire, set them up in the ERP with the right general ledger codes for their department.',
  spec:{
   'SYSTEMS TOUCHED':['HR system (employee record)','ERP general ledger module','A lookup table owned by Finance: department to GL segment'],
   'TRIGGER':['employee.created event from the HR system'],
   'DATA FLOW':['Receive the event and read the full employee record','Look up the GL segment for the department','Create or update the employee in the ERP with that coding','Anything without a mapping goes to a Finance review queue'],
   'FIELD MAPPING':[['department','GL segment (from the lookup table)'],['employee_id','Employee reference in the ERP'],['start_date','Effective date'],['employment_type','Contractor or employee GL account']],
   'EDGE CASES':['Department has no GL mapping yet: hold for Finance, do not guess','Start date in the middle of a period: apply the proration rule','Contractor converted to employee: close the old coding, open the new'],
   'OPEN QUESTIONS':['Who maintains the department to GL table when a department is added?','Is the HR system or the ERP the source of truth for cost center?']}},
 {label:'Remove access when someone changes team',
  ask:'When someone moves to a different team, remove the apps they no longer need and give them the new team’s apps.',
  spec:{
   'SYSTEMS TOUCHED':['HR system (department change)','Identity provider, e.g. Okta (groups)','The apps those groups grant access to'],
   'TRIGGER':['employee.department_changed event'],
   'DATA FLOW':['Work out the app set for the old team and the new team','Remove group memberships that only the old team needs','Add the new team’s groups','Record every change for the access review'],
   'FIELD MAPPING':[['new department','Role bundle (set of identity groups)'],['manager_id','Approver for any exception'],['effective_date','When the change is applied']],
   'EDGE CASES':['Apps both teams use: keep, never remove and re-add','Admin or break-glass access: never removed automatically, sent for review','Pending approvals in flight: hold until they resolve'],
   'OPEN QUESTIONS':['Is there a grace period before old access is removed?','Who signs off on exceptions?']}},
 {label:'Nightly usage data to the warehouse',
  ask:'Load our product usage data into the data warehouse every night so analytics can report on it.',
  spec:{
   'SYSTEMS TOUCHED':['Product database (usage events)','Data warehouse, e.g. Snowflake or BigQuery','A scheduler that runs the job and alerts on failure'],
   'TRIGGER':['Scheduled, nightly after the business day closes'],
   'DATA FLOW':['Extract records changed since the last successful run','Transform into the reporting model (accounts, users, daily usage)','Load incrementally, then run row-count and total checks','Mark the run complete only when the checks pass'],
   'FIELD MAPPING':[['events.account_id','dim_account.account_key'],['events.user_id','dim_user.user_key'],['events.created_at','fact_usage.event_date (in the account’s time zone)'],['events.type','fact_usage.event_type']],
   'EDGE CASES':['Records that arrive late: a reconciliation pass picks them up','Personal data columns: masked outside production','Source schema changes: alert and stop, never load silently'],
   'OPEN QUESTIONS':['How fresh does the data need to be: daily, or closer to real time?','Who is paged if the nightly run fails?']}},
];
const SX_ORDER = ['SYSTEMS TOUCHED','TRIGGER','DATA FLOW','FIELD MAPPING','EDGE CASES','OPEN QUESTIONS'];
const SX_TITLE = {'SYSTEMS TOUCHED':'Systems touched','TRIGGER':'Trigger','DATA FLOW':'Data flow','FIELD MAPPING':'Field mapping','EDGE CASES':'Edge cases','OPEN QUESTIONS':'Open questions for the customer'};
const SX_LIMIT = 3;
let sxActive = -1;
function sxEsc(s){ return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function sxUsed(){ return +(sessionStorage.getItem('sxLive') || 0); }
function sxRender(spec, ask, source){
  let h = `<div class="sx-dh"><span class="sx-dt">Technical spec, first draft</span><span class="sx-src ${source.cls}">${source.text}</span></div>`;
  h += `<p class="sx-ask"><span>Request</span>${sxEsc(ask)}</p>`;
  SX_ORDER.forEach((k, i) => {
    const v = spec[k]; if (!v || !v.length) return;
    let body;
    if (k === 'FIELD MAPPING' && v.every(r => Array.isArray(r))) {
      body = '<table class="sx-map"><thead><tr><th>From</th><th></th><th>To</th></tr></thead><tbody>' +
        v.map(r => `<tr><td>${sxEsc(r[0])}</td><td class="sx-ar">&rarr;</td><td>${sxEsc(r[1])}</td></tr>`).join('') + '</tbody></table>';
    } else if (k === 'DATA FLOW') {
      body = '<ol class="sx-ol">' + v.map(x => `<li>${sxEsc(x)}</li>`).join('') + '</ol>';
    } else {
      body = '<ul class="sx-ul">' + v.map(x => `<li>${sxEsc(x)}</li>`).join('') + '</ul>';
    }
    h += `<section class="sx-s" style="--d:${i * 60}ms"><h5>${SX_TITLE[k]}</h5>${body}</section>`;
  });
  document.getElementById('req-out').innerHTML = h;
}
/* Parse Claude's plain-text reply: a heading line per section, then lines below it. */
function sxParse(text){
  const spec = {}; let cur = null;
  text.split('\n').forEach(raw => {
    const line = raw.replace(/\*\*/g, '').trim();
    if (!line) return;
    const head = line.replace(/[:#]/g, '').trim().toUpperCase();
    if (SX_ORDER.includes(head)) { cur = head; spec[cur] = []; return; }
    if (!cur) return;
    let item = line.replace(/^([-*•]|\d+[.)])\s*/, '');
    if (cur === 'FIELD MAPPING') {
      const parts = item.split(/\s*(?:->|→|=>)\s*/);
      if (parts.length >= 2) { spec[cur].push([parts[0], parts.slice(1).join(' → ')]); return; }
    }
    spec[cur].push(item);
  });
  if (spec['FIELD MAPPING'] && !spec['FIELD MAPPING'].every(r => Array.isArray(r)))
    spec['FIELD MAPPING'] = spec['FIELD MAPPING'].map(r => Array.isArray(r) ? r.join(' → ') : r);
  return Object.keys(spec).length >= 3 ? spec : null;
}
function sxReveal(){
  if (window.innerWidth < 760) document.getElementById('req-out').scrollIntoView({behavior:'smooth', block:'start'});
}
function sxShowExample(i, quiet){
  sxActive = i;
  const ex = SX_EXAMPLES[i];
  document.getElementById('req-in').value = ex.ask;
  document.querySelectorAll('#sx-ex .sx-chip').forEach((c, j) => c.classList.toggle('on', j === i));
  sxRender(ex.spec, ex.ask, {cls:'ex', text:'Worked example'});
  sxButton();
  if (!quiet) sxReveal();
}
function sxTyped(){
  if (sxActive >= 0 && document.getElementById('req-in').value !== SX_EXAMPLES[sxActive].ask) {
    sxActive = -1;
    document.querySelectorAll('#sx-ex .sx-chip').forEach(c => c.classList.remove('on'));
  }
  sxButton();
}
function sxButton(){
  const btn = document.getElementById('live-btn'), t = document.getElementById('sx-go-t');
  const left = SX_LIMIT - sxUsed();
  btn.disabled = left <= 0 || !document.getElementById('req-in').value.trim();
  t.textContent = left <= 0 ? 'Live drafts used for this visit' : 'Draft it with Claude';
}
function sxLoading(ask){
  const steps = ['Reading the request', 'Identifying the systems', 'Mapping the fields', 'Writing the edge cases'];
  document.getElementById('req-out').innerHTML =
    `<div class="sx-dh"><span class="sx-dt">Technical spec, first draft</span><span class="sx-src live">Claude is writing</span></div>` +
    `<p class="sx-ask"><span>Request</span>${sxEsc(ask)}</p>` +
    `<div class="sx-load"><span class="sx-step" id="sx-step">${steps[0]}</span><i></i><i></i><i></i><i></i></div>`;
  let n = 0;
  return setInterval(() => { const el = document.getElementById('sx-step'); if (el) el.textContent = steps[++n % steps.length]; }, 1400);
}
async function runLiveReq(){
  const ask = document.getElementById('req-in').value.trim();
  const note = document.getElementById('live-note'), btn = document.getElementById('live-btn');
  if (!ask || sxUsed() >= SX_LIMIT) return;
  btn.disabled = true;
  document.querySelectorAll('#sx-ex .sx-chip').forEach(c => c.classList.remove('on'));
  const t0 = performance.now(), tick = sxLoading(ask);
  sxReveal();
  try {
    const res = await fetch('/api/translate', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({task:'spec', ask})});
    if (res.status === 429) throw Object.assign(new Error('limited'), {limited: true});
    if (!res.ok) throw new Error('status ' + res.status);
    const data = await res.json();
    const spec = data.spec && sxParse(data.spec);
    if (!spec) throw new Error('unreadable reply');
    sessionStorage.setItem('sxLive', sxUsed() + 1);
    const secs = ((performance.now() - t0) / 1000).toFixed(1);
    sxRender(spec, ask, {cls:'live', text:`Live from Claude, ${secs}s`});
    const left = SX_LIMIT - sxUsed();
    note.textContent = left > 0 ? `That was a real Claude API call. ${left} live draft${left > 1 ? 's' : ''} left this visit.` : 'That was a real Claude API call. Live drafts are used up for this visit; the examples still work.';
  } catch (err) {
    document.getElementById('req-out').innerHTML =
      `<div class="sx-dh"><span class="sx-dt">Technical spec, first draft</span><span class="sx-src err">Live call unavailable</span></div>` +
      (err.limited
        ? `<p class="sx-empty">The live demo is busy right now, so it is pausing new drafts for a few minutes. The worked examples above show full specs in the meantime.</p>`
        : `<p class="sx-empty">Claude could not be reached just now. Open one of the worked examples to see a full spec, or try again in a moment.</p>`);
  } finally {
    clearInterval(tick);
    sxButton();
  }
}
(function sxInit(){
  const box = document.getElementById('sx-ex'); if (!box) return;
  box.innerHTML = SX_EXAMPLES.map((e, i) => `<button type="button" class="sx-chip" onclick="sxShowExample(${i})">${e.label}</button>`).join('');
  sxShowExample(0, true);
})();
/* SA3 - gap scorecard */
const gaps = [
  {name:"Single sign-on for every user", sev:"high", on:true},
  {name:"Leavers lose access automatically", sev:"high", on:false},
  {name:"Two-factor login for admins", sev:"high", on:true},
  {name:"Costs mapped to the finance system", sev:"med", on:false},
  {name:"Alerts when an integration fails", sev:"med", on:false},
  {name:"Access granted by role", sev:"med", on:true}
];
function renderGaps(){
  const list = document.getElementById('gap-list');
  list.innerHTML = '';
  gaps.forEach((g,i)=>{
    const row = document.createElement('div');
    row.className = 'gap-row';
    row.innerHTML = `<button type="button" class="gap-check ${g.on?'on':''}" onclick="toggleGap(${i})" aria-pressed="${g.on}" aria-label="${g.name}"></button><span class="gap-n">${g.name}</span><span class="gap-sev ${g.sev}">${g.sev==='high'?'High risk':'Medium'}</span>`;
    list.appendChild(row);
  });
  const total = gaps.length;
  const inPlace = gaps.filter(g=>g.on).length;
  const openHigh = gaps.filter(g=>!g.on && g.sev==='high').length;
  const score = Math.round((inPlace/total)*100);
  const scoreColor = score>=80?'var(--mint)':score>=50?'var(--amber)':'var(--red)';
  document.getElementById('gap-score').innerHTML =
    `Readiness <span style="color:${scoreColor}">${score}%</span>, ${inPlace} of ${total} in place. ` +
    (openHigh?`<span style="color:var(--red)">Fix first: ${openHigh} high-risk gap${openHigh>1?'s':''}.</span>`:`<span style="color:var(--mint)">No high-risk gaps left.</span>`);
}
function toggleGap(i){ gaps[i].on = !gaps[i].on; renderGaps(); }
renderGaps();
/* SA6 - decision tree */
const tree = {
  q:"Sync is failing. What's the symptom?",
  opts:[
    {label:"Intermittent failures", next:{
      q:"Do failures correlate with volume spikes?",
      opts:[
        {label:"Yes", answer:"Root cause: rate limiting on the destination API. Fix: implement exponential backoff + request queuing. Batch writes under the rate ceiling."},
        {label:"No", answer:"Root cause: likely token expiry mid-sync. Fix: add proactive token refresh before batch runs; check OAuth refresh-token rotation."}
      ]
    }},
    {label:"Total failure, nothing syncs", next:{
      q:"Did it ever work, or is this a new setup?",
      opts:[
        {label:"Worked before", answer:"Root cause: a credential or endpoint changed. Fix: verify API key validity and check for a deprecated endpoint version in the destination's changelog."},
        {label:"New setup", answer:"Root cause: auth scope or field-mapping misconfiguration. Fix: confirm the integration user has write scope and required fields are mapped and non-null."}
      ]
    }},
    {label:"Data syncs but is wrong", next:{
      q:"Wrong values, or wrong records?",
      opts:[
        {label:"Wrong values", answer:"Root cause: a transformation/format mismatch (date, enum, units). Fix: audit the field mapping for type coercion; add validation on the transform step."},
        {label:"Wrong records", answer:"Root cause: filter or dedup logic is off. Fix: review the query filter and unique-key matching; check for duplicate source records."}
      ]
    }}
  ]
};
function renderTree(node, path){
  const box = document.getElementById('tree-box');
  let html = '';
  if(path.length) html += `<div class="tree-path">${path.join('  →  ')}</div>`;
  if(node.answer){
    html += `<div class="tree-answer"><div class="ta-label">Root cause + fix</div>${node.answer}</div>`;
    html += `<button class="proto-btn" style="margin-top:12px;" onclick="startTree()">↺ Start over</button>`;
    box.innerHTML = html;
    return;
  }
  html += `<div class="tree-q">${node.q}</div><div class="tree-opts">`;
  node.opts.forEach((o,i)=>{
    html += `<button class="proto-btn" onclick="treeStep(${i})">${o.label}</button>`;
  });
  html += `</div>`;
  box.innerHTML = html;
  window._treeNode = node;
  window._treePath = path;
}
function treeStep(i){
  const chosen = window._treeNode && window._treeNode.opts && window._treeNode.opts[i];
  if(!chosen) return;
  const newPath = [...window._treePath, chosen.label];
  renderTree(chosen.next || {answer:chosen.answer}, newPath);
}
function startTree(){ renderTree(tree, []); }
startTree();
/* SA7 - health dashboard */
function runHealth(){
  const u = +document.getElementById('h-usage').value;
  const i = +document.getElementById('h-integ').value;
  const a = +document.getElementById('h-admin').value;
  const score = Math.round(u*0.45 + i*0.35 + a*0.20);
  const el = document.getElementById('h-score');
  el.textContent = score;
  let color, rec;
  if(score>=70){ color='var(--mint)'; rec='Healthy: a candidate for an expansion conversation.'; }
  else if(score>=45){ color='var(--amber)'; rec='Watch: schedule an architecture review to deepen adoption.'; }
  else { color='var(--red)'; rec='At risk: act before the renewal.'; }
  el.style.color = color;
  document.getElementById('h-rec').textContent = rec;
}
runHealth();
/* SA8 - consolidation: what one platform retires. No prices: tools, contracts and integrations. */
const tools = [
  {name:"Standalone feedback inbox", links:["Slack","Email"], on:true},
  {name:"Separate roadmap tool", links:["Jira","Salesforce"], on:true},
  {name:"Survey tool", links:["Salesforce"], on:true},
  {name:"Support-ticket tagger", links:["Zendesk","Salesforce"], on:true},
  {name:"Feature voting portal", links:["Salesforce"], on:false},
  {name:"User research repository", links:["Slack","Google Drive"], on:false}
];
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
function renderConsol(){
  const list = document.getElementById('consol-list');
  list.innerHTML = '';
  tools.forEach((t,i)=>{
    const row = document.createElement('label');
    row.className = 'consol-item';
    row.innerHTML = `<input type="checkbox" ${t.on?'checked':''} onchange="toggleTool(${i})" onclick="event.stopPropagation()"> <span>${t.name}</span> <span class="price">connects to ${t.links.join(', ')}</span>`;
    list.appendChild(row);
  });
  const on = tools.filter(t=>t.on);
  const out = document.getElementById('consol-out');
  if (!on.length) { out.innerHTML = 'Tick the tools this customer runs today.'; return; }
  // Each tool keeps its own connection to every system; one platform connects to each system once.
  const point = on.reduce((n,t)=>n+t.links.length,0);
  const systems = new Set(on.flatMap(t=>t.links)).size;
  const retired = on.length - 1;
  out.innerHTML =
    `<div class="cx"><div><small>Today</small><b>${plural(on.length,'tool')}</b><span>${plural(on.length,'contract')} to renew · ${plural(point,'integration')} to maintain · feedback in ${plural(on.length,'place')}</span></div>`+
    `<div><small>On one platform</small><b>1 tool</b><span>1 contract · ${plural(systems,'integration')}, one per system · feedback in one place</span></div></div>`+
    `<p class="cx-sum">${retired ? `Retires <b>${plural(retired,'tool')}</b>, <b>${plural(retired,'renewal')}</b> and <b>${plural(point-systems,'duplicate integration')}</b>.` : 'One tool already: nothing to consolidate.'}</p>`;
}
function toggleTool(i){ tools[i].on = !tools[i].on; renderConsol(); }
renderConsol();
/* SA9 - warehouse query */
function runQuery(type){
  let out;
  if(type==='cost'){
    out =
`<span class="k">SELECT</span> tier, <span class="k">COUNT</span>(*) AS accounts, <span class="k">SUM</span>(monthly_usage) AS usage
<span class="k">FROM</span> usage_fact f
<span class="k">JOIN</span> account_dim d <span class="k">ON</span> f.acct_key = d.acct_key
<span class="k">GROUP BY</span> tier;
<span class="v">Enterprise    42     1,840,000
Growth       118       960,000
Starter      340       410,000</span>`;
  } else if(type==='growth'){
    out =
`<span class="k">SELECT</span> quarter, active_accounts,
  active_accounts - <span class="k">LAG</span>(active_accounts) <span class="k">OVER</span>(<span class="k">ORDER BY</span> quarter) AS delta
<span class="k">FROM</span> account_snapshot;
<span class="v">Q1 2026    468     -
Q2 2026    501    +33
Q3 2026    542    +41</span>`;
  } else {
    out =
`<span class="k">SELECT</span> tier, <span class="k">ROUND</span>(<span class="k">AVG</span>(integration_count),1) AS avg_integrations
<span class="k">FROM</span> usage_fact f
<span class="k">JOIN</span> account_dim d <span class="k">ON</span> f.acct_key = d.acct_key
<span class="k">GROUP BY</span> tier;
<span class="v">Enterprise    6.4
Growth        3.1
Starter       1.2</span>`;
  }
  document.getElementById('wh-out').innerHTML = out;
}
document.querySelectorAll('.navbar a').forEach(a=>{
  a.addEventListener('click', e=>{
    e.preventDefault();
    document.querySelector(a.getAttribute('href')).scrollIntoView({behavior:'smooth', block:'start'});
  });
});
/* Page interaction layer: scroll reveal, section tracking, reading progress,
   card pointer spotlight, and flow-diagram animation. All additive and
   guarded, so nothing here can break the prototypes above. */
(function () {
  var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* ---- scroll reveal ---------------------------------------------------- */
  var rv = document.querySelectorAll('[data-rv]');
  if (RM || !('IntersectionObserver' in window)) {
    for (var i = 0; i < rv.length; i++) rv[i].classList.add('in');
  } else {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    for (var j = 0; j < rv.length; j++) io.observe(rv[j]);
  }
  /* ---- flow diagrams animate only while on screen ----------------------- */
  var flows = document.querySelectorAll('.flow');
  if (!RM && 'IntersectionObserver' in window) {
    var fo = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.target.classList.toggle('on', e.isIntersecting); });
    }, { threshold: 0.15 });
    for (var f = 0; f < flows.length; f++) fo.observe(flows[f]);
  }
  /* ---- reading progress ------------------------------------------------- */
  var bar = document.querySelector('.bar');
  var prog = null;
  if (bar) { prog = document.createElement('div'); prog.className = 'prog'; bar.appendChild(prog); }
  /* ---- active section in the nav ---------------------------------------- */
  var links = [].slice.call(document.querySelectorAll('.nav a'));
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  var ticking = false;
  function frame() {
    ticking = false;
    if (prog) {
      var h = document.documentElement;
      var max = h.scrollHeight - h.clientHeight;
      prog.style.width = (max > 0 ? Math.min(100, (h.scrollTop / max) * 100) : 0) + '%';
    }
    var best = -1, y = window.scrollY + 160;
    for (var k = 0; k < secs.length; k++) if (secs[k] && secs[k].offsetTop <= y) best = k;
    for (var m = 0; m < links.length; m++) links[m].classList.toggle('act', m === best);
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  frame();
  /* ---- pointer spotlight on cards --------------------------------------- */
  if (!RM && window.matchMedia && window.matchMedia('(hover: hover)').matches) {
    document.addEventListener('pointermove', function (e) {
      var c = e.target.closest && e.target.closest('.card, .pj');
      if (!c) return;
      var r = c.getBoundingClientRect();
      c.style.setProperty('--px', (e.clientX - r.left) + 'px');
      c.style.setProperty('--py', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }
  /* ---- deep link straight to an open build ------------------------------ */
  function openFromHash() {
    var id = location.hash.slice(1);
    if (!id || id.indexOf('b-') !== 0) return;
    var el = document.getElementById(id);
    if (el) {
      el.classList.add('open');
      el.scrollIntoView({ block: 'start' });
    }
  }
  window.addEventListener('hashchange', openFromHash);
  openFromHash();
})();
