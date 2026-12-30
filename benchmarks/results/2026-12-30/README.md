# Results from 30 December 2026

The [benchmark guide](../../README.md) explains the method and what these results can't show.

| Folder | Requests | Skill version |
| --- | --- | --- |
| [`1-unseen-first-revision`](1-unseen-first-revision) | Eight, unseen at the time | First revision |
| [`2-original-prompts`](2-original-prompts) | The three from v1.0.0 | First revision |
| [`3-recheck-after-fixes`](3-recheck-after-fixes) | The eight from check 1, no longer unseen | Later revision |
| [`4-unseen-final`](4-unseen-final) | Eight new ones | Current version |

Each folder holds the same files:

- `drafts`: the agent's answers as given, including failed runs, with the model, token counts, and a hash of the guidance used.
- `packets.json`: the blinded scripts as the judge saw them.
- `key.json`: which label was which version. In all of these files, `working` is the new version.
- `judgments.json`: the judge's answers.
- `report.json`: the totals, made by `run.py report`.
