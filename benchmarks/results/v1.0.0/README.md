# Benchmark for v1.0.0

This describes the first published run. Its runner has since been replaced, so check out the `v1.0.0` tag to use the commands below. Paths in them are relative to that version.

A paired, text-only comparison using three newly written documentary samples about football and electricity demand, ground uplift in Staufen, and wavy garden walls. The samples and their public fact sources are in [samples.json](samples.json).

## Method

- **A** gives the agent the [task prompt](task.txt) and the source text.
- **B** gives it the identical task and source, with the complete `SKILL.md` and its writing profiles appended as prompt context. This tests the writing instructions under matched conditions. Native installation and discovery have their own checks.
- Each request starts a new process and conversation in an empty temporary working directory. The runner uses the same selected model and reasoning effort for both conditions within an agent. The prompt directs both conditions to work from supplied text without tools or ambient skills. Codex ignores user config and rules and runs read-only. Claude Code disables tools and slash commands. Antigravity runs in plan mode with slash commands disabled and relies on the common prompt to avoid tools; its standard system context can still be present. Gemini uses plan mode, OpenCode gets a deny permission configuration, and Copilot disables custom instructions and built-in MCP servers and denies shell commands. Agent-level system prompts and provider caching can vary across vendors.
- A separate evaluator, the release assistant, read the shuffled outputs with the sources and the [evaluation prompt](evaluation.txt), without the agent, condition, timings, or token counts. Ratings were recorded before opening the condition key. This is one evaluator's judgment of written delivery. No audio was rendered.
- The weighted score is out of 100. Natural spoken delivery is 25%, factual preservation 25%, rhythm and pacing 20%, storytelling 15%, meaning preservation 10%, and instruction compliance 5%. Each axis is scored from 0 to 5. Agent averages include complete A/B pairs only, with equal weight per sample.

## Reproduce

Use Python 3.10 or newer with no additional Python packages. Start the installed CLI's normal sign-in flow if needed. Verify included quota and that metered usage or overage is disabled before running. The flag records your confirmation. It does not change your billing settings. On a platform with a selectable model, choose an explicit model ID and use the same configuration for both conditions. The presets for unavailable agents are starting points and may need a supported model selected through `--model`.

~~~sh
python benchmarks/run.py run codex benchmark-run/raw --confirmed-no-extra-cost
python benchmarks/run.py run claude benchmark-run/raw --confirmed-no-extra-cost
python benchmarks/run.py run antigravity benchmark-run/raw --confirmed-no-extra-cost
~~~

The runner also accepts `gemini`, `opencode`, and `copilot` on machines where the corresponding CLI and a suitable included model are available. Codex and Claude receive the task over standard input. The other wrappers pass these short prompts as arguments, with a conservative Windows command-length check. Use a new output directory for a new replication. When interrupted, running the same command against the same directory keeps completed cases and retries failed cases. Stop on an unavailable model or exhausted quota.

~~~sh
python benchmarks/run.py blind benchmark-run/raw benchmark-run/blind.json benchmark-run/key.json
~~~

Give the evaluator the contents of [task.txt](task.txt), [evaluation.txt](evaluation.txt), and the generated anonymous packet. Keep the key and raw records away from the evaluator until ratings are saved in the requested JSON format.

~~~sh
python benchmarks/run.py score benchmark-run/key.json benchmark-run/ratings.json benchmark-run/scores.json
~~~

The published run includes [raw responses and failed attempts](raw), the [anonymous packet](blind.json), [ratings with notes](ratings.json), the [unblinding key](key.json), [paired scores](scores.json), and [environment and availability notes](agents.json). Successful raw records preserve the CLI's final answer verbatim with the requested model, effort, wall-clock seconds, and available provider token fields. The token fields are vendor-specific and can include cached context or reasoning. They should be compared within an agent only.

## Installation and test coverage

The skills CLI 1.7.0 copied the correct package for all six requested targets. Codex, Claude Code, Antigravity CLI, and GitHub Copilot CLI each found the project copy in their native skill listing. Gemini CLI and OpenCode were absent from the test environment.

Codex and Antigravity completed all three pairs. Claude Code completed A for all three samples. Each B run ended without usable output. Both conditions shared a fixed $0.02 CLI spending cap while the account's paid usage credits were off. The recorded failures do not establish whether the cap caused the failures. The raw baselines are retained and no quality delta is calculated. GitHub Copilot CLI reported the requested fixed model unavailable. This installation offered automatic model routing only, so a matched fixed-model run was unavailable.

## Reading the results

Codex improved on football and walls in this run. On Staufen, the skill output added the unsupported characterization “unexpected,” reducing its factual preservation score by five weighted points. For football, both Codex outputs added an unsupported audience count. Antigravity tied on football and Staufen and gained one point on walls.

There was one run per condition and prompt, with one evaluator and three topics. These scores describe the recorded outputs. Repeated samples, other models, or a different evaluator may yield a different result.
