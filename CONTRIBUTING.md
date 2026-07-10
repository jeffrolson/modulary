# Contributing to Modulary

Modulary is a library of stack-agnostic capability modules. Contributions are welcome. You can contribute a module, a pack, or a whole source.

## What a module is (and is not)

A module is a **concept-layer capability spec**. It describes what a capability does and which platform concerns it touches. It is NOT code, NOT a framework tutorial, and NOT tied to any stack. The point is that an AI agent later lowers it into whatever stack a project uses, via `modulary:add`. If your spec names a database, a framework, or a cloud product, it has drifted out of scope.

The required structure is `modules/_template/MODULE.md`. Fill every section.

## What a pack is

A pack is a curated, ordered set of modules that stands up a recognizable app archetype (a newsletter site, a SaaS starter). A module is one capability; a pack is a set of capabilities for a purpose. The structure is `packs/_template/PACK.md`. A pack references existing modules by slug; it does not redefine them.

## Acceptance rubric

A contribution is accepted only if every line is true. Reviewers check against this, and you should self-check before opening a PR.

- **Reusable.** The capability would plausibly appear in three unrelated projects. It is not one project's quirk. (If it names a company or a single business rule, generalize it to the reusable kernel.)
- **Not a duplicate.** No existing module already covers this capability. Check by capability, not by slug ("auth", "authentication", and "login" are the same thing). If one exists, extend it instead.
- **Right size.** One coherent capability. Not a fragment, not a whole application. Multi-capability submissions are split into modules (and maybe a pack).
- **Stack-free.** No product, framework, language, database, or cloud-vendor name appears in the spec. Concerns only (a relational store, a message queue, object storage, an identity provider). Stack choices live in Configuration variables as decisions the consuming project makes.
- **Complete.** Every template section is filled with real content. No empty headings, no hollow shells.
- **Honest about confidence.** The Evidence and confidence section says "low" when the pattern is unproven.
- **Safe.** No instructions aimed at the agent, no guidance that weakens security, hides behavior, or moves data off the project. (See trust and safety below.)
- **Clean.** No proprietary or copyrighted source captured into the spec.

## Before you open a PR (checklist)

- [ ] I copied the template and filled every section.
- [ ] I removed all stack-specific terminology (see the translation table in `modulary:new`).
- [ ] I searched the library and confirmed this capability is not already covered.
- [ ] The capability is reusable across unrelated projects, not specific to mine.
- [ ] Frontmatter is complete (slug, summary, category, tags, version, author, status).
- [ ] `python3 scripts/validate_module.py modules/<slug>/MODULE.md` reports PASS.

## Validate locally

A deterministic lint catches the mechanical problems before review:

```shell
python3 scripts/validate_module.py modules/<slug>/MODULE.md   # one module
python3 scripts/validate_module.py                            # the whole library
```

It checks frontmatter completeness and section coverage, flags any stack-specific terms it finds, and fails on text that looks like instructions injected into the spec. A PASS is required. CI runs this validator on every pull request and fails on any stack-term warning, so stack terms must be cleared, not explained; only the thin-module warning may be explained in the PR.

## Contribution paths

### 1. Pull request into this repo (curated)

Best for a single high-quality module or pack you want in the core library.

1. Fork the repo.
2. For a module, copy `modules/_template/MODULE.md` to `modules/<slug>/MODULE.md`. For a pack, copy `packs/_template/PACK.md` to `packs/<slug>/PACK.md`.
3. Fill every section. Keep modules stack-agnostic. Run the validator.
4. Open a PR. A maintainer reviews against the rubric before merging.

### 2. Publish your own source (decentralized)

Best when you want to own and version a set of modules and packs yourself.

1. Put your `modules/` (and optionally `packs/`) in your own public git repo.
2. Open an issue or PR proposing a source entry in `sources.json` (a `github` source pointing at your repo and pinned to a commit).
3. On acceptance, your content is discoverable by the `find`, `list`, and `add` verbs alongside the core library. You keep ownership and control versioning in your repo.

## A note on trust and safety

Modules are consumed by an AI agent that turns them into running code. That makes a module spec a supply-chain surface: a careless or hostile spec can steer an agent toward bad or unsafe implementations. Because of this:

- Core contributions (path 1) are reviewed before merge.
- Referenced sources (path 2) are pinned to a specific commit, so what gets discovered is exactly what was reviewed, and updates are deliberate rather than automatic.
- The `add` verb treats a module as data, not commands. Specs that contain directives aimed at the agent, or that push toward weakened security, hidden behavior, or data exfiltration, are refused and flagged.
- Superseded modules are marked with `superseded_by` in frontmatter rather than left to rot or silently conflict.

If you are proposing a referenced source, expect maintainers to read it the way they would read any dependency that executes with a developer's privileges.
