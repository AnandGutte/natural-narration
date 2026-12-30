# Benchmark guide

The benchmark gives the same request to an agent three times: with no skill, with v1.0.0, and with the version being tested. A judge then ranks the three scripts without knowing which is which.

**The current version has modest evidence behind it, and the evidence is mixed.** In the final check it was preferred over v1.0.0 on five of eight new requests, which chance could easily produce. An earlier revision lost clearly.

## Results

These were recorded on 30 December 2026. Every score is wins–losses for the new version. "Listen" is the script the audience would rather hear to the end. "Human" is the one that sounds most like an experienced person talking.

| Check | Judgments | Listen, vs v1.0.0 | Listen, vs no skill | Human, vs v1.0.0 | Human, vs no skill |
| --- | ---: | ---: | ---: | ---: | ---: |
| [1. Unseen requests, first revision](results/2026-12-30/1-unseen-first-revision) | 44 | 14–30 | 16–28 | 26–18 | 30–14 |
| [2. The three v1.0.0 prompts, first revision](results/2026-12-30/2-original-prompts) | 24 | 20–4 | 20–4 | 22–2 | 21–3 |
| [3. Check 1 requests again, after fixes](results/2026-12-30/3-recheck-after-fixes) | 8 | 4–4 | 4–4 | 7–1 | 8–0 |
| [4. New unseen requests, current version](results/2026-12-30/4-unseen-final) | 8 | **5–3** | **5–3** | **5–3** | **6–2** |

- **Check 1 was a loss.** The scripts sounded more natural but were less enjoyable to hear. They started late, ran short on thin notes, and altered the client's own jokes. The guidance was revised in response.
- **Check 2 is weak evidence.** Those prompts were known while the guidance was being rewritten.
- **Check 3 isn't a clean test either,** because the fixes were made in response to those same requests. It used a revision between the first and the current one.
- **Check 4 is the only one that tests the current text on requests it wasn't tuned on.** The skill wasn't changed afterwards.

### Accuracy and length in check 4

| Average per script | No skill | v1.0.0 | Current |
| --- | ---: | ---: | ---: |
| Unsupported claims | 2.50 | 2.75 | 1.12 |
| Facts lost or changed | 0.50 | 0.12 | 0.62 |
| **Total across eight scripts** | | | |
| Within the requested length | 4 of 8 | 4 of 8 | 3 of 8 |
| Stock phrases | 2 | 4 | 0 |

Unsupported claims fell in all four checks. Lost facts didn't: the current version lost or changed five, in two of the eight scripts. All five of its scripts that missed the requested length were too short.

### By writing agent

| Check 1 | Listen, vs v1.0.0 | Listen, vs no skill | Human, vs v1.0.0 | Human, vs no skill |
| --- | ---: | ---: | ---: | ---: |
| Antigravity (`gemini-4-hydrogen-low`) | 13–19 | 14–18 | 22–10 | 27–5 |
| Codex (`gpt-6.2-sol`, low effort) | 1–11 | 2–10 | 4–8 | 3–9 |

**Codex got worse with the first revision.** Codex finished complete sets for only three of the eight requests before reaching its usage limit, so the size of the drop is uncertain. Checks 3 and 4 had no Codex runs, so it isn't known whether the fixes helped there.

## What this can't tell you

- **One model did all the judging:** `gemini-helium-medium`, through Antigravity. In checks 3 and 4 the writer was a Gemini model too, and a judge may favour its own family.
- **No person has rated these scripts.**
- **No audio was made.** The judge read text and imagined the delivery.
- **The final check is small:** eight requests, one draft of each, one judgment of each. In check 1, where every set was judged in both orders, the order changed the winner in 4 of 22 comparisons with v1.0.0.
- **The current version hasn't been tested with Codex, Claude Code, or GitHub Copilot CLI.**
- **The guidance is pasted into the prompt.** Whether an agent picks up the skill by itself at the right moment is a separate question that hasn't been tested.
- **The first revisions aren't in the Git history.** Their drafts are published, with a hash of the guidance used, but checks 1 to 3 can't be rerun exactly.

