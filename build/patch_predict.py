import sys, re
p, frag = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
if 'predict.html' in s:
    sys.exit('already patched')
f = open(frag, encoding='utf-8').read()
feat_art = f[f.index("PRED_FEAT_ART = '''"):]
f = f[:f.index("PRED_FEAT_ART = '''")]

def R(a, b, src=None):
    global s
    assert a in s, 'missing: ' + a[:90]
    s = s.replace(a, b, 1)

# --- nav: 6 items + live demo on the right, collapse earlier
R("NAV_ITEMS = [('features.html', 'Features'), ('ai-assistants.html', 'AI and WhatsApp'), ('pricing.html', 'Pricing'),\n             ('agencies.html', 'For agencies'), ('blog.html', 'Blog'), ('dashboard.html', 'Live demo')]",
  "NAV_ITEMS = [('features.html', 'Features'), ('ai-assistants.html', 'AI tools'), ('predict.html', 'Predictions'),\n             ('pricing.html', 'Pricing'), ('agencies.html', 'For agencies'), ('blog.html', 'Blog')]")
R("""    lis = ''.join('<li><a href="' + h + '"' + (cur if h == active else '') + '>' + t + '</a></li>' for h, t in NAV_ITEMS)""",
  """    lis = ''.join('<li><a href="' + h + '"' + (cur if h == active else '') + '>' + t + '</a></li>' for h, t in NAV_ITEMS)
    lis += '<li class="m-only"><a href="dashboard.html">Live demo</a></li><li class="m-only"><a href="login.html">Log in</a></li>'""")
R('<a class="login" href="login.html">Log in</a>', '<a class="login" href="dashboard.html">Live demo</a>\n      <a class="login" href="login.html">Log in</a>')
R("/* ===== multi-page additions ===== */", """/* ===== multi-page additions ===== */
.m-only{display:none}
@media (max-width:1180px){
  .nav ul{display:none}
  .menu-btn{display:inline-flex}
  .nav.open ul{display:flex;flex-direction:column;position:absolute;left:0;right:0;top:72px;background:#fff;padding:14px 20px 22px;border-bottom:1px solid var(--line);margin:0;gap:4px;box-shadow:0 20px 30px -20px rgba(23,18,58,.25)}
  .nav.open ul a{display:block;padding:12px 4px;font-size:17px}
  .nav.open ul .m-only{display:block}
  .nav .right .login{display:none}
}""")

# --- footer
R('<li><a href="ai-assistants.html">AI and WhatsApp</a></li>', '<li><a href="ai-assistants.html">AI tools and WhatsApp</a></li><li><a href="predict.html">AI predictions</a></li>')

# --- plan lists + pricing table
R("src = src.replace('<li>Track 5 competitors</li>',",
  "src = src.replace('<li>Unlimited scheduled posts</li>', '<li>Unlimited scheduled posts</li><li>Predictions: what to post next and how it will do</li>', 1)\nsrc = src.replace('<li>Track 5 competitors</li>',")
R("('30 days', '2 years', '2 years', 'History')", "('30 days', 'All time', 'All time', 'History')")
R("('grp', 'AI and WhatsApp'), ", "('grp', 'AI predictions'), ('3 a month', 'Unlimited', 'Unlimited', 'Predict how a post will do'), (N, Y, Y, 'What to post next, every Monday'), (N, Y, Y, 'Idea generator'), (N, Y, Y, 'Compare any year with the last'),\n        ('grp', 'AI and WhatsApp'), ")

# --- features page: predictions split before the AI split
R("AI_FEAT_ART = '''", feat_art + "\nAI_FEAT_ART = '''")
R("{split('#17123A', 'var(--grape)', 'AI and WhatsApp'",
  "{split('#FFF1C7', 'var(--yellow)', 'Predictions', 'Know how a post will do before you post it.', "
  "'SocialNinja learns from your past posts. It predicts how each video will perform, tells you what to post next and keeps your full history.', "
  "['A score out of 100 and a likely reach for every post', 'What to post next, with the best day and time', 'Fresh ideas and every month of history, compared year on year'], PRED_FEAT_ART)}\n"
  "<div class=\"center-cta rv\" style=\"margin-top:-20px\"><a class=\"btn btn-ghost\" href=\"predict.html\">Try the predictor</a></div>\n"
  "{split('#17123A', 'var(--grape)', 'AI and WhatsApp'")

# --- AI page: "post from any AI tool"
R("<h1>Run your social media by just asking.</h1>", "<h1>Post from any AI tool. Or just ask.</h1>")
R("<p class=\"lede\">Connect SocialNinja to ChatGPT, Claude or Gemini, or simply message us on WhatsApp. Schedule posts, check results and reply to customers in plain words.</p>\n  <div class=\"asst-row\">",
  "<p class=\"lede\">Connect SocialNinja to ChatGPT, Claude, Gemini or any AI tool that supports connectors, or simply message us on WhatsApp. Post directly, check results, predict how a video will do and get ideas, in plain words.</p>\n  <div class=\"asst-row\">")
R("<span class=\"asst-pill\">{asst_icon('whatsapp', 28)}WhatsApp</span>\n  </div>",
  "<span class=\"asst-pill\">{asst_icon('whatsapp', 28)}WhatsApp</span><span class=\"asst-pill\" style=\"padding-left:16px\">+ any MCP-ready AI tool</span>\n  </div>")
R("<p class=\"lede\">SocialNinja works as a connector (an MCP server) for AI assistants. You add it once, log in, and choose what it is allowed to do.</p>",
  "<p class=\"lede\">SocialNinja works as a connector (an MCP server), the open standard many AI tools use. Add it once to ChatGPT, Claude, Gemini or any other tool that supports MCP, log in, and choose what it is allowed to do.</p>")
R("('#FFE9DA', 'What did Cafe Bloom post this week that did well?', 'Checks the competitors you track')]",
  "('#FFE9DA', 'How will this Reel do if I post it at 6 pm? What should I post next?', 'Predicts performance and suggests your next posts')]")
R("('Approve or reject posts', 'approve_post', 'Black'),",
  "('Predict how a post will do', 'predict_performance', 'All plans'), ('Suggest what to post next', 'suggest_next_posts', 'Green, Black'), ('Generate post ideas', 'generate_ideas', 'Green, Black'), ('Read full analytics history', 'get_history', 'Green, Black'), ('Approve or reject posts', 'approve_post', 'Black'),")
R("<h2>Just ask ChatGPT, Claude, Gemini or WhatsApp.</h2>", "<h2>Post from any AI tool, or just WhatsApp us.</h2>")

# --- page builder goes before the home builder, teaser on home after the AI teaser
R("MORE = '<span class=\"more\">", f + "\n\nMORE = '<span class=\"more\">")
R("home = home.replace('<section class=\"steps\" id=\"how\">', ai_teaser + '\\n<section class=\"steps\" id=\"how\">', 1)",
  "home = home.replace('<section class=\"steps\" id=\"how\">', ai_teaser + '\\n' + predict_teaser + '\\n<section class=\"steps\" id=\"how\">', 1)")
open(p, 'w', encoding='utf-8').write(s)
print('patched')
