"""Write mid-eval-report/build-info.tex: which commit this PDF is built from (supervisor review, 5 Dec, FT009/FT017).

A report cannot contain its own commit, so the build stamps it. main.tex reads the file if it exists and says
"not recorded" otherwise. The file is git-ignored. In GitHub Actions it also names the workflow run.

Run before latexmk:  python mid-eval-report/scripts/build_info.py
"""
import os
import subprocess
from pathlib import Path

REPORT = Path(__file__).resolve().parents[1]


def git(*args):
    done = subprocess.run(["git", "-C", str(REPORT), *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def source_line():
    sha = git("rev-parse", "HEAD")
    if sha is None:
        return "not recorded (built outside a git checkout)"
    line = r"commit \texttt{" + sha + "}"
    if git("status", "--porcelain", "--", "."):
        line += r" with uncommitted changes in \path{mid-eval-report/}"
    run, repo = os.environ.get("GITHUB_RUN_ID"), os.environ.get("GITHUB_REPOSITORY")
    if not (run and repo):
        return line + "; built locally"
    preview = " (the pull request's merge preview)" if os.environ.get("GITHUB_EVENT_NAME") == "pull_request" else ""
    url = f"https://github.com/{repo}/actions/runs/{run}"
    return line + preview + rf"; built by the Report workflow, run \href{{{url}}}{{{run}}}, artifact \texttt{{mid-eval-report-pdf}}"


def main():
    line = source_line()
    (REPORT / "build-info.tex").write_text(r"\newcommand{\reportsource}{" + line + "}\n", encoding="utf-8")
    print(line)


if __name__ == "__main__":
    main()
