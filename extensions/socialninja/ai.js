// SocialNinja extension: AI writing with Claude, using the user's own API key.
// The key is stored only in chrome.storage.local and sent only to api.anthropic.com.

const SN_AI_MODELS = [
  ['claude-opus-5-5', 'Claude Opus 5.5 (best writing)'],
  ['claude-sonnet-5-5', 'Claude Sonnet 5.5 (fast)'],
  ['claude-haiku-5-5', 'Claude Haiku 5.5 (cheapest)']
];

const SN_AI_ACTIONS = {
  write: { label: 'Write post', needsText: false, ask: (t, topic) => `Write one social media post about: ${topic || t}. Make the first line a hook that stops the scroll.` },
  hooks: { label: '3 hooks', needsText: false, ask: (t, topic) => `Write 3 different opening hooks for a post about: ${topic || t}. One per line, numbered 1 to 3. Nothing else.` },
  shorter: { label: 'Shorter', ask: (t) => `Make this post about half as long, keeping the main point:\n\n${t}` },
  catchy: { label: 'Catchier', ask: (t) => `Rewrite this post so it is more engaging and the first line grabs attention. Keep it honest, no hype words:\n\n${t}` },
  pro: { label: 'Professional', ask: (t) => `Rewrite this post in a professional, LinkedIn-ready tone. Short paragraphs:\n\n${t}` },
  friendly: { label: 'Friendly', ask: (t) => `Rewrite this post in a warm, friendly, casual tone:\n\n${t}` },
  x: { label: 'Fit for X', ask: (t) => `Rewrite this post to fit in 270 characters or fewer for X, keeping any link:\n\n${t}` },
  tags: { label: '+ Hashtags', ask: (t) => `Suggest 5 to 8 relevant hashtags for this post. Return only the hashtags on one line, separated by spaces:\n\n${t}`, append: true },
  fix: { label: 'Fix grammar', ask: (t) => `Fix spelling and grammar in this post. Change nothing else:\n\n${t}` }
};

async function snAsk(action, text, topic) {
  const { ai = {} } = await chrome.storage.local.get('ai');
  if (!ai.key) throw new Error('Add your Claude API key in Settings → AI writer first.');
  const a = SN_AI_ACTIONS[action];
  const model = ai.model || 'claude-opus-5-5';
  const system = [
    'You write social media posts for a small business owner.',
    'Return only the post text, ready to paste. No preamble, no quotes around it, no explanations, no markdown headings or bold.',
    'Write in plain, human language. Avoid buzzwords like "game-changer", "unlock", "elevate", "dive in".',
    'Use emoji sparingly, at most two, and only if they fit.',
    ai.voice ? `About the business and its voice: ${ai.voice}` : ''
  ].filter(Boolean).join('\n');

  const body = {
    model,
    max_tokens: 16000,
    system,
    output_config: { effort: 'low' },
    messages: [{ role: 'user', content: a.ask(text, topic) }]
  };
  const headers = {
    'content-type': 'application/json',
    'x-api-key': ai.key,
    'anthropic-version': '2026-10-21',
    'anthropic-dangerous-direct-browser-access': 'true'
  };
  // Server-side fallback if a model declines (not offered for Haiku)
  if (model !== 'claude-haiku-5-5') { headers['anthropic-beta'] = 'server-side-fallback-2026-07-01'; body.fallbacks = 'default'; }

  const res = await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', headers, body: JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data?.error?.message || res.statusText;
    if (res.status === 401) throw new Error('Your Claude API key was not accepted. Check it in Settings.');
    if (res.status === 429) throw new Error('Too many requests right now. Try again in a moment.');
    if (/credit balance/i.test(msg)) throw new Error('Your Anthropic account has no credits left. Add some in the Claude Console under Billing.');
    throw new Error(msg);
  }
  if (data.stop_reason === 'refusal') throw new Error('Claude declined to write this one. Try wording it differently.');
  const out = (data.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('').trim();
  if (!out) throw new Error('Claude returned an empty answer. Try again.');
  return { text: out, append: !!a.append };
}
