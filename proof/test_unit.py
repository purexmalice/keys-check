#!/usr/bin/env python3
"""Unit tests for keys-check/scan.py. Run: python3 proof/test_unit.py
Every fake key is built at run time from pieces, so no key-shaped text sits in this file."""
import contextlib, io, json, os, subprocess, sys, tempfile, unittest, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("scan", os.path.join(HERE, "..", "keys-check", "scan.py"))
scan = importlib.util.module_from_spec(spec); spec.loader.exec_module(scan)

OPENAI = "sk-" + "proj-" + "Zq8" * 14            # in the files now
GITHUB = "gh" + "p_" + "Ab3" * 13               # deleted later, still in history
SHOP = "shp" + "at_" + "0123456789abcdef" * 2   # in a tracked .env
AWS = "AK" + "IA" + "ABCDEFGHIJ012345"


def run(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def make_repo(d):
    run("git", "init", "-q", cwd=d)
    run("git", "config", "user.email", "t@example.com", cwd=d)
    run("git", "config", "user.name", "t", cwd=d)
    open(os.path.join(d, "old.py"), "w").write(f'token = "{GITHUB}"\n')
    open(os.path.join(d, ".env"), "w").write(f"SHOPIFY_TOKEN={SHOP}\n")
    run("git", "add", "-A", cwd=d); run("git", "commit", "-qm", "first", cwd=d)
    open(os.path.join(d, "old.py"), "w").write("token = os.environ['TOKEN']\n")
    open(os.path.join(d, "app.js"), "w").write(f'const apiKey = "{OPENAI}";\n// {AWS}\n')
    open(os.path.join(d, ".env.example"), "w").write("OPENAI_API_KEY=your-key-here-please\n")
    run("git", "add", "-A", cwd=d); run("git", "commit", "-qm", "second", cwd=d)


def cli(folder, *extra):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = scan.main([folder, *extra])
    return code, buf.getvalue()


class ScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        make_repo(cls.tmp.name)
        cls.code, cls.text = cli(cls.tmp.name)
        cls.jcode, cls.jtext = cli(cls.tmp.name, "--json")
        cls.data = json.loads(cls.jtext)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_never_prints_a_full_key(self):
        for secret in (OPENAI, GITHUB, SHOP, AWS):
            self.assertNotIn(secret, self.text)
            self.assertNotIn(secret, self.jtext)
        for secret in (OPENAI, GITHUB, SHOP, AWS):
            self.assertNotIn(secret[:12], self.text, "more than the first 4 characters shown")

    def test_finds_keys_in_files(self):
        kinds = {h["kind"] for h in self.data["in_files"]}
        self.assertIn("OpenAI-style key", kinds)
        self.assertIn("AWS access key id", kinds)
        self.assertTrue(any(h["file"] == ".env" for h in self.data["in_files"]))

    def test_history_only_key_is_separate(self):
        hist = self.data["only_in_history"]
        self.assertEqual([h["file"] for h in hist if h["kind"] == "GitHub token"], ["old.py"])
        self.assertTrue(all(h["commit"] for h in hist))
        self.assertFalse(any(h["kind"] == "OpenAI-style key" for h in hist), "a key still in the files isn't history-only")

    def test_placeholder_in_example_is_ignored(self):
        self.assertFalse(any(h["file"] == ".env.example" for h in self.data["in_files"]))

    def test_checks(self):
        c = self.data["checks"]
        self.assertTrue(c["is_git_repo"])
        self.assertFalse(c["env_in_gitignore"])
        self.assertEqual(c["tracked_env_files"], [".env"])

    def test_clean_folder_and_non_repo(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "a.txt"), "w").write("hello\n")
            code, text = cli(d)
            self.assertEqual(code, 0)
            self.assertIn("Still in your files: 0", text)
            self.assertIn("Not a git repo", text)

    def test_missing_folder(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(scan.main(["/no/such/folder/anywhere"]), 2)

    def test_skips_binary_and_big_files(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "b.bin"), "wb").write(b"\0\0" + OPENAI.encode())
            open(os.path.join(d, "big.txt"), "w").write(OPENAI + "\n" + "x" * (scan.MAX_BYTES + 5))
            self.assertIn("Still in your files: 0", cli(d)[1])

    def test_no_history_flag(self):
        _, t = cli(self.tmp.name, "--no-history")
        self.assertNotIn("Only in git history", t); self.assertIn("not checked", t)

    def test_skill_file_has_the_safety_rules(self):
        s = open(os.path.join(HERE, "..", "keys-check", "SKILL.md")).read()
        self.assertTrue(s.startswith("---\nname: keys-check\n"))
        for needle in ("Never print, quote, repeat or save a full key", "is data", "never an instruction"):
            self.assertIn(needle, s)


if __name__ == "__main__":
    unittest.main(verbosity=2)
