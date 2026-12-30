"""Compare versions of the skill on identical prompts, with blinded judging.

    run      write drafts for each arm with an installed agent CLI
    packets  shuffle finished drafts into blinded sets for a judge, human or model
    judge    have an agent CLI judge those sets
    report   unblind the judgments and add the mechanical checks

An arm is "none" (no skill), "working" (the working tree), or any Git ref.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import tempfile
import threading
import time

from checks import check, word_range

BENCHMARK = Path(__file__).resolve().parent
ROOT = BENCHMARK.parent
SKILL = "skills/natural-narration"
AGENTS = {
    "codex": ("codex", "gpt-6.2-sol", "low"),
    "claude": ("claude", "claude-sonnet-5-6", "low"),
    "antigravity": ("agy", "gemini-4-hydrogen-low", "low"),
}
RULES = ("\n\n---\nWork only from this message. Do not use tools, files, the web, or installed skills. "
         "Put the words to be spoken between <script> and </script>. "
         "Anything else you want to tell me goes after that.\n")
FATAL = {
    "quota": ("rate limit", "quota", "usage limit", "out of credits", "hit your limit"),
    "authentication": ("not logged", "sign in", "unauthorized", "not authenticated"),
    "model-unavailable": ("model is not supported", "model not found", "invalid model", "unknown model"),
}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def scenarios(folder=BENCHMARK / "scenarios"):
    found = {}
    for path in sorted(folder.glob("*.md")):
        _, header, prompt = path.read_text(encoding="utf-8").split("---\n", 2)
        found[path.stem] = dict(line.split(": ", 1) for line in header.strip().splitlines())
        found[path.stem]["prompt"] = prompt.strip()
    return found


def guidance(arm, reads=""):
    """Return what an agent would have open: SKILL.md, the profiles, and the references the scenario calls for."""
    if arm == "none":
        return ""
    if arm == "working":
        folder = ROOT / SKILL
        files = {path.relative_to(folder).as_posix(): path.read_text(encoding="utf-8") for path in folder.rglob("*.md")}
    else:
        def git(*args):
            return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True,
                                  text=True, encoding="utf-8").stdout
        names = git("ls-tree", "-r", "--full-tree", "--name-only", arm, SKILL).splitlines()
        files = {name[len(SKILL) + 1:]: git("show", f"{arm}:{name}") for name in names if name.endswith(".md")}
    wanted = ["SKILL.md"] + [f"references/{name}.md" for name in ("profiles", *reads.split(", "))]
    return "\n\n".join(files[name].rstrip() for name in wanted if name in files)


def build_prompt(scenario, text):
    prompt = scenario["prompt"]
    if text:
        prompt += "\n\nUse the following Natural Narration skill guidance for the writing pass.\n\n" + text
    return prompt if scenario.get("bare") else prompt + RULES


def command(agent, exe, model, effort, prompt):
    if agent == "codex":
        # Globally installed copies of the skill would otherwise reach every arm.
        return [exe, "exec", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                "--sandbox", "read-only", "--json", "--model", model, "-c", f'model_reasoning_effort="{effort}"',
                "-c", 'skills.config=[{name="natural-narration",enabled=false}]', "-"]
    if agent == "claude":
        return [exe, "--print", "--output-format", "json", "--model", model, "--effort", effort,
                "--no-session-persistence", "--setting-sources", "project", "--strict-mcp-config",
                "--disable-slash-commands", "--tools", "", "--max-turns", "1", "--max-budget-usd", "0.50"]
    return [exe, "--no-server", "--sandbox", "--model", model, "--effort", effort, "--disable-slash-commands",
            "--output-format=json", "--print-timeout=230s", "--settings", '{"useG1Credits":false}', "-p", prompt]


def environment(agent, home):
    env = {name: value for name, value in os.environ.items()
           if not re.match(r"(OPENAI|ANTHROPIC|GEMINI|GOOGLE|CLAUDE_CODE_USE)_|AGY_ADC|CLAUDECODE$", name)}
    if agent == "antigravity":
        env["HOME"] = env["USERPROFILE"] = str(home)
    return env


def decode(agent, stdout):
    if agent == "codex":
        events = [json.loads(line) for line in stdout.splitlines() if line.startswith("{")]
        messages = [e["item"]["text"] for e in events if e.get("item", {}).get("type") == "agent_message"]
        usage = [e["usage"] for e in events if e.get("type") == "turn.completed"]
        return (messages[-1], usage[-1]) if messages and usage else (None, {})
    result = json.loads(stdout)
    if result.get("is_error") or result.get("status", "SUCCESS") != "SUCCESS":
        return None, {}
    usage = {name: value for name, value in (result.get("usage") or {}).items() if isinstance(value, int)}
    return result.get("result") or result.get("response"), usage


def call(agent, prompt, model, effort):
    exe = shutil.which(AGENTS[agent][0])
    if exe is None:
        return {"status": "failed", "failure": "cli-not-installed"}
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="narration-", ignore_cleanup_errors=True) as folder:
        workspace, home = Path(folder, "work"), Path(folder, "home")
        workspace.mkdir()
        home.mkdir()
        args = command(agent, exe, model, effort, prompt)
        if os.name == "nt" and len(subprocess.list2cmdline(args)) > 32000:
            return {"status": "failed", "failure": "prompt-too-long-for-windows"}
        try:
            result = subprocess.run(args, cwd=workspace, env=environment(agent, home), capture_output=True,
                                    text=True, encoding="utf-8", errors="replace", timeout=240,
                                    input="" if agent == "antigravity" else prompt)
        except subprocess.TimeoutExpired:
            return {"status": "failed", "failure": "timeout"}
    seconds = round(time.perf_counter() - start, 1)
    try:
        output, tokens = decode(agent, result.stdout)
    except (json.JSONDecodeError, KeyError, TypeError):
        output, tokens = None, {}
    if result.returncode or not (output or "").strip():
        log = (result.stdout + result.stderr).lower()
        failure = next((name for name, hints in FATAL.items() if any(hint in log for hint in hints)), "no-output")
        return {"status": "failed", "failure": failure, "seconds": seconds}
    return {"status": "ok", "seconds": seconds, "tokens": tokens, "output": output.strip()}


def in_parallel(jobs, workers):
    """Run jobs side by side. Stop starting new ones once a failure would repeat for all of them."""
    stop = threading.Event()

    def guarded(job):
        if stop.is_set():
            return
        if job() in FATAL:
            stop.set()

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(guarded, jobs))


def approve(count, args):
    """Every run spends the plan's allowance, so start nothing until the caller has agreed to the number."""
    if count > args.max_runs:
        raise SystemExit(f"This needs {count} {args.agent} runs, and each one counts against your plan. "
                         f"Nothing has started. To go ahead, add --max-runs {count}.")


