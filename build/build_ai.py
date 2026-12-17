# ---------- AI assistants + WhatsApp page (inserted into build_site.py) ----------
MCP_URL = 'https://mcp.socialninja.app/mcp'
COPY_ICON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 012-2h10"/></svg>'

def asst_icon(k, size=34):
    # simple generic tiles, not the companies' official logos
    tiles = {
        'chatgpt': ('#10A37F', '<path d="M12 4l2.2 5.8L20 12l-5.8 2.2L12 20l-2.2-5.8L4 12l5.8-2.2z" fill="#fff"/>'),
        'claude': ('#D97757', '<g stroke="#fff" stroke-width="2.4" stroke-linecap="round"><path d="M12 4v16M4 12h16M6.3 6.3l11.4 11.4M17.7 6.3L6.3 17.7"/></g>'),
        'gemini': ('linear-gradient(135deg,#4285F4,#9B72CB 60%,#D96570)', '<path d="M12 3c.6 4.7 4.3 8.4 9 9-4.7.6-8.4 4.3-9 9-.6-4.7-4.3-8.4-9-9 4.7-.6 8.4-4.3 9-9z" fill="#fff"/>'),
        'whatsapp': ('#25D366', '<path d="M12 4.2a7.8 7.8 0 00-6.7 11.9L4.2 19.8l3.8-1a7.8 7.8 0 104-14.6zm4.5 11c-.2.5-1.1 1-1.6 1.1-.4.1-.9.1-1.5-.1-.4-.1-.8-.3-1.4-.5-2.4-1-4-3.5-4.1-3.7-.1-.2-1-1.3-1-2.5s.6-1.8.9-2c.2-.3.5-.3.6-.3h.5c.1 0 .4 0 .5.4l.8 1.8c.1.2.1.3 0 .5l-.3.4-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.1 1.5 1.8 1 .9 1.8 1.2 2.1 1.3.3.1.4.1.6-.1l.7-.9c.2-.2.3-.2.6-.1l1.7.8c.2.1.4.2.4.3.1.2.1.6-.1 1z" fill="#fff"/>'),
    }
    bg, path = tiles[k]
    return f'<span class="asst-ic" style="width:{size}px;height:{size}px;background:{bg}" aria-hidden="true"><svg viewBox="0 0 24 24" width="{int(size*.6)}" height="{int(size*.6)}">{path}</svg></span>'

