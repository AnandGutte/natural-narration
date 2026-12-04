# Natural Narration — a voiceover script humanizer

Natural Narration is an Agent Skill for writing and humanizing voiceover scripts for YouTube, documentaries, video essays, and explainers. It helps Codex, Claude Code, Antigravity CLI, and GitHub Copilot CLI turn stiff copy into natural spoken narration, with a focus on rhythm, transitions, pronunciation, and preserving the facts.

The writing workflow runs in your agent with no extra package or model to install. Optional local text-to-speech (TTS) uses a separately installed engine and an authorized voice reference.

## Install

From the project where you'll use the skill, run the following with Node.js 22.20 or later.

~~~sh
npx skills add AnandGutte/natural-narration --skill natural-narration
~~~

Choose your agent when prompted, then start a new session in that project. Use `--global` to install for future projects, or `--agent` to select an agent directly.

~~~sh
npx skills add AnandGutte/natural-narration --skill natural-narration --agent claude-code --yes
~~~

Use the [skills CLI agent list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) for other targets. For a manual install, copy the complete [`skills/natural-narration`](skills/natural-narration) directory into your agent's project skill directory.

| Agent | Project skill directory | Explicit invocation |
| --- | --- | --- |
| Codex | `.agents/skills/` | `$natural-narration` |
| Claude Code | `.claude/skills/` | `/natural-narration` |
| Antigravity CLI | `.agents/skills/` | `/natural-narration` |

## Write and edit voiceover scripts

Ask for the skill by name and give the agent your audience, tone, and source text. For a YouTube voiceover, include the section you want to revise and flag names, numbers, and claims the script needs to preserve.

> Use Natural Narration to rewrite this documentary opening for curious adults. Keep the facts and level of certainty. Return the spoken copy first, with any pronunciation or delivery notes below it.

> Use Natural Narration to humanize this YouTube voiceover script. Keep the technical terms and define them where they first matter. Make the sentences easier to read aloud and leave the approved closing line intact.

For audio work, ask for a short preview and use the [local generation guide](skills/natural-narration/references/generation.md) and [listening checklist](skills/natural-narration/references/listening.md). Compare different wording with the voice, model, speed, and seed fixed. Compare seeds using identical text. Use only authorized voice recordings and handle sensitive material according to your agent's data settings.

## Narration script examples

These are newly written text comparisons. The [full examples](skills/natural-narration/references/examples.md) include sources and explain the edits.

| Documentary topic | Before | After |
| --- | --- | --- |
| **Football and Britain's power grid** | During major televised football matches, simultaneous use of electric kettles at half-time can cause a spike in demand. Britain's grid operator prepares for that spike. | The football match breaks for half-time. You put the kettle on. When enough people do the same, electricity demand can jump. Britain's grid operator gets ready for that moment. |
| **Why the ground rose in Staufen** | Geothermal drilling allowed groundwater to reach rock containing anhydrite beneath Staufen. The mineral's transformation into gypsum caused expansion and lifted the ground above it. | Geothermal drilling opened a path for groundwater into the rock beneath Staufen. The water reached a mineral in the rock called anhydrite. As it turned into gypsum, the rock expanded and pushed the ground up. |
| **England's wavy brick walls** | The alternating curves of a crinkle-crankle garden wall provide enough rigidity for some examples to stand without buttresses, even when built just one brick thick. | Picture a crinkle-crankle garden wall. It bends one way, then the other. Those curves stiffen the wall. Some stand without buttresses, just one brick thick. |

## Cross-agent benchmark

Three documentary topics, one run per condition, and blind grading of the written outputs. The scores are out of 100. “With skill” means the agent received the packaged writing guidance in its prompt. Installer and native discovery checks are listed separately from writing quality.

| Agent | Installation check | Paired samples | Alone | With skill | Change |
| --- | --- | ---: | ---: | ---: | ---: |
| Codex · GPT-5.6 Sol | Installed and discovered | 3 | 76.0 | 80.7 | +4.7 |
| Claude Code · Sonnet 5.5 | Installed and discovered | 0 | — | — | Three baseline runs completed. Treatment runs failed. |
| Antigravity CLI · Gemini 4 Hydrogen | Installed and discovered | 3 | 85.0 | 85.3 | +0.3 |
| Gemini CLI | Installer target verified | 0 | — | — | CLI absent |
| OpenCode | Installer target verified | 0 | — | — | CLI absent |
| GitHub Copilot CLI | Installed and discovered | 0 | — | — | Fixed model unavailable |

Codex regressed by 5 points on Staufen after adding an unsupported characterization. Antigravity tied on two of the three samples. The small sample and one evaluator limit what the scores can establish. [Methods, raw outputs, and scores](benchmarks/README.md)

## What's included

- [Skill instructions](skills/natural-narration/SKILL.md) for drafting, previewing, and reviewing narration.
- [Writing profiles](skills/natural-narration/references/profiles.md) for conversational, educational, storytelling, documentary, professional, short-form, and casual narration.
- [Video handoff guidance](skills/natural-narration/references/integration.md) for approved scripts and audio.
- [Changelog](CHANGELOG.md) for release notes.

## License and attribution

Copyright (c) 2026 Anand Gutte. Licensed under [CC BY 4.0](LICENSE). Adapted from [Natural Narration in Local Voice Studio v0.2.0](https://github.com/AnandGutte/local-voice-studio/tree/v0.2.0/skills/natural-narration) by Anand Gutte. The standalone edition generalizes synthesis instructions, makes the editing path independent of a TTS engine, and adds writing examples. See the [Agent Skills specification](https://agentskills.io/specification) for the package format.

Browse the [skills.sh listing](https://skills.sh/anandgutte/natural-narration/natural-narration) or share feedback with a public or synthetic script in [GitHub Issues](https://github.com/AnandGutte/natural-narration/issues).
