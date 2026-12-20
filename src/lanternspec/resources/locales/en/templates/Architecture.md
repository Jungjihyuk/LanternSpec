---
id: CUR-architecture
type: current
status: ${current_status.active}
created: ${today}
updated: ${today}
links: []
template: Architecture
template_version: 1.0.3
based_on: 1.0.3
code: []
checked_commit: ""
---
# 📘 Architecture

> [!abstract] At a glance
> {{The parts of the system and how they flow, in one sentence (required)}}

## Overview
> [!guide]- ✍️ How to write — parts and directions as a diagram
> Draw the screen side (app, web …) and, if any, the server and outside services as boxes, joined by arrows in the direction they talk (Mermaid).
> Too many parts to take in at once: draw them with `lantern diagram new "Whole structure" --kind structure` and show that drawing here.

```mermaid
flowchart LR
  C["{{Client side}}"] --> S["{{Server side · outside services}}"]
```

## Parts
| Part | What it does | Code location | Technology |
|---|---|---|---|
| {{Part}} | {{What it does}} | `{{Path}}` | {{Technology}} |

## Main flows
> [!guide]- ✍️ How to write — only flows across several parts
> Only flows that pass through several parts, such as sign-in or sync. Leave out what happens inside one part.

{{Main flows}}

<!-- lantern:template-only -->
## Changelog
| Version | Date | What changed |
|---|---|---|
| 1.0.0 | 2026-10-27 | Base template |
| 1.0.1 | 2026-11-02 | Clearer writing guides (long ones split into lines, symbols and internal names in words) |
| 1.0.2 | 2026-11-11 | Notes folded, under titles that say what they are |
| 1.0.3 | 2026-12-20 | The guide says how to draw many parts as a diagram |
