[mach](README.md) / **editor**

# mach.editor

the analysis surface a language server builds on

an `EditorSession` serves the open buffers of a caller's session one request at a time: a
buffer is opened and updated, then analyzed to parse, resolve or sema as `mach check` of its file
alone does. `project_init` analyzes a whole project with the open buffers read in place of their
files, and `parse_text` parses a text with no session at all. what each answers with is an owned
`Envelope` that outlives later edits, while the trees and tables it lends borrow the session.
`mach.lsp`, the language server `mach lsp` runs, is what reaches this module.

Source: [`src/editor.mach`](../../src/editor.mach)

Uses types from [`mach.base.diagnostic`](base/diagnostic.md), [`mach.base.fail`](base/fail.md), [`mach.base.intern`](base/intern.md), [`mach.base.source`](base/source.md), [`mach.compile`](compile.md), [`mach.compile.project`](compile/project.md), [`mach.front.ast`](front/ast.md), [`mach.front.resolve`](front/resolve.md), [`mach.front.sema.product`](front/sema/product.md), [`mach.report.phase`](report/phase.md), [`mach.session`](session.md), [`mach.session.module`](session/module.md), [`mach.session.query`](session/query.md).

| Type | | |
| :--- | :--- | :--- |
| [`EditorSession`](#editorsession) | `rec` | one serial facade over a borrowed session, with compact open-buffer slots |
| [`Envelope`](#envelope) | `rec` | what an analysis says beside its products, copied so that it outlives buffer edits, later analyses and the Session |
| [`AnalysisResult`](#analysisresult) | `rec` | what analyze and parse_text return |
| [`ProjectSelection`](#projectselection) | `rec` | the build selection a project snapshot is analyzed under, over mach's own for the root |
| [`ProjectBuffer`](#projectbuffer) | `rec` | an open buffer's text, which a snapshot reads in place of the file at `path` |
| [`ProjectRequest`](#projectrequest) | `rec` | what one project_init call asks for |
| [`ProjectSnapshot`](#projectsnapshot) | `rec` | the whole project at a root analyzed for a tool, every artifact's closure with the open buffers' modules beside it |

| Functions | |
| :--- | :--- |
| [`analysis_dnit`](#analysis_dnit) | release an analysis result and everything it owns |
| [`envelope_dnit`](#envelope_dnit) | release what an envelope owns |
| [`envelope_source`](#envelope_source) | the source version a location in the envelope refers to |
| [`envelope_file`](#envelope_file) | the id the envelope's locations name the file at `path` by, FILE_NIL when none is in it |
| [`envelope_refused`](#envelope_refused) | the envelope of an analysis refused before it recorded any diagnostic |
| [`ast_of`](#ast_of) | the AST of the analyzed buffer |
| [`resolve_of`](#resolve_of) | the resolve product, under ast_of's view rules |
| [`sema_of`](#sema_of) | the sema product, under ast_of's view rules |
| [`module_of`](#module_of) | the module the analyzed buffer is, whose identity the origins of its symbols and types carry |
| [`analyze`](#analyze) | run the frontend over an open buffer to the requested phase |
| [`project_request`](#project_request) | a request for the project at `root` to `phase`, on mach's own selection and with no buffers |
| [`project_init`](#project_init) | analyze the project at a root on the target and profile mach selects for it, over the union of its artifacts, with each open buffer's text read in place of its file |
| [`project_dnit`](#project_dnit) | release a snapshot: its project, the overlays it set on its Session and everything it owns |
| [`project_module_count`](#project_module_count) | how many modules the snapshot loaded |
| [`project_module_by_path`](#project_module_by_path) | the module the snapshot loaded from the file at `path`, none when it loaded none |
| [`project_module_by_fqn`](#project_module_by_fqn) | the module the snapshot loaded under the fully qualified name `fqn`, none when it loaded none |
| [`project_module_fqn`](#project_module_fqn) | a module's fully qualified name, borrowed from the snapshot's Session |
| [`project_module_file`](#project_module_file) | the source file a module was read from, whose version the snapshot analyzed |
| [`project_module_routes`](#project_module_routes) | the declared target that checks each module the snapshot's own target leaves unchecked, by module index, in the snapshot's interner: the first target, in the order the manifest declares them, that the walk reached the module under and that the artifact it is attributed to builds |
| [`project_target`](#project_target) | the name of the declared target the snapshot read the project under, in its interner, or STR_NIL when it selected none |
| [`project_module_splits`](#project_module_splits) | the artifacts that would check module `index` otherwise than the snapshot does: those the snapshot's target builds whose entry reaches it and whose `$bin` it reads differently from the artifact it is attributed to |
| [`project_ast_of`](#project_ast_of) | a module's AST, under ast_of's rules over the snapshot's Session |
| [`project_resolve_of`](#project_resolve_of) | a module's resolve product, under resolve_of's rules |
| [`project_sema_of`](#project_sema_of) | a module's sema product, under sema_of's rules |
| [`project_module_is_root`](#project_module_is_root) | whether a module belongs to the project the snapshot was opened for, not to one of its dependencies |
| [`init`](#init) | an editor facade over a caller-owned Session, borrowed for serial use |
| [`open`](#open) | register a buffer's text under a path and return its FileId the text is loaded into the session SourceMap and set as the overlay for path, so a load reads the buffer instead of the file on disk |
| [`update`](#update) | replace an open buffer's text and drop its cached analysis |
| [`close`](#close) | close an open buffer: its overlay goes, so a load of its path reads the disk again, and its text, its analysis and every product read from them are freed |
| [`dnit`](#dnit) | retire every editor-owned input together and free the editor's structural state |
| [`parse_text`](#parse_text) | parse a text on its own, with no buffer, project or session: the text is copied into the result as its source under FILE_NIL, and lexical and syntax errors become the result's diagnostics |
| [`same_shape`](#same_shape) | whether two results' trees have the same shape, as ast.same_shape compares them |
| [`is_identifier`](#is_identifier) | whether a text is exactly one identifier token, as the lexer reads it standalone |
| [`fail_dnit`](#fail_dnit) | release an operational failure returned by analyze |

---

## Types

### EditorSession

```mach
pub rec EditorSession {
    s:               *mach.session.Session;
    alloc:           *std.allocator.Allocator;
    buffers:         *Buffer;
    buf_len:         u32;
    view_generation: u64;
    analyzing:       bool;
    loose:           Loose;
}
```

one serial facade over a borrowed session, with compact open-buffer slots

| Field | Type | |
| :--- | :--- | :--- |
| `s` | `*mach.session.Session` | the Session, the caller's |
| `alloc` | `*std.allocator.Allocator` | the Session's allocator, which owns every field below |
| `buffers` | `*Buffer` | `buf_len` slots, open or vacant |
| `view_generation` | `u64` | moves with every change that expires what an earlier result lent |
| `analyzing` | `bool` | whether an analysis is running |
| `loose` | `Loose` | the one project loaded, of the buffer last analyzed past its parse |

### Envelope

```mach
pub rec Envelope {
    alloc:       *std.allocator.Allocator;
    failure:     opt[mach.base.fail.Fail];
    message:     str;
    diagnostics: *mach.base.diagnostic.DiagnosticStore;
    sources:     Vector[AnalysisSource];
}
```

what an analysis says beside its products, copied so that it outlives buffer edits, later analyses and
the Session. a zero envelope says nothing

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | owns every field below. must outlive the envelope. nil for a zero one |
| `failure` | `opt[mach.base.fail.Fail]` | what kept the analysis from running, with its fail.Fail category, absent when it ran |
| `message` | `str` | the failure's text, or an internal standing's, "" for neither |
| `diagnostics` | `*mach.base.diagnostic.DiagnosticStore` | the owned store, with related locations, fix edits and lost-diagnostic evidence |
| `sources` | `Vector[AnalysisSource]` | the owned source versions every location in the store and the failure refers to. envelope_source finds one by FileId |

### AnalysisResult

```mach
pub rec AnalysisResult {
    alloc:              *std.allocator.Allocator;
    editor:             *EditorSession;
    session:            *mach.session.Session;
    view_generation:    u64;
    session_generation: u64;
    query_operation:    u64;
    query_revision:     mach.session.query.Revision;
    file:               mach.base.source.FileId;
    source_revision:    u64;
    phase:              mach.compile.FrontendPhase;
    status:             mach.report.phase.PhaseStatus;
    envelope:           Envelope;
    tree:               *mach.front.ast.Ast;
    names:              *mach.base.intern.Interner;
}
```

what analyze and parse_text return. the envelope is owned, and the raw products (ast_of, resolve_of,
sema_of) borrow the serial view the result was taken in. release exactly once with analysis_dnit,
never copy it as a second owner

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | owns the envelope, the tree and the names. must outlive the result |
| `editor` | `*EditorSession` | the EditorSession the buffer is open in, nil for a parse_text result |
| `session` | `*mach.session.Session` | that editor's Session |
| `view_generation` | `u64` | the editor's generation the products belong to |
| `session_generation` | `u64` | the Session's generation they belong to |
| `query_operation` | `u64` | the query operation they were made in |
| `query_revision` | `mach.session.query.Revision` | the query revision they were made at |
| `file` | `mach.base.source.FileId` | the analyzed buffer, FILE_NIL for a parse_text result |
| `source_revision` | `u64` | the revision of its text |
| `phase` | `mach.compile.FrontendPhase` | the phase the caller asked for |
| `status` | `mach.report.phase.PhaseStatus` | the phase's standing, accepted, rejected or internal. diagnostic counts never decide it |
| `envelope` | `Envelope` | the diagnostics, and the failure that kept the buffer's project from loading |
| `tree` | `*mach.front.ast.Ast` | the owned tree of a parse_text result. nil for an analysis of a buffer |
| `names` | `*mach.base.intern.Interner` | the owned interner the names of a parse_text result's tree are ids in. nil for an analysis of a buffer, whose tree's names are its session's |

### ProjectSelection

```mach
pub rec ProjectSelection {
    artifact: str;
    target:   str;
    profile:  str;
}
```

the build selection a project snapshot is analyzed under, over mach's own for the root. an
empty field takes mach's choice for its axis, as the command line does when it names none.
the analysis is over every artifact's closure whatever it names: a named artifact's entry
loads first, so a module it reaches is its, and reads its `$bin`, where another's reaches it too

| Field | Type | |
| :--- | :--- | :--- |
| `artifact` | `str` | the declared artifact name, or "" for the order the union loads entries in |
| `target` | `str` | the declared target name, or "" |
| `profile` | `str` | the declared profile name, or "" |

### ProjectBuffer

```mach
pub rec ProjectBuffer {
    path: str;
    text: str;
}
```

an open buffer's text, which a snapshot reads in place of the file at `path`

### ProjectRequest

```mach
pub rec ProjectRequest {
    root:         str;
    phase:        mach.compile.FrontendPhase;
    selection:    ProjectSelection;
    buffers:      *ProjectBuffer;
    buffer_count: u32;
}
```

what one project_init call asks for. every string and the buffer array are borrowed only
during the call

| Field | Type | |
| :--- | :--- | :--- |
| `root` | `str` | the project's directory, the one holding its mach.toml |
| `phase` | `mach.compile.FrontendPhase` | how far the frontend runs, compile.FRONTEND_PARSE, compile.FRONTEND_RESOLVE or compile.FRONTEND_SEMA |
| `selection` | `ProjectSelection` | the overrides of mach's selection, empty for none |
| `buffers` | `*ProjectBuffer` | the open buffers, nil with buffer_count 0 |
| `buffer_count` | `u32` | how many buffers |

### ProjectSnapshot

```mach
pub rec ProjectSnapshot {
    alloc:           *std.allocator.Allocator;
    session:         *mach.session.Session;
    phase:           mach.compile.FrontendPhase;
    loaded:          bool;
    project:         mach.compile.project.Project;
    overlays:        Vector[str];
    query_operation: u64;
    query_revision:  mach.session.query.Revision;
    status:          mach.report.phase.PhaseStatus;
    envelope:        Envelope;
    root:            str;
}
```

the whole project at a root analyzed for a tool, every artifact's closure with the open
buffers' modules beside it. the envelope is owned as AnalysisResult's is. the module products borrow the Session the snapshot was opened in and expire with its next query
operation. release exactly once with project_dnit, never copy it as a second owner

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | the Session's allocator, which owns every field below |
| `session` | `*mach.session.Session` | the Session the snapshot was opened in and whose overlays it holds |
| `phase` | `mach.compile.FrontendPhase` | the phase it was opened to |
| `loaded` | `bool` | whether `project` holds a project. false when the project could not be loaded |
| `project` | `mach.compile.project.Project` | the project, while `loaded` |
| `overlays` | `Vector[str]` | the paths of the overlays it set on the Session |
| `query_operation` | `u64` | the query operation its products were made in |
| `query_revision` | `mach.session.query.Revision` | the query revision they were made at |
| `status` | `mach.report.phase.PhaseStatus` | the frontend's standing over every module, accepted, rejected or internal |
| `envelope` | `Envelope` | the diagnostics, and the failure that kept the project from loading |
| `root` | `str` | the owned copy of the request's root, which the loaded project borrows |

## Functions

### analysis_dnit

```mach
pub fun analysis_dnit(result: *AnalysisResult)
```

release an analysis result and everything it owns. a zero result is a no-op. this
also ends the lifetime of every raw product borrowed from it

| Parameter | |
| :--- | :--- |
| `result` | the envelope. zeroed on return so a second call is a no-op |

### envelope_dnit

```mach
pub fun envelope_dnit(e: *Envelope)
```

release what an envelope owns. a zero envelope is a no-op

| Parameter | |
| :--- | :--- |
| `e` | the envelope. zeroed on return so a second call is a no-op |

### envelope_source

```mach
pub fun envelope_source(e: *Envelope, file: mach.base.source.FileId) opt[*mach.base.source.SourceFile]
```

the source version a location in the envelope refers to. use source.position on it rather than the
Session's current text, which may have moved on

| Parameter | |
| :--- | :--- |
| `e` | the envelope |
| `file` | the FileId from a location |
| **returns** | the owned SourceFile, valid until envelope_dnit. none when the envelope carries no version of that file |

### envelope_file

```mach
pub fun envelope_file(e: *Envelope, path: str) mach.base.source.FileId
```

the id the envelope's locations name the file at `path` by, FILE_NIL when none is in it

| Parameter | |
| :--- | :--- |
| `e` | the envelope |
| `path` | a cleaned path, as a source file carries it |

### envelope_refused

```mach
pub fun envelope_refused(alloc: *std.allocator.Allocator, f: mach.base.fail.Fail, sources: *mach.base.source.SourceMap) res[Envelope, mach.base.fail.Fail]
```

the envelope of an analysis refused before it recorded any diagnostic

| Parameter | |
| :--- | :--- |
| `alloc` | owns the envelope |
| `f` | the refusal, borrowed for the call |
| `sources` | the source map the refusal's places index, nil for a refusal with no place |
| **returns** | the envelope, released with envelope_dnit, or the allocation failure |

### ast_of

```mach
pub fun ast_of(result: *AnalysisResult) res[*mach.front.ast.Ast, mach.base.fail.Fail]
```

the AST of the analyzed buffer. raw products borrow the current serial view: a later
open, update, dnit, analyze or query operation expires the view, after
which every checked accessor answers a Fail and a pointer already obtained must not be
dereferenced. a rejected parse can still expose a partial AST. a fatal acquisition
exposes nil. a parse_text result owns its tree, which stays valid until analysis_dnit

| Parameter | |
| :--- | :--- |
| `result` | the envelope, whose EditorSession and Session must both still exist unless parse_text made it |
| **returns** | the borrowed AST, or the expiry failure |

### resolve_of

```mach
pub fun resolve_of(result: *AnalysisResult) res[*mach.front.resolve.ResolveResult, mach.base.fail.Fail]
```

the resolve product, under ast_of's view rules. the phase must be at least
compile.FRONTEND_RESOLVE. symbols may be SYMBOL_NIL or SYMBOL_REJECTED and must be checked before
indexing the symbol array

| Parameter | |
| :--- | :--- |
| **returns** | the borrowed product, or the expiry or phase failure |

### sema_of

```mach
pub fun sema_of(result: *AnalysisResult) res[*mach.front.sema.product.SemaResult, mach.base.fail.Fail]
```

the sema product, under ast_of's view rules. the phase must be compile.FRONTEND_SEMA

| Parameter | |
| :--- | :--- |
| **returns** | the borrowed product, or the expiry or phase failure |

### module_of

```mach
pub fun module_of(result: *AnalysisResult) res[mach.session.module.StableModuleId, mach.base.fail.Fail]
```

the module the analyzed buffer is, whose identity the origins of its symbols and types carry. the
lifetime rules are ast_of's

| Parameter | |
| :--- | :--- |
| `result` | the envelope |
| **returns** | the module's stable identity, or the expired-view error, or an error for a parse, which names no module |

### analyze

```mach
pub fun analyze(es: *EditorSession, file: mach.base.source.FileId, phase: mach.compile.FrontendPhase) res[AnalysisResult, mach.base.fail.Fail]
```

run the frontend over an open buffer to the requested phase. a parse is of the buffer alone. past it
the buffer is analyzed as `mach check` of its file is, so a file of a project belongs in a
project_init. ok means the result was produced: read its status for the phase's standing and its
envelope for a failure to load. the raw products borrow this serial session view. a result that
cannot be allocated is an operational failure owned by the editor session, released with fail_dnit

| Parameter | |
| :--- | :--- |
| `es` | the editor session |
| `file` | the FileId of an open buffer |
| `phase` | how far the frontend runs, compile.FRONTEND_PARSE, compile.FRONTEND_RESOLVE or compile.FRONTEND_SEMA |
| **returns** | the owned result, released with analysis_dnit, or the operational failure |

### project_request

```mach
pub fun project_request(root: str, phase: mach.compile.FrontendPhase) ProjectRequest
```

a request for the project at `root` to `phase`, on mach's own selection and with no buffers

### project_init

```mach
pub fun project_init(s: *mach.session.Session, req: *ProjectRequest) res[ProjectSnapshot, mach.base.fail.Fail]
```

analyze the project at a root on the target and profile mach selects for it, over the union of its artifacts,
with each open buffer's text read in place of its file. the request is composed from the
manifest and the selection as `mach check` composes it, so a tool never restates a build. the
Session is any the caller owns, not one an EditorSession serves, so a snapshot can be opened
off the thread that serves open buffers. it holds one snapshot at a time. ok means the owned
envelope was produced: read status for the standing and failure for a project that could not
load. the buffers' overlays stay set on the Session until project_dnit

| Parameter | |
| :--- | :--- |
| `s` | the Session. it must outlive the snapshot |
| `req` | the request |
| **returns** | the snapshot, released with project_dnit, or the operational failure, owned through the Session's allocator and released with fail.dnit |

### project_dnit

```mach
pub fun project_dnit(snap: *ProjectSnapshot) err[mach.base.fail.Fail]
```

release a snapshot: its project, the overlays it set on its Session and everything it owns. a
zero snapshot is a no-op. check the result: a failure leaves the snapshot intact for a retry

| Parameter | |
| :--- | :--- |
| `snap` | the snapshot. zeroed on success so a second call is a no-op |

### project_module_count

```mach
pub fun project_module_count(snap: *ProjectSnapshot) u32
```

how many modules the snapshot loaded. module indices run from 0 below it

### project_module_by_path

```mach
pub fun project_module_by_path(snap: *ProjectSnapshot, path: str) opt[u32]
```

the module the snapshot loaded from the file at `path`, none when it loaded none

### project_module_by_fqn

```mach
pub fun project_module_by_fqn(snap: *ProjectSnapshot, fqn: str) opt[u32]
```

the module the snapshot loaded under the fully qualified name `fqn`, none when it loaded none

### project_module_fqn

```mach
pub fun project_module_fqn(snap: *ProjectSnapshot, index: u32) res[str, mach.base.fail.Fail]
```

a module's fully qualified name, borrowed from the snapshot's Session

### project_module_file

```mach
pub fun project_module_file(snap: *ProjectSnapshot, index: u32) res[mach.base.source.FileId, mach.base.fail.Fail]
```

the source file a module was read from, whose version the snapshot analyzed

### project_module_routes

```mach
pub fun project_module_routes(snap: *ProjectSnapshot, out: *mach.base.intern.StrId, count: u32) err[mach.base.fail.Fail]
```

the declared target that checks each module the snapshot's own target leaves unchecked, by
module index, in the snapshot's interner: the first target, in the order the manifest declares
them, that the walk reached the module under and that the artifact it is attributed to builds.
STR_NIL for a module the snapshot checks, and for one no other declared target checks

| Parameter | |
| :--- | :--- |
| `snap` | a loaded snapshot |
| `out` | one entry per module, `project_module_count(snap)` of them |
| `count` | how many `out` holds |
| **returns** | ok, or the failure to read the manifest |

### project_target

```mach
pub fun project_target(snap: *ProjectSnapshot) mach.base.intern.StrId
```

the name of the declared target the snapshot read the project under, in its interner, or
STR_NIL when it selected none

### project_module_splits

```mach
pub fun project_module_splits(snap: *ProjectSnapshot, index: u32, out: *Vector[mach.base.intern.StrId]) err[mach.base.fail.Fail]
```

the artifacts that would check module `index` otherwise than the snapshot does: those the
snapshot's target builds whose entry reaches it and whose `$bin` it reads differently from the
artifact it is attributed to. every other one reaching it when its evaluation read
`$bin.name`, those of another kind when it read only `$bin.kind`, none when it read neither or
is not checked here. names are in the snapshot's interner, in the order the union loads entries

| Parameter | |
| :--- | :--- |
| `snap` | a loaded snapshot |
| `index` | the module |
| `out` | receives the names |
| **returns** | ok, or the failure to read the module or walk the entries |

### project_ast_of

```mach
pub fun project_ast_of(snap: *ProjectSnapshot, index: u32) res[*mach.front.ast.Ast, mach.base.fail.Fail]
```

a module's AST, under ast_of's rules over the snapshot's Session. nil when the module has none

### project_resolve_of

```mach
pub fun project_resolve_of(snap: *ProjectSnapshot, index: u32) res[*mach.front.resolve.ResolveResult, mach.base.fail.Fail]
```

a module's resolve product, under resolve_of's rules. nil when the module did not reach resolution

### project_sema_of

```mach
pub fun project_sema_of(snap: *ProjectSnapshot, index: u32) res[*mach.front.sema.product.SemaResult, mach.base.fail.Fail]
```

a module's sema product, under sema_of's rules. nil when the module was not type checked

### project_module_is_root

```mach
pub fun project_module_is_root(snap: *ProjectSnapshot, index: u32) res[bool, mach.base.fail.Fail]
```

whether a module belongs to the project the snapshot was opened for, not to one of its dependencies

### init

```mach
pub fun init(s: *mach.session.Session) EditorSession
```

an editor facade over a caller-owned Session, borrowed for serial use. neither may move
while the other holds its address, and there is no concurrent request support. tear
down with dnit before the Session

| Parameter | |
| :--- | :--- |
| `s` | the Session and its allocator, both owned by the caller |

### open

```mach
pub fun open(es: *EditorSession, path: str, text: str) res[mach.base.source.FileId, mach.base.fail.Fail]
```

register a buffer's text under a path and return its FileId
the text is loaded into the session SourceMap and set as the overlay for path, so a
load reads the buffer instead of the file on disk

| Parameter | |
| :--- | :--- |
| `es` | the editor session |
| `path` | the buffer's path, the overlay's key |
| `text` | the buffer's full text |
| **returns** | the FileId every other entry takes, or the SourceMap, slot, or overlay error |

### update

```mach
pub fun update(es: *EditorSession, fid: mach.base.source.FileId, text: str) res[bool, mach.base.fail.Fail]
```

replace an open buffer's text and drop its cached analysis

| Parameter | |
| :--- | :--- |
| `es` | the editor session |
| `fid` | the buffer's FileId from open |
| `text` | the new full text |
| **returns** | ok(true) when the text changed, ok(false) when the buffer is not open or the text is identical and nothing is dropped, or the SourceMap or overlay error |

### close

```mach
pub fun close(es: *EditorSession, fid: mach.base.source.FileId) err[mach.base.fail.Fail]
```

close an open buffer: its overlay goes, so a load of its path reads the disk again, and its text, its analysis and every
product read from them are freed. its FileId names nothing until the path is opened again, which gives the same one

| Parameter | |
| :--- | :--- |
| `es` | the editor session |
| `fid` | the buffer's FileId from open |
| **returns** | ok, a buffer that is not open being closed already, or the failure, which leaves the buffer open |

### dnit

```mach
pub fun dnit(es: *EditorSession) err[mach.base.fail.Fail]
```

retire every editor-owned input together and free the editor's structural state.
check the result: a failure leaves the editor and the Session intact for a retry, and
success leaves unrelated Session cache entries and stable source identities in place.
destroy the Session only after this succeeds. there is no separate close-all

| Parameter | |
| :--- | :--- |
| `es` | the editor session. nil is a no-op |

### parse_text

```mach
pub fun parse_text(alloc: *std.allocator.Allocator, text: str) res[AnalysisResult, mach.base.fail.Fail]
```

parse a text on its own, with no buffer, project or session: the text is copied into the
result as its source under FILE_NIL, and lexical and syntax errors become the result's
diagnostics. ok means the owned envelope was produced. read result.status for the parse's
standing and its envelope's failure for a fatal parse, whose tree is left empty. the tree is
read with ast_of and lives until analysis_dnit, which releases the result exactly once.
resolve_of and sema_of answer a phase failure

| Parameter | |
| :--- | :--- |
| `alloc` | owns the result. must outlive it |
| `text` | the source, borrowed only during the call |
| **returns** | the owned result, or the allocation failure |

### same_shape

```mach
pub fun same_shape(x: *AnalysisResult, y: *AnalysisResult) res[bool, mach.base.fail.Fail]
```

whether two results' trees have the same shape, as ast.same_shape compares them

| Parameter | |
| :--- | :--- |
| **returns** | whether the shapes match, or either tree's expiry failure |

### is_identifier

```mach
pub fun is_identifier(alloc: *std.allocator.Allocator, text: str) res[bool, mach.base.fail.Fail]
```

whether a text is exactly one identifier token, as the lexer reads it standalone

| Parameter | |
| :--- | :--- |
| `alloc` | scratch for the lex, freed before return |
| `text` | the candidate, borrowed only during the call |
| **returns** | whether it is one identifier token, or the failure that stopped the lex |

### fail_dnit

```mach
pub fun fail_dnit(es: *EditorSession, f: *mach.base.fail.Fail)
```

release an operational failure returned by analyze

| Parameter | |
| :--- | :--- |
| `es` | the editor session that returned the Fail |
| `f` | the Fail. nil is a no-op, and borrowed text (the out-of-memory message) is left alone |

