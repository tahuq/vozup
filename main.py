"""Drive letter checks for file paths (python, single file, no dependencies)"""
import sys

import re

DRIVE = re.compile(r"^([A-Za-z]):(.*)$", re.S)


def check(items):
    findings = []
    for idx, item in enumerate(items, 1):
        match = DRIVE.match(item)
        if match:
            letter, rest = match.groups()
            if letter.islower():
                findings.append((idx, item, "case", f"drive letter {letter} should be written {letter.upper()}"))
            if rest == "" or rest[0] not in "\\/":
                findings.append((idx, item, "drive-relative", f"relative to the current directory on drive {letter.upper()}, not its root"))
            rest = rest[1:] if rest[:1] in ("\\", "/") else rest
        else:
            rest = item
        if ":" in rest:
            findings.append((idx, item, "colon", "a colon is only valid directly after the drive letter"))
    return findings


def read_items(text: str) -> list[str]:
    items = []
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith(('#',)):
            items.append(line)
    return items


def run(args: list[str]) -> int:
    path = None
    from_stdin = False
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("--from-stdin", "-"):
            from_stdin = True
        elif arg.startswith("-"):
            print(f"vozup: unknown option {arg}", file=sys.stderr)
            return 2
        else:
            path = arg
        i += 1
    try:
        if from_stdin:
            text = sys.stdin.read()
        elif path is not None:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        else:
            print("vozup: give a file or --from-stdin", file=sys.stderr)
            return 2
    except (OSError, UnicodeDecodeError) as exc:
        print(f"vozup: cannot read input: {exc}", file=sys.stderr)
        return 2
    items = read_items(text)
    findings = check(items)
    findings.sort(key=lambda f: (f[0], f[2]))
    if findings:
        for idx, value, kind, message in findings:
            print(f"vozup: path {idx}: [{kind}] {message} ({value})")
    else:
        print(f"vozup: {len(items)} paths ok")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
