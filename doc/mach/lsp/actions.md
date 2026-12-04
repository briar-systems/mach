[mach](../README.md) / [lsp](README.md) / **actions**

# mach.lsp.actions

quick fixes, from the compiler's own fixes rather than its prose

A mach diagnostic carries two forms of the same advice. `help` is the sentence
a person reads in a terminal; `fixes` is that advice as spans and replacement
text. This binds to the second.

The distinction is the whole reason this module waited. Building quick fixes
from `help` would mean pattern-matching the compiler's English and rebuilding
the edit from it, which couples the editor to diagnostic WORDING - every
rephrasing upstream silently breaking a fix here, with no compile error and no
test to catch it. briar-systems/mach#3023 added the structured form for
exactly that reason.

A fix's edits apply together or not at all: wrapping an expression in a cast
needs `(` before it and `)::T` after, and applying half produces source that
does not parse. So one `Fix` becomes one `CodeAction` carrying all of its
edits, and alternatives - cast the value versus change the declared type - are
separate actions, because those are a choice a person makes.

Source: [`src/lsp/actions.mach`](../../../src/lsp/actions.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.project`](project.md).

| Functions | |
| :--- | :--- |
| [`code_actions`](#code_actions) | answer textDocument/codeAction for the requested range |

---

## Functions

### code_actions

```mach
pub fun code_actions(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator,
    docs: *mach.lsp.documents.Store, req_id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/codeAction for the requested range

Reads the retained snapshot's diagnostics; requesting actions analyses nothing
and publishes nothing, which is the invariant #142 established for this
server - what the editor shows must not depend on what was asked for.

