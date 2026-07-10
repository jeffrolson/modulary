---
description: Enumerate the capability modules and packs available across all configured Modulary sources. Trigger whenever the user wants to browse, inventory, or filter what modules or packs exist, even if they do not name Modulary. Use to see what is available before building. Read-only.
argument-hint: "[optional category or keyword to filter by]"
allowed-tools: Read, Glob, Grep
---

# modulary:list

Inventory the modules and packs available across configured sources.

## What this produces

A catalog of available modules (slug, one-line summary, category, source) and packs (slug, summary, member count), optionally filtered by the term in `$ARGUMENTS`.

## Natural language is fine

This verb is ambient: the user may invoke it with a slash command or simply ask "what's in the catalog?" or "show me what's available for payments". Treat any such question as a list.

## Steps

1. Read `${CLAUDE_PLUGIN_ROOT}/sources.json` to resolve the configured sources. Source paths inside that file resolve relative to the file's own directory. If the variable was not substituted or the file is not there (running on another platform, or developing inside the modulary repo itself), fall back to `sources.json` at the current repository root; if neither exists, ask the user to point at a local clone of the library.
2. For each source, find every directory containing a `MODULE.md` and read its frontmatter (slug, summary, category, tags, version), skipping any `_template` directory and any module whose frontmatter has `status: deprecated` or a non-empty `superseded_by`. Find every directory under `packs/` containing a `PACK.md` (again skipping any `_template` directory) and read its frontmatter and member list.
3. If `$ARGUMENTS` is present, filter to entries whose category, tags, or summary match.
4. Present modules grouped by category and sorted by slug, then a separate packs section.
5. Note the totals and which sources contributed.

## Examples

- `/modulary:list`
- `/modulary:list compliance`
- `what's in the catalog for customer lifecycle?` (no slash command needed)
