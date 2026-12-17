# Findings template

Use this exact structure for each finding in `findings.md`. One block per finding, separated by `---`.

```markdown
## F-NNN · [Severity] · [Screen]

**Title:** Short one-line description of the issue.

**Category:** navigation | missing-input | validation | mobile | accessibility | empty-state | state-loss | copy | performance | other

**Viewport:** desktop | mobile

**What happened**
What the user did (or tried to do) and what the product did in response. Stick to observable behavior.

**Expected**
What a reasonable user would expect to happen.

**Evidence**
![Annotated screenshot](screenshots-annotated/NN-screen-viewport.png)

Numbered badge **[N]** in the screenshot.

**Suggested fix**
One or two sentences. Concrete, not "needs design work". Example: "Add a primary CTA button labeled 'Add patient' in the top-right of the list view. On click, open the existing patient-creation modal."

---
```

## Top of findings.md

Open the file with:

```markdown
# Prototype Review — Findings

**URL reviewed:** <url>
**Reviewed:** <YYYY-MM-DD>
**Audience:** <exec-demo-prep | engineering-ticketing>

**Totals:** Blockers: N · Majors: N · Minors: N · Nits: N

## Top blockers

1. F-NNN — Title
2. F-NNN — Title
3. F-NNN — Title

## All findings

(sorted: blockers → majors → minors → nits, then by screen flow order)
```

## Summary.md

`summary.md` is a separate, much shorter file. Template:

```markdown
# Prototype Review — Summary

**URL:** <url> · **Reviewed:** <date>

**Status:** 🟢 Demo-ready / 🟡 Demo-ready with caveats / 🔴 Not demo-ready

**By the numbers**
- N blockers
- N majors
- N minors / nits

**Top three things to fix before the demo**

1. **[Screen] — Title.** One-sentence explanation.
2. **[Screen] — Title.** One-sentence explanation.
3. **[Screen] — Title.** One-sentence explanation.

**What's working well**
A short list of two or three things that genuinely work — anchors the review and prevents "all negative" perception.

**Full findings:** `findings.md`
**Screenshots:** `screenshots-annotated/`
```

Keep summary.md under 300 words. It's for paste-into-Slack consumption.
