---
id: ${id}
type: current
status: ${current_status.active}
created: ${today}
updated: ${today}
links: []
template: Diagram
template_version: 1.0.0
based_on: 1.0.0
diagram: ${kind}
code: []
checked_commit: ""
---
# ${kind_icon} ${name}

> [!abstract] At a glance
> {{The question this drawing answers, and the answer, in one sentence (required)}}

> [!guide]- ✍️ How to write — short words in the drawing, exact ones in the table
> The drawing uses short words; the exact conditions go in the table. Numbers such as `D1` join the two.
> - More than 5 questions in one step: split the step
> - To change the drawing, change the `.excalidraw` file (open it at excalidraw.com, or tell the AI)
> - The `.svg` is made from the `.excalidraw`, so leave it alone

## Drawing
${picture}

Source to edit: ${drawing}

<!-- lantern:if diagram=decision -->
## Decision table
| No. | Exact condition | Yes | No | Code |
|---|---|---|---|---|
| D1 | {{Condition}} | {{R1}} | {{D2}} | `{{Path}}` |

<!-- lantern:endif -->
<!-- lantern:if diagram=structure -->
## Parts table
| No. | Part | What it does | What it takes and gives | Code |
|---|---|---|---|---|
| M1 | {{Part}} | {{What it does}} | {{takes → gives}} | `{{Path}}` |

<!-- lantern:endif -->
<!-- lantern:if diagram=concept -->
## Terms table
| No. | Term | Plain meaning | Where our project uses it |
|---|---|---|---|
| C1 | {{Term}} | {{Plain meaning}} | {{Where}} |

<!-- lantern:endif -->
## Examples
| Case | The way it goes | Result |
|---|---|---|
| {{A case with real values}} | {{The numbers it passes}} | {{Result}} |

## History
| Date | What changed | Work |
|---|---|---|
| ${today} | Made | {{Link to the work}} |

<!-- lantern:template-only -->
## Changelog
| Version | Date | What changed |
|---|---|---|
| 1.0.0 | 2026-12-20 | Base template |
