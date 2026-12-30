"""Mechanical checks for a script that will be spoken aloud.

They find symptoms worth a second look. They cannot tell whether a script is good.

    python benchmarks/checks.py script.txt --words 410-490 --tts
"""

import argparse
import json
from pathlib import Path
import re
import statistics

WORDS_PER_MINUTE = 150

# Phrases that would fit a script on any subject, grouped by the habit behind them.
STOCK = {
    "announcing": r"here(?:'s| is) (?:the thing|the twist|the kicker|where (?:it|things) gets?)|let that sink in"
                  r"|but that(?:'s| is) not all|let(?:'s| us) dive|deep dive|buckle up|what happened next"
                  r"|little did \w+ know|(?:would |had )?chang(?:e|ed) everything|never be the same",
    "stock opener": r"what if i told you|have you ever wondered|^imagine\b|^picture this|in a world where",
    "false contrast": r"(?:\bnot|n't) (?:just|merely|simply|only)\b"
                      r"|\b(?:it|this|that) (?:was|is)(?: not|n't) [^.?!]{1,60}[.;,\u2014-]+ ?(?:it|this|that)(?:'s| is| was)\b",
    "question and answer": r"\bthe (?:result|answer|problem|reason|catch|solution)\?|\?\s+[a-z']+(?: [a-z']+){0,2}[.!]",
    "told to feel": r"\b(?:remarkabl[ey]|incredibl[ey]|extraordinary|breathtaking|heartbreaking|chilling|haunting"
                    r"|mind-blowing|jaw-dropping|unimaginable|stunning)\b",
    "inflated": r"\btestament to|\btapestry|\bnestled|vast expanse|stood the test of time|against all odds"
                r"|\b(?:powerful|stark|quiet|poignant|humbling|gentle) reminder|\breminder (?:that|of)\b|rest is history",
}
MARKUP = re.compile(r"^\s*(?:#{1,6}\s|[-*]\s|\d+\.\s|\[|\()|\*\*|__|<[^>]+>|\[[^\]]*\]"
                    r"|^\s*(?:narrator|voiceover|vo|host)\b[^:\n]{0,20}:", re.I | re.M)
UNSPOKEN = re.compile(r"\d[\d.,:/-]*\w*|[£$€%&°@=+~/]|\b(?:Dr|St|Rd|Mr|Mrs|vs|approx|est|ext|hrs?|yrs?|No)\.")


def words(text):
    return re.findall(r"[^\W_]+(?:['\u2019.,:-][^\W_]+)*", text)


def sentences(text):
    parts = re.split(r"(?<=[.?!])[\"'\u201d\u2019]?\s+|\n+", text.strip())
    return [part for part in parts if words(part)]


def check(script, target=None, tts=False, locked=None):
    plain = script.replace("\u2019", "'")
    lengths = [len(words(sentence)) for sentence in sentences(script)]
    count = len(words(script))
    stock = [[habit, match.group(0).strip()] for habit, pattern in STOCK.items()
             for match in re.finditer(pattern, plain, re.I | re.M)]
    result = {
        "words": count,
        "minutes": round(count / WORDS_PER_MINUTE, 2),
        "longest_sentence": max(lengths, default=0),
        "fragments": sum(length <= 4 for length in lengths),
        "sentences": len(lengths),
        "spread": round(statistics.pstdev(lengths) / statistics.mean(lengths), 2) if lengths else 0,
        "stock": stock,
        "markup": [match.group(0).strip() for match in MARKUP.finditer(script)],
    }
    if target:
        result["in_range"] = target[0] <= count <= target[1]
    if tts:
        result["unspoken"] = [match.group(0) for match in UNSPOKEN.finditer(script)]
    if locked:
        result["locked_kept"] = locked in script
    return result


def word_range(value):
    low, high = value.split("-")
    return int(low), int(high)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("script", type=Path)
    parser.add_argument("--words", type=word_range, help="target range, for example 410-490")
    parser.add_argument("--tts", action="store_true", help="flag digits, symbols, and abbreviations")
    parser.add_argument("--locked", help="a line that must survive unchanged")
    args = parser.parse_args()
    print(json.dumps(check(args.script.read_text(encoding="utf-8"), args.words, args.tts, args.locked),
                     ensure_ascii=False, indent=2))
