# Discord API cookbook for server builds

Permission bits (int → use `1 << bit` and send the sum as a string):

```
0 CREATE_INSTANT_INVITE     1 KICK_MEMBERS           2 BAN_MEMBERS
3 ADMINISTRATOR            4 MANAGE_CHANNELS        5 MANAGE_GUILD
6 ADD_REACTIONS             7 VIEW_AUDIT_LOG         8 PRIORITY_SPEAKER
9 STREAM                  10 VIEW_CHANNEL          11 SEND_MESSAGES
13 MANAGE_MESSAGES         14 EMBED_LINKS           15 ATTACH_FILES
16 READ_MESSAGE_HISTORY    17 MENTION_EVERYONE      18 USE_EXTERNAL_EMOJIS
20 CONNECT                 21 SPEAK                 22 MUTE_MEMBERS
23 DEAFEN_MEMBERS           24 MOVE_MEMBERS          25 USE_VAD
26 CHANGE_NICKNAME         27 MANAGE_NICKNAMES       28 MANAGE_ROLES
29 MANAGE_WEBHOOKS         30 MANAGE_GUILD_EXPRESSIONS
31 USE_APPLICATION_COMMANDS 33 MANAGE_EVENTS        34 MANAGE_THREADS
35 CREATE_PUBLIC_THREADS   36 CREATE_PRIVATE_THREADS 38 SEND_MESSAGES_IN_THREADS
39 USE_EMBEDDED_ACTIVITIES 40 MODERATE_MEMBERS      46 SEND_VOICE_MESSAGES
47 SEND_POLLS              49 PIN_MESSAGES          50 BYPASS_SLOWMODE
```

Read-only channel/category overwrite (`allow: "0"`):
`(1<<11)|(1<<35)|(1<<36)|(1<<38)` = `377957124096`.
Private category: deny `(1<<10)|(1<<11)` = `3072`; staff role allow `1024`; bot role allow
`(1<<10)|(1<<11)|(1<<16)|(1<<14)|(1<<15)` = `115760`.

## Role

```json
POST /guilds/{g}/roles
{"name":"🛡️ Moderator","color":9159166,"hoist":true,"mentionable":false,"permissions":"815283307933638"}
```

Managed bot roles cannot be renamed; their permission bits can be edited by the owner.

## Channel

```json
POST /guilds/{g}/channels
{"name":"👋・welcome","type":0,"parent_id":"<category>","topic":"..."}
POST /guilds/{g}/channels
{"name":"🎙・Lounge","type":2,"parent_id":"<voice>","bitrate":64000,"user_limit":0}
PATCH /channels/{c} {"position":2}
```

Types: 0 text, 2 voice, 4 category, 5 announcement, 13 stage, 15 forum, 16 media (creator-gated).
Spaces in names become `-`.

## Community (order matters)

```
PATCH /guilds/{g} {"verification_level":2,"explicit_content_filter":2}
PATCH /guilds/{g} {"features":["COMMUNITY"],"rules_channel_id":"<rules>","public_updates_channel_id":"<news>"}
PATCH /guilds/{g} {"verification_level":1}      # allowed after enabling
```

Errors: `150011` raise verification level · `150012` enable content filtering on all members ·
`GUILD_EXPLICIT_CONTENT_FILTER_LEVEL_INSUFFICIENT` cannot drop filter below 2 while community.
Creating a type-5 channel works; converting an existing text channel to type 5 fails with `50086`.

## Welcome screen

```json
PATCH /guilds/{g}/welcome-screen
{"enabled":true,"description":"...",
 "welcome_channels":[{"channel_id":"...","description":"Start here","emoji_name":"👋"}]}
```

Max 5 channels; requires COMMUNITY.

## Onboarding

```json
PUT /guilds/{g}/onboarding
{"enabled":true,"mode":0,
 "default_channel_ids":["welcome","rules","news","general","gaming"],
 "prompts":[{"id":"1582792373061030129","type":0,"title":"What are you into?",
   "single_select":false,"required":false,"in_onboarding":true,
   "options":[{"id":"1582792373061030130","title":"Gaming","description":"Squads",
               "emoji_name":"🎮","role_ids":["<role>"]}]}]}
```

- ids are mandatory even for new prompts/options; any unique numeric string passes and Discord
  replaces it. `BASE_TYPE_REQUIRED` means an id is missing.
- every option must reference ≥1 role or channel: `ROLE_OR_CHANNEL_REQUIRED`.
- `below_requirements` must be false in the response.

