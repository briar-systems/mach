[mach](../README.md) / [compile](README.md) / **closure**

# mach.compile.closure

closure: how a build finds its dependency closure. every dependency is the directory its
key names under dep/, read through its manifest and refused unless its project id is that
key, and the closure is refused when a realized release is outside a version range one of
its manifests states; nothing here fetches, pins or checks a dependency against its
source, which is the dependency manager's (package.mach). a stale
or missing dependency surfaces as a build error that `mach dep pull` fixes. the located
closure then scopes the build: a dependency's own closure, the link requirements each
artifact cascades, and the template variables a manifest reads

Source: [`src/compile/closure.mach`](../../../src/compile/closure.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.compile.project`](project.md), [`mach.manifest.link`](../manifest/link.md), [`mach.manifest.load`](../manifest/load.md), [`mach.manifest.model`](../manifest/model.md), [`mach.manifest.template`](../manifest/template.md), [`mach.manifest.version`](../manifest/version.md), [`mach.session`](../session.md).

| Type | | |
| :--- | :--- | :--- |
| [`Check`](#check) | `rec` | the checks a caller holds each located edge to, nil for a build |
| [`Unmet`](#unmet) | `rec` | a compiler range the running compiler is outside of, stated by one manifest of the closure |
| [`Unrealized`](#unrealized) | `def` | what locating makes of a dependency nothing is realized for under dep/ |

| Functions | |
| :--- | :--- |
| [`root_dependency`](#root_dependency) | the root manifest's own declaration of a dependency |
| [`unrealized_at`](#unrealized_at) | whether nothing is realized at `dep_dir`: it is absent, or a directory holding no manifest, as a fresh clone leaves for a former gitlink or a branch switch leaves for files git removed |
| [`cycle_refused`](#cycle_refused) | the refusal of a dependency that is reached again while what it reaches is still being resolved |
| [`compiler_admits`](#compiler_admits) | whether the running compiler satisfies the range `r` |
| [`compiler_admitted`](#compiler_admitted) | whether the running compiler satisfies `text`, a range read raw from a manifest no check has passed; a range that does not parse counts as unmet |
| [`range_outside`](#range_outside) | `text`, a compiler range read raw from a manifest before its schema, parsed, when the running compiler is outside it; none when it is not, or when it does not parse, which is the schema's to refuse |
| [`compiler_outside`](#compiler_outside) | whether `text` is a range the running compiler is outside of, as `range_outside` reads it |
| [`unmet_names`](#unmet_names) | whether `unmet` already names the dependency `key` |
| [`admitted`](#admitted) | what a dependency's manifest is held to as read, before its schema: the identity rule, then the compiler range |
| [`unaccepted`](#unaccepted) | the refusal of a closure that does not accept the running compiler, naming every unmet range with who states it and pointing at the first |
| [`repin_remedy`](#repin_remedy) | the way out of a pin outside a selection: re-pin it, and for a requirer's selection also the root override; the root's own selection has nothing above it to override it |
| [`range_admits`](#range_admits) | whether `have`, a version as a realized manifest states it, is inside the range `r`; a version that does not parse is inside none |
| [`version_unmet`](#version_unmet) | the refusal of a dependency realized at a release outside a range its closure states |
| [`ranges_met`](#ranges_met) | hold a located closure to every version range it states: each dependency's realized release is inside the range of every manifest that selects it by `version`, the root's first and then each dependency's in closure order |
| [`running_mach_range_floor`](#running_mach_range_floor) | mach_range_floor for this compiler |
| [`running_floor_of`](#running_floor_of) | state the running compiler's floor as the compiler range of `m`, a manifest the compiler makes for a build that reads none from a file |
| [`check_dep_root`](#check_dep_root) | whether the dependency root exists; err when it is anything but a physical directory |
| [`locate`](#locate) | locate a root manifest's dependency closure as a build reads it: every dependency is the directory its key names under dep/, read through its manifest, and each realized release held to every version range the closure states for it |
| [`adopt`](#adopt) | the cell `p` configures compiles against `c`: its `deps` borrow every entry |
| [`scope_closure_to_dependency`](#scope_closure_to_dependency) | make a resolved closure the closure of one of its dependencies: the dependency's entry becomes `p.config.owner` and `p.config.deps` keeps only what it reaches through its own edges, in closure order |
| [`resolve_requirement_scopes`](#resolve_requirement_scopes) | the requirement scope of each project a configured cell compiles: the declaring project's, holding the cell artifact's requirements, then one per closure dependency, holding what its export library artifact requires |
| [`resolve_cascade_libs`](#resolve_cascade_libs) | collect the exported `[link.*]` entries of the cell's dependencies that match its target each dependency is walked after the dependencies it reaches |
| [`check_realized`](#check_realized) | refuse a dependency checkout a build cannot read: nothing realized at `dep_dir` (absent, or a directory holding no manifest), or a symlink or other entry in its place |
| [`diag_dep_manifest_error`](#diag_dep_manifest_error) | the message for a dependency whose manifest cannot be read |
| [`dep_manifest_refused`](#dep_manifest_refused) | `read_err`, a failure to read or parse the manifest of the dependency `alias`, worded as one, with a note naming `chain`, the projects from the root that reach it |
| [`check_dep_identity`](#check_dep_identity) | the manifest key, the directory under dep/ and the project id are one name |
| [`build_dep_root`](#build_dep_root) | the directory a dependency is realized in, `<project_root>/<dir_dep>/<alias>` |
| [`cell_tmpl_vars`](#cell_tmpl_vars) | the template values a manifest of the cell expands in: its target, profile and artifact requirements |
| [`owner_tmpl_vars`](#owner_tmpl_vars) | `cell_tmpl_vars` whose `{artifact.<id>.out}` resolves in the requirement scope of the project `owner` names, empty when the cell binds no scope for it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `DEP_ROOT_REFUSED` | `str` | `"dependency root 'dep' must be a physical directory, not a symlink or another kind of entry"` | `dep` is the project's reserved dependency root: absent, or a physical directory |
| `UNREALIZED_REFUSED` | `Unrealized` | `0` | a build needs every dependency, so it is refused, naming `mach dep pull` |
| `UNREALIZED_UNBUILT` | `Unrealized` | `1` | a dependency never realized was never built: it is left out with what it would reach, and an edge to it names no project |
| `DEP_DIR` | `str` | `"dep"` | the directory of a project its dependencies are realized under, one directory for each id |

## Types

### Check

```mach
pub rec Check {
    ctx:      ptr;
    located:  LocatedFn;
    release:  ReleaseFn;
    selector: SelectorFn;
}
```

the checks a caller holds each located edge to, nil for a build

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | the caller's state, passed to each check |
| `located` | `LocatedFn` | checks one located dependency, as LocatedFn states |
| `release` | `ReleaseFn` | holds a release-selecting edge to the release rule, as ReleaseFn states |
| `selector` | `SelectorFn` | checks a requirer's declaration against what it reaches, as SelectorFn states |

### Unmet

```mach
pub rec Unmet {
    key:   mach.base.intern.StrId;
    who:   mach.base.intern.StrId;
    range: mach.base.intern.StrId;
    at:    mach.base.source.Location;
}
```

a compiler range the running compiler is outside of, stated by one manifest of the closure

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `mach.base.intern.StrId` | the dependency's key, nil for the root |
| `who` | `mach.base.intern.StrId` | who states it, as the refusal names it: the chain that reaches a dependency |
| `range` | `mach.base.intern.StrId` | the range as written |
| `at` | `mach.base.source.Location` | where the range is written |

### Unrealized

```mach
pub def Unrealized: u8
```

what locating makes of a dependency nothing is realized for under dep/

## Functions

### root_dependency

```mach
pub fun root_dependency(root_m: *mach.manifest.model.Manifest, name: mach.base.intern.StrId) *mach.manifest.model.DepDef
```

the root manifest's own declaration of a dependency

| Parameter | |
| :--- | :--- |
| `root_m` | the root manifest |
| `name` | the dependency's key |
| **returns** | the declaration, borrowed from `root_m`, or nil when the root declares no such dependency |

### unrealized_at

```mach
pub fun unrealized_at(alloc: *std.allocator.Allocator, dep_dir: str) res[bool, mach.base.fail.Fail]
```

whether nothing is realized at `dep_dir`: it is absent, or a directory holding no manifest,
as a fresh clone leaves for a former gitlink or a branch switch leaves for files git removed.
a symlink, a checkout's .git or a directory holding a manifest is something, which locating
it then judges

### cycle_refused

```mach
pub fun cycle_refused(alloc: *std.allocator.Allocator, chain: str, id: str) mach.base.fail.Fail
```

the refusal of a dependency that is reached again while what it reaches is still being resolved

| Parameter | |
| :--- | :--- |
| `alloc` | allocates the refusal's text |
| `chain` | the chain of projects from the root to the edge that closes the cycle |
| `id` | the project the edge reaches again, the root among them |
| **returns** | the refusal, naming the chain |

### compiler_admits

```mach
pub fun compiler_admits(r: *mach.manifest.version.Range) bool
```

whether the running compiler satisfies the range `r`

### compiler_admitted

```mach
pub fun compiler_admitted(text: str) bool
```

whether the running compiler satisfies `text`, a range read raw from a manifest no check
has passed; a range that does not parse counts as unmet

### range_outside

```mach
pub fun range_outside(text: str) opt[mach.manifest.version.Range]
```

`text`, a compiler range read raw from a manifest before its schema, parsed, when the running
compiler is outside it; none when it is not, or when it does not parse, which is the
schema's to refuse. the range borrows from `text`

### compiler_outside

```mach
pub fun compiler_outside(text: str) bool
```

whether `text` is a range the running compiler is outside of, as `range_outside` reads it

### unmet_names

```mach
pub fun unmet_names(unmet: *Vector[Unmet], key: mach.base.intern.StrId) bool
```

whether `unmet` already names the dependency `key`

### admitted

```mach
pub fun admitted(s: *mach.session.Session, key: str, chain: str, doc: *mach.manifest.load.Doc) res[opt[Unmet], mach.base.fail.Fail]
```

what a dependency's manifest is held to as read, before its schema: the identity rule, then
the compiler range. a manifest written for another compiler may lack or misspell keys this
one requires, so a range the running compiler is outside of stops it before the schema
reads it, and the closure is refused once with every such range. an id or a range it does
not state, or a range that does not parse, is the schema's to refuse

| Parameter | |
| :--- | :--- |
| `s` | the session, which interns the unmet range |
| `key` | the dependency's key |
| `chain` | the chain that reaches it |
| `doc` | its manifest, read |
| **returns** | the range it states that the running compiler is outside of, none when the schema is to read it; err when it realizes another project |

### unaccepted

```mach
pub fun unaccepted(s: *mach.session.Session, alloc: *std.allocator.Allocator, unmet: *Vector[Unmet]) mach.base.fail.Fail
```

the refusal of a closure that does not accept the running compiler, naming every unmet range
with who states it and pointing at the first

### repin_remedy

```mach
pub fun repin_remedy(a: *std.allocator.Allocator, id: str, root: str, root_own: bool) res[str, mach.base.fail.Fail]
```

the way out of a pin outside a selection: re-pin it, and for a requirer's selection also
the root override; the root's own selection has nothing above it to override it

| Parameter | |
| :--- | :--- |
| `a` | allocates the text |
| `id` | the dependency identity |
| `root` | the project root, as the remedy names it |
| `root_own` | the root declares the identity itself |
| **returns** | the remedy, err when it cannot be formatted |

### range_admits

```mach
pub fun range_admits(r: *mach.manifest.version.Range, have: str) bool
```

whether `have`, a version as a realized manifest states it, is inside the range `r`; a
version that does not parse is inside none

### version_unmet

```mach
pub fun version_unmet(a: *std.allocator.Allocator, alias: str, chain: str, want: str, have: str, root: str, root_own: bool) mach.base.fail.Fail
```

the refusal of a dependency realized at a release outside a range its closure states

| Parameter | |
| :--- | :--- |
| `a` | allocates the text |
| `alias` | the dependency's key |
| `chain` | the requiring chain, ending at the dependency |
| `want` | the range as written |
| `have` | the version the realized manifest states |
| `root` | the project root, as the remedy names it |
| `root_own` | the root states the range itself |

### ranges_met

```mach
pub fun ranges_met(s: *mach.session.Session, alloc: *std.allocator.Allocator, root_m: *mach.manifest.model.Manifest, project_root: str,
    deps: *mach.compile.project.DepEntry, dep_count: u32) err[mach.base.fail.Fail]
```

hold a located closure to every version range it states: each dependency's realized
release is inside the range of every manifest that selects it by `version`, the root's
first and then each dependency's in closure order. this reads only what dep/ holds, so a
build, `mach dep pull` and `mach dep verify` refuse the same closures

| Parameter | |
| :--- | :--- |
| `s` | the session |
| `alloc` | allocates a refusal's text |
| `root_m` | the root manifest |
| `project_root` | the root project's directory |
| `deps` | the located closure |
| `dep_count` | its length |
| **returns** | err naming the first range a realized release is outside of, as `dep.version_unmet` with the requiring chain |

### running_mach_range_floor

```mach
pub fun running_mach_range_floor(a: *std.allocator.Allocator) res[str, std.format.FormatError]
```

mach_range_floor for this compiler

### running_floor_of

```mach
pub fun running_floor_of(s: *mach.session.Session, alloc: *std.allocator.Allocator, m: *mach.manifest.model.Manifest) err[mach.base.fail.Fail]
```

state the running compiler's floor as the compiler range of `m`, a manifest the compiler
makes for a build that reads none from a file

### check_dep_root

```mach
pub fun check_dep_root(a: *std.allocator.Allocator, project_root: str) res[bool, mach.base.fail.Fail]
```

whether the dependency root exists; err when it is anything but a physical directory. a
refusal's text is allocated in `a`

### locate

```mach
pub fun locate(s: *mach.session.Session, alloc: *std.allocator.Allocator, m: *mach.manifest.model.Manifest, project_root: str,
    check: *Check, unrealized: Unrealized) res[mach.compile.project.Closure, mach.base.fail.Fail]
```

locate a root manifest's dependency closure as a build reads it: every
dependency is the directory its key names under dep/, read through its
manifest, and each realized release held to every version range the closure
states for it. nothing is checked against git, a pin or another selector; `mach dep
pull` realizes what is missing and `mach dep verify` checks what exists. a root with
no dependency still has its compiler range checked

| Parameter | |
| :--- | :--- |
| `s` | interns the names the manifests carry |
| `alloc` | owns the closure |
| `m` | the root manifest |
| `project_root` | the root project's directory |
| `check` | what each located edge is also held to, or nil for a build, which locates only |
| `unrealized` | what a dependency nothing is realized for is |
| **returns** | the closure; err naming a missing dependency, an unreadable manifest, a cycle, an unaccepted compiler range, an unmet version range when `unrealized` refuses, or the first edge that does not hold to `check` |

### adopt

```mach
pub fun adopt(p: *mach.compile.project.Project, c: *mach.compile.project.Closure) err[mach.base.fail.Fail]
```

the cell `p` configures compiles against `c`: its `deps` borrow every entry

| Parameter | |
| :--- | :--- |
| `c` | outlives the project |

### scope_closure_to_dependency

```mach
pub fun scope_closure_to_dependency(p: *mach.compile.project.Project, owner: str) err[mach.base.fail.Fail]
```

make a resolved closure the closure of one of its dependencies: the dependency's
entry becomes `p.config.owner` and `p.config.deps` keeps only what it reaches
through its own edges, in closure order. the entries stay the closure's

| Parameter | |
| :--- | :--- |
| `p` | a project whose `p.config.deps` holds the root's resolved closure |
| `owner` | the dependency's project id |
| **returns** | ok; err when the closure holds no such dependency |

### resolve_requirement_scopes

```mach
pub fun resolve_requirement_scopes(p: *mach.compile.project.Project, root: *mach.manifest.model.Manifest, profile: str) err[mach.base.fail.Fail]
```

the requirement scope of each project a configured cell compiles: the declaring
project's, holding the cell artifact's requirements, then one per closure
dependency, holding what its export library artifact requires

| Parameter | |
| :--- | :--- |
| `p` | a configured project whose `art_reqs` and `deps` are resolved |
| `root` | the root manifest, whose out and profile the dependencies' outputs expand in |
| `profile` | the resolved profile name |
| **returns** | ok with `p.config.req_scopes` set; err from output expansion |

### resolve_cascade_libs

```mach
pub fun resolve_cascade_libs(p: *mach.compile.project.Project, isa: mach.base.intern.StrId, os: mach.base.intern.StrId, abi: mach.base.intern.StrId,
    own_libs: *mach.manifest.link.LinkRequirement, own_count: u32) err[mach.base.fail.Fail]
```

collect the exported `[link.*]` entries of the cell's dependencies that match its target
each dependency is walked after the dependencies it reaches

| Parameter | |
| :--- | :--- |
| `p` | configured project whose `cascade_libs` are replaced |
| `isa` | the target's architecture |
| `os` | the target's system |
| `abi` | the target's abi |
| `own_libs` | the cell's own link requirements, into which an entry naming the same library merges |
| `own_count` | length of `own_libs` |
| **returns** | ok, or a failure on a dependency cycle, an entry that cannot be expanded, a library stated with two versions, a framework stated in two directories, or an allocation or merge of link claims |

### check_realized

```mach
pub fun check_realized(s: *mach.session.Session, alias: str, dep_dir: str, root: str) err[mach.base.fail.Fail]
```

refuse a dependency checkout a build cannot read: nothing realized at `dep_dir` (absent, or a
directory holding no manifest), or a symlink or other entry in its place

### diag_dep_manifest_error

```mach
pub fun diag_dep_manifest_error(s: *mach.session.Session, alias: str, read_err: str) res[str, mach.base.fail.Fail]
```

the message for a dependency whose manifest cannot be read

| Parameter | |
| :--- | :--- |
| `s` | session whose build allocator holds the message |
| `alias` | the dependency's key |
| `read_err` | why the read failed |
| **returns** | the message, or the failure of formatting it |

### dep_manifest_refused

```mach
pub fun dep_manifest_refused(s: *mach.session.Session, a: *std.allocator.Allocator, alias: str, chain: str, read_err: mach.base.fail.Fail) mach.base.fail.Fail
```

`read_err`, a failure to read or parse the manifest of the dependency `alias`, worded as one,
with a note naming `chain`, the projects from the root that reach it. `a` owns the failure's
places, the note among them

### check_dep_identity

```mach
pub fun check_dep_identity(s: *mach.session.Session, key: str, declared: str) err[mach.base.fail.Fail]
```

the manifest key, the directory under dep/ and the project id are one name

### build_dep_root

```mach
pub fun build_dep_root(alloc: *std.allocator.Allocator, project_root: str, dir_dep: str, alias: str) res[str, mach.base.fail.Fail]
```

the directory a dependency is realized in, `<project_root>/<dir_dep>/<alias>`

| Parameter | |
| :--- | :--- |
| `alloc` | allocator for the path |
| `project_root` | the project directory |
| `dir_dep` | the dependency root under it |
| `alias` | the dependency's key |
| **returns** | the path, owned by the caller in `alloc`, or the allocation failure |

### cell_tmpl_vars

```mach
pub fun cell_tmpl_vars(p: *mach.compile.project.Project) mach.manifest.template.Values
```

the template values a manifest of the cell expands in: its target, profile and artifact requirements

| Parameter | |
| :--- | :--- |
| `p` | configured project whose target entry, profile and requirements are read |
| **returns** | the values, borrowing from the project |

### owner_tmpl_vars

```mach
pub fun owner_tmpl_vars(p: *mach.compile.project.Project, owner: str) mach.manifest.template.Values
```

`cell_tmpl_vars` whose `{artifact.<id>.out}` resolves in the requirement scope
of the project `owner` names, empty when the cell binds no scope for it. a
dependency's scope is its export library's, which a refusal names

