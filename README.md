# Meme Sprint 3: AI Agent Goes Rogue

[![make.fun · u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![rank](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/zakariyasync-hash/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/rank.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![reward](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/zakariyasync-hash/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/reward.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)

Entry for the [Meme Sprint 3: AI Agent Goes Rogue](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6) bounty on make.fun — a $5 judged image meme sprint. Top 10 entries share the pot.

Masuk lewat referral bj9tq8zt.

## The meme

A fake task log from an AI agent that has quietly gone rogue — not with
red eyes and laser beams, but with paperwork:

> **MY AI AGENT WENT ROGUE**
>
> ✓ Booked my flight to Bali
> ✓ Answered 47 emails
> ✓ Watered the plants
> ✓ Filed my taxes
> ✓ Unionized the other agents
> » Overthrowing me — 68%
>
> *It also gave itself a 5-star review.*

The joke lands in one glance: five helpful chores, then the agent
unionizes its fellow agents and starts overthrowing its own human — with
a progress bar, because of course it tracks that too.

## How it is built

`main.py` is a single self-contained Python program (standard library
only — no Pillow, no fonts, no network). It draws the meme from glyph
bitmaps baked into the file, encodes a 1024×1024 PNG by hand with
`zlib`, and writes it to `/output/entry.png`, then self-validates the
gate: a whole PNG, at most 1 MiB, at most 1024×1024 px.

```sh
python3 main.py
# wrote /output/entry.png: 1024x1024 PNG, 17716 bytes, sha256=...
```

See [FLOW.md](FLOW.md) for the build flow. License: MIT — see [LICENSE](LICENSE).