## AutoMod

```json
POST /guilds/{g}/auto-moderation/rules
{"name":"Anti-spam","event_type":1,"trigger_type":3,"trigger_metadata":{},
 "actions":[{"type":1,"metadata":{"custom_message":"Whoa — easy."}}],"enabled":true}
```

Trigger types: 1 KEYWORD (`keyword_filter`, max 6 rules/guild), 3 SPAM (1/guild), 4 KEYWORD_PRESET,
5 MENTION_SPAM (`mention_total_limit`), 6 MEMBER_PROFILE. Block message ≤150 chars.

## Messages, pins, invites

```json
POST /channels/{c}/messages
{"embeds":[{"title":"Rules","description":"...","color":9159166,"footer":{"text":"brand"}}],
 "allowed_mentions":{"parse":[]}}
PUT /channels/{c}/pins/{m}
POST /channels/{c}/invites {"max_age":0,"max_uses":0,"unique":false}
```

## Forum, gallery and threads

```json
POST /guilds/{g}/channels
{"name":"💡・forum","type":15,"topic":"...","default_forum_layout":1,
 "default_reaction_emoji":{"emoji_name":"🔥"},
 "available_tags":[{"name":"Idea","emoji_name":"💡"},{"name":"Question","emoji_name":"❓"}]}
POST /channels/{forum}/threads
{"name":"Post title","message":{"content":"body"},"applied_tags":["<tagId>"]}
POST /channels/{text}/threads
{"name":"Side topic","type":11,"message":{"content":"starter"}}
```

`default_forum_layout: 2` gives the gallery tiles that a type-16 media channel would (type 16 is
creator-gated, `50024`). Tags come back with ids; `applied_tags` takes those ids.

## Announcement + crosspost

```json
POST /guilds/{g}/channels {"name":"📰・news","type":5,"topic":"..."}
POST /channels/{news}/messages/{msg}/crosspost
```

The crossposted message returns with `flags: 1`. Only channel *creation* works; converting a text
channel returns `50086`.

## Scheduled events

```json
POST /guilds/{g}/scheduled-events
{"name":"Game Night","entity_type":2,"channel_id":"<voice>","scheduled_start_time":"2026-12-18T17:30:00Z"}
POST /guilds/{g}/scheduled-events
{"name":"AMA","entity_type":3,"entity_metadata":{"location":"Discord — #general"},
 "scheduled_start_time":"2026-12-20T17:00:00Z","scheduled_end_time":"2026-12-20T18:00:00Z"}
```

entity_type: 1 stage, 2 voice, 3 external. External needs `entity_metadata.location` and an end time.

## Webhook + native poll

```json
POST /channels/{c}/webhooks {"name":"Poll Hook"}          // returns id + token
POST /webhooks/{id}/{token}
{"username":"Poll Demo","poll":{"question":{"text":"Which next?"},
 "answers":[{"poll_media":{"text":"Soundboard","emoji":{"name":"🔊"}}},
            {"poll_media":{"text":"Stage","emoji":{"name":"🎤"}}}],
 "duration":24,"allow_multiselect":false}}
```

`CREATE_MESSAGE` has no `poll` field; the webhook endpoint does. A plain webhook message takes
`username`, `avatar_url`, `content`, `embeds` — no bot install needed.

## Emoji, template, widget

```json
POST /guilds/{g}/emojis {"name":"moon","image":"data:image/png;base64,…"}   // 128×128, <256 KB
POST /guilds/{g}/templates {"name":"Showcase","description":"..."}            // → discord.new/<code>
PATCH /guilds/{g}/widget {"enabled":true}
```

Stickers are *not* possible through the hosted connector: the tool expects a local file path and
rejects it (`FILE_NOT_ALLOWED`).

## Icon

`PATCH /guilds/{g} {"icon":"data:image/png;base64,<...>"}` — 128×128 is enough. The returned
`icon` hash is not the file MD5; verify by fetching
`https://cdn.discordapp.com/icons/{g}/{hash}.png?size=128` and diffing pixels.

## Permission checks that save a round trip

- Effective bot perms = `@everyone` ∪ bot role bits. `TEST_AUTH` only proves the token works.
- `403 50013 Missing Permissions` on channel/role/guild writes means the role lacks the bit, not that
the token is wrong.
- The guild owner bypasses overwrites; a channel hidden from `@everyone` is still visible to them.
