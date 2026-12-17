// POST { task, ask } -> { spec }
// Key lives in a Vercel environment variable, never in the client bundle.
const SYSTEM = {
  'spec': `You are a senior solutions architect. Turn the business ask into a concise first-draft technical spec.
Use exactly these six headings, each on its own line in capitals:
SYSTEMS TOUCHED
TRIGGER
DATA FLOW
FIELD MAPPING
EDGE CASES
OPEN QUESTIONS
Under each heading write short lines starting with "- ". Under FIELD MAPPING write one mapping per line as "- source field -> destination field".
Under OPEN QUESTIONS list what you would need the customer to confirm. Plain text, no markdown bold or headers. Be specific and terse. Under 260 words.`,

  'gap-agent': `You are an implementation review agent. The user describes how a customer configured their account.
Return a prioritized list of gaps. For each: the issue, a severity of HIGH, MEDIUM or LOW, and the specific recommended fix.
Order by severity. Plain text, no markdown symbols. Under 200 words.`,

  'colleague-agent': `You are an internal team assistant for a solutions architecture team.
Answer the request directly and practically, as if you had access to the team's account and activity data.
Where you would need real data, name the specific source you would pull it from. Plain text. Under 180 words.`,

  'board-narrative': `You are drafting the narrative paragraph of a monthly business update from the metrics given.
Explain what the numbers mean together, and call out anything that would need a story from the executive.
Neutral, factual, no hype. Plain text. Under 150 words.`,

  'meeting-actions': `Extract action items from the meeting notes.
For each: the owner, the action, and the due date if one is stated. If no owner is named, write OWNER UNASSIGNED.
Ignore general discussion that carries no commitment. Plain text, one item per line. Under 150 words.`,

  'health-summary': `You are advising a customer success manager before a renewal conversation.
From the account health score and signals given, write the specific talking points to bring into the call and the one action to take this week.
Concrete, not generic. Plain text. Under 150 words.`
};

let resolvedModel = null;

// ---- Abuse limits -------------------------------------------------------
// The browser's 3-per-visit counter is a courtesy, not a control: anyone can
// call this endpoint directly. These checks run on the server for every call.
//
// Counters live in this function instance's memory. Vercel reuses a warm
// instance across many requests, so this stops a burst or a loop from one
// client, but separate instances keep separate counts. The hard ceilings are
// a Vercel Firewall rate-limit rule on this path and a spend limit on the
// Anthropic account.
const LIMITS = {
  perIpMinute: 5,    // one person drafting quickly
  perIpHour: 20,     // a long session
  globalHour: 60,    // everyone together, per instance
  globalDay: 300,
};
const MAX_BODY = 4000; // bytes; the page caps input at 600 characters
const ALLOWED_ORIGIN = /^https:\/\/georgia-sa-portfolio(-[a-z0-9-]+)?\.vercel\.app$|^http:\/\/localhost(:\d+)?$/;

const buckets = new Map(); // key -> { n, reset }
function hit(key, limit, windowMs, now) {
  let b = buckets.get(key);
  if (!b || now >= b.reset) { b = { n: 0, reset: now + windowMs }; buckets.set(key, b); }
  if (b.n >= limit) return Math.ceil((b.reset - now) / 1000);
  b.n += 1;
  return 0;
}
function sweep(now) {
  if (buckets.size < 5000) return;
  for (const [k, b] of buckets) if (now >= b.reset) buckets.delete(k);
}
function clientIp(req) {
  const h = req.headers || {};
  return String(h['x-real-ip'] || (h['x-forwarded-for'] || '').split(',')[0] || 'unknown').trim();
}
// Returns seconds to wait, or 0 if the call may go ahead. Checks every limit
// before counting, so a refused call does not use up anyone's allowance.
function rateLimit(ip, now = Date.now()) {
  sweep(now);
  const rules = [
    ['ip:m:' + ip, LIMITS.perIpMinute, 60e3],
    ['ip:h:' + ip, LIMITS.perIpHour, 3600e3],
    ['all:h', LIMITS.globalHour, 3600e3],
    ['all:d', LIMITS.globalDay, 86400e3],
  ];
  for (const [k, limit] of rules) {
    const b = buckets.get(k);
    if (b && now < b.reset && b.n >= limit) return Math.ceil((b.reset - now) / 1000);
  }
  for (const [k, limit, win] of rules) hit(k, limit, win, now);
  return 0;
}

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });

  // Only this site's pages may call it. A script can fake the header, so this
  // keeps other websites from embedding the demo; the limits below do the rest.
  const origin = (req.headers && req.headers.origin) || '';
  if (!ALLOWED_ORIGIN.test(origin)) return res.status(403).json({ error: 'Forbidden' });

  const size = Number((req.headers && req.headers['content-length']) || 0);
  if (size > MAX_BODY) return res.status(413).json({ error: 'Request too large' });

  const wait = rateLimit(clientIp(req));
  if (wait) {
    res.setHeader('Retry-After', String(wait));
    return res.status(429).json({ error: 'Too many requests', retryAfter: wait });
  }

  const key = process.env.ANTHROPIC_API_KEY || process.env.CLAUDE_API_KEY || process.env.ANTHROPIC_KEY;
  if (!key) return res.status(500).json({ error: 'API key not configured' });

  try {
    const { task, ask } = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    const system = SYSTEM[task] || SYSTEM['spec'];
    if (!ask || !String(ask).trim()) return res.status(400).json({ error: 'Empty input' });

    // Model availability differs per account, so try the cheap ones first and
    // remember whichever works for the life of this warm instance.
    const candidates = process.env.CLAUDE_MODEL
      ? [process.env.CLAUDE_MODEL]
      : ['claude-haiku-4-5', 'claude-3-5-haiku-20241022', 'claude-3-5-haiku-latest',
         'claude-sonnet-4-5', 'claude-3-5-sonnet-20241022'];
    const order = resolvedModel ? [resolvedModel, ...candidates.filter(m => m !== resolvedModel)] : candidates;

    let r = null, lastDetail = '';
    for (const model of order) {
      r = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: {
          'content-type': 'application/json',
          'x-api-key': key,
          'anthropic-version': '2023-06-01'
        },
        body: JSON.stringify({
          model,
          max_tokens: task === 'spec' ? 700 : 400,
          system,
          messages: [{ role: 'user', content: String(ask).slice(0, 1200) }]
        })
      });
      if (r.ok) { resolvedModel = model; break; }
      lastDetail = await r.text();
      // only a missing model is worth retrying; anything else is a real failure
      if (!lastDetail.includes('not_found_error')) break;
    }

    if (!r || !r.ok) {
      return res.status(502).json({ error: 'Upstream error', detail: lastDetail.slice(0, 300) });
    }

    const data = await r.json();
    const spec = (data.content || []).map(b => b.text || '').join('').trim();
    if (!spec) return res.status(502).json({ error: 'Empty response' });
    return res.status(200).json({ spec });
  } catch (err) {
    return res.status(500).json({ error: 'Request failed', detail: String(err).slice(0, 200) });
  }
};

module.exports.rateLimit = rateLimit;
module.exports.LIMITS = LIMITS;
module.exports.ALLOWED_ORIGIN = ALLOWED_ORIGIN;
