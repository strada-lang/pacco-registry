#!/usr/bin/env python3
"""Merge the pull request whose head is HEAD_SHA if nobody needs to look at it.

That is: it adds one file, packages/NAME/VERSION.toml, for a package that is
listed already; the version is the newest; repository, owners and modules are
the same as before; no C code is new; and the author is one of the owners the
listed version names. What the file says about the package was verified by the
check workflow before.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def key(version):
    return tuple(int(n) for n in version.split("."))


def reason_to_wait(author, files, text, root):
    """Why a person must look, or None"""
    if len(files) != 1 or files[0]["status"] != "added":
        return "it does more than add one file"
    m = re.fullmatch(r"packages/([a-z0-9]+(?:-[a-z0-9]+)*)/((?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2})\.toml", files[0]["filename"])
    if not m:
        return "the file is not a package file"
    name, version = m.groups()
    old = [tomllib.loads(f.read_text("utf-8")) for f in (root / "packages" / name).glob("*.toml")]
    if not old:
        return "it is a new package"
    last = max(old, key=lambda e: key(e["version"]))
    new = tomllib.loads(text)
    if new.get("name") != name or new.get("version") != version or "yanked" in new:
        return "the file does not fit its name"
    if key(version) <= key(last["version"]):
        return "it is older than the newest version"
    if author.lower() not in [o.lower() for o in last["owners"]]:
        return f"{author} is not an owner of {name}"
    if new.get("repo") != last["repo"]:
        return "the repository is another one"
    if new.get("owners") != last["owners"]:
        return "the owners changed"
    if new.get("c_code") is not False and last["c_code"] is False:
        return "it has C code now"
    if set(new.get("modules", [])) - set(last["modules"]):
        return "it has new modules"
    return None


def main():
    repo, sha = os.environ["REPO"], os.environ["HEAD_SHA"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        sys.exit("no commit")
    pulls = json.loads(gh("api", f"repos/{repo}/pulls?state=open&base=main&per_page=100"))
    pulls = [p for p in pulls if p["head"]["sha"] == sha and not p["draft"]]
    if len(pulls) != 1:
        print(f"{len(pulls)} open pull requests with this commit")
        return
    pull = pulls[0]
    number = str(pull["number"])
    files = json.loads(gh("api", f"repos/{repo}/pulls/{number}/files?per_page=100"))
    text = ""
    if len(files) == 1 and files[0]["status"] == "added":
        text = gh("api", "-H", "Accept: application/vnd.github.raw+json", f"repos/{repo}/git/blobs/{files[0]['sha']}")
    why = reason_to_wait(pull["user"]["login"], files, text, ROOT)
    if why:
        print(f"#{number} waits for a person: {why}")
        return
    # refuses if something was pushed after the check
    gh("pr", "merge", number, "--repo", repo, "--squash", "--match-head-commit", sha)
    print(f"#{number} merged")


if __name__ == "__main__":
    main()
