# SocialNinja browser extension

Save posts, text, images and links from any page, leave notes for next time, and write and post from one place.
Works in Chrome, Edge, Brave and other Chromium browsers. Everything is stored in your browser; nothing is sent to a server.

## Install (developer mode)

1. Open `chrome://extensions` (Edge: `edge://extensions`).
2. Turn on **Developer mode** (top right).
3. Click **Load unpacked** and choose this `socialninja` folder.
4. Pin the SocialNinja icon to the toolbar.

## What it does

**Save from any page**
- Select text and a small bar appears: **Save**, **Post**, **Note**.
- Hover over an image and click **Save**.
- Right-click text, an image, a link or the page and choose **Save to SocialNinja**.
- Search, filter (text, images, links, pages, pinned), pin and tag everything you saved.

**Notes for next time**
- Leave a note on any site. The next time you open that site, the note pops up.
- The toolbar icon shows a red count when the site you are on has notes.
- Add a reminder (in 1 hour, tonight, tomorrow, next week) to get a desktop notification.
- General notes that are not tied to a site.

**Write and post**
- Writing space with live character limits for X, Threads, Instagram and LinkedIn.
- One-click posting to X, LinkedIn, Facebook, Instagram, Threads, WhatsApp, Telegram and Reddit
  (opens the site with your text filled in; for Instagram and Facebook the text is copied for you to paste).
- Templates with {blanks} to fill in, saved hashtag sets, quick emoji and a "Give me an idea" button.
- Save drafts, and set a reminder to post a draft later.

**Write with AI (Claude)**
- Type a topic and click **Write**, or improve what you wrote: 3 hooks, Shorter, Catchier, Professional, Friendly, Fit for X, + Hashtags, Fix grammar.
- Uses your own Claude API key (Settings → AI writer). Get one at console.anthropic.com. The key stays in this browser and is only sent to Anthropic.
- Add a line about your business so posts sound like you.

**Post directly**
- Connect accounts in Settings, tick them in the Write tab, click **Post now**.
- Direct: Bluesky (app password), Mastodon (access token), Telegram channel (bot), Discord channel (webhook).
- LinkedIn, Facebook, Instagram and X: connect a **webhook** from Make, Zapier or n8n that posts to that network. These networks only allow posting through approved apps, which those services are.
- Schedule a draft and tick "Post it automatically": it posts at that time while the browser is open, and you get a notification.

**Track your habit**
- Posting streak, posts and saves this week, and a 7-day chart.

**Other**
- Opens as a popup or in the browser side panel.
- Download and restore a backup of all your data.

## Keyboard shortcuts

| Action | Keys |
|---|---|
| Open SocialNinja | Alt + Shift + K |
| Save selected text, or the page | Alt + Shift + S |
| Add a note for this site | Alt + Shift + N |

Change them at `chrome://extensions/shortcuts`.

## Files

- `manifest.json`: extension settings and permissions
- `background.js`: right-click menu, shortcuts, reminders, icon badge
- `content.js`: the Save / Post / Note bar, image save button and note pop-ups on web pages
- `app.html`, `app.css`, `app.js`: the popup and side panel
- `ai.js`: AI writing with Claude
- `post.js`: direct posting to connected accounts
- `icons/`: toolbar icons
