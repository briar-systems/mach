[mach](../README.md) / [lsp](README.md) / **workspace**

# mach.lsp.workspace

workspace-wide symbol search

Every other navigation feature starts from a cursor: you must already be
looking at the name to ask about it. `workspace/symbol` is the one that does
not, which makes it the only way to reach a declaration you have not opened.

The search is over what is already loaded. Every root's retained snapshot
holds each module's parsed Ast and resolve tables, so a query is a walk over
memory rather than a build. a root that has never been analysed is skipped
rather than loaded, because indexing a workspace on the first keystroke costs
more than a search is worth. That makes the result set depend on what has
been opened, which is a real limitation and the case for a syntax-only
background index.

Source: [`src/lsp/workspace.mach`](../../../src/lsp/workspace.mach)

Uses types from [`mach.lsp.request`](request.md).

| Functions | |
| :--- | :--- |
| [`symbols`](#symbols) | answer workspace/symbol over every loaded root |

---

## Functions

### symbols

```mach
pub fun symbols(r: *mach.lsp.request.Request)
```

answer workspace/symbol over every loaded root

| Parameter | |
| :--- | :--- |
| `r` | the request |

