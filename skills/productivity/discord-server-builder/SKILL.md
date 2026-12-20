---
name: discord-server-builder
description: Build and configure Discord servers via the bot API.
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [discord, community, server-setup, api]
    related_skills: [gaming-video-editing]
---

# Discord server builder

## When to Use

Use when the user wants a Discord server built or restructured from scratch — roles, categories,
channels, permissions, community onboarding, welcome screen, AutoMod, seed messages — instead of
clicking through the client. Also use when an existing server needs a permissions, onboarding or
information-architecture audit. For the UX layer (IA, onboarding flow, embed copy, panel placement),
read `references/server-ux.md` after the structure is live.

## 1. Find the bot and its real permissions

- If the user connected the Composio Discord connector, the tools are `connectors__discordbot__*`
  (`manage_connections(action="status")` shows it). Start with `GET_CONNECTED_GUILD` + `TEST_AUTH`.
- A bot's effective permissions are `@everyone` ∪ its own role bits — not the invite link's scope.
  The Composio-managed bot usually has only Send Messages, Read Message History, Send Messages in
  Threads, so every create/patch call returns `403 Missing Permissions` (50013).
- Get the least access that works: **Administrator**, or Manage Channels + Manage Roles +
  Manage Guild + Send Messages. Owner path: Server Settings → Roles → <bot role> → toggle → Save.
  Re-inviting the bot does not change its managed role.
- Alternative: the user's own bot token (Developer Portal → Bot → Reset Token) and an invite built
  with `permissions=8`; then drive the REST API directly (`build_server.py` pattern) with
  `DISCORD_BOT_TOKEN`.
- **Adding a bot can never be fully automated.** Discord exposes no endpoint that puts a bot into a
  guild: the owner must click an OAuth invite (or open the invite URL) and paste a token they created.
  Do every other piece first, then hand over one short instruction set (New Application → Reset Token
  → enable Server Members and Message Content intents → paste token → click invite). Never stall the
  rest of the build on it.
- **The Developer Portal can be driven from a logged-in browser, not scripted end-to-end.** The
  create flow is two modals: New Application → name + ToS checkbox → Create → a “Start building”
  chooser appears on top → “Create blank app”. A Create click alone does not create the app, and the
  button list re-renders between steps — re-dump it each time. Drive it through the DevTools console (computer-use skill →
  `references/browser-console-bridge.md`) or, more robustly, Firefox WebDriver BiDi
  (`references/firefox-bidi.md`). Selectors, intent switches and the 2FA wall on token reset:
  `references/manager-bot.md`.
- **A 407/blocked page in the browser is not a network outage.** Compare layers: `curl -s -o
  /dev/null -w '%{http_code}' https://discord.com/api/v10/gateway` from the terminal (200 = API
  reachable) against the browser's own error. Free-VPN extensions (SanVPN, VeePN and similar) proxy
  discord.com/developers and answer `407 Proxy Authentication Required`, logging “Blocked By <ext>”
  in the console. Fastest fix without losing the login: restart Firefox in Troubleshoot Mode
  (`firefox.exe -safe-mode`, then **Open** in the native dialog) — the profile keeps its session,
  every extension is off, and extensions return on the next normal launch.
- **No session anywhere → the user's own logged-in browser first; QR is a last resort.** Discord's
  QR login expires in ~2 minutes and the phone app can reject a fresh code with “can't find that
  device”, so try it at most twice before switching to a profile that is already logged in (safe mode
  drops the blocking extensions). Never ask for credentials and never lift another profile's cookies
  or token.
- Never ask the owner to hand over account credentials, and never use a user token — bot tokens only.

## 2. Inventory before touching anything

`GET` the guild (features, roles, system channel), all channels, all roles, members. Reuse instead of
deleting: rename default categories, move `#general` into the new layout, delete only the empty
leftovers. Confirm the owner account and whether the server is already a Community.

## 3. Build order

1. **Trim `@everyone`**: remove MENTION_EVERYONE, PIN_MESSAGES, BYPASS_SLOWMODE, CREATE_EVENTS,
   CREATE_GUILD_EXPRESSIONS. Keep view/send/read/react/connect/speak/thread basics.
