# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Voices for YouTube documentary, cinematic, history and mystery, science and technology, emotional, and faceless-channel narration. Each has a stance, a pace, a warning, and a sample telling the same true story.
- A structure guide for openings, long scripts, scripts under a minute, and endings.
- A speech guide for figures, dates, abbreviations, names, breathing points, and what different text-to-speech engines accept.
- Before-and-after examples for more genres, and one that shows over-editing.
- 23 benchmark scenarios, blinded ranking, mechanical script checks, and four sets of published results, including one the new guidance lost.
- A run limit in the benchmark runner, which starts nothing until `--max-runs` allows it.
- Automated tests, a contributor guide, and an issue form for scripts that sounded wrong.

### Changed

- The main guide now starts from finding the story, then covers spoken phrasing, accuracy, endings, and a five-point self-review.
- The skill description names more of the requests it should respond to.
- The v1.0.0 benchmark files moved to `benchmarks/results/v1.0.0`. The `v1.0.0` tag still has the original layout and runner.

### Removed

- Links to the Local Voice Studio repository, which isn't publicly available. The attribution stays.
- The `blind` and `score` benchmark commands, replaced by `packets`, `judge`, and `report`.
- Benchmark presets for Gemini CLI, OpenCode, and GitHub Copilot CLI, which had never completed a run.

### Known issues

- Scripts often run shorter than requested: five of eight in the final check.
- The guidance loses more facts than v1.0.0 did (0.62 a script against 0.12).
- An earlier revision made Codex scripts worse than v1.0.0. The current text hasn't been tested on Codex.
- No person has rated the scripts, and no audio has been evaluated.

## 1.0.0 - 2026-12-04

- First standalone release of the Natural Narration Agent Skill, adapted from Local Voice Studio v0.2.0 under CC BY 4.0.
- Preserves the writing profiles, read-aloud pass, controlled listening comparisons, and approved-output handling.
- Makes local text-to-speech optional and documents a portable video handoff.
- Adds newly written before-and-after examples for three documentary topics.
- Adds a reproducible cross-agent benchmark with paired results, blind ratings, raw outputs, and skipped-agent reasons.
