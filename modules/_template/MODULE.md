---
slug: example-capability
summary: "One sentence describing what this capability does."
category: "Uncategorized"
tags: []
version: 0.1.0
author: Your Name
status: draft
superseded_by: ""
---

# Module: Capability Name

> A Modulary module is a STACK-AGNOSTIC capability spec. It describes what a
> capability does and which platform concerns it touches, never how it is built
> in a specific framework, language, database, or cloud. If a section starts
> naming a product or vendor, generalize it to the concern (a relational store,
> a message queue, object storage, an identity provider) or move it to
> Configuration variables as a decision the consuming project makes.

## What this module provides

The behaviors this module provides, written as outcomes rather than implementations. Group related behaviors under short sub-headings.

- ...
- ...

## Surfaces

- **Public surface:** what an end user sees, if anything.
- **Admin surface:** what an operator or admin sees, if anything.

## Settings

Toggles and configurable behaviors, with sensible defaults.

- ...

## Roles and permissions

Who can do what. Note any new roles this module introduces.

- ...

## Platform interactions

- **Events emitted:** named events other modules can react to.
- **Events consumed:** events from other modules this one listens to.
- **Hard dependencies:** modules that must be present, by slug.
- **Soft dependencies:** modules that improve this one if present, by slug.
- **Shared entities:** the core entities this module owns or references, described conceptually (no schemas).

## Considerations and edge cases

Failure modes, security and privacy concerns, scale considerations, and tricky states. An effort and value estimate (best case, most probable, worst case, confidence) is welcome here.

- ...

## Configuration variables

The named decisions the consuming project must make when instantiating, described as concerns, not products.

- ...

## Out of scope

What this module deliberately does not cover, so a generated build spec does not overreach.

- ...

## Evidence and confidence

How well-proven this capability pattern is, plus any prior art.

- Confidence: low | medium | high
- Notes: ...
