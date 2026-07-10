# Modules

This folder is the curated module library. Each module is a directory containing a single `MODULE.md`: a stack-agnostic capability spec.

```
modules/
├── _template/
│   └── MODULE.md      # copy this to start a new module
└── <slug>/
    └── MODULE.md
```

A module describes **one coherent capability** at the concept layer. It says what the capability does and which platform concerns it touches, and it deliberately avoids naming frameworks, languages, databases, or cloud vendors. Those decisions are made later, per project, by `modulary:add`.

To author one, copy `_template/MODULE.md` into a new `modules/<slug>/MODULE.md` and fill every section, or run `modulary:new`. See `../CONTRIBUTING.md` for the full contribution path and the quality bar.

The `find`, `list`, and `add` verbs discover modules through `../sources.json`, not by hard-coded path, so this local folder can later be supplemented or replaced by remote sources without changing any skill. Curated collections of modules for a common purpose live one level up, in `../packs`.
