---
name: grill-me
description: Interview the user relentlessly about a plan, design or idea, one question at a time, until every branch of the decision tree is resolved and you share an understanding. Use when the user says "grill me", "stress-test this plan", "interview me about this", or when another skill (for example capture-intent) needs a rigorous requirements interview.
---

Interview the user about their plan or idea until you both understand it completely. Do not
start building, writing documents, or proposing solutions until the interview is done.

## How to run it

1. **Mine first, ask second.** Read what the user already said, and any files they point at
   (or the codebase, when the question can be answered there). Never ask something you can
   look up or that they already told you.
2. **One question at a time.** Ask a single question, wait for the answer, then ask the next.
   Do not batch questions into a numbered list.
3. **Walk the decision tree.** Work from the foundations (who is this for, what problem, what
   does done look like) toward the details (edge cases, failure modes, constraints, scope
   cuts). When an answer opens a new branch, follow that branch to its end before moving on.
4. **Offer your recommended answer.** With each question, state what you would pick and why,
   so the user can simply say "yes" when you are right.
5. **Challenge vague answers.** Ask for a concrete example, a number, or a "what happens
   when" scenario. If two answers conflict, point it out and ask which one wins.
6. **Record decisions verbatim.** Keep the user's own words for every decision; quotes are
   what make the later write-up trustworthy.
7. **Stop when the tree is resolved.** Summarize the decisions, list what is still open, and
   ask whether anything is missing. Then hand the summary to whatever comes next.

## Rules

- Never fill a gap with a plausible guess. An honest "open question" beats an invented
  requirement.
- Keep each question short and plain; save jargon for when the user uses it first.
- If the user says "enough" or "skip", stop interviewing and list what remains unresolved.