AI_CSS = '''
/* ===== AI assistants + WhatsApp ===== */
.asst-ic{display:inline-grid;place-items:center;border-radius:30%;flex:none}
.asst-row{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:26px}
.asst-pill{display:inline-flex;align-items:center;gap:9px;padding:7px 16px 7px 7px;border-radius:999px;background:#fff;border:1.5px solid var(--line);font-weight:600;font-size:15px}
.chat-demo{max-width:900px;margin:44px auto 0;border:2px solid var(--ink);border-radius:30px;background:#fff;box-shadow:12px 12px 0 var(--ink);overflow:hidden;text-align:left}
.cd-tabs{display:flex;gap:6px;padding:12px;border-bottom:1.5px solid var(--line);background:var(--soft);flex-wrap:wrap}
.cd-tabs button{display:flex;align-items:center;gap:8px;padding:7px 14px 7px 7px;border-radius:999px;font-weight:600;font-size:14.5px;color:var(--ink-2)}
.cd-tabs button[aria-selected="true"]{background:#fff;color:var(--ink);box-shadow:0 0 0 2px var(--ink)}
.cd-body{padding:26px;min-height:390px;display:flex;flex-direction:column;gap:14px;background:var(--cd-bg,#fff);transition:background .3s}
.cd-msg{max-width:78%;padding:12px 16px;border-radius:20px;font-size:15.5px;line-height:1.5;opacity:0;transform:translateY(10px);animation:fade .4s ease forwards}
.cd-msg.user{align-self:flex-end;background:var(--ink);color:#fff;border-bottom-right-radius:6px}
.cd-msg.bot{align-self:flex-start;background:var(--soft);border-bottom-left-radius:6px}
.cd-tool{align-self:flex-start;display:inline-flex;align-items:center;gap:8px;font-size:13px;font-weight:600;color:var(--ink-2);background:#fff;border:1.5px dashed #CFCAEB;border-radius:999px;padding:6px 12px;opacity:0;animation:fade .3s ease forwards}
.cd-tool i{width:8px;height:8px;border-radius:50%;background:var(--jade);animation:blink 1s steps(1) infinite}
.cd-card{margin-top:10px;background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:12px 14px;display:grid;grid-template-columns:48px 1fr;gap:12px;align-items:center}
.cd-card .th{width:48px;height:48px;border-radius:12px;background:linear-gradient(135deg,#FF4365,#8A4DFF)}
.cd-card b{display:block;font-size:14.5px}.cd-card small{color:var(--ink-2);font-size:13px}
.typing{align-self:flex-start;display:flex;gap:4px;padding:14px 16px;background:var(--soft);border-radius:20px}
.typing i{width:7px;height:7px;border-radius:50%;background:#A8A3C7;animation:bob2 1s infinite}
.typing i:nth-child(2){animation-delay:.15s}.typing i:nth-child(3){animation-delay:.3s}
@keyframes bob2{50%{transform:translateY(-5px)}}
.cd-input{display:flex;gap:10px;padding:14px 18px;border-top:1.5px solid var(--line);align-items:center;color:var(--ink-2);font-size:14.5px}
.cd-input span{flex:1;background:var(--soft);border-radius:999px;padding:11px 16px}
.cd-input button{padding:9px 16px;border-radius:999px;background:var(--ink);color:#fff;font-weight:600;font-size:14px}
.asks{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:40px}
.ask{border-radius:20px;padding:20px;font-size:16px;font-weight:600;position:relative;border:2px solid var(--ink);line-height:1.4}
.ask small{display:block;font-weight:500;color:var(--ink-2);font-size:13.5px;margin-top:8px}
.ask::before{content:"“";font:800 44px/1 var(--display);position:absolute;right:16px;top:8px;opacity:.25}
.connect-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:40px}
.conn{border:2px solid var(--ink);border-radius:26px;padding:26px;background:#fff;display:flex;flex-direction:column}
.conn header{display:flex;align-items:center;gap:12px;margin-bottom:16px}
.conn h3{font-size:24px}
.conn ol{padding-left:20px;display:grid;gap:8px;font-size:15px;color:#2C2752;margin-bottom:18px}
.conn .note{font-size:13px;color:var(--ink-2);margin-top:auto}
.url-box{display:flex;align-items:center;gap:8px;background:var(--ink);color:#fff;border-radius:14px;padding:10px 10px 10px 16px;font:600 14.5px ui-monospace,SFMono-Regular,Consolas,monospace;margin:30px auto 0;max-width:560px}
.url-box code{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.url-box button{display:inline-flex;align-items:center;gap:6px;background:#fff;color:var(--ink);border-radius:10px;padding:8px 12px;font:700 13.5px var(--body)}
.wa-sec{display:grid;grid-template-columns:1fr 380px;gap:60px;align-items:center}
.phone-wa{width:100%;max-width:360px;margin-inline:auto;border:10px solid var(--ink);border-radius:44px;overflow:hidden;background:#EFE7DD;box-shadow:14px 14px 0 #25D366}
.wa-top{background:#075E54;color:#fff;display:flex;align-items:center;gap:10px;padding:14px 14px 12px}
.wa-top b{display:block;font-size:15px}.wa-top small{font-size:12px;opacity:.8}
.wa-top .av{width:36px;height:36px;border-radius:50%;background:#fff;display:grid;place-items:center}
.wa-body{padding:14px 10px;display:flex;flex-direction:column;gap:8px;min-height:470px;background:#EFE7DD radial-gradient(rgba(0,0,0,.04) 1px,transparent 1px) 0 0/14px 14px}
.wa{max-width:84%;padding:8px 10px 6px;border-radius:12px;font-size:13.8px;line-height:1.4;box-shadow:0 1px 1px rgba(0,0,0,.08);opacity:0;animation:fade .35s ease forwards}
.wa.me{align-self:flex-end;background:#D9FDD3;border-top-right-radius:3px}
.wa.sn{align-self:flex-start;background:#fff;border-top-left-radius:3px}
.wa time{display:block;text-align:right;font-size:10.5px;color:#667781;margin-top:2px}
.wa .img{height:110px;border-radius:8px;margin-bottom:6px;background:radial-gradient(circle at 30% 30%,#FFC53D 0 16%,transparent 17%),linear-gradient(150deg,#FF4365,#8A4DFF)}
.wa .btns{display:grid;gap:4px;margin-top:6px}
.wa .btns span{display:block;text-align:center;color:#0B8A69;font-weight:600;border-top:1px solid #E9EDEF;padding-top:6px}
.cmds{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:24px}
.cmd{background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:14px}
.cmd code{display:block;font:600 14px ui-monospace,Consolas,monospace;color:#075E54;margin-bottom:4px}
.cmd span{font-size:13.5px;color:var(--ink-2)}
.tools-tbl td:first-child{font-weight:600}
.tools-tbl code{font:600 13px ui-monospace,Consolas,monospace;background:var(--soft);padding:3px 8px;border-radius:7px}
.safe{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:36px}
.safe div{border-radius:22px;padding:22px}
.safe b{display:block;font:800 19px var(--display);margin:12px 0 6px}
.safe p{font-size:14.5px;color:var(--ink-2)}
.ai-teaser{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center;background:var(--ink);color:#fff;border-radius:36px;padding:48px;position:relative;overflow:hidden}
.ai-teaser h2{font-size:clamp(30px,4vw,50px);margin:14px 0}
.ai-teaser p{color:#CFCBEA}
.ai-teaser .eyebrow{background:rgba(255,255,255,.1);color:#fff}
.ai-teaser .btn-main{background:#fff;color:var(--ink);box-shadow:0 5px 0 var(--yellow)}
.ai-teaser .btn-ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.5)}
.ai-teaser .btn-ghost:hover{background:rgba(255,255,255,.08)}
.mini-chats{display:grid;gap:12px}
.mini-chat{background:#fff;color:var(--ink);border-radius:18px;padding:12px 14px;display:grid;grid-template-columns:34px 1fr;gap:12px;align-items:center;font-size:14.5px;box-shadow:6px 6px 0 var(--c)}
.mini-chat:nth-child(2){margin-left:30px}.mini-chat:nth-child(4){margin-left:30px}
.mini-chat small{display:block;color:var(--ink-2);font-size:12.5px}
@media (max-width:1020px){.asks,.connect-grid{grid-template-columns:1fr 1fr}.wa-sec,.ai-teaser{grid-template-columns:1fr}.safe{grid-template-columns:1fr 1fr}.ai-teaser{padding:32px}}
@media (max-width:640px){.asks,.connect-grid,.cmds,.safe{grid-template-columns:1fr}.cd-body{padding:16px;min-height:430px}.cd-msg{max-width:92%}.mini-chat:nth-child(2),.mini-chat:nth-child(4){margin-left:0}}
'''
with open(OUT + '/css/site.css', 'a', encoding='utf-8') as fh:
    fh.write(AI_CSS)

