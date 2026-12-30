# Contributing

You don't have to write code to help. The three most useful things are:

1. **A script that sounded wrong.** [Open an issue](https://github.com/AnandGutte/natural-narration/issues/new/choose) with the request, what the agent wrote, and the line that stopped you.
2. **A listener's opinion.** Models did the published judging. Eight blinded sets are ready for a person to rank, with nothing to install or run first. See [Judge it yourself](benchmarks/README.md#judge-it-yourself).
3. **A scenario from real work.** Copy a file in [`benchmarks/scenarios`](benchmarks/scenarios), keep the request the way a person would type it, and use facts with a public source or notes you made up.

## Changing the skill

- Start from output that went wrong, not from a rule that seems missing. Quote it in the pull request.
- Look for something to remove first. `SKILL.md` has a word limit, and the tests enforce it.
- Say what to do and why. A list of banned phrases makes careful, lifeless scripts.
- Keep examples original and check them against their own source line.
- Compare your version with `main` on the `dev` scenarios, and include the results even if they're mixed. Leave the `held-out` scenarios for a final check, because tuning against them makes them useless.

~~~sh
python -m unittest discover tests
python benchmarks/run.py run codex compare/raw --arm main --arm working --only reel-point-nemo --only explainer-noise-cancelling --confirmed-no-extra-cost
~~~

The second command stops and tells you how many model runs it needs. **Each one counts against your own plan**, and the agent's built-in instructions make even a short draft expensive: ours averaged about 27,000 input tokens on Codex. Add `--max-runs` with a number you're happy to spend, and add scenarios once those two look right.

The tests need Python 3.10 or newer and nothing else. The [benchmark guide](benchmarks/README.md) covers judging and reporting.

## What not to send

No copyrighted scripts or transcripts, private client work, or voice recordings.

## Licence

Contributions are released under the project's licence, [CC BY 4.0](LICENSE). You keep the copyright in what you write.
