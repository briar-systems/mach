[mach](../README.md) / **lsp**

# mach.lsp

the language server `mach lsp` runs: a supervisor that owns the client's stdio and an
analysis worker it restarts, the transport, and one module per protocol feature

| Module | |
| :--- | :--- |
| [`actions`](actions.md) | quick fixes, from the compiler's own fixes rather than its prose |
| [`analysis`](analysis.md) | resolving a positional request to the document view that answers it |
| [`build`](build.md) | a single-slot worker for work that must not run on the analysis thread |
| [`callhierarchy`](callhierarchy.md) | call hierarchy: who calls this function, and what does it call |
| [`diagnostics`](diagnostics.md) | run the editor diagnostics slice and publish LSP diagnostics |
| [`documents`](documents.md) | the open-document registry bridging LSP URIs to editor buffers |
| [`features`](features.md) | offset -> id -> symbol queries over the editor resolve tables |
| [`folding`](folding.md) | folding ranges: the regions of a buffer an editor may collapse |
| [`formatting`](formatting.md) | document formatting: an open buffer in mach's one canonical layout |
| [`frontend`](frontend.md) | what the linked compiler frontend needs from the thread it runs on |
| [`hints`](hints.md) | inlay hints: naming the arguments at a call site |
| [`image`](image.md) | the executable image this process runs from, as the system names it |
| [`jobs`](jobs.md) | a single-consumer job queue handing message bodies to an analysis thread |
| [`json`](json.md) | JSON-RPC message reading and LSP payload construction |
| [`language`](language.md) | the rich language-feature request handlers |
| [`memo`](memo.md) | the semantic token answers kept so a `full/delta` request can be answered |
| [`mirror`](mirror.md) | what the supervisor must remember to rebuild a worker |
| [`names`](names.md) | whether a rename's new name keeps each file it touches meaning the same |
| [`naming`](naming.md) | what every name a project writes refers to, under every target at once |
| [`notes`](notes.md) | what a project says about itself rather than about one of its files |
| [`parked`](parked.md) | requests held until the snapshot they need exists |
| [`pending`](pending.md) | the client requests the worker still owes an answer, as the supervisor sees them |
| [`positions`](positions.md) | byte-offset \<-> LSP position conversions and span helpers |
| [`progress`](progress.md) | telling the person that analysis is running |
| [`project`](project.md) | retained per-root compiler snapshots for cross-module language features |
| [`published`](published.md) | the URIs the client is shown diagnostics on, as the supervisor relayed them |
| [`remarks`](remarks.md) | the remarks the last build that asked for mirl's report wrote for a project (`mach.build.remarks`), shown as hints on a document whose text still hashes as that build compiled it |
| [`render`](render.md) | the LSP value emit layer: one spelling per protocol value |
| [`request`](request.md) | what one message is handled with: the server state a handler reads and the parts of the message that are its own |
| [`selection`](selection.md) | selection ranges: expanding a cursor outward through the syntax around it |
| [`server`](server.md) | top-level server state, lifecycle, message loop, and dispatch |
| [`settings`](settings.md) | what a client configures at `initialize` |
| [`sideband`](sideband.md) | what the worker tells the supervisor about its own work |
| [`signature`](signature.md) | parameter hints for the call being written |
| [`supervisor`](supervisor.md) | crash containment and recovery: the client-facing half of the server |
| [`textdiff`](textdiff.md) | where two versions of a buffer differ, as an ordered list of windows |
| [`textedit`](textedit.md) | applying an LSP change list to a document's text |
| [`tokens`](tokens.md) | semantic tokens: classifying from meaning rather than spelling |
| [`trace`](trace.md) | the server's trace: notes about its own behaviour, and a record of messages |
| [`transport`](transport.md) | bounded LSP base-protocol framing over stdin/stdout |
| [`types`](types.md) | pure helpers over sema's typing output |
| [`uris`](uris.md) | `file://` URIs and the filesystem paths they name |
| [`uses`](uses.md) | references, rename and prepareRename |
| [`workspace`](workspace.md) | workspace-wide symbol search |