## Before the next release

1. Bring scripts within the requested length.
2. Stop dropping facts the listener needs.
3. Fix and retest the drop on Codex.
4. Judge the narration as generated audio, not only as text.
5. Get a blind evaluation from independent people.

## Judge it yourself

This needs no agent, no account, and no model runs, and it helps with item 5.

1. Open [`packets.json`](results/2026-12-30/4-unseen-final/packets.json) from check 4. Each packet has a request and three scripts labelled X, Y, and Z. Leave `key.json`, `judgments.json`, and the `drafts` folder closed until you've finished, because they give the answers away.
2. Read each script aloud once, and rank the three using the questions in [`judge.txt`](judge.txt).
3. Save your answers in this form, with one entry for each packet you judged:

   ~~~json
   {
     "judge": "a person",
     "judgments": {
       "P001": {
         "listen": [["Y"], ["X"], ["Z"]],
         "human": [["Y"], ["X", "Z"]],
         "unsupported": {"X": [], "Y": [], "Z": ["quoted claim"]},
         "lost": {"X": [], "Y": [], "Z": []},
         "worst_line": {"X": "", "Y": "", "Z": ""}
       }
     }
   }
   ~~~

   Best comes first. Labels in the same inner list are tied. Use the packet's own ID in place of `P001`.
4. Unblind and total them:

   ~~~sh
   python benchmarks/run.py report benchmarks/results/2026-12-30/4-unseen-final/drafts benchmarks/results/2026-12-30/4-unseen-final/key.json my-judgments.json
   ~~~

Results that disagree with the table above are especially welcome in an [issue](https://github.com/AnandGutte/natural-narration/issues).

## Run a new comparison

You need Python 3.10 or newer, Git, and a signed-in `codex`, `claude`, or `agy` command.

**Every draft and every judgment is a model run that counts against your plan.** The agent's own instructions make even short drafts expensive: 72 measured Codex drafts averaged about 27,000 input tokens each, most of them cached. Without `--max-runs`, the runner only says how many runs it needs and starts nothing. `--confirmed-no-extra-cost` records that you've checked your billing settings. It doesn't change them.

~~~sh
python benchmarks/run.py run codex compare/raw --arm none --arm v1.0.0 --arm working --only reel-point-nemo --confirmed-no-extra-cost
python benchmarks/run.py packets compare/raw compare/packets.json compare/key.json
python benchmarks/run.py judge antigravity compare/packets.json compare/key.json compare/judgments.json --confirmed-no-extra-cost
python benchmarks/run.py report compare/raw compare/key.json compare/judgments.json
~~~

- An arm is `none`, `working` (your working tree), or any Git ref.
- Pick scenarios with `--only` or `--split`, and add `--repeats` for more drafts of each.
- Judge with a different vendor's model from the one that wrote the drafts, or judge them yourself.
- Repeating a command keeps finished drafts and retries failed ones. The runner stops when a limit or sign-in problem would affect every run.

## Scenarios

There are 23 in [`scenarios`](scenarios), covering most of the voices, from a 25-second reel to a six-minute story. Factual ones link to a public source, and the rest use invented notes.

| Split | Count | Use |
| --- | ---: | --- |
| `dev` | 12 | Tuning. Includes the eight requests from check 1, which are no longer unseen. |
| `held-out` | 8 | A final check only. These were used in check 4, so replace any that you tune against. |
| `v1` | 3 | The v1.0.0 prompts, unchanged. |

Results from tuning on the `dev` requests aren't published, because they say little about new work.

## Mechanical checks

[`checks.py`](checks.py) counts words, long sentences, stock phrases, stray markup, and symbols a voice may misread. It works on any script and uses no model:

~~~sh
python benchmarks/checks.py script.txt --words 410-490 --tts
~~~

It finds symptoms. It can't tell whether a script is good.

## The v1.0.0 benchmark

The first benchmark compared the skill with no skill on three documentary passages, using a different scoring method, so its scores can't be compared with these. Its [method and results](results/v1.0.0/README.md) are kept as published.
