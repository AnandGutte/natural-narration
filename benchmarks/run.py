"""Generate paired narration outputs and prepare anonymized scoring packets."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import tempfile
import time

BENCHMARK = Path(__file__).resolve().parent
SKILL = BENCHMARK.parent / "skills" / "natural-narration"
AGENTS = {
    "codex": ("codex", "gpt-5.6-sol", "low"),
    "claude": ("claude", "claude-sonnet-5-5", "low"),
    "antigravity": ("agy", "gemini-4-hydrogen-low", "low"),
    "gemini": ("gemini", "gemini-3-flash-preview", "default"),
    "opencode": ("opencode", "opencode/big-pickle", "default"),
    "copilot": ("copilot", "gpt-5.6-sol", "low"),
}
WEIGHTS = {"delivery": 25, "facts": 25, "rhythm": 20, "story": 15, "meaning": 10, "compliance": 5}
QUOTA_FAILURES = ("rate limit", "quota", "usage limit", "out of credits", "capacity", "429")
AUTH_FAILURES = ("not logged", "sign in", "unauthorized", "not authenticated", "authentication required", "401")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def provider_environment():
    environment = os.environ.copy()
    for name in (
        "OPENAI_API_KEY", "OPENAI_BASE_URL", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN",
        "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX",
        "CLAUDE_CODE_USE_FOUNDRY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
        "AGY_ADC_AUTH", "GOOGLE_APPLICATION_CREDENTIALS",
    ):
        environment.pop(name, None)
    environment["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
    environment["CLAUDE_CODE_MAX_OUTPUT_TOKENS"] = "2048"
    environment.pop("CLAUDECODE", None)
    return environment


def command(agent, exe, model, effort, prompt):
    if agent == "codex":
        return [exe, "exec", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config",
                "--ignore-rules", "--sandbox", "read-only", "--json", "--model", model,
                "-c", f'model_reasoning_effort="{effort}"', "-"]
    if agent == "claude":
        return [exe, "--print", "--output-format", "json", "--model", model, "--effort", effort,
                "--no-session-persistence", "--setting-sources", "project", "--strict-mcp-config",
                "--disable-slash-commands", "--tools", "", "--max-turns", "1", "--max-budget-usd", "0.02"]
    if agent == "antigravity":
        return [exe, "--mode", "plan", "--model", model, "--effort", effort,
                "--disable-slash-commands", "--output-format=json", "--print-timeout=80s",
                "--settings", '{"useG1Credits":false}', "-p", prompt]
    if agent == "gemini":
        return [exe, "--model", model, "--approval-mode", "plan", "--output-format", "json", "-p", prompt]
    if agent == "opencode":
        return [exe, "run", "--model", model, "--format", "json", prompt]
    return [exe, "--model", model, "--reasoning-effort", effort, "--no-custom-instructions",
            "--no-ask-user", "--disable-builtin-mcps", "--deny-tool", "shell(*)",
            "--max-ai-credits=30", "--usage-output-file", "usage.json", "--trust-folder", "--output-format", "json", "-p", prompt]


def decode(agent, stdout):
    if agent in {"antigravity", "claude", "gemini"}:
        result = json.loads(stdout)
        if result.get("is_error") or result.get("error") or result.get("status", "SUCCESS") != "SUCCESS":
            return None, {}, None
        if agent == "claude":
            model_usage = result.get("modelUsage", {})
            usage = {name: result.get("usage", {}).get(name) for name in
                     ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")}
            return result.get("result"), usage, ", ".join(model_usage) or None
        return result.get("response"), result.get("usage") or result.get("stats", {}), result.get("model")
    events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
    if agent == "codex":
        messages = [e["item"]["text"] for e in events if e.get("type") == "item.completed"
                    and e.get("item", {}).get("type") == "agent_message"]
        completed = [e.get("usage", {}) for e in events if e.get("type") == "turn.completed"]
        return (messages[-1] if messages and completed else None), (completed[-1] if completed else {}), None
    if agent == "opencode":
        messages = [e.get("part", {}).get("text", "") for e in events if e.get("type") == "text"]
        completed = [e.get("part", {}).get("tokens", {}) for e in events if e.get("type") == "step_finish"]
        return "".join(messages) or None, completed[-1] if completed else {}, None
    messages = [e.get("data", {}).get("content", "") for e in events if e.get("type") == "assistant.message"]
    return (messages[-1] if messages else None), {}, None


def classify(log):
    lower = log.lower()
    if "model" in lower and any(word in lower for word in ("unsupported", "not found", "invalid", "does not exist", "is not available")):
        return "unavailable-model"
    if any(pattern in lower for pattern in QUOTA_FAILURES):
        return "quota-or-rate-limit"
    if any(pattern in lower for pattern in AUTH_FAILURES):
        return "authentication"
    return "cli-failure-or-empty-output"


def run_case(agent, sample, condition, model, effort, guidance):
    exe = shutil.which(AGENTS[agent][0])
    meta = {"agent": agent, "sample": sample["id"], "condition": condition, "model": model, "effort": effort}
    if exe is None:
        return dict(meta, status="not-tested", failure="cli-not-installed")
    env = provider_environment()
    if agent == "opencode":
        env["OPENCODE_DISABLE_AUTOUPDATE"] = "true"
        env["OPENCODE_CONFIG_CONTENT"] = '{"permission":"deny"}'
    prompt = (BENCHMARK / "task.txt").read_text(encoding="utf-8") + "\nSource text:\n" + sample["input"]
    if condition == "B":
        prompt += "\n\nUse the following Natural Narration skill guidance for the writing pass.\n\n" + guidance
    start = time.perf_counter()
    try:
        with tempfile.TemporaryDirectory(prefix="narration-case-") as workspace:
            args = command(agent, exe, model, effort, prompt)
            if os.name == "nt":
                limit = 7500 if Path(exe).suffix.lower() in {".cmd", ".bat"} else 30000
                if len(subprocess.list2cmdline(args).encode("utf-16-le")) // 2 > limit:
                    return dict(meta, status="failed", failure="windows-command-too-long")
            result = subprocess.run(args, cwd=workspace, env=env, text=True, encoding="utf-8",
                                    errors="replace", input=prompt if agent in {"codex", "claude"} else "",
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=100)
            usage_file = Path(workspace) / "usage.json"
            usage_details = read_json(usage_file) if usage_file.exists() else {}
    except subprocess.TimeoutExpired:
        return dict(meta, status="failed", failure="timeout", seconds=round(time.perf_counter() - start, 2))
    except OSError:
        return dict(meta, status="failed", failure="cli-launch-failure")
    elapsed = round(time.perf_counter() - start, 2)
    try:
        output, tokens, reported_model = decode(agent, result.stdout)
    except (json.JSONDecodeError, TypeError, KeyError):
        output = None
    if result.returncode or not output or not output.strip():
        diagnostic = result.stdout + "\n" + result.stderr
        return dict(meta, status="failed", failure=classify(diagnostic),
                    exit_code=result.returncode, seconds=elapsed)
    if agent == "copilot" and usage_details:
        tokens = {name: value for name, value in usage_details.items()
                  if name.lower() in {"models", "usage", "modelusage", "tokencounts"}}
    return dict(meta, status="ok", seconds=elapsed, reported_model=reported_model,
                tokens=tokens, output=output)


def generate(args):
    args.output.mkdir(parents=True, exist_ok=True)
    model = args.model or AGENTS[args.agent][1]
    effort = args.effort or AGENTS[args.agent][2]
    guidance = "\n\n".join(
        (SKILL / name).read_text(encoding="utf-8").rstrip()
        for name in ("SKILL.md", "references/profiles.md")
    )
    digest = hashlib.sha256(guidance.encode()).hexdigest()
    samples = read_json(BENCHMARK / "samples.json")
    jobs = [(sample, condition) for sample in samples for condition in ("A", "B")]
    random.Random(20261204).shuffle(jobs)
    for sample, condition in jobs:
        path = args.output / f'{args.agent}-{sample["id"]}-{condition}.json'
        if path.exists():
            previous = read_json(path)
            if previous.get("status") == "ok":
                if (previous.get("model"), previous.get("effort"), previous.get("guidance_sha256")) != (model, effort, digest):
                    raise SystemExit("Existing output uses different settings. Choose a new directory.")
                continue
        result = run_case(args.agent, sample, condition, model, effort, guidance)
        if result.get("status") != "not-tested":
            result["guidance_sha256"] = digest
        write_json(path, result)
        print(path.name, result["status"], result.get("failure", ""), flush=True)
        if result.get("failure") in {"authentication", "quota-or-rate-limit", "unavailable-model", "cli-not-installed"}:
            break


def blind(args):
    samples = {sample["id"]: sample for sample in read_json(BENCHMARK / "samples.json")}
    records = [read_json(path) for path in sorted(args.raw.glob("*.json"))]
    records = [r for r in records if r["status"] == "ok"]
    random.Random(args.seed).shuffle(records)
    packet, key = [], {}
    for index, record in enumerate(records, 1):
        anonymous_id = f"R{index:02d}"
        sample = samples[record["sample"]]
        packet.append({"id": anonymous_id, "source": sample["input"], "facts": sample["facts"], "rewrite": record["output"]})
        key[anonymous_id] = {field: record[field] for field in ("agent", "sample", "condition")}
    write_json(args.packet, packet)
    write_json(args.key, key)


def score(args):
    key, ratings = read_json(args.key), read_json(args.ratings)
    if key.keys() != ratings.keys():
        raise SystemExit("Ratings must cover each anonymous ID exactly once.")
    rows = {}
    for item, record in key.items():
        values = ratings[item]
        if any(type(values.get(axis)) is not int or not 0 <= values[axis] <= 5 for axis in WEIGHTS):
            raise SystemExit(f"Invalid ratings for {item}.")
        weighted = sum(values[axis] * weight for axis, weight in WEIGHTS.items()) / 5
        group = rows.setdefault(record["agent"], {}).setdefault(record["sample"], {})
        group[record["condition"]] = weighted
    summary = {}
    for agent, groups in sorted(rows.items()):
        pairs = {sample: values for sample, values in sorted(groups.items()) if values.keys() == {"A", "B"}}
        if not pairs:
            continue
        baseline = sum(pair["A"] for pair in pairs.values()) / len(pairs)
        guidance = sum(pair["B"] for pair in pairs.values()) / len(pairs)
        summary[agent] = {"pairs": pairs, "baseline": round(baseline, 2),
                          "skill": round(guidance, 2), "delta": round(guidance - baseline, 2)}
    write_json(args.output, summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="action", required=True)
    run = subcommands.add_parser("run", help="Generate a paired run using verified included usage")
    run.add_argument("agent", choices=AGENTS)
    run.add_argument("output", type=Path)
    run.add_argument("--model")
    run.add_argument("--effort")
    run.add_argument("--confirmed-no-extra-cost", action="store_true", required=True)
    run.set_defaults(handler=generate)
    pack = subcommands.add_parser("blind", help="Prepare a packet and a separate condition key")
    for name in ("raw", "packet", "key"):
        pack.add_argument(name, type=Path)
    pack.add_argument("--seed", type=int, default=97153)
    pack.set_defaults(handler=blind)
    calculate = subcommands.add_parser("score", help="Unblind saved ratings and calculate paired results")
    for name in ("key", "ratings", "output"):
        calculate.add_argument(name, type=Path)
    calculate.set_defaults(handler=score)
    args = parser.parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()
