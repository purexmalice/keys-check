#!/usr/bin/env python3
"""Keys check scanner. Read only. Never prints a full key: it shows the first 4 characters and the length.

usage: python3 scan.py [PROJECT_FOLDER] [--no-history] [--max-commits N] [--json]
"""
import argparse, hashlib, json, os, re, subprocess, sys

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", ".cache", "vendor"}
MAX_BYTES = 1_000_000

# (kind, regex). Group 1, if present, is the secret; otherwise the whole match is.
PATTERNS = [
    ("OpenAI-style key", re.compile(r"\b(sk-(?:proj-|svcacct-)?[A-Za-z0-9_\-]{32,})")),
    ("Anthropic key", re.compile(r"\b(sk-ant-[A-Za-z0-9_\-]{24,})")),
    ("Google API key", re.compile(r"\b(AIza[0-9A-Za-z_\-]{35})\b")),
    ("AWS access key id", re.compile(r"\b((?:AKIA|ASIA)[0-9A-Z]{16})\b")),
    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,})\b")),
    ("Slack token", re.compile(r"\b(xox[abprs]-[A-Za-z0-9-]{10,})\b")),
    ("Shopify token", re.compile(r"\b(shp(?:at|ss|ca|pa)_[a-f0-9]{32})\b")),
    ("Stripe key", re.compile(r"\b((?:sk|rk)_live_[A-Za-z0-9]{16,})\b")),
    ("Private key block", re.compile(r"(-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----)")),
    ("Key set in a file", re.compile(
        r"""(?i)(?:api[_-]?key|secret|token|passwd|password|private[_-]?key)["']?\s*[:=]\s*["']([A-Za-z0-9_\-+/=.]{20,})["']""")),
]
ENV_LINE = re.compile(r"""^\s*(?:export\s+)?[A-Za-z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD|PASSWD)[A-Za-z0-9_]*\s*=\s*["']?([^\s"'#]{16,})""")
PLACEHOLDER = re.compile(r"(?i)(your|example|placeholder|changeme|change_me|xxxx|\.\.\.|<|>|\$\{|\{\{|redacted|dummy|sample|todo)")


def redact(secret):
    return f"{secret[:4]}... ({len(secret)} characters)"


def fingerprint(secret):
    return hashlib.sha256(secret.encode()).hexdigest()[:16]


def find_secrets(line, in_env_file=False):
    """Yield (kind, secret) for each key-shaped thing in one line."""
    seen = set()
    for kind, rx in PATTERNS:
        for m in rx.finditer(line):
            s = m.group(1) if m.groups() else m.group(0)
            if s in seen or PLACEHOLDER.search(s):
                continue
            seen.add(s)
            yield kind, s
    if in_env_file:
        m = ENV_LINE.match(line)
        if m and m.group(1) not in seen and not PLACEHOLDER.search(m.group(1)):
            yield "Key in an env file", m.group(1)


def is_env_name(name):
    base = os.path.basename(name)
    return (base == ".env" or base.startswith(".env.") or base.endswith(".env")) and not base.endswith((".example", ".sample", ".template"))


def scan_files(root):
    hits = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            try:
                if os.path.islink(p) or os.path.getsize(p) > MAX_BYTES:
                    continue
                with open(p, "rb") as f:
                    raw = f.read()
            except OSError:
                continue
            if b"\0" in raw[:4096]:
                continue
            text = raw.decode("utf-8", "replace")
            env = is_env_name(fn)
            for n, line in enumerate(text.splitlines(), 1):
                for kind, s in find_secrets(line, env):
                    hits.append({"where": "files", "kind": kind, "file": rel, "line": n,
                                 "shown": redact(s), "_fp": fingerprint(s)})
    return hits


def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, errors="replace")


def scan_history(root, max_commits):
    hits = []
    p = subprocess.Popen(["git", "-C", root, "log", "--all", "-p", "-U0", "--no-color", "--no-ext-diff",
                          f"--max-count={max_commits}", "--format=@@COMMIT %h"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")
    commit, fname = "", ""
    for line in p.stdout:
        if line.startswith("@@COMMIT "):
            commit = line.split()[1]
        elif line.startswith("+++ "):
            fname = line[4:].strip()
            fname = fname[2:] if fname.startswith("b/") else fname
        elif line.startswith("+") and not line.startswith("+++"):
            for kind, s in find_secrets(line[1:], is_env_name(fname)):
                hits.append({"where": "history", "kind": kind, "file": fname, "commit": commit,
                             "shown": redact(s), "_fp": fingerprint(s)})
    p.wait()
    return hits


def checks(root):
    out = {"is_git_repo": False, "env_in_gitignore": None, "tracked_env_files": []}
    r = git(root, "rev-parse", "--is-inside-work-tree")
    if r.returncode != 0:
        return out
    out["is_git_repo"] = True
    gi = os.path.join(root, ".gitignore")
    if os.path.exists(gi):
        with open(gi, errors="replace") as f:
            lines = {l.strip() for l in f}
        out["env_in_gitignore"] = bool(lines & {".env", ".env*", "*.env", "/.env"})
    else:
        out["env_in_gitignore"] = False
    for name in git(root, "ls-files").stdout.splitlines():
        if is_env_name(name):
            out["tracked_env_files"].append(name)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", default=".")
    ap.add_argument("--no-history", action="store_true")
    ap.add_argument("--max-commits", type=int, default=3000)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.folder)
    if not os.path.isdir(root):
        print(f"Not a folder: {a.folder}", file=sys.stderr)
        return 2
    now = scan_files(root)
    now_fps = {h["_fp"] for h in now}
    c = checks(root)
    old = []
    if c["is_git_repo"] and not a.no_history:
        seen = set()
        for h in scan_history(root, a.max_commits):
            key = (h["_fp"], h["file"])
            if key in seen:
                continue
            seen.add(key)
            h["still_in_files"] = h["_fp"] in now_fps
            if not h["still_in_files"]:
                old.append(h)
    for h in now + old:
        h.pop("_fp", None)
    result = {"folder": root, "in_files": now, "only_in_history": old, "checks": c}
    if a.json:
        print(json.dumps(result, indent=2))
        return 0
    print(f"Keys check: {root}")
    print(f"\nStill in your files: {len(now)}")
    for h in now:
        print(f"  - {h['kind']} in {h['file']}:{h['line']}  {h['shown']}")
    if c["is_git_repo"] and a.no_history:
        print("\nGit history: not checked (--no-history).")
    if c["is_git_repo"] and not a.no_history:
        print(f"\nOnly in git history (deleted from the files, still in the history): {len(old)}")
        for h in old:
            print(f"  - {h['kind']} in {h['file']} (commit {h['commit']})  {h['shown']}")
    if c["is_git_repo"]:
        print("\nChecks:")
        print("  - .env is in .gitignore: " + {True: "yes", False: "NO", None: "unknown"}[c["env_in_gitignore"]])
        te = c["tracked_env_files"]
        print("  - .env files tracked by git: " + (", ".join(te) if te else "none"))
    else:
        print("\nNot a git repo, so no history to check.")
    print("\nNo hits doesn't prove a project is clean. It means this scan didn't see a key.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
