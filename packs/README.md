# Packs

A pack is a curated, ordered collection of modules that together stand up a recognizable app archetype, for example a newsletter site or a SaaS starter.

```
packs/
├── _template/
│   └── PACK.md
└── <pack-slug>/
    └── PACK.md
```

A module is one capability. A pack is a set of capabilities assembled for a purpose. Adding a pack (`/modulary:add <pack-slug>`) instantiates each member module into the current project, in the pack's declared order, resolving inter-module dependencies.

Packs are contributable the same way modules are. See `../CONTRIBUTING.md`.

This directory is reserved and intentionally near-empty. Build packs once there are enough modules to compose and a real need to apply them as a set, not before.