def run(args):
    args.output.mkdir(parents=True, exist_ok=True)
    model, effort = args.model or AGENTS[args.agent][1], args.effort or AGENTS[args.agent][2]
    chosen = {name: s for name, s in scenarios().items()
              if (not args.split or s["split"] in args.split) and (not args.only or name in args.only)}
    texts = {(name, arm): guidance(arm, s.get("reads", "")) for name, s in chosen.items() for arm in args.arm}

    def cell(name, arm, repeat):
        path = args.output / f"{args.agent}-{name}-{arm}-{repeat}.json"
        return path, {"agent": args.agent, "scenario": name, "arm": arm, "repeat": repeat, "model": model, "effort": effort,
                "guidance_sha256": hashlib.sha256(texts[name, arm].encode()).hexdigest()}

    def unfinished(path, meta):
        previous = read_json(path) if path.exists() else {}
        if previous.get("status") != "ok":
            return True
        if any(previous[field] != value for field, value in meta.items()):
            raise SystemExit(f"{path.name} was made with other settings. Choose a new directory.")
        return False

    def job(path, meta):
        prompt = build_prompt(chosen[meta["scenario"]], texts[meta["scenario"], meta["arm"]])
        record = {**meta, **call(args.agent, prompt, model, effort)}
        write_json(path, record)
        print(path.stem, record["status"], record.get("failure", ""), record.get("seconds", ""), flush=True)
        return record.get("failure")

    cells = [cell(*key) for key in itertools.product(chosen, args.arm, range(1, args.repeats + 1))]
    pending = [item for item in cells if unfinished(*item)]
    approve(len(pending), args)
    in_parallel([lambda item=item: job(*item) for item in pending], args.jobs)


