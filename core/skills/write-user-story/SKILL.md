---
name: write-user-story
description: Write structured product/engineering user stories in tracker-ready markdown with User Story, Overview (Why + Description), optional Design/UX Changes, and Acceptance Criteria (Given/When/Then table). Use this skill whenever the user asks to write a user story, ticket, tracker task, Jira-style story, requirements doc, spec, PRD-lite, or wants to turn a feature idea, bug, or improvement request into a structured ticket — even if they don't explicitly say "user story". Also use when the user provides a rough feature description and asks for it to be "formalized", "documented", "made into a ticket", or written "for the team". Output is markdown formatted to paste directly into an issue tracker (Jira, Linear, GitHub Issues and similar).
---

# User Story Writer

Write user stories in a structured ticket format. Output should be paste-ready markdown that produces clean headings, bullets, and tables when pasted into an issue tracker's rich text editor.

## When to use this skill

Trigger this skill whenever the user wants to convert a feature idea, improvement, refactor, or bug into a formal ticket. Common phrasings:

- "Write a user story for…"
- "Create a ticket for…"
- "Help me document this feature"
- "Turn this into a spec / ticket / story"
- "I need acceptance criteria for…"
- They paste a rough description and ask for it to be "structured" or "formalized"

If the request is ambiguous (e.g. just "help me with this feature"), confirm whether they want a full user story or just brainstorming before applying this format.

## Output format

Always produce a single markdown document with the following section order. Skip section 3 (Design / UX Changes) only when the change is purely backend/infrastructure with no UI surface — when in doubt, include it.

```
# [Concise Title — Action-Oriented]

## User Story
As a **[role]**,
I want **[capability]**,
so that **[outcome / business value]**.

## Overview

### Why
[2–5 bullets describing the current problem, pain points, and risks. Bold the key terms so a skimmer catches them.]

[Optional closing sentence summarizing the cumulative risk or impact.]

### Description
[1–2 short paragraphs describing what this ticket changes at a high level. Bold the key behavior changes. Avoid repeating the bullets from "Why" — focus on the solution, not the problem.]

## Design / UX Changes

### 1. [Change Name]
- [Specific, observable change]
- [Specific, observable change]

### 2. [Change Name]
- [Specific, observable change]
- Supported behaviors:
  - [Sub-behavior 1]
  - [Sub-behavior 2]

[…continue numbering for each distinct UX/design concern…]

## Acceptance Criteria

| AC # | Given | When | Then |
|------|-------|------|------|
| **AC1 — [Short Name] (Design #N)** | [Precondition] | [Action / event] | - [Observable outcome 1]<br>- [Observable outcome 2] |
| **AC2 — [Short Name] (Design #N)** | [Precondition] | [Action / event] | - [Observable outcome 1]<br>- [Observable outcome 2] |
```

## Writing rules

### Title
- Start with a short tag in square brackets indicating the area/feature when relevant (e.g. `[Notifications]`, `[Billing]`, `[Customer Intake]`).
- Use an action verb: "Improve", "Add", "Refactor", "Support", "Enable".
- Keep under ~12 words.

### User Story sentence
- Always exactly three lines: role, capability, outcome.
- Bold the role, capability noun, and the "so that" outcome.
- The role is a real user/persona (Admin, Customer, Agent, Billing Manager). Never write "user" if a more specific role exists.
- The "so that" must describe a *business outcome*, not a restated feature. Bad: "so that the form works correctly". Good: "so that phone numbers are correctly owned and easy to manage across multiple Twilio Accounts".

### Why section
- Lead with the *current* state and what's wrong with it. Frame as concrete pain points, not abstract complaints.
- 3–5 bullets is the sweet spot. Each bullet is one short sentence.
- Bold 1–3 key terms per bullet so the section is skimmable.
- Close with a one-line summary of the cumulative risk if the impact isn't obvious from the bullets alone (e.g. "This design increases the risk of misconfiguration and does not scale well…").

