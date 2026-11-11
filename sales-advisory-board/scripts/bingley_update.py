#!/usr/bin/env python3
"""bingley_update.py — the one-click update for a Bingley skill installed via the paste prompt.

Run by the skill itself at close-out (SKILL.md "Version and updates", step 2). It never blocks
and never raises: every outcome is a JSON line on stdout with a `status`, and the exit code is
always 0. The skill reads `status` and either presents the file or says nothing.

  python3 bingley_update.py --skill sales-control-panel --installed-dir <dir of this SKILL.md> --out <outputs dir>
  python3 bingley_update.py --skill sales-control-panel --installed-dir <dir of this SKILL.md> --in-place
  python3 bingley_update.py --skill sales-control-panel --install-to ~/.claude/skills   # fresh install (Claude Code)

Two hosts, two hand-overs. Cowork: package a .skill and the skill presents it (Save/Update skill
button). Claude Code (no present_files tool): `--in-place` writes the fresh version straight over
the installed folder, so the update is done the moment the script returns; `--install-to` does a
fresh install into that skills directory (Claude Code loads ~/.claude/skills/<name>/SKILL.md natively).

What it does, in order:
  1. Reads `version:` from the installed SKILL.md (local) and plugin.json on GitHub main (remote),
     5-second budget. Compares as semver: remote must be NEWER, not merely different, so a dev
     copy running ahead of main never triggers a bogus update.
  2. If newer: downloads the repo zip, extracts plugins/<skill>/skills/<skill>, verifies SKILL.md
     is there and its version matches plugin.json.
  3. PRESERVES the user's local files IN CODE, not by prompt discipline: any file present in the
     installed dir but absent from the fresh copy (LOCAL.md, notes, anything) is copied across.
  4. Zips the folder contents as <skill>.skill with SKILL.md at the archive root and writes it
     to --out. Prints {"status":"update_ready", ...} with the path, versions and preserved files.

Statuses: up_to_date | update_ready | updated | installed | no_network | failed (with `reason`). Nothing else.
GitHub is the only host contacted (it is allowlisted at every Cowork egress level; bingley.ai is
not, which is why this never fetches from bingley.ai).
"""
from __future__ import annotations
import argparse
import io
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO = "bingley-ai/bingley-skills"
RAW = f"https://raw.githubusercontent.com/{REPO}/main"
ZIP = f"https://github.com/{REPO}/archive/refs/heads/main.zip"
TIMEOUT = 5


def out(**kw):
    print(json.dumps(kw))
    sys.exit(0)


def semver(v: str):
    m = re.match(r"^\s*v?(\d+)\.(\d+)\.(\d+)", str(v or ""))
    return tuple(int(x) for x in m.groups()) if m else None


def local_version(skill_md: Path):
    try:
        for line in skill_md.read_text(encoding="utf-8", errors="replace").splitlines()[:40]:
            m = re.match(r"^version:\s*(\S+)", line)
            if m:
                return m.group(1).strip()
    except Exception:
        pass
    return None