asks = [('#FFE3E9', 'Schedule a Reel for Friday 8 pm on Instagram and Facebook about our winter menu.', 'Plans and schedules the post'),
        ('#D5F7EC', 'How did my posts do last week? What should I post more of?', 'Reads your results and suggests next steps'),
        ('#FFF1C7', 'Show me unanswered DMs and draft friendly replies.', 'Pulls your inbox and writes drafts for you to approve'),
        ('#E2E7FF', 'Write 10 captions for Diwali and put them in next week as drafts.', 'Fills your calendar with drafts'),
        ('#EEE3FF', 'Make the November report for Bloom Cafe and email it to the client.', 'Builds and sends client reports'),
        ('#FFE9DA', 'What did Cafe Bloom post this week that did well?', 'Checks the competitors you track')]
asks_html = ''.join(f'<div class="ask rv" style="background:{bg}">{q}<small>{a}</small></div>' for bg, q, a in asks)

conns = [('claude', 'Claude', ['Open <b>Settings → Connectors</b>', 'Choose <b>Add custom connector</b>', 'Paste the SocialNinja link below', 'Log in to SocialNinja and press <b>Allow</b>']),
         ('chatgpt', 'ChatGPT', ['Open <b>Settings → Apps and connectors</b>', 'Choose <b>Add</b> or <b>Create</b> a connector', 'Paste the SocialNinja link below', 'Log in to SocialNinja and press <b>Allow</b>']),
         ('gemini', 'Gemini', ['Open the connector or extension settings', 'Add a new MCP server', 'Paste the SocialNinja link below', 'Log in to SocialNinja and press <b>Allow</b>'])]