### Description section
- Describe the *solution shape*, not implementation details. Reads like a product summary, not a technical design doc.
- Bold the key behavior changes (e.g. **Twilio Account selection is required first**).
- 1–2 short paragraphs. If it grows longer, the content probably belongs in Design / UX Changes instead.

### Design / UX Changes section
- Number each concern (`### 1.`, `### 2.`, …). The numbers will be referenced from Acceptance Criteria.
- Each subsection is a tight cluster of related changes (field placement, validation, locking, list view, etc.).
- Use bullets, not prose. Bullets should describe *observable* behavior — what the admin/user sees or can do — not internal logic.
- When a change has variants or sub-behaviors, nest them under a "Supported behaviors:" or "For example:" parent bullet.
- Use italics (`*…*`) for example helper text or copy strings, exactly as it would appear in the UI.

### Acceptance Criteria table
- Use a markdown table with columns: AC #, Given, When, Then.
- Number each AC: **AC1 — [Short Name] (Design #N)** in the first column. The "(Design #N)" tag links the AC back to the numbered Design section that motivated it.
- "Given" = precondition / state. "When" = action or event. "Then" = observable outcome.
- The "Then" cell often contains multiple bullets — use `<br>- ` to render them as bulleted lines inside the table cell (most trackers respect this).
- Each AC tests *one* behavior. If a "Then" cell has more than ~3 bullets, split into two ACs.
- Cover every numbered Design section with at least one AC. The screenshot example has AC1–AC6 mapping to Design #1–#6.

## Style conventions

- **Bold** for key terms, role names in the user story, and behavior changes in Description. Be deliberate — bolding everything bolds nothing.
- *Italics* only for UI copy strings, helper text, or short example phrases.
- No emojis.
- Prefer short sentences. Engineering docs are skimmed, not read.
- Avoid hedging ("maybe", "perhaps", "we might want to"). Acceptance criteria especially must be definite.
- Use the team's existing vocabulary. If the user mentions "Ring Group", "Twilio Account", "Provider", reuse those exact terms — don't paraphrase to "phone group" or "telecom account".

## Eliciting missing information

A good user story needs: role, capability, outcome, current pain points, desired behavior, and observable success conditions. If the user's request is missing critical pieces, ask before drafting. Use `ask_user_input_v0` for narrow choices (e.g. role, scope), or ask in chat for open-ended ones.

Common gaps to probe:
- **Role**: Who is the actor? (Admin, end user, specific persona)
- **Trigger / current pain**: What's broken or missing today?
- **Scope**: Is this a UX change only, backend only, or both?
- **Edge cases**: What should happen on validation failure, duplicate input, missing data?
- **Locking / immutability**: Can fields be edited after creation?

Don't over-interview. If the user has provided a detailed description (a screenshot, a doc, a long paragraph), draft from what they gave you and ask only about genuinely unclear points.

## Worked example

**User input:** "I want admins to select a Twilio Account first before creating a Ring Group, because right now phone numbers get auto-generated under the wrong account."

**Expected output:** A document like the one in `references/example-ring-groups.md` — title `[Ring Groups] Improve Twilio Account-First Phone Number Generating Flow`, user story with Admin role, Why bullets covering wrong-account creation and limited flexibility, Description explaining the restructured flow, six numbered Design sections (account-first ordering, flexible number handling, helper text, validation, field locking, list view column), and an AC1–AC6 table mapping back to each Design section.

See `references/example-ring-groups.md` for the full reference output.

## Tracker paste behavior

Rich text editors in most trackers render markdown on paste, with some quirks:
- `#`, `##`, `###` headings render correctly.
- Tables render correctly. Use `<br>` inside cells for line breaks; bullets inside cells (`<br>- `) render as plain text with dashes, which is the desired look.
- Nested bullets (2-space indent) work.
- **Bold** and *italics* work.
- Don't use HTML tags other than `<br>` inside table cells — they render literally.

Output the markdown directly in the chat (or in a code block if the user asks) so they can copy-paste it into the tracker.
