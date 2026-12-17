# Example findings

These are sample findings written in the style expected. Use them to calibrate tone, specificity, and the level of "actionable" required.

---

## F-001 · Blocker · onboarding-step-2

**Title:** "Continue" button submits nothing — form has no inputs.

**Category:** missing-input

**Viewport:** desktop

**What happened**
On step 2 of onboarding, the page header reads "Tell us about your organization" and shows a "Continue" button. There are no input fields, no dropdowns, no checkboxes — just the heading, a paragraph of explainer text, and the button. Clicking Continue navigates to step 3 without collecting any data.

**Expected**
Step 2 should contain the organization-info fields the heading promises (name, size, industry, etc.). Either the form was forgotten in this build, or the heading is wrong for this screen.

**Evidence**
![Annotated screenshot](screenshots-annotated/02-onboarding-step-2-desktop.png)

Badge **[1]** marks the empty form area between heading and CTA.

**Suggested fix**
Either render the organization-info form (likely already wired up in `onboarding-step-3` or backend), or change the heading and explainer copy to match what this screen actually does. Confirm intent with the PM before shipping.

---

## F-002 · Major · patient-list

**Title:** No way to add a new patient from the list view.

**Category:** missing-input

**Viewport:** desktop, mobile

**What happened**
The patient list shows a table of existing patients with filter/sort controls but no "Add patient" button, "+" icon, or any other affordance to create a new record. The empty state (when filters return no results) reads "No patients match" with no primary action.

**Expected**
A list view should always offer a way to add to it. Convention: top-right primary button labeled "Add patient" or "+ New". The empty state should also surface this action.

**Evidence**
![Annotated screenshot](screenshots-annotated/05-patient-list-desktop.png)

Badge **[2]** marks the area where the primary CTA is expected (top-right of table header).

**Suggested fix**
Add a primary button "Add patient" in the top-right of the list header. On the empty state, replace "No patients match" with "No patients yet — add your first patient" and place the same button below.

---

## F-003 · Major · signup-form

**Title:** Submitting empty form shows no error — page silently refreshes.

**Category:** validation

**Viewport:** desktop

**What happened**
On the signup form, clicking "Create account" with all fields empty causes the page to refresh and clear focus. No inline errors, no toast, no scroll-to-error. The browser URL doesn't change but the user has no indication what happened.

**Expected**
Required fields should show inline errors ("Email is required", etc.) and focus should jump to the first invalid field. The submit button should be disabled or show a loading state during validation.

**Evidence**
![Annotated screenshot](screenshots-annotated/08-signup-empty-submit-desktop.png)

Badge **[3]** marks the submit button; **[4]** marks where errors should appear.

**Suggested fix**
Add client-side validation on submit: highlight empty required fields in red, show inline error text below each, scroll to and focus the first invalid input. Match the validation pattern used elsewhere in the product if one exists.

---

## F-004 · Minor · mobile-nav

**Title:** Hamburger menu doesn't close when a nav item is tapped.

**Category:** navigation, mobile

**Viewport:** mobile

**What happened**
Open the hamburger menu, tap a nav item — the menu navigates to the new screen but the overlay/drawer stays open, covering the destination content. User must tap the X to dismiss.

**Expected**
Selecting a nav item should close the drawer automatically on navigation.

**Evidence**
![Annotated screenshot](screenshots-annotated/11-mobile-nav-stuck-mobile.png)

Badge **[5]** shows the drawer still open over the destination page.

**Suggested fix**
Add `onClick={() => { navigate(item.href); setDrawerOpen(false); }}` (or equivalent) to each drawer item. Standard mobile-nav pattern.

---

## F-005 · Nit · landing-hero

**Title:** Hero heading uses smart quotes inconsistently with rest of page.

**Category:** copy

**Viewport:** desktop, mobile

**What happened**
Hero h1 reads `It's the simplest way to onboard` with a straight apostrophe, while the rest of the page (testimonials, footer) uses curly apostrophes (`'`).

**Expected**
Consistent typographic style across the site.

**Evidence**
![Annotated screenshot](screenshots-annotated/00-landing-desktop.png)

Badge **[6]** circles the hero apostrophe.

**Suggested fix**
Replace with a curly apostrophe in the hero string, or normalize all copy to straight quotes — pick a house style.

---

## Notes on tone

- Notice the findings name the screen, the action, and the observed result — they don't say "this is bad" or "this needs work."
- Suggested fixes are at the level of "what to change", not "how to implement it in React." Engineering decides the latter.
- Even nits get a screenshot and a badge. The CEO doesn't want to dig.
- F-002 spans desktop and mobile but is one finding because it's the same missing affordance. Two screenshots, one entry.

## Examples: when a finding is actually a question

One of the most common mistakes is filing as a "blocker" something that's actually a question for the builder. Some examples of the right call:

**Example A — Stubbed data**

You see a dropdown with three hardcoded options when production should have hundreds.

- ❌ Bad finding: "F-007 · Blocker · Dropdown has only 3 options instead of full list."
- ✅ Question instead: "Q-007 — Is this dropdown showing seed data, or is the real data source not wired up yet?"

The reason: this might be 100% intentional for a vendor demo. Flagging as a blocker burns trust.

**Example B — Missing flow that might be out of scope**

The patient list has no "Add patient" button, AND the user's CEO told them in Phase 0 that "creation flows aren't in this build."

- ❌ Wrong: F-002 (from above) gets logged as a major finding.
- ✅ Right: skip it as a finding, and instead log: "Q-008 — Confirm: 'Add patient' was out of scope for this build, right? When is it planned?"

Phase 0 context is the difference. Without it, F-002 looks legit.

**Example C — Ambiguous label**

A button says "Process queue" with no further context.

- ✅ Both: log F-014 (minor, copy) suggesting clearer label, AND log Q-014 with `w: "what"` — "What does 'Process queue' actually do? Single-row, batch, state transition? The label is ambiguous."

When a single observation can produce both, do both, and reference each from the other.

## Classifying questions: the 5W call

Every question in `open-questions.json` gets a `w` field — exactly one of `what`, `who`, `why`, `when`, `where`. Quick guide:

- "What does X do?" → **what**
- "What's the difference between X and Y here?" → **what**
- "Who is the target user?" / "Who has admin access?" → **who**
- "Why did you split this into two steps?" → **why**
- "Is X already wired up?" / "When will X be live?" → **when**
- "Where will this be hosted/embedded?" → **where**

If a question feels like two Ws, pick the one that *unlocks the next meeting topic* — the more concrete one usually wins. "Is the email pipeline live?" looks like a *what* question but it's really *when* (when does it become live?), so it goes under When.