conns_html = ''.join(f'<div class="conn rv"><header>{asst_icon(k, 44)}<h3>{n}</h3></header><ol>{"".join(f"<li>{s}</li>" for s in steps)}</ol><p class="note">Menu names can change as each app updates. Stuck? We set it up with you on WhatsApp.</p></div>' for k, n, steps in conns)

tools = [('Plan and schedule posts', 'schedule_post', 'Green, Black'), ('Save drafts to the calendar', 'create_draft', 'Green, Black'),
         ('Read results and best times', 'get_results', 'Green, Black'), ('Read and reply to messages', 'list_messages · reply_message', 'Green, Black'),
         ('Check competitors', 'get_competitors', 'Green, Black'), ('Approve or reject posts', 'approve_post', 'Black'), ('Build and send client reports', 'create_report', 'Black')]
tools_rows = ''.join(f'<tr><td>{a}</td><td><code>{b}</code></td><td>{c}</td></tr>' for a, b, c in tools)

wa_cmds = [('post this tomorrow 7pm', 'Send a photo with this and it is scheduled'), ('how did this week go?', 'A short summary of your results'),
           ('messages', 'See and reply to new DMs and reviews'), ('approve', 'Say yes to posts waiting for you'),
           ('ideas for Diwali', 'Caption ideas in your tone'), ('pause all posts', 'Stops everything in one go')]
wa_cmds_html = ''.join(f'<div class="cmd"><code>{c}</code><span>{d}</span></div>' for c, d in wa_cmds)

