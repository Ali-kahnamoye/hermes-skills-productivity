# Server UX — designing the community layer

Use after the server structure exists (channels, roles, onboarding, AutoMod). This file covers the
visual and copy decisions that make the server feel designed instead of assembled. Ground them in
`ui-ux-pro-max` output, not taste.

## 1. Get a design system first

```bash
cd "$HERMES_HOME/skills/creative/ui-ux-pro-max"
python scripts/search.py "<community type> <feel words>" --design-system -p "<server name>"
```

- **Query the feel, not the audience.** `"gaming community discord server minimal dark"` can resolve to
  *3D & Hyperrealism* (wrong for a chat server); `"community chat minimal dark violet"` resolves to
  *Minimalism & Swiss* with a night-indigo + violet palette. If the returned style fights the product,
  retry once with narrower feel words and state which run you used.
- Only the **palette** transfers to Discord. Typography, spacing scale and 44 px targets are owned by
  the Discord client.
- Optionally run `--domain ux` queries for the specific flow: `"onboarding progressive disclosure first
  run"`, `"navigation hierarchy categories"`. Apply the rule, not the code example.

## 2. Token mapping

| Token | Value (example) | Where it lands |
| --- | --- | --- |
| background | `#0F172A` | icon/base reference |
| primary | `#4338CA` | emphasis only |
| accent | `#7C3AED` | every embed side-bar (`0x7C3AED`) |
| muted foreground | `#94A3B8` | captions, italic subtext |
| success / warn / destructive | `#22C55E` / `#F59E0B` / `#DC2626` | log embeds by severity |

- One footer format everywhere: `brand · section`.
- Titles sentence case, no emoji — the channel icon already carries the emoji.
- Keep the same color for informational embeds and the accent for the brand; reserve red/green/amber
  for state in `#mod-log`.

## 3. Information-architecture rules

- **Five categories maximum, one job each**: start · chat · games · voice · staff.
- **Three read-only channels maximum**: start channel, rules, announcements. A dedicated `#roles`
  channel is a click for no new information — put the explanation in the start channel and let
  onboarding (plus any bot panel) do the assigning.
- Category permissions do the gating: read-only category denies SEND_MESSAGES + thread creation;
  staff category denies VIEW_CHANNEL for `@everyone`.
- Onboarding is the canonical role picker: keep prompts optional and re-editable in *Channels & Roles*;
  a permanent panel is a convenience, not the only path.

## 4. Copy rules

- **One primary action per screen.** The start channel opens with one instruction (read the rules);
  the other steps are listed, not competing.
- Number steps as `**1 · Read the rules** → <#channel-id>`, never more than three.
- Bold lead-ins, italic captions, no brackets; keep every embed ≤ 8 lines.
- State the contract of read-only channels: "staff post, everyone reads"; close rules with what
  happens when something is off.
- After any rename/move, re-check that every `<#id>` in every message still resolves.

## 5. Deliberate deviations from the design system

- **Emoji channel icons** are correct here — Discord has no SVG/icon API for channels, and emoji is
  the platform convention. Do not strip them to satisfy a web-oriented "no emoji as icons" rule.
- **44 px targets, focus rings, light mode, responsive breakpoints** are the client's job.
- Minimalism here means *fewer channels, shorter copy, one accent*, not a redesign of the client.

## 6. What to change through the API

| Surface | Field |
| --- | --- |
| Channel | `name`, `topic` (one action-oriented line), `position`, `parent_id` |
| Welcome screen | `description` + up to 5 `welcome_channels` with `emoji_name` |
| Onboarding | prompt `title`/`description`, option `title`/`description`/`role_ids` |
| Messages | embed `title`, `description`, `color`, `footer.text`; pin the start + rules messages |
| Bot output | mirror the same copy in the bot source so automated welcome/panel messages match |

Keep a `UX.md` in the project holding the tokens, the IA, the copy rules and the deviations, so the
next change reuses the same system instead of inventing a second one.

## 7. Verify

- Read back every edited message: footer and color match the tokens, links resolve.
- `LIST_GUILD_CHANNELS`: read-only channel count, no orphan `#roles` after a merge.
- `GET_GUILD_WELCOME_SCREEN`: new description, start channel first.
- `GET_GUILDS_ONBOARDING`: prompts still optional, `below_requirements: false`.
