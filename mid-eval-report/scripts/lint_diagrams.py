import re
import sys
from pathlib import Path


def lint(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    problems = []
    is_dot = any(line.strip().split(" ")[0] == "@startdot" for line in lines)
    if not is_dot and not any(line.strip() == "!include style.iuml" for line in lines):
        problems.append("missing !include style.iuml")
    included = set()
    for i, line in enumerate(lines):
        code = line.split("'", 1)[0] if not line.lstrip().startswith("'") else ""
        if re.search(r"\so--|--o\s", code):
            problems.append(f"line {i + 1}: aggregation")
        if re.search(r"\*--|--\*", code):
            if i == 0 or not lines[i - 1].strip().startswith("' composition:"):
                problems.append(f"line {i + 1}: composition without a ' composition: reason")
        if re.match(r"\s*(note|end note)\b", code):
            problems.append(f"line {i + 1}: note")
        if "<<planned" in code:
            problems.append(f"line {i + 1}: planned stereotype")
        m = re.match(r"\s*(\w+)\s*\.\.>\s*(\w+)\s*:\s*<<include>>", code)
        if m:
            included.add((m.group(1), m.group(2)))
    targets = {b for _, b in included}
    if any(a in targets for a, _ in included):
        problems.append("<<include>> chain: an included use case includes another")
    return problems


if __name__ == "__main__":
    failed = False
    for name in sys.argv[1:]:
        for problem in lint(name):
            print(f"{name}: {problem}")
            failed = True
    sys.exit(1 if failed else 0)