ai_body = f'''<section class="page-hero with-ribbon" style="padding-bottom:110px">
  {RIBBON()}
  <div class="wrap rv"><span class="eyebrow"><i style="background:var(--grape)"></i>New · AI assistants and WhatsApp</span>
  <h1>Run your social media by just asking.</h1>
  <p class="lede">Connect SocialNinja to ChatGPT, Claude or Gemini, or simply message us on WhatsApp. Schedule posts, check results and reply to customers in plain words.</p>
  <div class="asst-row">
    <span class="asst-pill">{asst_icon('chatgpt', 28)}ChatGPT</span><span class="asst-pill">{asst_icon('claude', 28)}Claude</span><span class="asst-pill">{asst_icon('gemini', 28)}Gemini</span><span class="asst-pill">{asst_icon('whatsapp', 28)}WhatsApp</span>
  </div>

  <div class="chat-demo" id="chat-demo">
    <div class="cd-tabs" role="tablist" aria-label="Choose an assistant">
      <button type="button" role="tab" aria-selected="true" data-asst="chatgpt">{asst_icon('chatgpt', 26)}ChatGPT</button>
      <button type="button" role="tab" aria-selected="false" data-asst="claude">{asst_icon('claude', 26)}Claude</button>
      <button type="button" role="tab" aria-selected="false" data-asst="gemini">{asst_icon('gemini', 26)}Gemini</button>
      <button type="button" role="tab" aria-selected="false" data-asst="whatsapp">{asst_icon('whatsapp', 26)}WhatsApp</button>
    </div>
    <div class="cd-body" id="cd-body" aria-live="polite"></div>
    <div class="cd-input" aria-hidden="true"><span id="cd-placeholder">Ask ChatGPT…</span><button type="button" tabindex="-1">Send</button></div>
  </div></div>
</section>

<section style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>Things you can ask.</h2><p class="lede">Talk like you would to a helpful assistant. SocialNinja does the work in your account.</p></div>
  <div class="asks">{asks_html}</div>
</div></section>

<section class="steps" id="connect"><div class="wrap">
  <div class="sec-head rv"><h2>Connect your AI assistant in 2 minutes.</h2><p class="lede">SocialNinja works as a connector (an MCP server) for AI assistants. You add it once, log in, and choose what it is allowed to do.</p></div>
  <div class="url-box rv"><code id="mcp-url">{MCP_URL}</code><button type="button" data-copy="#mcp-url">{COPY_ICON}<span>Copy</span></button></div>
  <div class="connect-grid">{conns_html}</div>
</div></section>

<section id="whatsapp"><div class="wrap wa-sec">
  <div class="rv">
    <span class="eyebrow"><i style="background:#25D366"></i>WhatsApp</span>
    <h2 style="margin:14px 0">No app? No problem. Do it all from WhatsApp.</h2>
    <p class="lede">Save the SocialNinja number, send a photo and say when to post it. Get your weekly results, reply to customers and approve posts, right inside the chat you already use all day.</p>
    <div class="cmds">{wa_cmds_html}</div>
    <div class="center-cta" style="justify-content:flex-start"><a class="btn btn-main" href="signup.html">Link my WhatsApp {ARROW}</a><a class="btn btn-ghost" href="dashboard.html">Try it in the live demo</a></div>
  </div>
  <div class="phone-wa rv" aria-label="Example WhatsApp chat with SocialNinja">
    <div class="wa-top"><span class="av"><svg width="26" height="26" aria-hidden="true"><use href="#mark"/></svg></span><span><b>SocialNinja</b><small>Business account</small></span></div>
    <div class="wa-body" id="wa-body">
      <div class="wa me" style="animation-delay:.2s"><div class="img"></div>post this tomorrow 7pm on insta and fb 🙏<time>6:41 pm ✓✓</time></div>
      <div class="wa sn" style="animation-delay:.9s">Done! ✅ Your post is scheduled for <b>tomorrow, 7:00 pm</b> on Instagram and Facebook.<br><br>Caption idea: <i>"Winter menu is here ❄️ Which one are you trying first?"</i><div class="btns"><span>Use this caption</span><span>Write my own</span></div><time>6:41 pm</time></div>
      <div class="wa me" style="animation-delay:1.8s">how did this week go?<time>6:43 pm ✓✓</time></div>
      <div class="wa sn" style="animation-delay:2.6s">📈 Great week! Reach <b>up 18%</b> to 12,400 people. Best post: your Friday Reel.<br>💬 You have <b>3 new messages</b>. Want to see them?<time>6:43 pm</time></div>
    </div>
  </div>
</div></section>

<section style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>You stay in control.</h2></div>
  <div class="safe">
    <div class="rv" style="background:#D5F7EC"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0B8A69" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg><b>You approve first</b><p>Choose whether posts go straight out or wait for your thumbs-up.</p></div>
    <div class="rv" style="background:#E2E7FF"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#3B5BFF" stroke-width="2.2" stroke-linecap="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/></svg><b>No passwords shared</b><p>Assistants log in through SocialNinja. They never see your social media passwords.</p></div>
    <div class="rv" style="background:#FFF1C7"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#C98A00" stroke-width="2.2" stroke-linecap="round"><path d="M4 6h16M4 12h10M4 18h6"/></svg><b>Pick what it can do</b><p>Allow reading only, or also posting and replying. Change it any time.</p></div>
    <div class="rv" style="background:#FFE3E9"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#FF4365" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M8 8l8 8M16 8l-8 8"/></svg><b>Switch off in one tap</b><p>Disconnect any assistant or WhatsApp number from your settings.</p></div>
  </div>
</div></section>

<section style="padding-top:10px"><div class="wrap">
  <div class="sec-head rv"><h2>What the connector can do.</h2><p class="lede">For the curious and for developers: these are the actions SocialNinja offers to AI assistants.</p></div>
  <div class="table-wrap rv" style="margin-top:0"><table class="cmp tools-tbl"><thead><tr><th scope="col">Action</th><th scope="col">Tool name</th><th scope="col">Plans</th></tr></thead><tbody>{tools_rows}</tbody></table></div>
</div></section>

<section id="faq" style="padding-top:20px"><div class="wrap faq-grid">
  <div class="rv"><h2>Questions about AI and WhatsApp.</h2></div>
  <div class="rv">
    <details open><summary>What is an MCP connector?</summary><p>MCP is an open standard that lets AI assistants use other apps safely. Adding SocialNinja as a connector lets ChatGPT, Claude or Gemini schedule posts and read results in your account, only with your permission.</p></details>
    <details><summary>Which plan do I need?</summary><p>WhatsApp alerts are free on every plan. Posting and replying from WhatsApp or an AI assistant come with the Green and Black belts.</p></details>
    <details><summary>Can the AI post without asking me?</summary><p>Only if you allow it. By default, anything an assistant creates is saved as a draft for you to approve.</p></details>
    <details><summary>Does WhatsApp cost extra?</summary><p>No. Messaging the SocialNinja WhatsApp number is included in your plan.</p></details>
    <details><summary>Do I need a paid ChatGPT, Claude or Gemini plan?</summary><p>Some assistants only allow connectors on certain plans. Check your assistant's settings, or use WhatsApp, which works for everyone.</p></details>
  </div>
</div></section>
{cta_band('Your social media, one message away.', 'Connect ChatGPT, Claude, Gemini or WhatsApp in 2 minutes.')}'''
page('ai-assistants.html', 'AI assistants and WhatsApp · SocialNinja',
     'Connect SocialNinja to ChatGPT, Claude or Gemini with our MCP connector, or run everything from WhatsApp. Schedule posts, check results and reply to customers by just asking.',
     'ai-assistants.html', ai_body)