2. **Roles in display order**: a new role is inserted at position 1 (bottom) and pushes earlier ones
   up, so creation order becomes the display order. `REORDER_GUILD_ROLES` afterwards to fix
   collisions (`position` = higher is more powerful).
   - **A freshly invited bot's managed role lands at the bottom.** It can only manage roles below
     its own and cannot raise itself, so auto-role and role-panel buttons return `50013` until an
     admin actor moves its role above every role it hands out (the builder bot can move anything
     below itself; otherwise the owner drags it in Server Settings → Roles). Reference the bot's
     managed role by name (its integration role) and reorder it after it joins.
3. **Categories, then children** with `parent_id`. Category overwrites are copied to children at
   creation and keep cascading.
   - read-only: deny SEND_MESSAGES + CREATE_PUBLIC/PRIVATE_THREADS + SEND_MESSAGES_IN_THREADS.
   - staff: deny VIEW_CHANNEL for `@everyone`, allow VIEW for the staff role **and** the bot role
     (VIEW + SEND + READ + EMBED + ATTACH, or the bot cannot post there).
4. **COMMUNITY** → welcome screen → onboarding → AutoMod (see cookbook for the exact order and
   validation errors).
5. **Seed messages** (embeds, color + footer), pin them (PIN_MESSAGES, not MANAGE_MESSAGES), then
   create a permanent invite with `max_age: 0, max_uses: 0`.
6. **Icon**: `UPDATE_GUILD` takes a `data:image/png;base64,...` URI, 128×128 is enough. Keep the
   generated file too — the user may want the 512/1024 versions.

## 4. Pitfalls that cost real time

- **Channel names cannot contain spaces** — the API rewrites `👋 welcome` to `👋-welcome`. Use the
  `・` separator (`👋・welcome`) when you want a clean look.
- **Enabling COMMUNITY needs verification level 2 AND explicit_content_filter 2 at that moment**
  (`150011`, `150012`). After it is on, verification can be lowered back to 1, but the content
  filter must stay 2 while the server is a community.
- **Announcement channels: create, never convert.** `POST /guilds/{g}/channels` with `type: 5`
  works and gives a followable channel; converting an existing text channel returns
  `50086 Community server channels must be text channels`. Crossposting
  (`POST /channels/{c}/messages/{m}/crosspost`) returns the message with `flags: 1`.
- **Onboarding PUT requires ids for new prompts and options** (any unique snowflake works; Discord
  regenerates them) and every option must grant **at least one role or channel**
  (`ROLE_OR_CHANNEL_REQUIRED`). A "no pings" option is impossible — model it with two real roles.
- **Welcome screen** requires COMMUNITY, max 5 channels, each with `description` + `emoji_name`.
- **AutoMod**: trigger_type 1 keyword (max 6/guild), 3 spam (max 1), 5 mention (max 1).
  `custom_message` ≤ 150 chars. Create rules after COMMUNITY or the guild feature list looks odd.
- **Icon hash is not the MD5 of the uploaded file**; verify by downloading the CDN URL and comparing
  pixels instead of hashing.
- After each `UPDATE_GUILD` check `default_message_notifications` — the connector can silently reset it.
- **A 200 from `UPDATE_GUILD` does not mean every requested field applied.** Read the returned
  object: a `features` list that omits the flag you sent (e.g. `MEMBER_VERIFICATION_GATE_ENABLED`)
  means Discord dropped it — membership screening is client-only. Compare the response body, never
  the status code.
- A guild owner bypasses every overwrite; test visibility as a normal member, not as the owner.
- **Type 16 media channels are creator-gated** (`50024 Cannot execute action on this channel type`).
  A forum with `default_forum_layout: 2` gives the same gallery view.
- **Role icons, gradient role colors, server tags and animated icons need boosts**
  (`50101 This server needs more boosts`). Do not list them as done; document them as gated.
- **Custom emoji upload via `data:image/png;base64,…` works; stickers do not.** Sticker creation takes
  a local file path and the hosted connector rejects it (`FILE_NOT_ALLOWED`) — leave stickers out.
- **`CREATE_MESSAGE` has no `poll` field** even though Discord supports native polls. Post the poll
  through a webhook: `EXECUTE_WEBHOOK` accepts `poll.question.text`, `answers[].poll_media`, `duration`.
- **Template and widget are one call each**: `CREATE_GUILD_TEMPLATE` → `discord.new/<code>`;
  `UPDATE_GUILD_WIDGET_SETTINGS {enabled:true}`. Both make a portfolio server linkable.
