import argparse
import json
import sys

from .core import lint, load_rules, summarize


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="postlint", description="Lint a social post before you publish it.")
    p.add_argument("file", help="text file with the post, or - for stdin")
    p.add_argument("-p", "--platform", action="append",
                   help="platform to check (repeatable). Default: all in the rules file")
    p.add_argument("--rules", help="path to a custom rules.json")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    try:
        rules = load_rules(a.rules)
        text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
        text = text.rstrip("\n")
        platforms = a.platform or sorted(rules)
        report = {pl: lint(text, pl, rules) for pl in platforms}
    except (OSError, KeyError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({pl: {"result": summarize(f), "findings": [
            {"severity": s, "code": c, "message": m} for s, c, m in f]} for pl, f in report.items()},
            indent=2))
    else:
        for pl, f in report.items():
            print(f"[{pl}] {summarize(f).upper()}")
            for s, c, m in f:
                print(f"  {s:<5} {c}: {m}")
    return 1 if any(summarize(f) == "fail" for f in report.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
