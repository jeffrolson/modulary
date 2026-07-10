---
description: Author a new stack-agnostic capability module and write it into the Modulary library, after checking it is reusable, not a duplicate, and free of stack-specific terminology. The user describes the capability in plain language or points at code; you generalize and draft it. Output is a LIBRARY ASSET, not project code. To pull an existing module into a project, use modulary:add instead.
argument-hint: "[describe the capability, or point at code, in plain language]"
disable-model-invocation: true
allowed-tools: Read, Write, Glob, Grep
---

# modulary:new

Author a reusable, stack-agnostic capability module and add it to the library.

`new` is a quality gate, not a scribe. It refuses to write a module that is too narrow, already exists, or stack-bound. Run the checks below BEFORE writing anything.

## Quality gate (run before writing)

1. **Already exists?** Run the equivalent of `modulary:find` for this capability across the sources in `${CLAUDE_PLUGIN_ROOT}/sources.json` (fall back to `sources.json` at the current repository root if the variable was not substituted or the file is not there; if neither exists, ask the user to point at a local clone of the library). Match by capability, not by slug ("authentication", "auth", and "login" are the same thing). If a module already covers it, stop. Offer to extend the existing module, or to capture only the genuinely new variant. Never create a near-duplicate.
2. **Reusable enough?** Would this capability plausibly appear in three unrelated projects? Strip the project specifics and look for a general kernel. If it is a one-off quirk (it names a company or a single business rule), do not capture it as-is; propose the reusable kernel instead (for example "acme-welcome-email" becomes "transactional-email") and confirm.
3. **Right size?** One coherent capability. If it spans several, propose splitting into modules (and possibly a pack). If it is a fragment, fold it into a broader module.
4. **Stack-free?** See "Strip the stack" below. The spec must name concerns, never products.
5. **Fillable?** If the capability cannot meaningfully fill the platform-interactions and edge-case sections, that hollowness is the signal it is too thin to be a module. Say so rather than writing an empty shell.

Only after these pass do you write the file. Briefly tell the user which checks you ran.

## Strip the stack

A module describes WHAT a capability does and WHICH platform concerns it touches, never HOW it is built. When the user or their code uses stack-specific terminology, generalize it to the underlying concept before writing. Never let a product, framework, language, database, or cloud-vendor name into the spec.

Translate, do not transcribe:

| If the user says | Write instead |
| --- | --- |
| Postgres, MySQL, a specific SQL database | a relational store |
| MongoDB, DynamoDB, a specific NoSQL database | a document or key-value store |
| Redis | an in-memory data store |
| Kafka, SQS, a specific broker | a message queue or streaming log |
| S3, R2, GCS | object storage |
| React, Vue, Angular | the UI layer |
| Django, Rails, Express, a specific framework | the application framework |
| Node, Python, a specific runtime | the application runtime |
| Stripe | a payment provider |
| SendGrid, SES | an email delivery provider |
| Auth0, Clerk, Okta | an identity provider |
| AWS, GCP, Cloudflare, a specific cloud | the hosting platform or a serverless platform |
| Splunk, Datadog, CloudWatch | a log analytics or observability backend |

General concepts are fine and encouraged: REST, HTTP, WebSocket, JSON, CSV, OAuth, webhook, cron, pub/sub, queue, cache, object storage. They describe behavior, not a vendor. The test: would the spec still be true on a completely different stack? If a word would have to change, it does not belong in the spec.

If the user insists a stack detail matters, capture it in the "Configuration variables" or "Considerations" section as a named decision the consuming project makes, never as a hard-coded choice inside the capability.

## What this produces

A new `modules/<slug>/MODULE.md` in the current repository, written against the library template, with complete frontmatter (slug, summary, category, tags, version, author, status: draft). Inside the modulary library repo, that IS the library location. Inside any other project, it is a contribution draft: tell the user so, and point them at the submission path (fork `jeffrolson/modulary`, copy the module folder in, open a pull request; see the library's `CONTRIBUTING.md`).

## Steps

1. Run the Quality gate.
2. Read `${CLAUDE_PLUGIN_ROOT}/modules/_template/MODULE.md` for the structure (fall back to `modules/_template/MODULE.md` at the current repository root if the variable was not substituted or the file is not there; if neither exists, ask the user to point at a local clone of the library).
3. Resolve and generalize the capability from `$ARGUMENTS` (read referenced code if pointed at it). Apply "Strip the stack" throughout.
4. Derive a kebab-case slug.
5. Fill every section with stack-free content: behaviors, not implementations.
6. Write to `modules/<slug>/MODULE.md` in the current repository and report the path, the checks you ran, and any stack terms you generalized.
7. Tell the user to lint it before submitting: `python3 scripts/validate_module.py modules/<slug>/MODULE.md` from a clone of the library repo (the script ships with the plugin at `${CLAUDE_PLUGIN_ROOT}/scripts/validate_module.py`), and to fix anything it flags. If the draft was written outside the library repo, restate the pull-request path from "What this produces".

## Natural language is fine

The user gives intent in a sentence or points at code; you do the writing, the generalizing, and the checks. Ask at most one scoping question, only if needed.

## Examples

- `/modulary:new a way to let users sign in with a magic link instead of a password`
- `/modulary:new turn the notification system in src/notify into a reusable module`
- `/modulary:new a double-opt-in email confirmation flow`
