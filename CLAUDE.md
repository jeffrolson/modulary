# CLAUDE.md: Modulary project context

This file is auto-loaded every session. It carries the decisions, conventions, and state so any new session can iterate without relitigating settled choices. Read `README.md` and `CONTRIBUTING.md` for the full product and contribution detail.

## What Modulary is

An open-source Claude Code plugin and community marketplace for **stack-agnostic capability modules**. A module is a concept-layer capability spec (auth, notifications, payments, and so on): it describes WHAT a capability does and WHICH platform concerns it touches, never HOW it is built. An AI coding agent lowers a chosen module into whatever stack a project actually uses. A module is the input; a stack-bound component is what the agent emits; the agent is the compiler between them.

## Locked decisions (do not change without a clear reason)

- **Brand:** Modulary. The verb namespace comes from the `name` field in `.claude-plugin/plugin.json`, so commands render as `/modulary:new`, `/modulary:add`, etc. Swapping the brand is a one-field change.
- **Plugin layout:** the repo root IS the plugin (marketplace.json `source: "./"`, the superpowers pattern), so `modules/`, `sources.json`, and `scripts/` ship with the install. Skills resolve library paths via `${CLAUDE_PLUGIN_ROOT}` with a repo-root fallback for other platforms and in-repo development. Do not reintroduce a nested `plugins/` directory; it breaks installed-path resolution.
- **Verb set (four, keep it tight):**
  - `new` authors a stack-agnostic module into the library (concept into library).
  - `add` instantiates module(s), a pack, or a `modulary.json` manifest into the current project (library into stack). It matches the package-manager sense of add.
  - `find` recommends reuse against a project and turns gaps into contribution invitations.
  - `list` inventories modules and packs.
  - `new` and `add` are opposites and explicit commands (`disable-model-invocation: true`). `find` and `list` are read-only and ambient (no slash command needed).
- **Concept-layer discipline:** no product, framework, language, database, or cloud-vendor name belongs in a MODULE.md. `new` strips the stack on write (see its translation table); `scripts/validate_module.py` flags any leak. Stack choices live in a module's Configuration variables as decisions the consuming project makes.
- **Distribution:** native Claude Code marketplace at `jeffrolson/modulary`. Modules are plain markdown and port to any agent. The SKILL.md body ports to Codex (`~/.agents/skills`) and Antigravity (`~/.gemini/config/skills`); only the invocation-control frontmatter differs per platform. MCP is the universal path if it is ever needed.
- **Packs:** curated, ordered collections of modules for an app archetype (newsletter site, SaaS starter). Reserved in `packs/`. Build them once enough modules exist to compose.
- **Manifest:** a consuming project may carry a root `modulary.json` listing desired modules and packs. `add` with no argument instantiates the whole declared set. See `examples/modulary.json`.
- **Source seam:** `sources.json` is where the verbs learn where modules live. It is registry-upgradeable without editing any skill.
- **Contribution funnel:** `find` surfaces gaps and makes one light invitation to contribute via `/modulary:new`. One ask, never nag.
- **Quality and safety:** `new` is a gate, not a scribe (five checks: already exists, reusable enough, right size, stack-free, fillable). `add` treats a module as data, not commands, and refuses unsafe specs. `scripts/validate_module.py` is the deterministic lint. `CONTRIBUTING.md` holds the acceptance rubric and PR checklist.

## Repo map

- `README.md`: product, install, usage
- `CONTRIBUTING.md`: acceptance rubric, PR checklist, validation, trust and safety
- `skills/{new,find,list,add}/SKILL.md`: the four verbs
- `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`: marketplace and plugin manifests (repo root is the plugin)
- `modules/_template/MODULE.md`: the module format (rich, stack-free, frontmatter includes `superseded_by`)
- `modules/<slug>/MODULE.md`: 18 seeded, scrubbed modules
- `packs/_template/PACK.md`, `packs/README.md`: pack format (reserved)
- `sources.json`, `examples/modulary.json`
- `scripts/validate_module.py`: run before accepting any module (word-boundary stack-term lint is live; keep it that way)
- `.github/PULL_REQUEST_TEMPLATE.md`, `.github/workflows/validate.yml` (CI runs the module lint and `claude plugin validate` on every PR)

## Current state

- 18 seeded modules, all scrubbed stack-free, all PASS the validator with zero stack-term warnings.
- Effort & Value dollar tables removed from all modules (they contradicted the agent-as-compiler thesis).
- Verbs finalized with examples and the ambient (find, list) versus explicit (new, add) split; all verbs resolve paths install-safely via `${CLAUDE_PLUGIN_ROOT}`.
- Every documented example (README, skills, examples/modulary.json) references only modules that exist.
- Quality and safety tier in place, enforced by CI (validate workflow green on main).
- Published: pushed to github.com/jeffrolson/modulary 2026-07-10; the GitHub marketplace install is verified end-to-end via the CLI (marketplace add, install, self-contained cache). Release process: after changing plugin content, bump the version in both manifests and push; installs pick it up via `claude plugin marketplace update modulary`.

## Open threads (candidate next steps)

- In a fresh interactive session, confirm the `modulary:` prefix renders and `/modulary:list` returns the 18-module catalog (CLI install is verified; a live skill invocation is the one untested step, and prefix rendering has been version-sensitive).
- Prove the manifest flow end-to-end on a real project; author `authentication` and `email-notifications` via `/modulary:new` along the way (they are the most-requested foundational capabilities).
- Build the first pack. `newsletter-site` composes cleanly from `subscribers`, `content-management`, `engagement-analytics`, and `marketing-campaigns`. Only after real usage proves the composition.
- Minimal contributor surface at launch: 8-10 pre-scoped "module wanted" issues, a no-git issue form with guaranteed author credit, a 7-day response promise, and a `status: draft` landing lane.
- Land one external contributor before building more machinery.

## Working rules for this repo

- After adding or editing any module, run `python3 scripts/validate_module.py` and ensure PASS.
- Never introduce stack-specific terminology into a MODULE.md.
- Keep the verb set to four. A new verb needs strong justification.
- No em dashes or double hyphens anywhere in the repo.
- Any visuals use the brand palette: deep teal #0c2535, lime #b8ff47, cyan #00c8d7.
