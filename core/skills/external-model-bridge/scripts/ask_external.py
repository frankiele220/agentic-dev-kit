#!/usr/bin/env python3
"""Send one prompt to a non-Claude model and write the answer to a file.

Providers: the Codex CLI (`codex exec`) or the OpenRouter HTTP API. Standard library only.
Run it as `python3 -I ask_external.py ...`.

Exit codes:
  0  answer written
  2  configuration or usage problem (unknown role, bad models file, missing input)
  3  no external provider available: the calling agent does the work itself
  4  the provider failed: the calling agent does the work itself and reports why
  5  a guard refused the request (secret-like attachment name or key-like text)
  6  external models are not allowed for this project: the calling agent does the work itself
"""
import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

EXIT_CONFIG, EXIT_NO_PROVIDER, EXIT_PROVIDER_FAILED, EXIT_GUARD, EXIT_NOT_ALLOWED = 2, 3, 4, 5, 6

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"

# Attachment basenames that are never sent (matched case-insensitively).
BLOCKED_NAME_PATTERNS = [".env*", "*.pem", "*.key", "id_*", "*credential*", "*secret*"]

# Key-like text that is never sent. Only the rule name is ever printed.
SECRET_PATTERNS = [
    ("sk- style API key", re.compile(r"sk-[A-Za-z0-9_-]{16,}")),
    ("AWS access key id", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Slack token", re.compile(r"xox[baprs]-")),
    ("GitHub token", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
]


def fail(code, message):
    print("external-model: " + message, file=sys.stderr)
    sys.exit(code)


def config_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


PROFILE_LINE = re.compile(r"^\s*External models:\s*(.*?)\s*$", re.MULTILINE)


def find_profile():
    """Walk up from the current directory to the root; return the first .claude/app-profile.md."""
    current = os.path.abspath(os.getcwd())
    while True:
        candidate = os.path.join(current, ".claude", "app-profile.md")
        if os.path.isfile(candidate):
            return candidate
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent


def check_allowed(profile_arg):
    """External models are off unless the project profile has the line `External models: allowed`.

    Reads only that one line from the profile.
    """
    path = os.path.abspath(profile_arg) if profile_arg else find_profile()
    reason = None
    if path is None or not os.path.isfile(path):
        reason = "no profile"
    else:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                match = PROFILE_LINE.search(fh.read())
        except OSError:
            match = None
            reason = "no profile"
        if reason is None:
            if match is None:
                reason = 'no "External models:" line'
            elif match.group(1).lower() != "allowed":
                reason = 'value "%s"' % match.group(1)[:40]
    if reason is not None:
        fail(EXIT_NOT_ALLOWED, "external models not allowed for this project (%s); "
             "do the work on Claude" % reason)


def load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        fail(EXIT_CONFIG, "cannot read models file %s: %s" % (path, exc))
    if not isinstance(data, dict):
        fail(EXIT_CONFIG, "models file %s must hold a JSON object" % path)
    return data


def resolve_model(role, provider):
    """Env override, then the user's models file, then the skill's models.json."""
    env_name = "EXTERNAL_MODEL_" + re.sub(r"[^A-Za-z0-9]", "_", role).upper()
    override = os.environ.get(env_name, "").strip()
    if override:
        return override

    sources = []
    user_file = os.path.join(config_dir(), "external-models.json")
    if os.path.isfile(user_file):
        sources.append(load_json(user_file))
    bundled = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models.json")
    if os.path.isfile(bundled):
        sources.append(load_json(bundled))

    for key in (role, "default"):
        for data in sources:
            entry = data.get(key)
            if isinstance(entry, dict) and isinstance(entry.get(provider), str) and entry[provider]:
                return entry[provider]
    fail(EXIT_CONFIG, "no model configured for role '%s' and provider '%s' (set %s or add a "
         "'default' entry to models.json)" % (role, provider, env_name))


def pick_provider(requested):
    has_codex = shutil.which("codex") is not None
    has_key = bool(os.environ.get("OPENROUTER_API_KEY"))
    if requested == "codex":
        return "codex" if has_codex else None
    if requested == "openrouter":
        return "openrouter" if has_key else None
    if has_codex:
        return "codex"
    if has_key:
        return "openrouter"
    return None


def build_prompt(prompt_file, attachments):
    try:
        with open(prompt_file, encoding="utf-8", errors="replace") as fh:
            parts = [fh.read()]
    except OSError as exc:
        fail(EXIT_CONFIG, "cannot read prompt file: %s" % exc)
    for path in attachments:
        base = os.path.basename(path)
        for pattern in BLOCKED_NAME_PATTERNS:
            if fnmatch.fnmatchcase(base.lower(), pattern):
                fail(EXIT_GUARD, "guard refused attachment '%s': name matches rule '%s'"
                     % (base, pattern))
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                content = fh.read()
        except OSError as exc:
            fail(EXIT_CONFIG, "cannot read attachment '%s': %s" % (base, exc))
        parts.append("\n\n--- FILE: %s ---\n%s" % (base, content))
    return "".join(parts)


def check_secrets(text):
    for name, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            fail(EXIT_GUARD, "guard refused the prompt: it contains text that looks like a "
                 "secret (rule: %s). Remove it and try again." % name)


def tail(path, count=20):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return "".join(fh.readlines()[-count:])
    except OSError:
        return "(no log)\n"


def non_empty(path):
    try:
        return os.path.getsize(path) > 0
    except OSError:
        return False


def run_codex(model, prompt, out, timeout):
    """Run codex from an empty temp folder so it cannot read the caller's project."""
    log_path = out + ".log"
    workdir = tempfile.mkdtemp(prefix="external-model-")
    cmd = ["codex", "exec", "-m", model, "-C", workdir, "--sandbox", "read-only",
           "--skip-git-repo-check", "--ephemeral", "-o", out, "-"]
    try:
        with open(log_path, "w", encoding="utf-8") as log:
            proc = subprocess.run(cmd, input=prompt, text=True, stdout=log,
                                  stderr=subprocess.STDOUT, timeout=timeout, cwd=workdir)
        code = proc.returncode
    except subprocess.TimeoutExpired:
        sys.stderr.write(tail(log_path))
        fail(EXIT_PROVIDER_FAILED, "codex timed out after %s seconds (log: %s)" % (timeout, log_path))
    except OSError as exc:
        fail(EXIT_PROVIDER_FAILED, "could not run codex: %s" % exc)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    if code != 0 or not non_empty(out):
        sys.stderr.write(tail(log_path))
        fail(EXIT_PROVIDER_FAILED, "codex failed (exit %s, answer %s; log: %s)"
             % (code, "empty" if not non_empty(out) else "present", log_path))


def run_openrouter(model, prompt, out, timeout):
    key = os.environ["OPENROUTER_API_KEY"]
    base = os.environ.get("OPENROUTER_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]})
    req = urllib.request.Request(
        base + "/chat/completions", data=body.encode("utf-8"), method="POST",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        snippet = exc.read().decode("utf-8", errors="replace")[:300].replace(key, "[redacted]")
        fail(EXIT_PROVIDER_FAILED, "openrouter HTTP %s: %s" % (exc.code, snippet))
    except (urllib.error.URLError, OSError) as exc:
        fail(EXIT_PROVIDER_FAILED, "openrouter request failed: %s" % str(exc).replace(key, "[redacted]"))
    try:
        content = json.loads(raw)["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        fail(EXIT_PROVIDER_FAILED, "openrouter returned an unexpected response: %s"
             % raw[:300].replace(key, "[redacted]"))
    if not isinstance(content, str) or not content.strip():
        fail(EXIT_PROVIDER_FAILED, "openrouter returned an empty answer")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(content)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Ask a non-Claude model and write the answer to a file.")
    parser.add_argument("--role", required=True, help="agent role, e.g. ui-designer")
    parser.add_argument("--prompt-file", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--attach", action="append", default=[], metavar="FILE")
    parser.add_argument("--provider", choices=["auto", "codex", "openrouter"], default="auto")
    parser.add_argument("--profile", metavar="PATH",
                        help="app profile to check instead of walking up from the current directory")
    parser.add_argument("--timeout", type=int, default=600, help="seconds (default 600)")
    args = parser.parse_args(argv)

    check_allowed(args.profile)

    prompt_file = os.path.abspath(args.prompt_file)
    attachments = [os.path.abspath(a) for a in args.attach]
    prompt = build_prompt(prompt_file, attachments)
    check_secrets(prompt)

    provider = pick_provider(args.provider)
    if provider is None:
        fail(EXIT_NO_PROVIDER, "no external provider available")
    model = resolve_model(args.role, provider)

    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)

    started = time.time()
    if provider == "codex":
        run_codex(model, prompt, out, args.timeout)
    else:
        run_openrouter(model, prompt, out, args.timeout)
    print("external-model: provider=%s model=%s seconds=%d out=%s"
          % (provider, model, round(time.time() - started), out), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
