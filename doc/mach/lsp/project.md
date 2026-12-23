[mach](../README.md) / [lsp](README.md) / **project**

# mach.lsp.project

retained per-root compiler snapshots for cross-module language features

Each project root owns a separately allocated stable Session and at most one
live editor project snapshot. Open documents retain their own canonical path,
text, and revision. A snapshot is opened through editor.project_init with every
governing buffer read in place of its file, so imports, comptime context,
resolve, sema, and diagnostics share `mach check`'s exact semantics.

ModuleId, FileId, interner, type, and query identities never cross Root
boundaries. Documents inside an already-loaded ancestor dependency graph route
to that graph. Otherwise the nearest manifest owns them.

A root is one world: a project read under one target, its modules attributed
to one artifact where several reach them. The world a project's
documents route to first is its own, under the target the `target` setting
names when the manifest declares it, else the one matching the host, else the
first the manifest declares. Its load decides every gate under every declared
target, so it knows the module of a document its own target leaves unchecked
is checked by another, and the document is served by the world of that
target. A document whose module reads `$bin` where artifacts that disagree on
it reach it is checked once more in a world led by each other artifact, and
what those say beside its own world is published with it. Every world but a
project's own is loaded when first needed and held to the `maxWorlds` bound.

A root that already has a snapshot rebuilds off the analysis thread. The
incoming snapshot is built into a SECOND Session, from a BuildInput captured
on the analysis thread, so the two never share mutable state and the old
snapshot keeps answering every request until the new one is swapped in. The
swap happens in `pump`, between messages, which is what makes it safe: every
request runs to completion on the analysis thread, so no borrowed pointer into
a Session outlives the message that took it. A root with no snapshot at all
has nothing to serve, so its FIRST build still runs inline.

