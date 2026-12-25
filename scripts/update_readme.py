"""Rebuild the project section of README.md from the owner's public repos.

Runs from .github/workflows/update-readme.yml. Pinned repos are listed first
(in PINNED order), then the most recently pushed public, non-fork repos.
Needs only the standard library and a GITHUB_TOKEN for rate limits.
"""
import json
import os
import re
import urllib.request

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "raahuldhiman-dev")
PINNED = ["mirro", "rag-chatbot", "google-docs-mirror", "stock-price-predictor",
          "voice-ai-assistant", "aws-face-detection-aws-s3"]
MAX_ROWS = 8
SKIP = {OWNER, f"{OWNER}.github.io", "rahuldhiman.github.io", "rahuldhimann",
        "ml-practice", "tannu"}  # profile/site repos and non-engineering repos
START, END = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"


def api(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def main():
    repos = api(f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner&sort=pushed")
    usable = {r["name"]: r for r in repos
              if not r["fork"] and not r["private"] and not r["archived"]
              and r["name"] not in SKIP and r.get("description")}
    order = [n for n in PINNED if n in usable]
    order += [n for n in usable if n not in order]
    rows = []
    for name in order[:MAX_ROWS]:
        r = usable[name]
        lang = r["language"] or "-"
        stars = f" ⭐ {r['stargazers_count']}" if r["stargazers_count"] else ""
        desc = r["description"].replace("|", "\\|")
        rows.append(f"| [**{name}**]({r['html_url']}) | {desc} | {lang}{stars} | {r['pushed_at'][:10]} |")
    block = "\n".join([
        START,
        "## 🆕 Recently updated",
        "",
        "| Project | What it does | Language | Last updated |",
        "|---|---|---|---|",
        *rows,
        "",
        f'<div align="center"><a href="https://github.com/{OWNER}?tab=repositories">'
        '<img src="https://img.shields.io/badge/All%20repositories-0e75b6?style=for-the-badge&logo=github&logoColor=white" alt="All repositories" /></a></div>',
        END,
    ])
    text = open("README.md", encoding="utf-8").read()
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    if new != text:
        open("README.md", "w", encoding="utf-8", newline="\n").write(new)
        print("README updated")
    else:
        print("no change")


if __name__ == "__main__":
    main()