- **`403 Forbidden` / `FILE_UPLOAD_FAILED` from the hosted connector is identity-level, not your
  payload.** If `TEST_AUTH` fails too, stop rewriting payloads: it is the connector gateway
  (auth/quota), not permissions. Retry later, queue the remaining writes in `PENDING.md`, and tell the
  user the durable path is their own bot token hitting `https://discord.com/api/v10` directly — that
  removes the connector from the loop for every future change.

## 4b. When the server needs a bot (event layer)

Static channels, embeds and native onboarding cover the structure. Anything that reacts to events —
welcome messages, logging, button/reaction roles, temp voice, a member counter — needs a gateway bot
running on some host. Full blueprint in `references/manager-bot.md` (intents, role hierarchy,
persistent components, stats loop, autostart, offline tests).

- **A live member count is never a channel type.** Discord has no native counter: a bot rewrites the
  name of a locked voice channel on a timer. Discord allows **2 channel renames per 10 minutes per
  channel**, so 10 minutes is the fastest safe cadence. Deny `Connect` for `@everyone`, place it in its
  own `📊 STATS` category, and never promise “live” from static messages.
- **Without a bot, a Hermes cron job can drive the counter.** Every 10 minutes: `GET_GUILD` with
  `with_counts` → `UPDATE_CHANNEL` with the new name. Cron jobs follow the main model, so if it has no
  balance or the wrong provider, pin a working one: `hermes cron edit <id> --model <model> --provider
  <provider>`. Prove it end-to-end by renaming the channel to a wrong count, firing the job, and
  reading the name back.
- **Privileged intents are portal toggles, not code**: Server Members Intent + Message Content Intent.
  Without them `client.login()` dies with `Used disallowed intents` before any handler runs.
- **Check the API path before promising bot work.** `curl -s -o /dev/null -w '%{http_code}'`
  `https://discord.com/api/v10/gateway` must answer 200 from the host. A logged-in Discord desktop app
  can keep running on an already-open session while the API/TLS is blocked — app-online is not
  network-proof.

## 4c. Showcase / portfolio servers

When the server doubles as a portfolio, add a `🧪 SHOWCASE` category (after VOICE, before STAFF) with
one channel per surface: `#catalog` (pinned index, read-only), `#forum` (tags + default reaction),
`#media` (forum gallery layout), `#polls`, `#threads`, `#events`, `#webhooks`, `#stage`,
`#announcements-lab`, plus custom emoji, a server template and the widget. Full recipe and demo
matrix: `references/showcase-catalog.md`. Keep the catalog honest — list gated features separately
(boost-gated, creator-gated, client-only) instead of inventing demos that cannot exist.

## 5. Verify before reporting

- `GET_GUILD`: `features` contains COMMUNITY / GUILD_ONBOARDING / WELCOME_SCREEN_ENABLED /
  AUTO_MODERATION, `rules_channel_id` set, icon non-null, name/description right.
- `GET_GUILDS_ONBOARDING`: `below_requirements: false`, prompts with role ids.
- `LIST_GUILD_CHANNELS`: each child has the right `parent_id`, `position`, overwrites.
- `LIST_AUTO_MODERATION_RULES`: all rules `enabled`.
- Read back every seeded message (ids differ from what you sent) and confirm the pins.
- Report the invite, the icon, and any leftover role or permission the user should review.

## 6. Deliverables

Keep a `BLUEPRINT.md` (structure + constraints) and the builder script next to the assets so the server
can be rebuilt or extended. Add a `UX.md` with the design tokens, IA rules and copy rules whenever the
server gets a designed onboarding (recipe: `references/server-ux.md`). Offer to revert the bot role to
a safe permission set once the build is done.

Connector calls fail transiently. When one does, write the remaining operations with their exact
payloads into a `PENDING.md` queue and retry in one batch — this user asks for retries and resumption,
not abandonment of a half-built server.

When the user pauses the build, write a `RESUME-<area>.md` next to the blueprint first: a state table
(done / blocked / not started), the gotchas that already cost time, and the remaining steps in order
with the exact commands or JS to run. Restore anything you changed to get there (their browser back
in normal mode, not safe mode) before stopping — the next session resumes from that file instead of
re-deriving the state.
