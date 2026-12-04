[mach](../README.md) / [lsp](README.md) / **workspace**

# mach.lsp.workspace

workspace-wide symbol search

Every other navigation feature starts from a cursor: you must already be
looking at the name to ask about it. `workspace/symbol` is the one that does
not, which makes it the only way to reach a declaration you have not opened.

The search is over what is already loaded. Every root's retained snapshot
holds each module's parsed Ast and resolve tables, so a query is a walk over
memory rather than a build; a root that has never been analysed is skipped
rather than loaded, because indexing a workspace on the first keystroke is the
cost #95 was about. That makes the result set depend on what has been opened,
which is a real limitation and the reason a syntax-only background index is
worth considering later.

Source: [`src/lsp/workspace.mach`](../../../src/lsp/workspace.mach)

Uses types from [`mach.lsp.project`](project.md).

| Functions | |
| :--- | :--- |
| [`symbols`](#symbols) | answer workspace/symbol over every loaded root |

---

## Functions

### symbols

```mach
pub fun symbols(ws: *mach.lsp.project.Workspace, alloc: *Allocator, id_raw: str, query: str)
```

answer workspace/symbol over every loaded root

| Parameter | |
| :--- | :--- |
| `ws` | the workspace |
| `alloc` | request allocator |
| `id_raw` | the raw JSON request id, consumed here |
| `query` | the client's query string; empty matches nothing |

