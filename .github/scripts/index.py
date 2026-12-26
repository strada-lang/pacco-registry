#!/usr/bin/env python3
"""Write the newest version of every package as JSON: index.py FILE"""
import json
import pathlib
import sys
import tomllib


def key(version):
    return tuple(int(n) for n in version.split("."))


def packages(root):
    out = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        entries = [tomllib.loads(f.read_text("utf-8")) for f in d.glob("*.toml")]
        entries = sorted((e for e in entries if not e.get("yanked")), key=lambda e: key(e["version"]), reverse=True)
        if not entries:
            continue
        fields = ("name", "version", "description", "license", "keywords", "owners", "repo", "modules", "c_code")
        package = {k: entries[0][k] for k in fields}
        package["dependencies"] = entries[0].get("dependencies", {})
        package["versions"] = [e["version"] for e in entries]
        out.append(package)
    return out


if __name__ == "__main__":
    here = pathlib.Path(__file__).resolve().parents[2]
    text = json.dumps({"packages": packages(here / "packages")}, ensure_ascii=False, sort_keys=True)
    pathlib.Path(sys.argv[1]).write_text(text + "\n", "utf-8")
