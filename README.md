# Modulary

A community library of **stack-agnostic capability modules** for AI coding agents, plus four verbs to work with them. A module captures a reusable capability (subscriber management, audit logging, an admin dashboard, and the like) at the concept layer. An agent lowers a chosen module into whatever stack your project actually uses.

## The idea

Most projects rebuild the same capabilities from scratch. Modulary stores each capability once, as a spec that says *what* it must do and *which platform concerns* it touches, and deliberately leaves *how* it is built undecided. The "how" is resolved per project, at build time, by the agent.

This is a concept-layer library, not a component library:

| Layer | What it is | Stack-bound? | Who decides the stack |
| --- | --- | --- | --- |
| Capability / concept | What the feature must do | No | The module author |
| **Module** (this library) | A cohesive capability spec | No | The module author |
| Component | A deployable, contracted instance | Yes | The agent, when you `add` it |
| Implementation | Actual code | Yes | The agent |

A module is the input. A component is what comes out the far end. The agent is the compiler between them.

## The four verbs

| Command | Does | Output |
| --- | --- | --- |
| `/modulary:new` | Author a capability as a stack-agnostic module | A library asset (`modules/<slug>/MODULE.md`) |
| `/modulary:find` | Audit a project against the library, recommend reuse | A fit-gap recommendation |
| `/modulary:list` | Inventory available modules and packs | A catalog |
| `/modulary:add` | Add modules to your project by lowering them into your stack | Project build specs (`./docs/specs/<slug>.md`) |

`new` and `add` are opposites. `new` strips the stack out to store a reusable concept (author). `add` puts a stack back in for one project (consume), the way a package manager's `add` brings a dependency into your project.

## How to use it (you just talk)

None of these verbs need a form, flags, or exact names. A verb is a slash command plus a plain sentence: you type the command, describe what you want in natural language, and the verb does the work, asking at most one question if it needs to. You never look up a slug.

`find` and `list` are ambient, so you can skip the slash command and just ask. "What do I already have for sending email?" reaches for `find` on its own. `new` and `add` write files, so they stay explicit commands.

| You want to | You type | What you get |
| --- | --- | --- |
| Capture something you built | `/modulary:new a way to sign in with a magic link` | A reusable module, drafted for you from your project |
| Reuse something | `/modulary:add subscribers, an audit log, and an admin dashboard` | Build specs for each, fitted to your stack |
| See what fits a project | `/modulary:find I'm building a paid newsletter, what can I reuse?` | A reuse recommendation |
| Browse the catalog | `/modulary:list compliance` | Everything in that category |

The names sound heavier than the work:

- **`new` does not mean "write a spec."** You describe the capability in a sentence, or point it at code you already wrote (`/modulary:new turn src/auth into a module`), and it writes the stack-agnostic spec for you. Your job is one sentence and a quick review.
- **`add` does not mean "build it yourself."** You name the capability; it produces the implementation plan against your actual stack.
- **`find` is just "what do I already have for this?"** asked in plain English.
- **You never need exact slugs.** Describe it; the verb resolves the match or asks.

## Adding several at once

`add` accepts more than one thing:

- **Several modules:** `/modulary:add subscribers engagement-analytics audit-log`
- **A pack** (a curated archetype): `/modulary:add <pack-slug>`. Packs are reserved until enough modules exist to compose; see `packs/`.
- **A project manifest:** put a `modulary.json` at your project root listing the modules and packs you want, then run `/modulary:add` with no argument to instantiate them all. This makes a project's module usage declarative and reviewable. See `examples/modulary.json`.

## Modules and packs

A **module** is one capability. A **pack** is a curated, ordered set of modules that stands up a recognizable app archetype (newsletter site, SaaS starter). Modules live in `modules/`, packs in `packs/`. See each folder's README. Packs are reserved and intentionally near-empty until there are enough modules to compose. The library ships with a starter set of seeded modules across categories like compliance, identity and access, content, and customer lifecycle, so `list` and `find` return real results on the first run.

## Install

Modulary is two things: the **modules** (plain markdown specs, readable by any agent) and the **verbs** (skills in the open SKILL.md format, which Claude Code, Codex, and Antigravity all support). The modules work everywhere with zero setup. The verbs install per platform.

### Claude Code

```shell
/plugin marketplace add jeffrolson/modulary
/plugin install modulary@modulary
/reload-plugins
```

Then invoke the namespaced commands: `/modulary:list`, `/modulary:add subscribers`. Confirm they appear with the `modulary:` prefix after install.

### Codex

Codex watches `~/.agents/skills/` (global) and `.agents/skills/` (per project). Clone the repo and place the four skill folders there:

```shell
git clone https://github.com/jeffrolson/modulary
cp -r modulary/skills/* ~/.agents/skills/
```

Restart Codex if the skills do not appear. Invoke as `$new`, `$add`, `$find`, `$list`. To make them explicit-only, set `allow_implicit_invocation: false` in an `agents/openai.yaml` alongside each skill.

### Antigravity

Antigravity watches `~/.gemini/config/skills/` (global) and `.agents/skills/` (per project). Place the skill folders there:

```shell
git clone https://github.com/jeffrolson/modulary
cp -r modulary/skills/* ~/.gemini/config/skills/
```

Invoke via slash commands in the agent panel.

### Portability note

The SKILL.md **body** ports across all three tools unchanged. The one frontmatter field that differs is invocation control: Claude Code uses `disable-model-invocation: true`; on Codex the equivalent lives in `agents/openai.yaml` as `allow_implicit_invocation: false`. Adjust that one field per platform if you want strictly explicit invocation. The `modules/` specs need no adjustment anywhere, since they are plain markdown the agent reads directly.

## How modules are discovered

The `find`, `list`, and `add` verbs read `sources.json` to learn where modules and packs live. Day one that is the local repo. Later you can add remote `github` or `url` sources, or repoint at a hosted registry, without editing any skill. The source list is the seam that lets the library grow from a folder into an ecosystem.

## Contributing

Others can add modules and packs: open a pull request into `modules/` or `packs/`, or publish your own source and propose a `sources.json` entry. See `CONTRIBUTING.md`, including the trust-and-safety expectations, since modules are consumed by an agent that turns them into code.

Quality is enforced at three points: the `new` verb is a gate that refuses narrow, duplicate, or stack-bound modules and strips stack-specific terminology as it writes; `scripts/validate_module.py` lints frontmatter, flags stack terms, and fails on instructions injected into a spec; and every pull request is checked against an acceptance rubric in `CONTRIBUTING.md`.

## License

MIT. See `LICENSE`.