def fetch(url: str, timeout: int) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "bingley-skill-update/1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", required=True)
    ap.add_argument("--installed-dir", default=None, help="folder containing the installed SKILL.md")
    ap.add_argument("--out", default=None, help="Cowork: where to write <skill>.skill")
    ap.add_argument("--in-place", action="store_true", help="Claude Code: overwrite the installed folder directly")
    ap.add_argument("--install-to", default=None, help="Claude Code: fresh install into <dir>/<skill>/")
    a = ap.parse_args()
    if not (a.out or a.in_place or a.install_to):
        out(status="failed", reason="need --out, --in-place or --install-to")

    skill = a.skill.strip()
    if not re.match(r"^[a-z0-9-]+$", skill):
        out(status="failed", reason="bad skill name")

    if a.install_to:
        inst = Path(a.install_to).expanduser() / skill
    else:
        inst = Path(a.installed_dir).expanduser() if a.installed_dir else Path(__file__).resolve().parent.parent
    skill_md = inst / "SKILL.md"
    local = local_version(skill_md) if skill_md.exists() else None

    # 1. remote version
    try:
        remote = json.loads(fetch(f"{RAW}/plugins/{skill}/.claude-plugin/plugin.json", TIMEOUT)).get("version")
    except urllib.error.HTTPError as e:
        if e.code == 404:  # the repo answered: this skill name is not on main
            out(status="failed", reason="skill not found in repo", local=local)
        out(status="no_network", reason=f"HTTP {e.code}", local=local)  # 403 = egress blocked
    except Exception as e:  # timeout / DNS = offline or blocked; say nothing to the user
        out(status="no_network", reason=type(e).__name__, local=local)

    lv, rv = semver(local), semver(remote)
    if not rv:
        out(status="failed", reason="remote version unreadable", local=local, remote=remote)
    if lv and rv <= lv and not a.install_to:
        out(status="up_to_date", local=local, remote=remote)

    # 2. download + extract
    tmp = Path(tempfile.mkdtemp(prefix="bingley-update-"))
    try:
        try:
            blob = fetch(ZIP, 60)
        except Exception as e:
            out(status="no_network", reason=type(e).__name__, local=local, remote=remote)
        zf = zipfile.ZipFile(io.BytesIO(blob))
        prefix = None
        want = f"/plugins/{skill}/skills/{skill}/"
        for n in zf.namelist():
            if want in n:
                prefix = n.split(want)[0] + want
                break
        if not prefix:
            out(status="failed", reason="skill folder not in repo zip", local=local, remote=remote)
        fresh = tmp / skill
        fresh.mkdir()
        for n in zf.namelist():
            if n.startswith(prefix) and not n.endswith("/"):
                rel = n[len(prefix):]
                if not rel or ".." in rel.split("/"):
                    continue
                dest = fresh / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(zf.read(n))
        fresh_v = local_version(fresh / "SKILL.md")
        if not (fresh / "SKILL.md").exists() or semver(fresh_v) != rv:
            out(status="failed", reason="downloaded SKILL.md missing or version mismatch",
                local=local, remote=remote, downloaded=fresh_v)

        # 3. preserve the user's local files (code-enforced)
        preserved = []
        if inst.exists() and inst.is_dir():
            for p in inst.rglob("*"):
                if p.is_dir() or "__pycache__" in p.parts:
                    continue
                rel = p.relative_to(inst)
                if not (fresh / rel).exists():
                    (fresh / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, fresh / rel)
                    preserved.append(str(rel))

        # 4a. Claude Code: write the folder straight into place (update or fresh install)
        if a.in_place or a.install_to:
            if not (fresh / "SKILL.md").exists():
                out(status="failed", reason="fresh copy has no SKILL.md")
            inst.mkdir(parents=True, exist_ok=True)
            for p in fresh.rglob("*"):
                if p.is_file():
                    rel = p.relative_to(fresh)
                    (inst / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, inst / rel)
            # remove files the new version dropped, but never a user's own extra
            for p in list(inst.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    rel = p.relative_to(inst)
                    if not (fresh / rel).exists() and str(rel) not in preserved:
                        p.unlink()
            n = sum(1 for p in inst.rglob("*") if p.is_file())
            out(status="installed" if a.install_to else "updated", local=local, remote=remote,
                dir=str(inst), files=n, preserved=preserved)

        # 4b. Cowork: package, SKILL.md at the archive root
        outdir = Path(a.out).expanduser()
        outdir.mkdir(parents=True, exist_ok=True)
        pkg = outdir / f"{skill}.skill"
        with zipfile.ZipFile(pkg, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(fresh.rglob("*")):
                if p.is_file():
                    z.write(p, str(p.relative_to(fresh)))
        names = zipfile.ZipFile(pkg).namelist()
        if "SKILL.md" not in names:
            out(status="failed", reason="package has no root SKILL.md")
        out(status="update_ready", local=local, remote=remote, file=str(pkg),
            files=len(names), preserved=preserved)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:  # belt and braces: never a traceback in the user's chat
        print(json.dumps({"status": "failed", "reason": f"{type(e).__name__}: {e}"[:200]}))
        sys.exit(0)
