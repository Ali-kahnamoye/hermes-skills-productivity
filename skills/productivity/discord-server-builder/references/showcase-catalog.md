# Showcase catalog — a portfolio Discord server

Use when the server itself must prove what Discord can do: one category, one channel per surface,
everything live rather than described. It also doubles as the server's own documentation.

## Layout

```
🧪 SHOWCASE
  📚・catalog           pinned index, read-only (deny SEND_MESSAGES)
  💡・forum             type 15 + tags + default reaction
  🖼️・media             type 15 with default_forum_layout 2 (gallery)
  🗳️・polls             native poll posted via webhook
  🧵・threads           public thread with a starter message
  📅・events            announcement post for the scheduled events
  🔗・webhooks          message from a webhook with custom name/avatar
  🎤・stage             type 13 (structure only; instance needs a bot in voice)
  📰・announcements-lab type 5 + a crossposted message
```

Position it after the voice category and before staff so the member flow
(start → chat → games → voice) stays intact.

## Demo recipes

| Demo | Call |
| --- | --- |
| Forum with tags | `POST /guilds/{g}/channels` `{type:15, topic, default_forum_layout:1, default_reaction_emoji:{emoji_name:"🔥"}, available_tags:[{name:"Idea",emoji_name:"💡"},{name:"Question",emoji_name:"❓"},{name:"Showcase",emoji_name:"🎨"}]}` |
| Gallery layout | same with `default_forum_layout: 2` — use this instead of type 16 (creator-gated) |
| Forum post | `POST /channels/{forum}/threads` `{name, message:{content, embeds}, applied_tags:[tagId]}` |
| Thread in text | `POST /channels/{c}/threads` `{name, type:11, message:{content}}` (starter message is not always echoed for text channels — send one in the thread after) |
| Announcement channel | `POST /guilds/{g}/channels` `{name, type:5}` — creation works; **conversion** of a text channel fails `50086` |
| Crosspost | `POST /channels/{c}/messages/{m}/crosspost` → message comes back with `flags: 1` |
| Native poll | create a webhook, then `EXECUTE_WEBHOOK` with `poll:{question:{text}, answers:[{poll_media:{text,emoji:{name}}}], duration:24, allow_multiselect:false}` |
| Webhook message | `EXECUTE_WEBHOOK` with `username`, `avatar_url`, `content`, `embeds` — no bot invite needed |
| Scheduled event | `POST /guilds/{g}/scheduled-events` `{name, entity_type:2, channel_id}` (voice) or `{entity_type:3, entity_metadata:{location}, scheduled_end_time}` (external) |
| Custom emoji | `POST /guilds/{g}/emojis` `{name, image:"data:image/png;base64,…"}` (128×128 PNG, <256 KB) |
| Server template | `POST /guilds/{g}/templates` `{name, description}` → `discord.new/<code>` |
| Widget | `PATCH /guilds/{g}/widget` `{enabled:true}` |
| Member counter | locked voice channel + 10-min rename (cron or bot), see the main skill |

## Catalog message

One embed, fields per surface, each entry linking its channel with `<#id>`:
Start & navigation · Channel types · Engagement · Integrations · Moderation & safety ·
**Gated or not wired**. Pin it in `#catalog`.

## Gated list to state explicitly

- Boost-gated: role icons, gradient role colors, server tag, animated icon (`50101`).
- Creator-gated: media channel type 16 (`50024`).
- Client-only: membership screening.
- Blocked by the hosted connector: sticker upload (`FILE_NOT_ALLOWED`), soundboard (no tool).
- Needs a gateway bot: stage instance, buttons/modals/context menus, live logs, temp voice.

## Verify

- `LIST_GUILD_CHANNELS`: forum `available_tags` populated, gallery layout 2, announcement `type: 5`.
- `LIST_GUILD_SCHEDULED_EVENTS`: both events present.
- `LIST_GUILD_EMOJIS`: custom emoji uploaded and `available`.
- Read back the poll message (`poll.question.text`, answers) and the crossposted message (`flags: 1`).
- Template code resolves to `discord.new/<code>`; widget settings report `enabled: true`.
