# Per-screen adversarial checklist

Run through this list on every screen visited. Each item is a discrete check; if it fails, record a finding.

## Navigation

- [ ] Browser back button returns to the previous logical screen (not the marketing homepage, not a 404, not the same page).
- [ ] Forward button works after a back action.
- [ ] Breadcrumbs (if present) match the current location and each crumb is clickable.
- [ ] The active nav item is visually marked as active.
- [ ] Clicking the logo returns to the home/dashboard.
- [ ] All links resolve — no 404s, no `href="#"` placeholders, no `javascript:void(0)` dead-ends.
- [ ] External links open appropriately (target/rel attributes set).
- [ ] Deep-linking works — copy the URL, open in a fresh tab, land on the same screen.

## Missing inputs / dead-end screens

- [ ] Every list view has a way to add an item (button, + icon, "New" link).
- [ ] Every detail view has a way to edit or delete the item it shows.
- [ ] Empty states ("No items yet") include a primary action to create the first item.
- [ ] If copy or a header references a feature ("Manage your X"), the management UI is actually present, not a stub.
- [ ] Filters and sorts that exist in the UI actually work (not decorative).
- [ ] Search boxes accept input and return results (or "no results" state).

## Form validation edge cases

For every form, attempt all of:

- [ ] Submit with all fields empty → expect inline errors, not a blank screen or a console error.
- [ ] Submit with one required field missing → error should point to that field specifically.
- [ ] Invalid email format (`not-an-email`) → should be caught client-side.
- [ ] Phone number with letters, with too few/many digits.
- [ ] Very long string (2000 chars) in a text field → no overflow, no crash.
- [ ] Leading/trailing whitespace in name fields → trimmed or preserved consistently.
- [ ] Special characters (`'`, `"`, `<`, `>`, `&`, emoji) — rendered safely, not breaking layout.
- [ ] Submit, then immediately submit again (double-click) → no duplicate records.
- [ ] Required-field indicators (asterisk, "required" label) match what the validation enforces.
- [ ] Success state after valid submit is unambiguous (toast, redirect, confirmation page).
- [ ] Failure state after invalid submit preserves the user's entered data — they shouldn't have to retype.

## Loading / empty / error states

- [ ] Loading spinners eventually resolve. If a state takes >5 seconds, that's a finding.
- [ ] Loading states have actual loading indicators (not just a blank screen).
- [ ] Empty states have helpful copy + a next action, not just "No data".
- [ ] Network error state exists. Test by enabling offline mode via `browser_evaluate` setting `navigator.onLine = false`, or by navigating to a URL that 500s.
- [ ] 404 page is branded and offers a way back to the app.

## Mobile (375×812)

- [ ] No horizontal scrollbar on any screen.
- [ ] Tap targets are ≥44×44px (buttons, links, icons).
- [ ] Mobile nav (hamburger/drawer) opens and closes correctly.
- [ ] Fixed headers/footers don't cover content.
- [ ] Modals are scrollable if they exceed viewport height.
- [ ] Forms are usable: inputs not cut off, keyboard doesn't obscure submit button.
- [ ] Tables that don't fit either scroll horizontally with indication, or transform into a card layout.
- [ ] Font sizes are readable (≥14px body, ≥16px inputs to avoid iOS zoom).

## Accessibility

- [ ] Every `<input>` has an associated `<label>`. Check the snapshot: a textbox with no accessible name is a finding.
- [ ] Heading levels descend in order — no `h1 → h3` skipping.
- [ ] Buttons used for actions are `<button>`, not `<div onclick>`.
- [ ] Links that look like buttons are still semantically links (or vice versa) — and they match user intent.
- [ ] Images have `alt` attributes (decorative images use `alt=""`).
- [ ] Color contrast: primary text ≥4.5:1 against background, large text (18pt+) ≥3:1.
- [ ] Focus is visible on every interactive element when tabbed to.
- [ ] Focus order follows visual order — tabbing shouldn't jump around the page.
- [ ] No focus traps inside modals (Escape closes; Tab cycles within).
- [ ] Form errors are announced (associated with the input via `aria-describedby` or similar).

## State loss / unexpected behavior

- [ ] Refresh mid-flow → form state, scroll position, expanded sections preserved where reasonable.
- [ ] Browser back after submit → returns to a sensible state, doesn't resubmit.
- [ ] Multiple tabs → opening the same app in two tabs doesn't break either.
- [ ] Logout → all sensitive data cleared from view; back button after logout doesn't show authenticated content.
- [ ] Session timeout (if applicable) → gracefully handled with a re-auth prompt, not a silent failure.

## Content & copy

- [ ] No lorem ipsum, no `[placeholder]` text, no `TODO` comments, no `undefined` rendered as text.
- [ ] Dates formatted consistently across screens (don't mix `2026-05-18` and `May 18, 2026` in the same view).
- [ ] Currencies have symbols and consistent decimals.
- [ ] Pluralization is correct ("1 item" vs "2 items", not "1 items").
- [ ] Error messages are user-facing, not stack traces or error codes.
- [ ] Spelling and grammar — at minimum on primary nav, headings, CTAs.

## Performance smoke test

- [ ] Initial page load completes in <5 seconds on the test connection.
- [ ] Interactions (clicks, form submits) respond within 1 second visually (even if the operation continues — there should be feedback).
- [ ] No console errors on page load. Use `browser_evaluate` to read `window.console` history if available, or check the network panel via the snapshot.

## Don't forget

- This is a *prototype*. Some checks won't apply — note them as "N/A" rather than skipping silently.
- Re-read your findings before writing the report. Merge duplicates. If two findings have the same root cause, link them.