ai_teaser = f'''<section style="padding:30px 0"><div class="wrap"><div class="ai-teaser rv">
  <div><span class="eyebrow"><i style="background:var(--grape)"></i>New · AI and WhatsApp</span>
  <h2>Just ask ChatGPT, Claude, Gemini or WhatsApp.</h2>
  <p>Connect SocialNinja to your favourite AI assistant, or message us on WhatsApp. Schedule posts, check results and reply to customers in plain words.</p>
  <div class="center-cta" style="justify-content:flex-start;margin-top:26px"><a class="btn btn-main" href="ai-assistants.html">See how it works {ARROW}</a><a class="btn btn-ghost" href="ai-assistants.html#whatsapp">Use it on WhatsApp</a></div></div>
  <div class="mini-chats" aria-hidden="true">
    <div class="mini-chat" style="--c:#10A37F">{asst_icon('chatgpt')}<span>"Schedule a Reel for Friday 8 pm"<small>ChatGPT · Scheduled on Instagram ✓</small></span></div>
    <div class="mini-chat" style="--c:#D97757">{asst_icon('claude')}<span>"How did last week go?"<small>Claude · Reach up 18% 📈</small></span></div>
    <div class="mini-chat" style="--c:#9B72CB">{asst_icon('gemini')}<span>"Draft replies to my new DMs"<small>Gemini · 3 drafts ready</small></span></div>
    <div class="mini-chat" style="--c:#25D366">{asst_icon('whatsapp')}<span>"post this tomorrow 7pm"<small>WhatsApp · Done! ✅</small></span></div>
  </div>
</div></div></section>'''
