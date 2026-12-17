"""Tests for ask_external.py. Run from this folder: python3 -I -m unittest discover -s . -p 'test_*.py' -v

Uses a stub `codex` executable on a private PATH and a stub local HTTP server for OpenRouter.
No real network or Codex calls.
"""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ask_external.py")

STUB_CODEX = """#!%(python)s
import json, os, sys
argv = sys.argv[1:]
stdin = sys.stdin.read()
with open(os.environ["STUB_RECORD"], "w") as fh:
    json.dump({"argv": argv, "stdin": stdin, "cwd": os.path.realpath(os.getcwd()),
               "cwd_entries": os.listdir(".")}, fh)
if os.environ.get("STUB_FAIL"):
    print("stub codex error: boom", file=sys.stderr)
    sys.exit(1)
out = argv[argv.index("-o") + 1]
with open(out, "w") as fh:
    fh.write("codex answer")
"""


class Handler(http.server.BaseHTTPRequestHandler):
    seen = []

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        Handler.seen.append({"path": self.path, "auth": self.headers.get("Authorization"),
                             "body": json.loads(body)})
        payload = json.dumps({"choices": [{"message": {"content": "router answer"}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


class BridgeTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.addCleanup(self._tmp.cleanup)
        self.empty_bin = os.path.join(self.tmp, "empty-bin")
        os.mkdir(self.empty_bin)
        self.prompt = self.write("brief.md", "Design a login card.")
        self.out = os.path.join(self.tmp, "answer.md")
        self.caller_cwd = os.path.join(self.tmp, "project")
        os.mkdir(self.caller_cwd)
        self.write("project/app.py", "print('project file')")
        self.set_profile("External models: allowed\n")

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as fh:
            fh.write(text)
        return path

    def set_profile(self, text):
        folder = os.path.join(self.caller_cwd, ".claude")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "app-profile.md")
        if text is None:
            if os.path.exists(path):
                os.remove(path)
        else:
            with open(path, "w") as fh:
                fh.write(text)
        return path

    def stub_codex(self):
        bin_dir = os.path.join(self.tmp, "codex-bin")
        os.mkdir(bin_dir)
        path = os.path.join(bin_dir, "codex")
        with open(path, "w") as fh:
            fh.write(STUB_CODEX % {"python": sys.executable})
        os.chmod(path, 0o755)
        return bin_dir

    def run_bridge(self, path_dir, extra_env=None, extra_args=(), role="ui-designer"):
        env = {"PATH": path_dir, "HOME": self.tmp, "CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "cfg"),
               "TMPDIR": self.tmp, "NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost"}
        env.update(extra_env or {})
        cmd = [sys.executable, "-I", SCRIPT, "--role", role, "--prompt-file", self.prompt,
               "--out", self.out, "--timeout", "30"] + list(extra_args)
        return subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=self.caller_cwd)

    def test_no_profile_exits_6(self):
        self.set_profile(None)
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": os.path.join(self.tmp, "r.json")})
        self.assertEqual(res.returncode, 6, res.stderr)
        self.assertIn("external models not allowed for this project (no profile)", res.stderr)
        self.assertIn("do the work on Claude", res.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "r.json")))

    def test_profile_without_line_exits_6(self):
        self.set_profile("# Profile\n\n> Set `External models: allowed` to opt in.\n")
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": os.path.join(self.tmp, "r.json")})
        self.assertEqual(res.returncode, 6, res.stderr)
        self.assertIn('no "External models:" line', res.stderr)

    def test_profile_off_exits_6(self):
        self.set_profile("External models: off\n")
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": os.path.join(self.tmp, "r.json")})
        self.assertEqual(res.returncode, 6, res.stderr)
        self.assertIn('value "off"', res.stderr)

    def test_profile_other_value_exits_6(self):
        self.set_profile("External models: maybe\n")
        res = self.run_bridge(self.empty_bin)
        self.assertEqual(res.returncode, 6, res.stderr)
        self.assertIn('value "maybe"', res.stderr)

    def test_profile_allowed_is_case_insensitive_and_found_in_parent(self):
        self.set_profile("Stack: x\n  External models:   ALLOWED  \n")
        sub = os.path.join(self.caller_cwd, "src", "deep")
        os.makedirs(sub)
        self.caller_cwd = sub
        res = self.run_bridge(self.empty_bin)
        self.assertEqual(res.returncode, 3, res.stderr)

    def test_profile_option_used_from_cwd_without_profile(self):
        explicit = self.write("elsewhere-profile.md", "External models: allowed\n")
        self.set_profile(None)
        res = self.run_bridge(self.empty_bin, extra_args=["--profile", explicit])
        self.assertEqual(res.returncode, 3, res.stderr)
        self.assertIn("no external provider available", res.stderr)

    def test_profile_option_pointing_to_off_exits_6(self):
        explicit = self.write("elsewhere-profile.md", "External models: off\n")
        res = self.run_bridge(self.empty_bin, extra_args=["--profile", explicit])
        self.assertEqual(res.returncode, 6, res.stderr)

    def test_no_provider_exits_3(self):
        res = self.run_bridge(self.empty_bin)
        self.assertEqual(res.returncode, 3, res.stderr)
        self.assertIn("no external provider available", res.stderr)

    def test_codex_path(self):
        record = os.path.join(self.tmp, "record.json")
        att = self.write("tokens.css", ":root { --brand: #123456; }")
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": record}, ["--attach", att])
        self.assertEqual(res.returncode, 0, res.stderr)
        with open(record) as fh:
            seen = json.load(fh)
        argv = " ".join(seen["argv"])
        self.assertIn("exec -m gpt-6.3-astra", argv)
        self.assertIn("--sandbox read-only", argv)
        self.assertIn("--skip-git-repo-check", argv)
        self.assertIn("--ephemeral", argv)
        self.assertIn("-o " + self.out, argv)
        self.assertEqual(seen["argv"][-1], "-")
        # Codex must run in an empty temp folder, not the caller's project.
        workdir = seen["argv"][seen["argv"].index("-C") + 1]
        self.assertEqual(os.path.realpath(workdir), seen["cwd"])
        self.assertNotEqual(seen["cwd"], os.path.realpath(self.caller_cwd))
        self.assertIn("external-model-", os.path.basename(seen["cwd"]))
        self.assertEqual(seen["cwd_entries"], [])
        self.assertFalse(os.path.exists(workdir), "temp folder should be removed afterward")
        self.assertIn("Design a login card.", seen["stdin"])
        self.assertIn("\n\n--- FILE: tokens.css ---\n:root { --brand: #123456; }", seen["stdin"])
        with open(self.out) as fh:
            self.assertEqual(fh.read(), "codex answer")
        self.assertIn("provider=codex model=gpt-6.3-astra", res.stderr)
        self.assertTrue(os.path.isfile(self.out + ".log"))

    def test_env_override_of_model(self):
        record = os.path.join(self.tmp, "record.json")
        res = self.run_bridge(self.stub_codex(),
                              {"STUB_RECORD": record, "EXTERNAL_MODEL_UI_DESIGNER": "other-model-1"})
        self.assertEqual(res.returncode, 0, res.stderr)
        with open(record) as fh:
            argv = json.load(fh)["argv"]
        self.assertEqual(argv[argv.index("-m") + 1], "other-model-1")
        self.assertIn("model=other-model-1", res.stderr)

    def test_unknown_role_uses_default_entry(self):
        record = os.path.join(self.tmp, "record.json")
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": record}, role="some-new-role")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("model=gpt-6.3-astra", res.stderr)

    def test_openrouter_path(self):
        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        Handler.seen = []
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        env = {"OPENROUTER_API_KEY": "test-key-not-real",
               "OPENROUTER_BASE_URL": "http://127.0.0.1:%d/api/v1" % server.server_address[1]}
        res = self.run_bridge(self.empty_bin, env)
        self.assertEqual(res.returncode, 0, res.stderr)
        with open(self.out) as fh:
            self.assertEqual(fh.read(), "router answer")
        req = Handler.seen[0]
        self.assertEqual(req["path"], "/api/v1/chat/completions")
        self.assertEqual(req["auth"], "Bearer test-key-not-real")
        self.assertEqual(req["body"]["model"], "openai/gpt-6.3-astra")
        self.assertIn("Design a login card.", req["body"]["messages"][0]["content"])
        self.assertNotIn("test-key-not-real", res.stderr)
        self.assertIn("provider=openrouter", res.stderr)

    def test_env_file_attachment_refused(self):
        att = self.write(".env.local", "FOO=bar")
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": os.path.join(self.tmp, "r.json")},
                              ["--attach", att])
        self.assertEqual(res.returncode, 5, res.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "r.json")))

    def test_other_blocked_names_refused(self):
        for name in ("server.pem", "tls.key", "id_rsa", "aws-credentials.json", "my_secrets.txt"):
            att = self.write(name, "x")
            res = self.run_bridge(self.empty_bin, extra_args=["--attach", att])
            self.assertEqual(res.returncode, 5, name + ": " + res.stderr)

    def test_key_like_text_refused(self):
        fake = "sk-" + "a1B2c3D4e5F6g7H8i9"
        self.prompt = self.write("brief.md", "Use this key: " + fake)
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": os.path.join(self.tmp, "r.json")})
        self.assertEqual(res.returncode, 5, res.stderr)
        self.assertNotIn(fake, res.stderr)
        self.assertIn("rule", res.stderr)

    def test_key_like_text_in_attachment_refused(self):
        att = self.write("notes.md", "token ghp_" + "A" * 24)
        res = self.run_bridge(self.empty_bin, extra_args=["--attach", att])
        self.assertEqual(res.returncode, 5, res.stderr)

    def test_codex_failure_exits_4(self):
        res = self.run_bridge(self.stub_codex(),
                              {"STUB_RECORD": os.path.join(self.tmp, "r.json"), "STUB_FAIL": "1"})
        self.assertEqual(res.returncode, 4, res.stderr)
        self.assertIn("stub codex error: boom", res.stderr)

    def test_unreadable_user_models_file_exits_2(self):
        cfg = os.path.join(self.tmp, "cfg")
        os.mkdir(cfg)
        # A user models file that is not a JSON object is a config error.
        with open(os.path.join(cfg, "external-models.json"), "w") as fh:
            fh.write("[1, 2]")
        res = self.run_bridge(self.stub_codex(), {"STUB_RECORD": os.path.join(self.tmp, "r.json")})
        self.assertEqual(res.returncode, 2, res.stderr)

    def test_unknown_role_without_default_exits_2(self):
        skill = os.path.join(self.tmp, "x")
        os.makedirs(os.path.join(skill, "scripts"))
        script = os.path.join(skill, "scripts", "ask_external.py")
        with open(SCRIPT) as src, open(script, "w") as dst:
            dst.write(src.read())
        with open(os.path.join(skill, "models.json"), "w") as fh:
            json.dump({"ui-designer": {"codex": "m1", "openrouter": "m2"}}, fh)
        env = {"PATH": self.stub_codex(), "HOME": self.tmp, "CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "cfg"),
               "STUB_RECORD": os.path.join(self.tmp, "r.json")}
        res = subprocess.run([sys.executable, "-I", script, "--role", "nope", "--prompt-file", self.prompt,
                              "--out", self.out], env=env, capture_output=True, text=True,
                             cwd=self.caller_cwd)
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn("no model configured for role 'nope'", res.stderr)


if __name__ == "__main__":
    unittest.main()
