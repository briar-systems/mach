[mach](../README.md) / **editor**

# mach.editor

the analysis surface a language server builds on

an `EditorSession` serves the open buffers of a caller's session one request at a time: a
buffer is opened and updated, then analyzed to parse, resolve or sema as `mach check` of its file
alone does. `project_init` analyzes a whole project with the open buffers read in place of their
files, and `parse_text` parses a text with no session at all. what each answers with is an owned
`Envelope` that outlives later edits, while the trees and tables it lends borrow the session.
`mach.lsp`, the language server `mach lsp` runs, is what reaches this module.

The directory's root module is [`mach.editor`](../editor.md).

| Module | |
| :--- | :--- |
| [`refusals`](refusals.md) | the programs the front end refuses, each analyzed in memory as an editor holds it |

