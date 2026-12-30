# Natural Narration

An Agent Skill for writing voiceover scripts that sound like a person telling you something. It writes from notes, rewrites stiff drafts, and prepares scripts for text-to-speech (TTS), for YouTube, documentaries, explainers, video essays, Shorts and Reels, and workplace narration.

Most generated narration reads the notes back in order, with every fact at the same weight:

> Pellbrook library opened in 1924. In 1931, a nine-year-old borrowed a book called Birds of the Shore. It was never returned. In 2019, it came back in the post with no name. Inside, the margins held eighty-eight years of bird sightings, all in one handwriting. The library waived the fine.

The skill asks the agent to find the story first, then tell it:

> In 2019 a parcel turned up at Pellbrook library with no name on it. Inside was one of the library's own books, Birds of the Shore, eighty-eight years overdue. A nine-year-old had taken it out in 1931, and once you opened it you could see why it had never come back. It had been in use the whole time. The margins were full of bird sightings, year after year of them, all in the same handwriting. The library waived the fine.

Both passages are illustrations from the skill's own guide, not benchmark output. For unedited agent output, see the [benchmark drafts](benchmarks/results/2026-12-30/4-unseen-final/packets.json).

## What it does

- **Finds a way in, a point, and an ending,** so the script isn't a list of facts.
- **Keeps to your facts.** It tells the agent not to invent weather, motives, crowds, or numbers, and to list anything that needs checking.
- **Writes for one hearing,** with plain verbs, clear pronouns, and one new name or number at a time.
- **Prepares text for a synthetic voice:** figures, dates, abbreviations, and hard names, with [notes on what different engines accept](skills/natural-narration/references/speech.md).
- **Reviews its own draft** for stock phrasing, unsupported claims, overloaded sentences, and length.

It's plain Markdown. There's no package, model, or account to add, and making audio is optional.

## Voices

There are [eleven](skills/natural-narration/references/profiles.md): YouTube documentary, educational explainer, cinematic, history and mystery, science and technology, short-form, commentary, professional documentary, emotional, faceless channel, and workplace. Each one tells the same true story, the 1628 sinking of the warship Vasa, so you can hear what changes. Here are two:

> **Educational explainer:** Stand up in a canoe and you'll feel it straight away. Sitting down, your weight is low, so the boat tips a little and comes back. Standing, your weight is high, and a small tip wants to become a big one. The Vasa was built standing up.

> **Conversational commentary:** I keep thinking about the vice admiral. He's just watched them stop the test, because the ship's about to go over, and what he's supposed to have said is, "If only His Majesty were at home." And I know exactly what that is. That's a man who's realised somebody has to write to the boss, and he's hoping it won't be him.

## Install

With Node.js 22.20 or later, run this in the project where you'll use the skill:

~~~sh
npx skills add AnandGutte/natural-narration --skill natural-narration
~~~

Choose your agent when prompted, then start a new session. Add `--global` to install it for every project, or `--agent claude-code --yes` to skip the questions. The skills CLI lists [other agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

To install by hand, copy the whole [`skills/natural-narration`](skills/natural-narration) folder into your agent's skill directory:

| Agent | Project skill directory | Call it by name |
| --- | --- | --- |
| Codex | `.agents/skills/` | `$natural-narration` |
| Claude Code | `.claude/skills/` | `/natural-narration` |
| Antigravity CLI | `.agents/skills/` | `/natural-narration` |

With v1.0.0, installation and discovery were checked in these three agents and in GitHub Copilot CLI.

## Use

Say what it's for, who's listening, and how long it should run, then paste your notes or draft.

> Use Natural Narration to write a three-minute history voiceover from these notes. The audience is curious adults. Keep the facts and say what nobody knows.

> This script sounds robotic. Fix the lines that trip the ear, leave the rest alone, and keep the last line exactly as it is.

> Prepare this update for a text-to-speech voice that only takes plain text. About a minute.

You get the spoken words first, then short notes on anything to check or pronounce. The [examples](skills/natural-narration/references/examples.md) show rewrites in several genres, including one that goes too far.

## How well does it work?

**Modestly, on the evidence so far.** In a blind comparison on eight new requests, written and judged by Gemini models:

| | New version | v1.0.0 | No skill |
| --- | ---: | ---: | ---: |
| Preferred by the listener, new version's wins–losses | | 5–3 | 5–3 |
| Unsupported claims per script | 1.12 | 2.75 | 2.50 |
| Facts lost or changed per script | 0.62 | 0.12 | 0.50 |
| Scripts within the requested length | 3 of 8 | 4 of 8 | 4 of 8 |

Eight requests are too few to prove a preference. An earlier revision lost the same comparison 14–30 against v1.0.0, and was revised because of it.

Known limitations:

- **Length:** scripts often run short. Ask for a word count, and check it.
- **Missing facts:** compare the script with your notes before recording.
- **Codex:** the earlier revision made Codex scripts worse than v1.0.0 did (1–11). The current version hasn't been tested there.
- **Audio and people:** no audio has been evaluated, and no person has rated the scripts.

The [benchmark guide](benchmarks/README.md) has every draft, judgment, and limitation.

## Contributing

You can help without writing code. [Report a script that sounded wrong](https://github.com/AnandGutte/natural-narration/issues/new/choose), or [rank eight blinded sets](benchmarks/README.md#judge-it-yourself) as a listener. The [contributor guide](CONTRIBUTING.md) covers changes to the skill, and the [changelog](CHANGELOG.md) lists what's new.

## License

Copyright (c) 2026 Anand Gutte. Licensed under [CC BY 4.0](LICENSE), which allows commercial use, changes, and redistribution. If you share the skill or an adapted version, the licence requires you to credit the author, link to the licence, and say what you changed.

Adapted from the Natural Narration skill in Local Voice Studio v0.2.0, also by Anand Gutte. This edition stands alone, makes audio optional, and adds its own voices, structure, speech, and example guides.

## Recommended attribution

**Scripts and recordings you make with the skill need no credit.** If you'd like to mention it anyway, this is enough:

> Script written with Natural Narration by Anand Gutte: https://github.com/AnandGutte/natural-narration