Source: [`src/lsp/project.mach`](../../../src/lsp/project.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.editor`](../editor.md), [`mach.front.ast`](../front/ast.md), [`mach.front.ast.decl`](../front/ast/decl.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.resolve`](../front/resolve.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.lsp.build`](build.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.notes`](notes.md), [`mach.lsp.positions`](positions.md), [`mach.lsp.remarks`](remarks.md), [`mach.lsp.textdiff`](textdiff.md), [`mach.session`](../session.md), [`mach.session.module`](../session/module.md), [`mach.type`](../type.md), [`mach.type.kind`](../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Site`](#site) | `rec` | where a resolved symbol's declaration lives - the Ast and SourceFile to read its spans from, and the document URI to report |
| [`Root`](#root) | `rec` | one project root and its compiler-owned semantic snapshot |
| [`Splits`](#splits) | `rec` | the artifacts whose worlds check one module besides the world it belongs to |
| [`Workspace`](#workspace) | `rec` | project roots and the standalone-editor fallback |
| [`ModuleView`](#moduleview) | `rec` | a borrowed view of one loaded module for the workspace-wide use-site walk - its parsed Ast, resolve side tables, and backing source file |
| [`DocumentView`](#documentview) | `rec` | compiler-owned snapshot of one open document |
| [`RecordSite`](#recordsite) | `rec` | the nominal back-link from a record / union TypeId to its declaring site - what a field go-to-def / rename follows from a value's type to the `rec` / `uni` declaration whose fields it must walk |
| [`TypeSite`](#typesite) | `rec` | the declaring site of a nominal type, whatever kind declares it |

| Functions | |
| :--- | :--- |
| [`init`](#init) | construct an empty workspace over the server's sessions |
| [`configure`](#configure) | apply what the client configured: the target a project's own world reads, and how many worlds of another target stay loaded |
| [`attach_documents`](#attach_documents) | attach the live document store after the mutually referring server fields are initialized |
| [`start_builder`](#start_builder) | start the build worker and say how it should wake the analysis thread |
| [`type_interner`](#type_interner) | the governing root's type interner, or the standalone fallback when root is nil |
| [`interner`](#interner) | the governing root's string interner, or the standalone fallback when root is nil |
| [`load_epoch`](#load_epoch) | the workspace's current load epoch - a counter bumped on every successful root build |
| [`sema_epoch`](#sema_epoch) | the workspace's semantic snapshot epoch, bumped with each successful retained frontend analysis |
| [`dnit`](#dnit) | release every retained project and its stable per-root Session |
| [`root_for`](#root_for) | the root governing the document at `uri`, loading it on first use, or nil when the document resolves single-file (no ancestor `mach.toml`, or a remembered failed load) |
| [`root_for_loaded`](#root_for_loaded) | the root governing the document at `uri` ONLY when it is already loaded - never triggering a build |
| [`free_names`](#free_names) | release names from `other_targets` |
| [`other_targets`](#other_targets) | the targets `root`'s project declares, but for the one its snapshot reads |
| [`target_world`](#target_world) | the world that reads `target` of `home`'s project, current with every open buffer, loaded or rebuilt here when it is not |
| [`trim_around`](#trim_around) | release worlds of other targets past the bound, keeping `home` |
| [`load_splits`](#load_splits) | load every world, besides the document's own, that checks the document `d` as another artifact and is not tracked yet |
| [`splits_of`](#splits_of) | the loaded worlds, besides `own`, that check the document `d` as another artifact |
| [`document_file`](#document_file) | the file id the document `d` has in world `r`, or nil when `r` did not load it or its snapshot predates the document's text, whose spans it would misplace |
| [`free_build_output`](#free_build_output) | release a build result that was never installed |
| [`pump`](#pump) | collect a finished rebuild and start the next one |
| [`reconcile`](#reconcile) | bring the root of `uri` up to date with disk now, whenever it was last scanned, so a request that needs a current root can tell that it is not one |
| [`retry_failed`](#retry_failed) | load every root whose last load failed and whose files have changed since |
| [`document_changed`](#document_changed) | mirror a changed document into every already-tracked root it belongs to and mark those snapshots stale |
| [`document_closed`](#document_closed) | mark every root a closing document belonged to stale |
| [`invalidate_uri`](#invalidate_uri) | advance the input revision of every root whose tree or graph holds the changed file: the LSP triggers are `workspace/didChangeWatchedFiles` and a save |
| [`root_covers_document`](#root_covers_document) | whether `d` is mirrored into `r`'s session, and so shares its snapshot |
| [`site_of`](#site_of) | where symbol `sym` is declared, as an Ast / SourceFile / URI triple |
| [`defining_symbol_in`](#defining_symbol_in) | the declaration-bearing symbol `sym` names within `root`: `sym` itself when it carries its declaration, otherwise the defining module's own symbol, or nil when that module is not loaded |
| [`file_text`](#file_text) | the source of `fid` in `root`'s session, read against the client's buffer when an open document holds it and has moved past the snapshot |
| [`module_id_at`](#module_id_at) | the identity of the module at snapshot index `i` in [0, module_count), the id its symbols carry as their origin |
| [`free_site`](#free_site) | release a Site's URI when it owns one |
| [`document_view`](#document_view) | analyze through the retained project containing `d` and return its exact ModuleEntry, current or not |
| [`root_current`](#root_current) | whether `root`'s snapshot covers the current text of every buffer it mirrors |
| [`document_behind`](#document_behind) | whether `d`'s text has moved past the snapshot that analyzes it |
| [`catch_up`](#catch_up) | start the build that will bring the root of `uri` up to date, when the slot is free |
| [`current_pending`](#current_pending) | whether a request on `uri` that needs a current root can wait for one: the root is behind, and a build that would bring it up to date is scheduled or running |
| [`refusal`](#refusal) | why nothing about `uri` can be answered from a snapshot that covers its buffers, or nil when one covers it |
| [`load_refusal`](#load_refusal) | what kept the project of the document at `uri` from loading, whose own analysis nothing stands in for |
| [`module_count`](#module_count) | the number of loaded modules in `root`, or 0 when root is nil / not loaded |
| [`module_view`](#module_view) | a borrowed view of loaded module `mid` in `root` for the use-site walk, or none when there is no project, the id is out of range, the module did not resolve, or its source is missing |
| [`module_tree`](#module_tree) | as `module_view`, for every loaded module that has a tree |
| [`module_parsed`](#module_parsed) | whether the snapshot's parse of loaded module `mid` was accepted, so its tree holds all of it |
| [`ahead_document`](#ahead_document) | the open document mirroring module `mid` of `root` whose text has moved past the snapshot, or nil when no open buffer is ahead of what the snapshot saw of that module |
| [`type_of`](#type_of) | the semantic type of expression `eid` in SemaResult `sr`, or TYPE_NIL when `sr` is nil or `eid` is out of range |
| [`decl_type_of`](#decl_type_of) | the declared (or inferred) type of decl `did` in SemaResult `sr`, or TYPE_NIL when unavailable |
| [`type_ref_of`](#type_ref_of) | the semantic type a written Ast type node denotes, or TYPE_NIL when unavailable |
| [`record_decl`](#record_decl) | the declaring site a record / union TypeId nominally refers to, resolved against the session's type interner and the root's loaded module array - the nominal back-link field features follow |
| [`record_decl_in`](#record_decl_in) | `record_decl` extended to resolve a record / union declared in the active buffer |
| [`type_in_module`](#type_in_module) | the TypeSite a module's public type name resolves to, following a `fwd` re-export to the declaring module |
| [`record_site_at`](#record_site_at) | a RecordSite for the rec / uni declaration `decl` in the active buffer (`own` / `own_a` / `own_text`), or none when `decl` is not a rec / uni |
| [`type_site_in`](#type_site_in) | the declaring site of a nominal TypeId, whatever its declaration kind - the back-link `textDocument/typeDefinition` follows from a value to the declaration that names its type |
| [`type_site_from`](#type_site_from) | build a TypeSite for the decl `decl` in `a` (backed by `file`), or none when the decl is absent or declares no type name |
| [`module_uri`](#module_uri) | a freshly built, normalized `file://` URI for loaded module `mid`'s source file in `root` (from the root's path snapshot), owned by the caller, or nil when there is no project, the id is out of range, or allocation fails |
| [`diagnostics_of`](#diagnostics_of) | the diagnostics a root's live snapshot recorded, located through the root's Session sources |
| [`root_session`](#root_session) | the session a root's types and interners belong to |
| [`root_count`](#root_count) | how many root slots the workspace holds |
| [`root_at`](#root_at) | the own world in slot `i`, or nil when the slot is empty or holds a world of another target, whose modules its own world holds too |
| [`world_target`](#world_target) | the declared target a world of another target reads, or nil for a project's own world and a world led by an artifact |
| [`world_lead`](#world_lead) | the artifact whose entry a world loads first, or nil |
| [`root_is_loaded`](#root_is_loaded) | whether `r` holds a live snapshot that can be queried without rebuilding |
| [`module_fqn`](#module_fqn) | the interned FQN of a loaded module, or nil |
| [`module_by_fqn`](#module_by_fqn) | the loaded module in `root` called `fqn`, or none |
| [`module_for_uri`](#module_for_uri) | the loaded module in `root` whose source file is the document at `uri` (matched on the normalized filesystem path), or none |
| [`is_project_module`](#is_project_module) | whether loaded module `mid` in `root` belongs to the user's own editable project rather than a dependency |
| [`has_project`](#has_project) | whether a file URI has an ancestor mach.toml, without loading a project |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `PUMP_IDLE` | `u8` | `0` | what `pump` did, so the caller knows whether diagnostics moved: nothing |
| `PUMP_SWAPPED` | `u8` | `1` | a snapshot was swapped in |

## Types

### Site

```mach
pub rec Site {
    a:     *mach.front.ast.Ast;
    text:  mach.lsp.positions.Text;
    uri:   str;
    sym:   *mach.front.resolve.Symbol;
    owned: bool;
}
```

where a resolved symbol's declaration lives - the Ast and SourceFile to
read its spans from, and the document URI to report. for a buffer-local symbol
this is the request's own buffer. for a cross-module symbol it is the defining
dependency module's on-disk file

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*mach.front.ast.Ast` | Ast owning the symbol's decl (spans are decl-ids into this tree) |
| `text` | `mach.lsp.positions.Text` | SourceFile backing `a`, paired with its length (span text, positions) |
| `uri` | `str` | document URI of `text.file` |
| `sym` | `*mach.front.resolve.Symbol` | the declared symbol |
| `owned` | `bool` | whether `uri` is heap-owned by this Site and must be freed |

### Root

```mach
pub rec Root {
    path:               str;
    target:             str;
    lead:               str;
    read_target:        str;
    mod_routes:         *str;
    mod_splits:         *Splits;
    used_ns:            i64;
    loaded:             bool;
    analyzed_once:      bool;
    snap:               mach.editor.ProjectSnapshot;
    mod_paths:          *str;
    mod_ids:            *mach.session.module.StableModuleId;
    mod_files:          *mach.base.source.FileId;
    mod_path_count:     u32;
    mod_fingerprints:   *SourceFingerprint;
    man_mtime:          i64;
    lock_mtime:         i64;
    vendored:           bool;
    s:                  *mach.session.Session;
    spare:              *mach.session.Session;
    spare_snap:         mach.editor.ProjectSnapshot;
    spare_has_snap:     bool;
    spare_cold:         bool;
    input_revision:     u64;
    snapshot_revision:  u64;
    attempted_revision: u64;
    manifest_notes:     mach.lsp.notes.Notes;
    failure:            str;
    refusal:            mach.editor.Envelope;
    last_disk_scan_ns:  i64;
    wins:               *mach.lsp.textdiff.Windows;
    wins_rev:           *u64;
    wins_len:           u32;
}
```

one project root and its compiler-owned semantic snapshot

| Field | Type | |
| :--- | :--- | :--- |
| `path` | `str` | owned absolute directory containing mach.toml |
| `target` | `str` | owned name of the declared target this world reads, nil for the project's own world |
| `lead` | `str` | owned name of the artifact whose entry this world loads first, nil for the union's own order |
| `read_target` | `str` | owned name of the declared target the snapshot read, nil while none has loaded |
| `mod_routes` | `*str` | per module, the owned name of the declared target whose world checks it where this one does not, else nil |
| `mod_splits` | `*Splits` | per module, the artifacts whose worlds check it besides this one, for the modules of open documents |
| `used_ns` | `i64` | when a document was last routed to this world |
| `loaded` | `bool` | whether snap is live |
| `analyzed_once` | `bool` | a build has loaded this root |
| `snap` | `mach.editor.ProjectSnapshot` | retained editor project snapshot, valid only while loaded |
| `mod_paths` | `*str` | canonical source path per snapshot module index |
| `mod_ids` | `*mach.session.module.StableModuleId` | stable module identity per snapshot module index |
| `mod_files` | `*mach.base.source.FileId` | source FileId per snapshot module index |
| `mod_path_count` | `u32` | number of mod_paths, mod_ids and mod_files entries |
| `mod_fingerprints` | `*SourceFingerprint` | on-disk fingerprint per mod_paths entry |
| `man_mtime` | `i64` | last observed manifest mtime |
| `lock_mtime` | `i64` | last observed lockfile mtime |
| `vendored` | `bool` | whether the root belongs to an ancestor dependency tree |
| `s` | `*mach.session.Session` | serving Session, owning every identity `snap` refers to |
| `spare` | `*mach.session.Session` | the idle Session the next build runs into |
| `spare_snap` | `mach.editor.ProjectSnapshot` | a dead snapshot still held by `spare`, released by that build |
| `spare_has_snap` | `bool` | whether spare_snap is live |
| `spare_cold` | `bool` | the spare has never built and no warm-up of it has started |
| `input_revision` | `u64` | newest revision of what a build reads: a covered buffer's or a change seen on disk |
| `snapshot_revision` | `u64` | input revision captured by the serving snapshot attempted_revision:last input revision analyzed, including a failed attempt |
| `manifest_notes` | `mach.lsp.notes.Notes` | what the client was last shown on this root's mach.toml |
| `failure` | `str` | owned text of the load failure the client was last told, nil once a build has loaded |
| `refusal` | `mach.editor.Envelope` | what kept the last build from loading, zero once one has |
| `last_disk_scan_ns` | `i64` | last fallback fingerprint scan time |
| `wins` | `*mach.lsp.textdiff.Windows` | per module, where the snapshot's text differs from the open buffer holding that module. valid for `wins_rev`, released whenever the snapshot is replaced |
| `wins_rev` | `*u64` | per module, the document revision `wins` was computed for, 0 when none |
| `wins_len` | `u32` | length of `wins` and `wins_rev` |

### Splits

```mach
pub rec Splits {
    names: *str;
    len:   u32;
}
```

the artifacts whose worlds check one module besides the world it belongs to

| Field | Type | |
| :--- | :--- | :--- |
| `names` | `*str` | owned artifact names |
| `len` | `u32` | how many |

### Workspace

```mach
pub rec Workspace {
    s:          *mach.session.Session;
    alloc:      *Allocator;
    roots:      **Root;
    root_cap:   u32;
    load_epoch: u32;
    sema_epoch: u32;
    docs:       *mach.lsp.documents.Store;
    builder:    mach.lsp.build.Builder;
    building:   *Root;
    target:     str;
    max_worlds: i64;
    refused:    str;
    remarks:    mach.lsp.remarks.Store;
}
```

project roots and the standalone-editor fallback

| Field | Type | |
| :--- | :--- | :--- |
| `s` | `*mach.session.Session` | fallback Session for documents outside projects |
| `alloc` | `*Allocator` | workspace allocator |
| `roots` | `**Root` | one pointer per slot, each Root allocated on its own, so a *Root stays valid until `free_root` releases it |
| `root_cap` | `u32` | how many slots `roots` holds |
| `load_epoch` | `u32` | successful snapshot build counter |
| `sema_epoch` | `u32` | semantic snapshot build counter |
| `docs` | `*mach.lsp.documents.Store` | borrowed live document store |
| `builder` | `mach.lsp.build.Builder` | the worker rebuilds run on, one build at a time |
| `building` | `*Root` | the root whose build is in flight or finished and uncollected, or nil |
| `target` | `str` | owned name of the target a project's own world reads when its manifest declares it, nil for mach's own selection |
| `max_worlds` | `i64` | how many worlds of another target stay loaded |
| `refused` | `str` | owned text `refusal` last composed, or nil |
| `remarks` | `mach.lsp.remarks.Store` | the remark file each project's last build that asked for mirl's report wrote |

### ModuleView

```mach
pub rec ModuleView {
    a:       *mach.front.ast.Ast;
    rr:      *mach.front.resolve.ResolveResult;
    sr:      *mach.front.sema.product.SemaResult;
    text:    mach.lsp.positions.Text;
    file_id: mach.base.source.FileId;
}
```

a borrowed view of one loaded module for the workspace-wide
use-site walk - its parsed Ast, resolve side tables, and backing source file

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*mach.front.ast.Ast` | the module's parsed Ast (decl / expr / type ids index into it) |
| `rr` | `*mach.front.resolve.ResolveResult` | the module's ResolveResult side tables |
| `sr` | `*mach.front.sema.product.SemaResult` | the module's SemaResult, or nil when its sema did not run |
| `text` | `mach.lsp.positions.Text` | the SourceFile backing `a`, paired with its length (positions, span text) |
| `file_id` | `mach.base.source.FileId` | FileId of that source file, the identity a nominal type names |

### DocumentView

```mach
pub rec DocumentView {
    root:     *Root;
    module:   mach.session.module.StableModuleId;
    a:        *mach.front.ast.Ast;
    rr:       *mach.front.resolve.ResolveResult;
    sr:       *mach.front.sema.product.SemaResult;
    text:     mach.lsp.positions.Text;
    interner: *mach.base.intern.Interner;
    revision: u64;
    file_id:  mach.base.source.FileId;
    stale:    bool;
    parse_ok: bool;
}
```

compiler-owned snapshot of one open document.

| Field | Type | |
| :--- | :--- | :--- |
| `root` | `*Root` | the root that analyzes it |
| `module` | `mach.session.module.StableModuleId` | its module's identity there |
| `a` | `*mach.front.ast.Ast` | the module's parsed Ast |
| `rr` | `*mach.front.resolve.ResolveResult` | its resolve result |
| `sr` | `*mach.front.sema.product.SemaResult` | its sema result, or nil when sema did not run |
| `text` | `mach.lsp.positions.Text` | the analyzed file, read against the client's buffer when stale |
| `interner` | `*mach.base.intern.Interner` | the session's string interner |
| `revision` | `u64` | the input revision the snapshot captured |
| `file_id` | `mach.base.source.FileId` | the module's source file in that session |
| `stale` | `bool` | the snapshot predates the document's current text. `text` then maps the snapshot's offsets into the client's buffer |
| `parse_ok` | `bool` | the snapshot's own parse of this module was accepted |

### RecordSite

```mach
pub rec RecordSite {
    origin:       mach.session.module.StableModuleId;
    decl:         mach.front.ast.id.DeclId;
    file:         mach.base.source.FileId;
    name:         mach.base.intern.StrId;
    name_span:    mach.base.source.Span;
    a:            *mach.front.ast.Ast;
    text:         mach.lsp.positions.Text;
    fields_start: u32;
    fields_len:   u32;
    is_rec:       bool;
}
```

the nominal back-link from a record / union TypeId to its declaring
site - what a field go-to-def / rename follows from a value's type to the `rec` /
`uni` declaration whose fields it must walk. carries the field range (uniform
across rec / uni, both being TypedName slices in `a.typed_names`) and the
module's Ast / source so field spans can be read directly

| Field | Type | |
| :--- | :--- | :--- |
| `origin` | `mach.session.module.StableModuleId` | ModuleId of the declaring module |
| `decl` | `mach.front.ast.id.DeclId` | DeclId of the rec / uni declaration in `origin`'s Ast |
| `file` | `mach.base.source.FileId` | FileId of the declaring module's source |
| `name` | `mach.base.intern.StrId` | the declared name |
| `name_span` | `mach.base.source.Span` | where the declaration spells it |
| `a` | `*mach.front.ast.Ast` | the declaring module's parsed Ast (field spans index into it) |
| `text` | `mach.lsp.positions.Text` | SourceFile backing `a`, paired with its length |
| `fields_start` | `u32` | start index into `a.typed_names` of the first field |
| `fields_len` | `u32` | number of fields (record fields / union variants) |
| `is_rec` | `bool` | true for a record, false for a union |

### TypeSite

```mach
pub rec TypeSite {
    origin:    mach.session.module.StableModuleId;
    decl:      mach.front.ast.id.DeclId;
    file:      mach.base.source.FileId;
    name_span: mach.base.source.Span;
    a:         *mach.front.ast.Ast;
    text:      mach.lsp.positions.Text;
    kind:      mach.front.ast.decl.DeclKind;
}
```

the declaring site of a nominal type, whatever kind declares it

| Field | Type | |
| :--- | :--- | :--- |
| `origin` | `mach.session.module.StableModuleId` | ModuleId of the declaring module |
| `decl` | `mach.front.ast.id.DeclId` | DeclId of the rec / uni / tag declaration in `origin`'s Ast |
| `file` | `mach.base.source.FileId` | FileId of the declaring source file |
| `name_span` | `mach.base.source.Span` | byte span of the declared type name in `text` |
| `a` | `*mach.front.ast.Ast` | the declaring module's parsed Ast |
| `text` | `mach.lsp.positions.Text` | SourceFile backing `a`, paired with its length |
| `kind` | `mach.front.ast.decl.DeclKind` | the declaration kind that named the type |

## Functions

### init

```mach
pub fun init(s: *mach.session.Session, alloc: *Allocator) Workspace
```

construct an empty workspace over the server's sessions

| Parameter | |
| :--- | :--- |
| `s` | compiler session the graphs load into |
| `alloc` | allocator for all workspace-owned storage |
| **returns** | an empty, rootless Workspace |

### configure

```mach
pub fun configure(w: *Workspace, target: str, max_worlds: i64)
```

apply what the client configured: the target a project's own world reads, and
how many worlds of another target stay loaded

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `target` | a declared target's name, borrowed, or nil for mach's own selection |
| `max_worlds` | the bound on worlds of another target |

### attach_documents

```mach
pub fun attach_documents(w: *Workspace, docs: *mach.lsp.documents.Store)
```

attach the live document store after the mutually referring server fields are
initialized

| Parameter | |
| :--- | :--- |
| `w` | workspace to configure |
| `docs` | borrowed live document store |

### start_builder

```mach
pub fun start_builder(w: *Workspace, wake: mach.lsp.build.WakeFn, ctx: ptr) bool
```

start the build worker and say how it should wake the analysis thread

`wake` runs ON the build worker and must do nothing but wake: the analysis
thread is what looks at the result, in `pump`. Without a start the workspace
still works - `schedule_build` is refused and every build runs inline - so a
worker that cannot spawn degrades to the old behaviour rather than failing.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `wake` | called on the worker once a build finishes |
| `ctx` | opaque context handed to `wake` |
| **returns** | true when the worker started |

### type_interner

```mach
pub fun type_interner(w: *Workspace, root: *Root) *mach.type.TypeInterner
```

the governing root's type interner, or the standalone fallback when root is nil

| Parameter | |
| :--- | :--- |
| `w` | workspace containing the fallback |
| `root` | governing compiler root |
| **returns** | the session's type interner |

### interner

```mach
pub fun interner(w: *Workspace, root: *Root) *mach.base.intern.Interner
```

the governing root's string interner, or the standalone fallback when root is nil

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the governing compiler root, or nil |
| **returns** | the session's string interner |

### load_epoch

```mach
pub fun load_epoch(w: *Workspace) u32
```

the workspace's current load epoch - a counter bumped on every
successful root build. the server snapshots it around a feature request. a
change means a lazy project load completed, so the open buffers it now governs
can have their diagnostics re-published with semantic (dep-aware) results
without waiting for an edit

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| **returns** | the current load epoch |

### sema_epoch

```mach
pub fun sema_epoch(w: *Workspace) u32
```

the workspace's semantic snapshot epoch, bumped with each successful retained
frontend analysis

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| **returns** | the current sema epoch |

### dnit

```mach
pub fun dnit(w: *Workspace)
```

release every retained project and its stable per-root Session

| Parameter | |
| :--- | :--- |
| `w` | workspace to tear down. all owned fields are zeroed |

### root_for

```mach
pub fun root_for(w: *Workspace, uri: str) *Root
```

the root governing the document at `uri`, loading it on first use,
or nil when the document resolves single-file (no ancestor `mach.toml`, or a
remembered failed load). a document that is a dependency module of a root
rooted elsewhere - whether that root is already loaded, or is an ancestor
project loaded here on demand - is routed to that root read-only, rather than
spun up as its own project, regardless of document open order

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | the document's URI |
| **returns** | a borrowed pointer to the governing Root, or nil |

### root_for_loaded

```mach
pub fun root_for_loaded(w: *Workspace, uri: str) *Root
```

the root governing the document at `uri` ONLY when it is
already loaded - never triggering a build. unlike `root_for`, this neither
loads a fresh root nor speculatively loads a vendoring ancestor nor reloads a
stale one. it returns nil when no loaded root holds the document. the
diagnostics publish path uses this so opening or editing a buffer publishes
instantly (parse-only) instead of blocking on a ~tens-of-seconds project build.
the project still loads lazily on the first feature request, where
`root_for` runs. a document already governed by a loaded root resolves
dep-aware. matches `root_for`'s routing: a loaded twin rooted
elsewhere wins, else the document's own root when it is loaded

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | the document's URI |
| **returns** | a borrowed pointer to the governing loaded Root, or nil |

### free_names

```mach
pub fun free_names(alloc: *Allocator, names: *Vector[str])
```

release names from `other_targets`

### other_targets

```mach
pub fun other_targets(alloc: *Allocator, root: *Root, out: *Vector[str]) bool
```

the targets `root`'s project declares, but for the one its snapshot reads

| Parameter | |
| :--- | :--- |
| `alloc` | owns the names |
| `root` | a loaded root |
| `out` | receives the names, released with `free_names` whatever is returned |
| **returns** | false when the manifest could not be read |

### target_world

```mach
pub fun target_world(w: *Workspace, home: *Root, target: str) res[*Root, str]
```

the world that reads `target` of `home`'s project, current with every open buffer, loaded or
rebuilt here when it is not

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `home` | a loaded world of the project |
| `target` | a declared target |
| **returns** | the world, good until `trim_around`, or why there is none, borrowed likewise |

### trim_around

```mach
pub fun trim_around(w: *Workspace, home: *Root)
```

release worlds of other targets past the bound, keeping `home`

### load_splits

```mach
pub fun load_splits(w: *Workspace, d: *mach.lsp.documents.Document)
```

load every world, besides the document's own, that checks the document `d` as
another artifact and is not tracked yet

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `d` | the open document |

### splits_of

```mach
pub fun splits_of(w: *Workspace, own: *Root, d: *mach.lsp.documents.Document, out: **Root, cap: u32) u32
```

the loaded worlds, besides `own`, that check the document `d` as another
artifact. what a world that is not loaded would say is not known, and it is
left out

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `own` | the document's own world |
| `d` | the document |
| `out` | receives up to `cap` worlds |
| `cap` | how many `out` holds |
| **returns** | how many worlds were written |

### document_file

```mach
pub fun document_file(r: *Root, d: *mach.lsp.documents.Document) mach.base.source.FileId
```

the file id the document `d` has in world `r`, or nil when `r` did not load it
or its snapshot predates the document's text, whose spans it would misplace

| Parameter | |
| :--- | :--- |
| `r` | a root, or nil |
| `d` | the open document |
| **returns** | the file id, or nil |

### free_build_output

```mach
pub fun free_build_output(o: *BuildOutput)
```

release a build result that was never installed

`s` is borrowed from the Root and is deliberately not touched: an abandoned
result leaves the spare Session exactly where it was, ready for the next build.

| Parameter | |
| :--- | :--- |
| `o` | the result, or nil |

### pump

```mach
pub fun pump(w: *Workspace, idle: bool) u8
```

collect a finished rebuild and start the next one

The analysis thread calls this at every message boundary and whenever the
build worker signals. It is the only place a Root's Session changes, and it is
by construction between messages, which is the whole safety argument for
rebuilding off-thread.

Coalescing lives here: a swap is immediately followed by at most one new build,
and only when input actually advanced past what the finished one covered. A
burst of edits during a build therefore costs one follow-up, not one per edit.

A root's spare Session starts empty, and the first build into it is a cold
one, twenty times a warm rebuild on this repository. When the slot is
free and nothing waits to be handled, the spare is warmed by building the
snapshot's own input into it. Real work takes the slot first, and input that
has already arrived is never made to wait behind a warm-up.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `idle` | no message is waiting to be handled, so a warm-up may take the slot |
| **returns** | PUMP_SWAPPED when a snapshot changed and diagnostics must republish |

### reconcile

```mach
pub fun reconcile(w: *Workspace, uri: str)
```

bring the root of `uri` up to date with disk now, whenever it was last scanned,
so a request that needs a current root can tell that it is not one. never
builds, so it is safe on any request

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | a document of the root, open or not, or nil |

### retry_failed

```mach
pub fun retry_failed(w: *Workspace) bool
```

load every root whose last load failed and whose files have changed since

A root with a snapshot is rebuilt by `pump` once its input moves. A
root without one is otherwise retried only when a request reaches it, so a
manifest fixed outside the editor would keep showing its refusal until then.
A retry that is refused again counts too: the reason its buffers show can move.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| **returns** | whether any root was retried |

### document_changed

```mach
pub fun document_changed(w: *Workspace, d: *mach.lsp.documents.Document) res[bool, str]
```

mirror a changed document into every already-tracked root it belongs to and
mark those snapshots stale. a not-yet-tracked root picks it up during load.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `d` | the open document |
| **returns** | ok |

### document_closed

```mach
pub fun document_closed(w: *Workspace, d: *mach.lsp.documents.Document)
```

mark every root a closing document belonged to stale. the serving snapshot
keeps reading the buffer's last text until the rebuild, which reads the file

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `d` | the open document |

### invalidate_uri

```mach
pub fun invalidate_uri(w: *Workspace, uri: str)
```

advance the input revision of every root whose tree or graph holds the changed
file: the LSP triggers are `workspace/didChangeWatchedFiles` and a save. the
serving snapshot is kept, and answers until the rebuild this schedules has
produced a replacement

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | the URI of the changed file |

### root_covers_document

```mach
pub fun root_covers_document(w: *Workspace, r: *Root, d: *mach.lsp.documents.Document) bool
```

whether `d` is mirrored into `r`'s session, and so shares its snapshot

Diagnostics for a document can only move when the root that analyzes it is
rebuilt, so this is the republish set after a change: the documents a root
actually governs, not every open buffer in the session.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `r` | the root to test against, or nil |
| `d` | the open document |
| **returns** | true when `r` governs `d` |

### site_of

```mach
pub fun site_of(w: *Workspace, root: *Root, own: mach.session.module.StableModuleId, own_a: *mach.front.ast.Ast, own_text: mach.lsp.positions.Text, uri: str, sym: *mach.front.resolve.Symbol) opt[Site]
```

where symbol `sym` is declared, as an Ast / SourceFile / URI triple.
a buffer-local symbol (origin equals the buffer's module) reports against the
request buffer. a cross-module symbol reports against the defining dependency
module's on-disk file, read from `root`'s own project module array (whose ids
are private to that root), with a freshly built `file://` URI the caller must
free (see `free_site`). none when there is no project, or the defining module
cannot be located

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root the buffer resolved against, or nil |
| `own` | the buffer's own module id |
| `own_a` | the buffer's Ast |
| `own_text` | the buffer's text, as the request reads it |
| `uri` | the request document's URI |
| `sym` | the symbol whose declaration site is wanted |
| **returns** | some(Site), or none when the defining module cannot be located |

### defining_symbol_in

```mach
pub fun defining_symbol_in(root: *Root, sym: *mach.front.resolve.Symbol) *mach.front.resolve.Symbol
```

the declaration-bearing symbol `sym` names within `root`: `sym` itself when it
carries its declaration, otherwise the defining module's own symbol, or nil
when that module is not loaded

| Parameter | |
| :--- | :--- |
| `root` | the root the symbol was resolved under, or nil |
| `sym` | any symbol, including a `use` or `fwd` binding |
| **returns** | the defining symbol, or nil |

### file_text

```mach
pub fun file_text(w: *Workspace, root: *Root, fid: mach.base.source.FileId) mach.lsp.positions.Text
```

the source of `fid` in `root`'s session, read against the client's buffer
when an open document holds it and has moved past the snapshot. a file that is
not a loaded module pairs as it is

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the loaded root whose session `fid` belongs to |
| `fid` | a file id in that session |
| **returns** | the pairing. its file is nil when `fid` is unknown |

### module_id_at

```mach
pub fun module_id_at(root: *Root, i: u32) mach.session.module.StableModuleId
```

the identity of the module at snapshot index `i` in [0, module_count), the
id its symbols carry as their origin. nil when there is none

| Parameter | |
| :--- | :--- |
| `root` | a root, or nil |
| `i` | a snapshot module index |
| **returns** | the module's identity, or the nil id |

### free_site

```mach
pub fun free_site(w: *Workspace, site: *Site)
```

release a Site's URI when it owns one

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `site` | the site to release |

### document_view

```mach
pub fun document_view(w: *Workspace, d: *mach.lsp.documents.Document) res[DocumentView, str]
```

analyze through the retained project containing `d` and return its exact
ModuleEntry, current or not

A snapshot built before `d`'s current text describes EARLIER text. It is
still returned, marked `stale`, with its `text` read against the client's
buffer: every offset it reports is carried through the one window where the
two texts differ, and nothing inside that window crosses. A feature that
can answer from earlier semantics does so with no further knowledge. One that
cannot - a rename, a reference list - refuses a stale view, and the server
holds it until the rebuild already scheduled here lands.

The test is per document, not per root, and that distinction is load-bearing
rather than merely tighter. A root-wide test says "stale" whenever ANY covered
buffer has moved, including when the move was a rebuild that FAILED: the
attempt is recorded, the snapshot revision is not, and the root is then
permanently stale with nothing left to schedule. Keyed on the document, a
failed rebuild leaves every buffer the last good snapshot still describes
exactly where it was, which is what "a failure keeps serving" has to mean.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `d` | the open document |
| **returns** | the view, or why there is none |

### root_current

```mach
pub fun root_current(root: *Root) bool
```

whether `root`'s snapshot covers the current text of every buffer it mirrors

A request whose answer must be complete or must edit text - a rename, a
reference list - needs this rather than the per-document test: an edit to a
SIBLING buffer leaves the requesting one current while the snapshot's picture
of the sibling, and so of what the answer covers there, is out of date.

| Parameter | |
| :--- | :--- |
| `root` | a root, or nil |
| **returns** | true when the root is loaded and caught up |

### document_behind

```mach
pub fun document_behind(w: *Workspace, d: *mach.lsp.documents.Document) bool
```

whether `d`'s text has moved past the snapshot that analyzes it

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `d` | the open document |
| **returns** | true when the text is newer than the loaded snapshot |

### catch_up

```mach
pub fun catch_up(w: *Workspace, uri: str)
```

start the build that will bring the root of `uri` up to date, when the slot is
free. never swaps a snapshot in, so it is safe while a request's tree is live

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | a document of the root |

### current_pending

```mach
pub fun current_pending(w: *Workspace, uri: str) bool
```

whether a request on `uri` that needs a current root can wait for one: the root
is behind, and a build that would bring it up to date is scheduled or running.
a failed attempt at this input is not pending, and waiting for it would wait
forever

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | a document of the root, open or not, or nil |
| **returns** | true when a current snapshot for its root is on its way |

### refusal

```mach
pub fun refusal(w: *Workspace, uri: str) str
```

why nothing about `uri` can be answered from a snapshot that covers its buffers, or nil when
one covers it

Asked once no such snapshot is on its way. The text is what the last build was refused with
when there is one, and is good until the next refusal.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | a document inside a project |
| **returns** | the reason, borrowed, or nil |

### load_refusal

```mach
pub fun load_refusal(w: *Workspace, uri: str) *mach.editor.Envelope
```

what kept the project of the document at `uri` from loading, whose own analysis nothing stands in for

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `uri` | a document inside a project |
| **returns** | the refusal, borrowed until the project is built again, or nil when a loaded root answers for the document or no load of its project has been refused |

### module_count

```mach
pub fun module_count(root: *Root) u32
```

the number of loaded modules in `root`, or 0 when root is nil /
not loaded. the workspace-wide references / rename walk iterates [0, count)

| Parameter | |
| :--- | :--- |
| `root` | the root governing the request, or nil |
| **returns** | the loaded module count |

### module_view

```mach
pub fun module_view(w: *Workspace, root: *Root, mid: mach.session.module.StableModuleId) opt[ModuleView]
```

a borrowed view of loaded module `mid` in `root` for the use-site
walk, or none when there is no project, the id is out of range, the module did
not resolve, or its source is missing. the returned pointers are owned by the
loaded project / session

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root governing the request, or nil |
| `mid` | a loaded module id in [0, module_count) |
| **returns** | some(ModuleView), or none |

### module_tree

```mach
pub fun module_tree(w: *Workspace, root: *Root, mid: mach.session.module.StableModuleId) opt[ModuleView]
```

as `module_view`, for every loaded module that has a tree

The load reads the union of what every declared target reaches, and `rr` and `sr` are nil for a
module this root's own target does not.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root governing the request, or nil |
| `mid` | a loaded module id |
| **returns** | some(ModuleView), or none when the module has no tree or no source |

### module_parsed

```mach
pub fun module_parsed(root: *Root, mid: mach.session.module.StableModuleId) bool
```

whether the snapshot's parse of loaded module `mid` was accepted, so its tree holds all of it

### ahead_document

```mach
pub fun ahead_document(w: *Workspace, root: *Root, mid: mach.session.module.StableModuleId) *mach.lsp.documents.Document
```

the open document mirroring module `mid` of `root` whose text has moved past
the snapshot, or nil when no open buffer is ahead of what the snapshot saw of
that module. the one place a snapshot module is paired with a live buffer

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the module's root, or nil |
| `mid` | a module of `root`'s snapshot |
| **returns** | the ahead document, or nil |

### type_of

```mach
pub fun type_of(sr: *mach.front.sema.product.SemaResult, eid: mach.front.ast.id.ExprId) mach.type.kind.TypeId
```

the semantic type of expression `eid` in SemaResult `sr`, or TYPE_NIL
when `sr` is nil or `eid` is out of range. the narrow read the feature layer
makes to learn an expression's type - handed a retained SemaResult, never the
session. delegates to the pure helper so the rule lives
in one unit-testable place

| Parameter | |
| :--- | :--- |
| `sr` | a buffer's / module's SemaResult, or nil |
| `eid` | the expression id to type |
| **returns** | the expression's TypeId, or TYPE_NIL |

### decl_type_of

```mach
pub fun decl_type_of(sr: *mach.front.sema.product.SemaResult, did: mach.front.ast.id.DeclId) mach.type.kind.TypeId
```

the declared (or inferred) type of decl `did` in SemaResult `sr`,
or TYPE_NIL when unavailable. the decl-keyed twin of `type_of`

| Parameter | |
| :--- | :--- |
| `sr` | a buffer's / module's SemaResult, or nil |
| `did` | the declaration id to type |
| **returns** | the declaration's TypeId, or TYPE_NIL |

### type_ref_of

```mach
pub fun type_ref_of(sr: *mach.front.sema.product.SemaResult, tid: mach.front.ast.id.TypeId) mach.type.kind.TypeId
```

the semantic type a written Ast type node denotes, or TYPE_NIL when
unavailable. the type-position twin of `type_of`, for a cursor sitting on a
type annotation rather than on a value

| Parameter | |
| :--- | :--- |
| `sr` | a buffer's / module's SemaResult, or nil |
| `tid` | the Ast type id to resolve |
| **returns** | the written type's TypeId, or TYPE_NIL |

### record_decl

```mach
pub fun record_decl(w: *Workspace, root: *Root, tid: mach.type.kind.TypeId) opt[RecordSite]
```

the declaring site a record / union TypeId nominally refers to,
resolved against the session's type interner and the root's loaded module array -
the nominal back-link field features follow. peels a pointer to its pointee and
maps a generic instance to its template. none when `tid` is not a nominal type,
the declaring module is not a loaded project module, or the declaration is not a
rec / uni. the returned Ast / file pointers are owned by the loaded project /
session. a record declared in the active buffer (whose synthetic module id is not
in the loaded array) is not found here - use `record_decl_in`, which falls back to
the buffer's live Ast for that case

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root the type was resolved under, or nil |
| `tid` | a TypeId, typically read from a SemaResult via `type_of` |
| **returns** | some(RecordSite), or none |

### record_decl_in

```mach
pub fun record_decl_in(w: *Workspace, root: *Root, own: mach.session.module.StableModuleId, own_fid: mach.base.source.FileId, own_a: *mach.front.ast.Ast, own_rr: *mach.front.resolve.ResolveResult, own_text: mach.lsp.positions.Text, tid: mach.type.kind.TypeId) opt[RecordSite]
```

`record_decl` extended to resolve a record / union declared in
the active buffer. a buffer's own nominal type is interned under its synthetic
module id (`own`), which is not in the loaded module array, so `record_decl`
alone would miss a field access on a record the edited buffer itself declares.
when the nominal's origin is `own`, the declaration is read from the buffer's
live Ast / text (`own_a` / `own_text`). otherwise it defers to a loaded module

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root the type was resolved under, or nil |
| `own` | the buffer's own module id |
| `own_fid` | the buffer's file id |
| `own_a` | the buffer's live Ast |
| `own_rr` | the buffer's resolution, or nil |
| `own_text` | the buffer's text, as the request reads it |
| `tid` | a TypeId, typically read from a SemaResult via `type_of` |
| **returns** | some(RecordSite), or none |

### type_in_module

```mach
pub fun type_in_module(w: *Workspace, root: *Root, module_fqn: str, type_name: str) opt[TypeSite]
```

the TypeSite a module's public type name resolves to, following a `fwd`
re-export to the declaring module

The text bridge for member completion while the buffer is ahead of the
snapshot: the buffer names a module and a type as bytes, and this is where
those bytes cross into the snapshot's identity. It admits any type-declaring
kind, so a `tag` (whose members are named through the type) resolves as well
as a rec / uni. A public symbol that carries its own DeclId is a local
declaration. One that does not is a `fwd` re-export, followed to the module
that declares it, however many hops sit between them.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | a loaded root |
| `module_fqn` | the module's fully qualified name |
| `type_name` | a type declared there |
| **returns** | where it is declared, or none |

### record_site_at

```mach
pub fun record_site_at(itn: *mach.base.intern.Interner, alloc: *Allocator, own: mach.session.module.StableModuleId, own_fid: mach.base.source.FileId, own_a: *mach.front.ast.Ast, own_text: mach.lsp.positions.Text, decl: mach.front.ast.id.DeclId) opt[RecordSite]
```

a RecordSite for the rec / uni declaration `decl` in the active
buffer (`own` / `own_a` / `own_text`), or none when `decl` is not a rec / uni.
the buffer-side entry point for a cursor sitting on a field's own declaration
name: the decl is in the buffer being edited, so its Ast / file are the live
ones. the resulting site carries the declaring file and the interned record
name, the identity every other module's references are matched against

| Parameter | |
| :--- | :--- |
| `itn` | the interner the session's nominal types name records in |
| `alloc` | scratch allocator for the name copy handed to the interner |
| `own` | the buffer's own module id |
| `own_fid` | the buffer's own FileId |
| `own_a` | the buffer's live Ast |
| `own_text` | the buffer's text, as the request reads it |
| `decl` | the rec / uni DeclId in the buffer |
| **returns** | some(RecordSite), or none |

### type_site_in

```mach
pub fun type_site_in(w: *Workspace, root: *Root, own: mach.session.module.StableModuleId, own_fid: mach.base.source.FileId, own_a: *mach.front.ast.Ast, own_rr: *mach.front.resolve.ResolveResult, own_text: mach.lsp.positions.Text, tid: mach.type.kind.TypeId) opt[TypeSite]
```

the declaring site of a nominal TypeId, whatever its declaration
kind - the back-link `textDocument/typeDefinition` follows from a value to the
declaration that names its type

`RecordSite` answers the narrower question a field feature asks (where are this
type's fields), so it admits rec / uni only. A type reference carries no such
restriction, and a `tag` is the type of every `opt` and `res` a cursor can land
on, so reusing RecordSite here would answer null for the most common types in
the language. A pointer is peeled and a generic instance maps to its template,
both through `nominal_of`.

A type declared in the active buffer is interned under the buffer's synthetic
module id, which is not in the loaded module array, so the buffer's live Ast is
consulted first - the same split `record_decl_in` makes.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root the type was resolved under, or nil |
| `own` | the buffer's own module id |
| `own_fid` | the buffer's own FileId |
| `own_a` | the buffer's live Ast |
| `own_rr` | the buffer's resolution, or nil |
| `own_text` | the buffer's text, as the request reads it |
| `tid` | a TypeId, typically read from a SemaResult |
| **returns** | some(TypeSite), or none for a type with no nominal declaration |

### type_site_from

```mach
pub fun type_site_from(origin: mach.session.module.StableModuleId, decl: mach.front.ast.id.DeclId, fid: mach.base.source.FileId, a: *mach.front.ast.Ast, text: mach.lsp.positions.Text) opt[TypeSite]
```

build a TypeSite for the decl `decl` in `a` (backed by `file`), or
none when the decl is absent or declares no type name. the one place a new
type-declaring kind is admitted

| Parameter | |
| :--- | :--- |
| `origin` | module declaring the type |
| `decl` | its declaration |
| `fid` | its source file |
| `a` | the module's Ast |
| `text` | the file and its length |
| **returns** | the site |

### module_uri

```mach
pub fun module_uri(w: *Workspace, root: *Root, mid: mach.session.module.StableModuleId) str
```

a freshly built, normalized `file://` URI for loaded module `mid`'s
source file in `root` (from the root's path snapshot), owned by the caller, or
nil when there is no project, the id is out of range, or allocation fails

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root governing the request, or nil |
| `mid` | a loaded module id |
| **returns** | an owned URI, or nil |

### diagnostics_of

```mach
pub fun diagnostics_of(root: *Root) *mach.base.diagnostic.DiagnosticStore
```

the diagnostics a root's live snapshot recorded, located through the root's
Session sources. nil when no snapshot is live

| Parameter | |
| :--- | :--- |
| `root` | a root, or nil |
| **returns** | its snapshot's diagnostics, or nil |

### root_session

```mach
pub fun root_session(r: *Root) *mach.session.Session
```

the session a root's types and interners belong to

Rendering a type needs the session that interned it. a type id is meaningless
against any other.

| Parameter | |
| :--- | :--- |
| `r` | a root, or nil |
| **returns** | the session, or nil |

### root_count

```mach
pub fun root_count(w: *Workspace) u32
```

how many root slots the workspace holds

Slots are never removed, so an index is a durable handle across a walk.
some slots are empty and some hold roots that failed to load.

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| **returns** | the slot count |

### root_at

```mach
pub fun root_at(w: *Workspace, i: u32) *Root
```

the own world in slot `i`, or nil when the slot is empty or holds a world of
another target, whose modules its own world holds too

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `i` | a slot index |
| **returns** | the own world, or nil |

### world_target

```mach
pub fun world_target(r: *Root) str
```

the declared target a world of another target reads, or nil for a project's
own world and a world led by an artifact

| Parameter | |
| :--- | :--- |
| `r` | a root, or nil |
| **returns** | the target name, or nil |

### world_lead

```mach
pub fun world_lead(r: *Root) str
```

the artifact whose entry a world loads first, or nil

| Parameter | |
| :--- | :--- |
| `r` | a root, or nil |
| **returns** | the artifact name, or nil |

### root_is_loaded

```mach
pub fun root_is_loaded(r: *Root) bool
```

whether `r` holds a live snapshot that can be queried without rebuilding

| Parameter | |
| :--- | :--- |
| `r` | a root, or nil |
| **returns** | true when a snapshot is live |

### module_fqn

```mach
pub fun module_fqn(root: *Root, mid: mach.session.module.StableModuleId) str
```

the interned FQN of a loaded module, or nil

The name a module alias stands for. `module_uri` gives where it lives. this
gives what it is called, so hover can say `module std.text.string` rather than
echoing the `use` line the cursor is already on.

| Parameter | |
| :--- | :--- |
| `root` | the root owning the module |
| `mid` | module id within that root |
| **returns** | borrowed FQN text, or nil when the module is not loaded |

### module_by_fqn

```mach
pub fun module_by_fqn(root: *Root, fqn: str) opt[mach.session.module.StableModuleId]
```

the loaded module in `root` called `fqn`, or none

A name is the one identity that can cross from the client's buffer into this
root's snapshot: a `use` typed since the snapshot resolves to nothing there,
but the path it names is text, and this finds what that text means here.

| Parameter | |
| :--- | :--- |
| `root` | the root to search, or nil |
| `fqn` | a module path as written, `std.print` |
| **returns** | some(ModuleId), or none when no loaded module has that name |

### module_for_uri

```mach
pub fun module_for_uri(w: *Workspace, root: *Root, uri: str) opt[mach.session.module.StableModuleId]
```

the loaded module in `root` whose source file is the document
at `uri` (matched on the normalized filesystem path), or none. This is the
canonical document-to-ModuleEntry identity used for routing and views.
matching is lexical (`.` / `..` collapse only): the std fs surface exposes
neither realpath nor inode identity, so a buffer opened through a symlinked or
differently-cased path does not match its twin and that file is walked as a
separate module - yielding duplicate locations / a duplicate WorkspaceEdit key
for the same physical file

| Parameter | |
| :--- | :--- |
| `w` | the workspace |
| `root` | the root governing the request, or nil |
| `uri` | a document URI |
| **returns** | some(ModuleId), or none |

### is_project_module

```mach
pub fun is_project_module(root: *Root, mid: mach.session.module.StableModuleId) bool
```

whether loaded module `mid` in `root` belongs to the user's
own editable project rather than a dependency. False when the whole root is
vendored. Otherwise the snapshot's own root-membership answer.

| Parameter | |
| :--- | :--- |
| `root` | the root governing the request, or nil |
| `mid` | a loaded module id |
| **returns** | true for a project-owned module |

### has_project

```mach
pub fun has_project(w: *Workspace, uri: str) bool
```

whether a file URI has an ancestor mach.toml, without loading a project

| Parameter | |
| :--- | :--- |
| `w` | workspace allocator owner |
| `uri` | document URI |
| **returns** | true when project analysis is required |

