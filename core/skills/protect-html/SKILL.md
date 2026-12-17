---
name: protect-html
description: >
  Password-protect a finished HTML file with real client-side encryption — the page content is AES-256-GCM encrypted and only decrypts in the browser when the correct password is entered, so the file stays a single self-contained .html that can be emailed or hosted anywhere yet reveals nothing without the password. Use this skill whenever the user wants to "password protect" / "lock" / "add a password to" / "make private" an HTML file, deck, report, workflow doc, or slide. ALSO: whenever you generate ANY HTML deliverable for the user, proactively ASK whether it needs a password before handing it over — if yes, get the password (shared out-of-band) and apply this skill. Trigger on "password protect this", "lock this file", "add a password", "make this private/confidential", "gate this behind a password", or after building any HTML when protection might matter.
---

# Protect HTML (client-side password gate)

Wrap a finished HTML file in a password gate. The original markup is **AES-256-GCM encrypted**; a tiny **Web Crypto** gate page derives the key from the password (PBKDF2-SHA256, 250k iterations, random salt) and decrypts **in the browser**. Only ciphertext ships, so the file is safe to email or host on Vercel and still reveals nothing without the password. This is the same approach as the StatiCrypt tool — re-implemented dependency-free so the output stays a single self-contained file.

## Always ask first
Whenever you produce an HTML deliverable for the user (a deck, report, workflow doc, evidence page, etc.), **ask: "Does this file need a password?"** before delivering. If yes, ask the user to give you the password (they share it out-of-band — never put it in the same email/message as the file), then apply this skill.

## How to apply
Node (v18+) is required at build time; the gate itself needs no dependencies.

```
node ~/.claude/skills/protect-html/encrypt.mjs <input.html> "<password>" <output.html> ~/.claude/skills/protect-html/gate-template.html
```

- `<input.html>` — the finished, fully-built HTML file (do all content work first; protection is the LAST step).
- `<password>` — the password the user gave you (quote it; it never appears in the output, only a PBKDF2-derived check).
- `<output.html>` — where to write the gated file. To replace in place, write to a temp path then move over the original.
- The gate template path is the 4th arg.

The script prints the output size and confirms. **Verify**: `grep` a known phrase from the original in the output — it must be **absent** (only ciphertext should remain).

## What the reader experiences
A clean lock screen ("This document is protected — enter the password to view"). Correct password → the original page renders with all its own scripts running (the gate uses `document.write` of the decrypted HTML). Wrong password → AES-GCM auth fails → "Incorrect password" with no content leaked.

## Optional polish
- Brand-tint the gate by editing the gradient/colors in `gate-template.html` (default is a neutral medical-blue). You can also drop a brand favicon `<link>` into the gate `<head>` — do this so the browser tab shows the brand mark on the lock screen too (the deck's own favicon lives inside the encrypted payload and only appears after unlock).
- The gate `<title>` is deliberately generic ("Protected · enter password") so it doesn't leak what's inside.

## Password-manager saveable (default) & passkeys
- **Saveable by default.** The gate form has **no `autocomplete="off"`**, a **named** password input (`name="password"` + `autocomplete="current-password"`), and an **off-screen username** field (`autocomplete="username"`). That combination is what makes Chrome / iCloud Keychain / 1Password offer to **save** the password and **autofill** it next time. Never re-add `autocomplete="off"` — it silently blocks the save prompt. Optionally set the off-screen username `value` to something document-specific (e.g. the file name) so managers key it distinctly.
- **Passkeys — set expectations honestly.** A **portable, emailed `file://` HTML cannot use passkeys.** WebAuthn requires a served **HTTPS origin (an `rpId` domain)** and a **user-created credential** — you can't pre-encrypt content against a passkey the recipient hasn't enrolled, and `file://` has no origin. So for a self-contained file the realistic answer is a **password-manager-friendly password gate** (above): a manager can store it behind the user's device biometrics/passkey unlock, which is the practical "passkey-like" experience.
  - If genuine **passkey / biometric / SSO** unlock is required, don't do it in the file — **host it and gate the URL**: **Vercel Deployment Protection** (password or SSO), **Cloudflare Access** (passkeys/SSO + revocation + audit), or Basic Auth. These protect the hosted URL and are the correct tool for real PHI.
  - Advanced (hosted only): the WebAuthn **PRF extension** can derive a symmetric key from a passkey for client-side decryption on an HTTPS domain, but it needs a per-recipient enrollment step and still won't work on emailed files — treat as a bespoke build, not the default.

## Security reality — set expectations honestly
- **This is real protection for a portable file** (content is genuinely encrypted), but its strength = the **password's** strength. Because an attacker who has the file can brute-force offline, **use a long passphrase**; PBKDF2 slows guessing but does not rescue a weak password.
- **One shared password. No revocation, no expiry, no per-recipient access, no audit log.** If the password leaks, re-encrypt the original with a new one. Once a legitimate viewer unlocks it, they can re-save the plaintext.
- **Share the password out-of-band** (different channel than the file).
- **Escalate to server-side protection** for anything genuinely sensitive (real patient data / PHI, anything needing revocation or audit): Vercel Deployment Protection (password or SSO), HTTP Basic Auth via `vercel.json`/middleware, or Cloudflare Access. Those protect the hosted URL (content never sent unauthenticated) — but do **not** protect a raw .html that gets emailed.
- **Never** use a fake gate (JS string compare / hidden `<div>`): the content and password sit in the file and are trivially read via View Source or DevTools.

## Files
- `encrypt.mjs` — Node build-time encryptor (PBKDF2 250k + AES-256-GCM; output = base64 of `salt(16) | iv(12) | ciphertext | tag(16)`).
- `gate-template.html` — the browser gate (Web Crypto decrypt; placeholders `__PAYLOAD__` and `__ITERS__` are filled by `encrypt.mjs`).
