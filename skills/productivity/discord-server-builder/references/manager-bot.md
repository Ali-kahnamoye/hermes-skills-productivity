# Manager bot — the event layer

One gateway bot replaces the usual stack (welcome, reaction roles, logging, temp voice, member stats).
Blueprint distilled from a Node/discord.js 14 build that ships with offline tests.

## Stack and layout

Node 20+ with `discord.js@14` (npm still works when pip/TLS is flaky). One folder per server:

```
bot.js            client, handlers, slash commands, stats loop
config.json       guild id + channel/role ids + name templates (snowflakes)
token.txt         token on its own line (never in chat); DISCORD_TOKEN also accepted
data/             warnings.json, tempvoice.json
logs/bot.log      append-only; start.bat loops and restarts on crash
<launcher>.vbs + install-autostart.ps1   hidden launcher copied into the Startup folder
test/offline.js   checks that run without a token
```

## Intents and login

```js
new Client({ intents: [Guilds, GuildMembers, GuildMessages, MessageContent,
                        GuildModeration, GuildVoiceStates],
             partials: [Partials.Message, Partials.Channel, Partials.GuildMember] })
```

`GuildMembers` and `MessageContent` are privileged and must be enabled in the Developer Portal, or
`client.login()` rejects with `Used disallowed intents`. Catch the login error and print that hint.

## Offline tests (run before a token exists)

`buildClient(config)` returns a configured client without logging in. Assert:

- every config id matches `^\d{15,22}$`;
- command JSON: unique names, description ≤100 chars, ≤25 options, no duplicate option names;
- role panel: ≤5 rows × 5 buttons, `custom_id` ≤100 chars, `label` ≤80 chars;
- token regex `[\w-]{15,}\.[\w-]{5,}\.[\w-]{20,}`; lines starting with `PASTE` are placeholders and skipped;
- the stats template contains `{count}`.

That is what “it works” means before the bot is invited — say so explicitly instead of implying a live
connection.

## Role panel

Buttons with `custom_id = role:<roleId>`, five per row; the handler toggles the role and replies
ephemeral. On `ClientReady`, look for an existing bot message in the panel channel (match the footer)
and edit it; post only if absent. Editing in place is what prevents duplicate panels after a restart.

## Member counter

- Category `📊 STATS` + voice channel `👥 Members: {count}`; deny `Connect` on both so nobody joins it.
- `setInterval` every 10 minutes; `channel.setName()` only when the name actually changed. Discord
  rate-limits channel renames to **2 per 10 minutes per channel** — a shorter timer just backs off and
  the counter lags instead of updating.
- `guild.memberCount` needs no presence intent; an *online* counter needs `GuildPresences` (privileged),
  so skip it unless the portal intent is on.
- Recreate the channel on `ClientReady` if it was deleted manually; otherwise the loop has no target.

## Temp voice

Hub channel under the voice category. On `VoiceStateUpdate` into the hub: create a voice channel named
after the member in the hub's parent, move the member in, remember the id in `data/tempvoice.json`.
Delete when the last member leaves. On start, load the saved ids and clean the empty ones.

## Logging and moderation

- `messageDelete` / `messageUpdate`: skip bots, truncate content to ~900 chars.
- `guildMemberAdd/Remove/Update`: joins, leaves (with roles), role diffs.
- Every moderation command writes one embed to `#mod-log`: actor, target, reason.
- Guards before acting: `moderatable` / `kickable` / `bannable`; then `member.timeout(ms, reason)`,
  `guild.members.ban(id, { deleteMessageSeconds })`, `bulkDelete` (messages <14 days).
- Prefer guild-scoped `guild.commands.set()` — global commands can lag an hour.

## Build order

1. token → 2. offline tests (7–8/8) → 3. invite with `permissions=8` (the owner clicks) → 4. start and
watch for `ready as …` and `registered N guild commands` → 5. move the bot's managed role above the
roles it assigns. Only then claim the bot is live.

## Developer Portal checklist (DOM facts)

- The app-list card is an `<a class="cardLink_*">`; there is no href list to scrape. Click the card,
  then read the app id from `location.href` (`/developers/applications/<APP_ID>`).
- Create flow: name + ToS modal → Create → a “Start building” chooser on top → “Create blank app”.
  A Create click alone creates nothing, and the button list re-renders between steps.
- Privileged intents are `input[role=switch][type=checkbox]`. State lives in the **`.checked`
  property** — there is no `aria-checked` attribute, so a selector on it returns null and you end up
  toggling blind. Read `.checked`, click only when false, read again after the re-render.
- “Save Changes” renders only while the form is dirty; if it is absent right after a toggle, the change
  is already saved.
- Token reset: button → confirm modal (“Yes, do it!”) → with 2FA on, a “Multi-Factor Authentication”
  panel with **Submit**. That is a human gate: the owner enters the code in the browser; never ask for
  it in chat. The new token is shown once in that modal and cannot be reopened — read it while it is
  open and write it straight to `token.txt`. If the dialog is closed, reset again; the old token is dead.
- Drive the portal through the user's logged-in Firefox by WebDriver BiDi (`computer-use` skill →
  `references/firefox-bidi.md`). The DevTools-console bridge also works but loses focus on every page
  change.

## Pitfalls

- A new bot's managed role lands at the bottom and the bot cannot raise it; role adds and panel toggles
  return `50013` until an admin actor moves it up.
- Persistent buttons only survive restarts because their `customId`s are static — never encode per-user
  state in them.
- `setInterval` keeps the process alive; crashes are handled by the `start.bat` restart loop, not by
  Discord. Keep the log path stable so `ready as` is the first thing you check after a start.
- Welcome/log embeds and the panel copy must mirror the server's `UX.md` tokens, or automated messages
  drift from the hand-written ones.