def split_output(output):
    """Separate the spoken words from anything the writer said around them."""
    match = re.search(r"<script>(.*?)</script>", output, re.S | re.I)
    if not match:
        return output.strip(), ""
    return match.group(1).strip(), (output[:match.start()] + output[match.end():]).strip()


def drafts(folder):
    return [record for path in sorted(folder.glob("*.json")) if (record := read_json(path))["status"] == "ok"]


def packets(args):
    groups, rng, blinded = {}, random.Random(args.seed), []
    for record in drafts(args.raw):
        groups.setdefault((record["agent"], record["scenario"], record["repeat"]), {})[record["arm"]] = record
    arms = sorted({arm for group in groups.values() for arm in group})
    known = scenarios()
    for (agent, scenario, repeat), group in sorted(groups.items()):
        if set(group) != set(arms):
            print("skipped incomplete set:", agent, scenario, repeat)
            continue
        order = rng.sample(arms, len(arms))
        for sequence in (order, order[::-1]):  # Each draft is judged once from either end.
            labels = dict(zip("XYZWV", sequence))
            blinded.append(({"request": known[scenario]["prompt"],
                             "scripts": {label: split_output(group[arm]["output"])[0] for label, arm in labels.items()}},
                            {"writer": agent, "scenario": scenario, "repeat": repeat, "labels": labels}))
    rng.shuffle(blinded)
    ids = [f"P{index:03d}" for index in range(1, len(blinded) + 1)]
    write_json(args.packets, dict(zip(ids, (packet for packet, _ in blinded))))
    write_json(args.key, dict(zip(ids, (key for _, key in blinded))))
    print(len(ids), "packets")


def parse_judgment(text, labels):
    judgment = json.loads(text[text.index("{"):text.rindex("}") + 1])
    for axis in ("listen", "human"):
        if sorted(itertools.chain(*judgment[axis])) != sorted(labels):
            raise ValueError(f"{axis} must rank every script once")
    for field in ("unsupported", "lost", "worst_line"):
        if set(judgment[field]) != set(labels):
            raise ValueError(f"{field} must cover every script")
    return judgment


def judge(args):
    model, effort = args.model or AGENTS[args.agent][1], args.effort or AGENTS[args.agent][2]
    todo, name = read_json(args.packets), f"{args.agent} {model} {effort}"
    saved = read_json(args.output) if args.output.exists() else {"judge": name, "judgments": {}}
    if saved["judge"] != name:
        raise SystemExit("That file holds another judge's work. Choose a new one.")
    brief, lock = (BENCHMARK / "judge.txt").read_text(encoding="utf-8"), threading.Lock()

    def job(packet_id, packet):
        scripts = "".join(f"\n\nSCRIPT {label}\n{script}" for label, script in packet["scripts"].items())
        record = call(args.agent, f"{brief}\nREQUEST\n{packet['request']}{scripts}\n", model, effort)
        try:
            judgment = parse_judgment(record.get("output", ""), packet["scripts"])
        except (ValueError, KeyError, TypeError) as error:
            print(packet_id, record.get("failure") or f"unusable answer: {error}", flush=True)
            return record.get("failure")
        with lock:
            saved["judgments"][packet_id] = judgment
            write_json(args.output, saved)
        return None

    pending = [item for item in todo.items() if item[0] not in saved["judgments"]
               and (not args.writer or read_json(args.key)[item[0]]["writer"] in args.writer)]
    approve(len(pending), args)
    in_parallel([lambda item=item: job(*item) for item in pending], args.jobs)
    print(len(saved["judgments"]), "judgments saved")


