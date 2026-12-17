# App Profile — <APP NAME>

> Copy this file to `<project>/.claude/app-profile.md` and fill it in. Every global agent in the
> roster reads it as its FIRST action and refuses to guess if it is missing. This file is the RAG
> pack: it does not contain the knowledge, it tells each role exactly where that app's knowledge is.

## External models
External models: off

> `allowed` | `off`. Set `allowed` to let roles such as `ui-designer` draft on an external model
> through the `external-model-bridge` skill. Leave `off` (or omit the line) for projects with
> patient or other confidential data.

## Stack
- **Frontend:** <framework + version, routing, state management>
- **Backend:** <runtime, framework>
- **Database:** <engine, ORM/query layer, migration tool>
- **Tests:** <runner + the exact command>
- **Type-check / lint:** <exact commands>

## Conventions
- <naming, folder layout, import style — anything an agent would otherwise invent>
- <commit message style, branch policy>

## Glossary
| Term | Means |
|---|---|
| <domain word> | <what it actually is in this app — the thing no agent can infer from code> |

## Contract paths
- **API contract (frozen):** `contracts/openapi.yaml`
- **Data model:** `docs/architecture/data-model.md`
- **Design tokens:** `src/styles/tokens.css`
- **Component inventory:** `docs/design/component-inventory.md`
- **Task slices:** `docs/architecture/task-slices.md`

## Retrieval map — what each role reads
Keep these lists SHORT. Their whole purpose is to stop an agent sweeping the repo and burning its
context on files that do not bear on its slice.

| Role | Must read |
|---|---|
| `product-manager` | <prior product briefs and roadmap, research or analytics notes, glossary> |
| `business-analyst` | <glossary, prior PRDs or specs, ticket template> |
| `system-architect` | <existing schema dumps, domain docs, prior ADRs> |
| `ui-designer` | <brand tokens, existing component library, a11y bar> |
| `frontend-engineer` | <framework conventions doc, an exemplar component> |
| `mobile-engineer` | <mobile stack + versions, navigation and state conventions, an exemplar screen> |
| `backend-engineer` | <schema, an exemplar service + its test> |
| `api-engineer` | <auth scheme, error envelope, an exemplar handler> |
| `test-engineer` | <test runner + exact commands, test database setup, an exemplar test per layer> |
| `code-reviewer` | <conventions doc, review checklist, an exemplar of code done right here> |
| `devops-engineer` | <environments + deploy targets, CI config, secret store, runbooks, security baseline> |

## Secrets
Read from `<env file / secret manager>`. Never write a credential into a tracked file.

## Hard constraints
- <anything that must never happen in this app: no writes to table X, no new dependencies, etc.>
