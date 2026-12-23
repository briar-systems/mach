[mach](../README.md) / [lsp](README.md) / **request**

# mach.lsp.request

what one message is handled with: the server state a handler reads and the parts of the message that are its own

Source: [`src/lsp/request.mach`](../../../src/lsp/request.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.memo`](memo.md), [`mach.lsp.project`](project.md).

| Type | | |
| :--- | :--- | :--- |
| [`Request`](#request) | `rec` | one message being handled |

---

## Types

### Request

```mach
pub rec Request {
    ws:       *mach.lsp.project.Workspace;
    es:       *mach.editor.EditorSession;
    alloc:    *Allocator;
    docs:     *mach.lsp.documents.Store;
    memo:     *mach.lsp.memo.Memo;
    markdown: bool;
    id:       *json.value.Value;
    params:   *json.value.Value;
    uri:      str;
}
```

one message being handled. everything in it is borrowed for the length of the handler

| Field | Type | |
| :--- | :--- | :--- |
| `ws` | `*mach.lsp.project.Workspace` | per-root project graphs backing cross-module analysis |
| `es` | `*mach.editor.EditorSession` | editor session for buffers outside any project |
| `alloc` | `*Allocator` | the server's allocator |
| `docs` | `*mach.lsp.documents.Store` | uri to editor buffer registry |
| `memo` | `*mach.lsp.memo.Memo` | semantic token answers kept for delta requests |
| `markdown` | `bool` | the client renders markdown hover content |
| `id` | `*json.value.Value` | the request's id, nil for a notification |
| `params` | `*json.value.Value` | the message's `params`, nil when it has none |
| `uri` | `str` | the document a feature request is about, nil for one that names none |