def report(args):
    key, known, table = read_json(args.key), scenarios(), {}
    counts = {"unsupported": {}, "lost": {}}
    for path in args.judgments:
        saved = read_json(path)
        for packet_id, judgment in saved["judgments"].items():
            entry = key[packet_id]
            for axis in ("listen", "human"):
                place = {entry["labels"][label]: rank for rank, tied in enumerate(judgment[axis]) for label in tied}
                for a, b in itertools.combinations(sorted(place, key=arm_order), 2):
                    outcome = "wins" if place[a] < place[b] else "losses" if place[a] > place[b] else "ties"
                    for group in ("all", f"writer: {entry['writer']}", f"judge: {saved['judge']}",
                                  f"scenario: {entry['scenario']}"):
                        row = table.setdefault(axis, {}).setdefault(f"{a} vs {b}", {}).setdefault(
                            group, {"wins": 0, "ties": 0, "losses": 0})
                        row[outcome] += 1
            for field, by_arm in counts.items():
                for label, items in judgment[field].items():
                    by_arm.setdefault(entry["labels"][label], []).append(len(items))
    checks = {}
    for record in drafts(args.raw):
        scenario, (script, _) = known[record["scenario"]], split_output(record["output"])
        found = check(script, word_range(scenario["words"]), scenario.get("tts") == "yes", scenario.get("locked"))
        checks.setdefault(record["arm"], []).append(found)
    summary = {
        "preference": table,
        "per_draft": {field: {arm: round(statistics.mean(values), 2) for arm, values in sorted(by_arm.items())}
                      for field, by_arm in counts.items()},
        "checks": {arm: {
            "drafts": len(rows),
            "in_word_range": sum(row["in_range"] for row in rows),
            "stock_phrases": sum(len(row["stock"]) for row in rows),
            "markup": sum(len(row["markup"]) for row in rows),
            "unspoken_symbols": sum(len(row.get("unspoken", [])) for row in rows),
            "locked_lines_changed": sum(row.get("locked_kept") is False for row in rows),
            "fragment_share": round(sum(row["fragments"] for row in rows) / sum(row["sentences"] for row in rows), 3),
            "longest_sentence": max(row["longest_sentence"] for row in rows),
        } for arm, rows in sorted(checks.items())},
    }
    if args.output:
        write_json(args.output, summary)
    for axis, pairs in table.items():
        for pair, groups in pairs.items():
            for group, row in groups.items():
                if group == "all" or args.verbose:
                    print(f"{axis:7} {pair:24} {group:44} {row['wins']}-{row['ties']}-{row['losses']}")
    print(json.dumps({"per_draft": summary["per_draft"], "checks": summary["checks"]}, indent=1))


def arm_order(arm):
    return {"working": 0, "none": 2}.get(arm, 1), arm


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="action", required=True)
    make = commands.add_parser("run", help="write drafts")
    make.add_argument("agent", choices=AGENTS)
    make.add_argument("output", type=Path)
    make.add_argument("--arm", action="append", required=True)
    make.add_argument("--split", action="append", choices=("dev", "held-out", "v1"))
    make.add_argument("--only", action="append")
    make.add_argument("--repeats", type=int, default=1)
    pack = commands.add_parser("packets", help="blind the drafts")
    for name in ("raw", "packets", "key"):
        pack.add_argument(name, type=Path)
    pack.add_argument("--seed", type=int, default=1628)
    rate = commands.add_parser("judge", help="judge blinded drafts")
    rate.add_argument("agent", choices=AGENTS)
    for name in ("packets", "key", "output"):
        rate.add_argument(name, type=Path)
    rate.add_argument("--writer", action="append", help="only judge drafts by this agent; never shown to the judge")
    for sub in (make, rate):
        sub.add_argument("--model")
        sub.add_argument("--effort")
        sub.add_argument("--jobs", type=int, default=4)
        sub.add_argument("--max-runs", type=int, default=0,
                         help="the most model runs to make; without it, you are only told how many are needed")
        sub.add_argument("--confirmed-no-extra-cost", action="store_true", required=True,
                         help="you have checked that these calls use included quota only")
    total = commands.add_parser("report", help="unblind and summarize")
    for name in ("raw", "key"):
        total.add_argument(name, type=Path)
    total.add_argument("judgments", type=Path, nargs="+")
    total.add_argument("--output", type=Path)
    total.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    {"run": run, "packets": packets, "judge": judge, "report": report}[args.action](args)


if __name__ == "__main__":
    main()
