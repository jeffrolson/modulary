---
description: Audit a project or brief against the Modulary library and recommend which existing modules or packs to reuse, and turn the gaps it finds into contribution opportunities. Trigger whenever the user asks what they can reuse, what already exists for a capability, or what to build a project from, even if they do not name Modulary. Use before building a new project or feature to avoid reinventing capabilities. Output is a fit-gap RECOMMENDATION, not code and not a new module.
argument-hint: "[describe the project or capability, or point at a path]"
allowed-tools: Read, Glob, Grep
---

# modulary:find

Match a project's needs against the library, recommend reusable modules, and turn gaps into contributions.

## What this produces

A ranked fit-gap: which library modules cover the project's needs (reuse), which partially fit (adapt), and which capabilities have no module yet (gap). This verb only recommends. It does not write modules and does not instantiate anything.

## Natural language is fine

This verb is ambient: the user may invoke it with a slash command or simply ask a plain question like "what do I already have for auth?". Treat any such question as a find. No structured input is required.

## Steps

1. Read `${CLAUDE_PLUGIN_ROOT}/sources.json` to resolve the module sources to search. Source paths inside that file resolve relative to the file's own directory. If the variable was not substituted or the file is not there (running on another platform, or developing inside the modulary repo itself), fall back to `sources.json` at the current repository root; if neither exists, ask the user to point at a local clone of the library.
2. Locate available modules (directories containing `MODULE.md`) and packs (directories under `packs/` containing `PACK.md`). Skip any `_template` directory and any module whose frontmatter has `status: deprecated` or a non-empty `superseded_by`. Count what remains so coverage can be reported honestly.
3. Determine the project's needed capabilities from `$ARGUMENTS` (a description, or by scanning a provided path for signals such as routes, models, and config).
4. Map needs to modules. Classify each as Reuse (strong match), Adapt (partial), or Gap (no module). If a single pack covers a large share of the needs, recommend the pack instead of listing its members.
5. Present a table: capability, matched module or pack, match strength, recommended action.

## Turn gaps into contributions

Gaps are the moment a consumer can become a contributor, because a gap is a capability the user is about to build anyway. After the table, if there are any gaps, add one short invitation. Keep it to a few lines, and follow these rules:

- **Name the opportunity, not the absence.** Frame the gap as reusable value the user is about to create regardless: built once, it serves every future project and the next person who hits the same gap.
- **Show momentum honestly.** State coverage, for example "the library covers N capabilities and is missing M your project needs." Never invent numbers; use the counts from step 2.
- **Reciprocity, lightly.** A factual line such as "most Modulary modules began as someone's gap" sets the give-back norm without guilt.
- **Make the next step one command.** Point to `/modulary:new <slug>`, and note that it drafts a stack-agnostic MODULE.md from this project's context, so contributing is review-and-refine, not a blank page.
- **Name the payoff.** The module carries the author's name, and a pull request is the path (see `CONTRIBUTING.md`).
- **Ask once.** A single, well-placed invitation converts better than repeated prompts and respects the user's attention. Do not repeat it, do not nag if the user moves on, and never block the recommendation behind it.

The recommendation is the job. The invitation is a light, genuinely useful nudge that hands over a one-command path, never a sales pitch.

## Examples

- `/modulary:find I'm building a SaaS with team accounts and Stripe billing, what can I reuse?`
- `/modulary:find what do I already have for sending email?`
- `what modules do I have for auth?` (no slash command needed)

## Example close (only when gaps exist)

> The library covers 12 capabilities and is missing 1 that your project needs: **double-opt-in-email**.
>
> You are going to build this anyway. Captured once, it is reusable for every future newsletter project, and for the next person who runs `find` and hits the same gap. Most Modulary modules started exactly this way.
>
> To contribute it, run `/modulary:new double-opt-in-email`. It drafts a stack-agnostic spec from this project's context, so you review and refine rather than start from blank. Then open a PR (see `CONTRIBUTING.md`). The module will carry your name as author.

If there are no gaps, skip the invitation entirely and close by pointing to `/modulary:add` for the strongest matches.
