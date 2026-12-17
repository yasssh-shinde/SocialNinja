import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
if 'build_ai.py' in s or 'ai-assistants.html' in s:
    sys.exit('already patched')

def R(a, b, count=1):
    global s
    assert a in s, 'missing: ' + a[:80]
    s = s.replace(a, b, count)

# plan lists (home + pricing both come from src)
R("src = open(SRC, encoding='utf-8').read()\n",
  "src = open(SRC, encoding='utf-8').read()\n"
  "src = src.replace('<li>Link in bio page</li>', '<li>Link in bio page</li><li>WhatsApp alerts when posts go live</li>', 1)\n"
  "src = src.replace('<li>Track 5 competitors</li>', '<li>Track 5 competitors</li><li>Post and reply from WhatsApp, ChatGPT, Claude or Gemini</li>', 1)\n"
  "src = src.replace('<li>Priority help on WhatsApp</li>', '<li>AI and WhatsApp approvals for your team</li><li>Priority help on WhatsApp</li>', 1)\n"
  "src = src.replace('<span class=\"pill\"><i>New</i> Google Business Profile posts are here</span>', '<a class=\"pill\" href=\"ai-assistants.html\" style=\"text-decoration:none\"><i>New</i> Works with ChatGPT, Claude, Gemini and WhatsApp →</a>', 1)\n")

# nav
R("NAV_ITEMS = [('features.html', 'Features'), ('pricing.html', 'Pricing'), ('agencies.html', 'For agencies'),\n             ('switch.html', 'Switching tools'), ('blog.html', 'Blog'), ('dashboard.html', 'Live demo')]",
  "NAV_ITEMS = [('features.html', 'Features'), ('ai-assistants.html', 'AI and WhatsApp'), ('pricing.html', 'Pricing'),\n             ('agencies.html', 'For agencies'), ('blog.html', 'Blog'), ('dashboard.html', 'Live demo')]")

# footer
R('<li><a href="dashboard.html">Live demo</a></li><li><a href="switch.html">Switching tools</a></li>',
  '<li><a href="ai-assistants.html">AI and WhatsApp</a></li><li><a href="dashboard.html">Live demo</a></li><li><a href="switch.html">Switching tools</a></li>')

# pricing compare rows
R("('grp', 'Help'), ('Email', 'WhatsApp', 'Priority WhatsApp', 'Support')",
  "('grp', 'AI and WhatsApp'), ('Alerts', 'Post, reply, results', 'Everything', 'WhatsApp'), (N, Y, Y, 'ChatGPT, Claude and Gemini connector (MCP)'), (N, N, Y, 'Approve posts and send reports by chat'),\n        ('grp', 'Help'), ('Email', 'WhatsApp', 'Priority WhatsApp', 'Support')")

# features page: new split before teams
ai_feat = ("{split('#17123A', 'var(--grape)', 'AI and WhatsApp', 'Just ask. SocialNinja does the rest.', "
           "'Connect ChatGPT, Claude or Gemini with our MCP connector, or message us on WhatsApp. Schedule posts, read results and reply to customers in plain words.', "
           "['Works with ChatGPT, Claude and Gemini', 'Send a photo on WhatsApp and say when to post it', 'Nothing goes live without your OK, unless you allow it'], "
           "AI_FEAT_ART, True)}\n<div class=\"center-cta rv\" style=\"margin-top:-20px\"><a class=\"btn btn-ghost\" href=\"ai-assistants.html\">See AI and WhatsApp</a></div>\n")
R("{split('#D5F7EC', 'var(--jade)', 'Teams and approvals'", ai_feat + "{split('#D5F7EC', 'var(--jade)', 'Teams and approvals'")
R("feat_body = f'''", "AI_FEAT_ART = '''<div class=\"mini-chats\" style=\"max-width:380px\">"
  "<div class=\"mini-chat\" style=\"--c:#10A37F\"><span class=\"asst-ic\" style=\"width:34px;height:34px;background:#10A37F\"></span><span>\"Schedule a Reel for Friday 8 pm\"<small>ChatGPT · Scheduled ✓</small></span></div>"
  "<div class=\"mini-chat\" style=\"--c:#D97757\"><span class=\"asst-ic\" style=\"width:34px;height:34px;background:#D97757\"></span><span>\"How did last week go?\"<small>Claude · Reach up 18%</small></span></div>"
  "<div class=\"mini-chat\" style=\"--c:#25D366\"><span class=\"asst-ic\" style=\"width:34px;height:34px;background:#25D366\"></span><span>\"post this tomorrow 7pm\"<small>WhatsApp · Done! ✅</small></span></div></div>'''\n"
  "feat_body = f'''")

# AI page builder goes in before the home builder
R("MORE = '<span class=\"more\">", open(sys.argv[2], encoding='utf-8').read() + "\n\nMORE = '<span class=\"more\">")
# home: AI teaser right after the features bento
R("page('index.html', 'SocialNinja · Plan, post and measure every social channel from one dashboard',\n     'SocialNinja is a colourful, easy social media tool for small businesses, creators and agencies. Schedule posts, reply from one inbox, track competitors and send client reports. Priced in rupees.',\n     '', home,",
  "home = home.replace('<section class=\"steps\" id=\"how\">', ai_teaser + '\\n<section class=\"steps\" id=\"how\">', 1)\n"
  "page('index.html', 'SocialNinja · Plan, post and measure every social channel from one dashboard',\n     'SocialNinja is a colourful, easy social media tool for small businesses, creators and agencies. Schedule posts, reply from one inbox, track competitors and send client reports. Priced in rupees.',\n     '', home,")
open(p, 'w', encoding='utf-8').write(s)
print('patched')
