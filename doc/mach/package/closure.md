[mach](../README.md) / [package](README.md) / **closure**

# mach.package.closure

closure: the walk every dependency command shares. it reads the root's declarations,
then the declarations of each realized dependency, whether it was reached by a version
range, a git ref or a path; the root's dep/ holds every identity once, and every identity
a source realizes is pinned in the root manifest:

- the pin of an identity is the `pin` of the root's `[dep.<id>]` table: the root's own
  declaration, or for an identity it reaches through another dependency a table of the pin
  alone. pull realizes that pin into dep/\<id> as files and records there which one it holds,
  and nothing else is read: no repository and no record outside the manifest
- a range a dependency declares resolves with the root's own (mach dep add, mach dep
  update), whether the dependency was reached by a ref or a path: when the root has no pin
  for the identity yet, it is seeded by the dependency's own pin for it, update --all moves
  it to the highest release every range admits, and a root declaration of the same identity
  overrides it
- an identity a source realizes with no pin in the root manifest is refused with `run mach
  dep update <root> <id>`, which pins it whether the root or a dependency declares it

Source: [`src/package/closure.mach`](../../../src/package/closure.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.manifest.load`](../manifest/load.md), [`mach.manifest.version`](../manifest/version.md), [`mach.package.report`](report.md), [`mach.package.source`](source.md), [`mach.report.layout`](../report/layout.md), [`mach.session`](../session.md).

| Type | | |
| :--- | :--- | :--- |
| [`Operation`](#operation) | `rec` | one operation on a project's dependencies: the session and storage it works in, the project root, the checkouts table of the source member, and where it reports |
| [`RangeDecl`](#rangedecl) | `rec` | a further range declared for the identity of a request by another requirer: the closure keeps one request per identity, and every range on it takes part in resolution |
| [`Request`](#request) | `rec` | one declared dependency of the closure |
| [`Overridden`](#overridden) | `rec` | a requirement a root declaration replaced: `chain` asked for `asked` |
| [`Walk`](#walk) | `rec` | how a closure walk reads a dependency a source realizes: from what dep/\<id> holds, or when `realize`, a fixed selection is first brought to the identity the walk chooses for it, its pin or the identity its selector names |

| Functions | |
| :--- | :--- |
| [`init`](#init) | open an operation on the project at `root`, which need not exist yet, released with `dnit` |
| [`dnit`](#dnit) | release the operation; err names the releases table's scratch it could not remove, once the rest is released |
| [`ended`](#ended) | `outcome` of the work an operation held, then the operation released: a failure to release it is the outcome when the work succeeded, and is reported beside it otherwise |
| [`releases`](#releases) | the releases table of the operation, opened by its first resolution as `walk` reads: offline or not, and announcing each url it reads from the network unless quiet |
| [`selects_release`](#selects_release) | a release-selected git dependency: its requirements are the chosen release's |
| [`realize`](#realize) | walk and realize the closure into `reqs`, the root's manifest read from `candidate` when it is not nil and otherwise from the project; every dependency a source realizes is brought to the pin that manifest holds |
| [`ranges_held`](#ranges_held) | hold the closure `doc` declares, as dep/ now holds it, to every version range it states, as a build locates and holds it, so a command that realizes a closure never leaves one a build refuses |
| [`pin_command`](#pin_command) | the command that pins and realizes a version-selected dependency with no checkout yet; pull's refusal and init's note on a dependency it could not realize both name it |
| [`unpinned_refusal`](#unpinned_refusal) | the refusal text for a dependency a source realizes, which the root manifest does not pin |
| [`place`](#place) | bring dep/\<id> to the files of `identity` unless it holds them already, recording on `r` what it held and the release found at `identity`: the source writes them into a staging directory beside dep/\<id>, which replaces dep/\<id> whole once they are in place, so a failure leaves dep/\<id> as it was |
| [`said`](#said) | say what a command did to each dependency of the closure `reqs`, in closure order: a path dependency's copy as its sync left it, and a git dependency's pin as moved from the pin `before` held for it, the manifest as the command found it (nil for a command that moves no pin), and otherwise from what dep/\<id> held |
| [`stated_release`](#stated_release) | the release a realized tree at `dir` states, its manifest's `project.version` owned by `a`: the release published at its pin, as resolution reads a release's version from its manifest |
| [`selector_of`](#selector_of) | what a git dependency selects its pin by, as a result's field names it: its ref, or its version range under `range` |
| [`index`](#index) | the position of an identity among the requests |
| [`requests_dnit`](#requests_dnit) | free every request and then the vector itself |
| [`declared`](#declared) | the root's own declarations in its manifest `doc`, appended to `reqs` |
| [`root_pin`](#root_pin) | the pin the root manifest `root` holds for identity `id`, "" when it holds none |
| [`pin_record`](#pin_record) | whether the root manifest's `[dep.<key>]` table holds a pin alone, pinning an identity the root reaches but does not declare |
| [`conflict_text`](#conflict_text) | the example table is valid TOML as printed: values are escaped as the manifest writer would write them |
| [`preflight`](#preflight) | walk the closure the manifest `doc` declares into `reqs`, reading each dependency's manifest from what dep/\<id> holds and a path dependency's from its source |
| [`effects`](#effects) | a note for each change made before a failure, which the caller shows after it |
| [`root_id_of`](#root_id_of) | the id a root manifest that passed its schema check declares, which the schema requires, so every chain a dependency command names starts with it |
| [`key_text`](#key_text) | a string key as the dependency commands read it: absent reads as empty |
| [`root_manifest`](#root_manifest) | the root project's manifest, held to every check the manifest makes before a dependency command acts on it: it is the user's own, so unlike a dependency's it is never read past a refusal |
| [`parse_file`](#parse_file) | read and parse a manifest file, naming the file when it is not valid TOML |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COPY_NONE` | `u8` | `0` |  |

## Types

### Operation

```mach
pub rec Operation {
    s:             *mach.session.Session;
    a:             *std.allocator.Allocator;
    root:          str;
    checkouts:     mach.package.source.Checkouts;
    rep:           *mach.package.report.Report;
    releases:      mach.package.source.Releases;
    releases_open: bool;
    synced:        str;
}
```

one operation on a project's dependencies: the session and storage it works in, the
project root, the checkouts table of the source member, and where it reports. `releases`
is the one table every resolution of the operation reads a url's releases from, so a url is
listed and its manifests fetched once however many times the operation resolves; it is
opened by the first resolution, and `releases_open` says whether it has been. `synced` is
the id of the path dependency whose copy the operation has already synced, nil before one

### RangeDecl

```mach
pub rec RangeDecl {
    range:    str;
    admits:   mach.manifest.version.Range;
    requirer: str;
}
```

a further range declared for the identity of a request by another requirer: the closure
keeps one request per identity, and every range on it takes part in resolution

| Field | Type | |
| :--- | :--- | :--- |
| `range` | `str` | the range as written |
| `admits` | `mach.manifest.version.Range` | `range` parsed, borrowing from it |
| `requirer` | `str` | who declares it |

### Request

```mach
pub rec Request {
    id:           str;
    url:          str;
    src_path:     str;
    ref:          str;
    version:      str;
    chain:        str;
    requirer:     str;
    root_decl:    bool;
    is_git:       bool;
    via_release:  bool;
    pin:          str;
    seed:         str;
    release:      str;
    held:         str;
    held_release: str;
    effect:       str;
    range:        opt[mach.manifest.version.Range];
    also:         Vector[RangeDecl];
    decl:         str;
    overrode:     Vector[Overridden];
    copied:       u8;
}
```

one declared dependency of the closure. `via_release` marks a declaration read from a
manifest reached through a release-selected edge, whose requirements the resolver reads
itself from the chosen release; every other declaration is the closure's own. `pin` is the
identity the root manifest pins it at, "" when it pins none, and a realizing walk sets it to
the identity it chose for a fixed selection. `seed` is the declaring dependency's own pin
for a range it declares, nil when it has none. `release` is the release a realizing walk
found at the pin of a range, as the manifest there states it, nil before one is found.
`held` is the identity dep/\<id> held when the walk replaced it, "" for none, and nil while
the walk has not changed dep/\<id>; `held_release` is the release those files stated, nil
where they stated none or select no release. `decl` is the request's selector as its
manifest line spells it; `overrode` holds, on a root declaration by `ref` or `path`, every
differing requirement of the same identity it replaced; `copied` is what realizing a path dependency did to its copy, COPY_NONE or one of
package_path's copy outcomes

### Overridden

```mach
pub rec Overridden {
    chain: str;
    asked: str;
}
```

a requirement a root declaration replaced: `chain` asked for `asked`

### Walk

```mach
pub rec Walk {
    offline: bool;
    all:     bool;
    name:    str;
    quiet:   bool;
    realize: bool;
}
```

how a closure walk reads a dependency a source realizes: from what dep/\<id> holds, or when
`realize`, a fixed selection is first brought to the identity the walk chooses for it, its
pin or the identity its selector names. a branch keeps its pin unless the walk moves it:
every one under `all`, or the identity `name` names. `offline` reaches no source, and a walk
that reads releases from the network says so first unless `quiet`

## Functions

### init

```mach
pub fun init(s: *mach.session.Session, a: *std.allocator.Allocator, root: str, rep: *mach.package.report.Report) res[Operation, mach.base.fail.Fail]
```

open an operation on the project at `root`, which need not exist yet, released with `dnit`

### dnit

```mach
pub fun dnit(op: *Operation) err[mach.base.fail.Fail]
```

release the operation; err names the releases table's scratch it could not remove, once the
rest is released

### ended

```mach
pub fun ended(op: *Operation, outcome: err[mach.base.fail.Fail]) err[mach.base.fail.Fail]
```

`outcome` of the work an operation held, then the operation released: a failure to release
it is the outcome when the work succeeded, and is reported beside it otherwise

### releases

```mach
pub fun releases(op: *Operation, walk: *Walk) res[*mach.package.source.Releases, mach.base.fail.Fail]
```

the releases table of the operation, opened by its first resolution as `walk` reads: offline
or not, and announcing each url it reads from the network unless quiet. every later
resolution of the operation reads the same table

### selects_release

```mach
pub fun selects_release(r: *Request) bool
```

a release-selected git dependency: its requirements are the chosen release's

### realize

```mach
pub fun realize(op: *Operation, reqs: *Vector[Request], quiet: bool, offline: bool, verify_only: bool,
    candidate: *mach.manifest.load.Doc) err[mach.base.fail.Fail]
```

walk and realize the closure into `reqs`, the root's manifest read from `candidate` when
it is not nil and otherwise from the project; every dependency a source realizes is brought
to the pin that manifest holds. `verify_only` realizes nothing and refuses a directory under
dep/ outside the closure, where a realizing walk notes and retains it

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `reqs` | receives the closure, which the caller frees |
| `quiet` | report no results; what the walk did to each dependency is recorded on its request, which `said` reports |
| `offline` | fetch nothing |
| `verify_only` | change nothing |
| `candidate` | the root manifest, or nil to read it from the project |
| **returns** | err naming the first failure |

### ranges_held

```mach
pub fun ranges_held(op: *Operation, doc: *mach.manifest.load.Doc) err[mach.base.fail.Fail]
```

hold the closure `doc` declares, as dep/ now holds it, to every version range it states,
as a build locates and holds it, so a command that realizes a closure never leaves one a
build refuses

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `doc` | the root manifest the closure was realized for |
| **returns** | err naming the first range a realized release is outside of |

### pin_command

```mach
pub fun pin_command(a: *std.allocator.Allocator, root: str, id: str) res[str, mach.base.fail.Fail]
```

the command that pins and realizes a version-selected dependency with no checkout yet;
pull's refusal and init's note on a dependency it could not realize both name it

### unpinned_refusal

```mach
pub fun unpinned_refusal(a: *std.allocator.Allocator, root: str, r: *Request) res[str, mach.base.fail.Fail]
```

the refusal text for a dependency a source realizes, which the root manifest does not pin

| Parameter | |
| :--- | :--- |
| `a` | allocates the text, which the caller owns |
| `root` | the project root, as the command names it |
| `r` | the request, whose selection the text names |
| **returns** | the text naming the command that pins it, err when it cannot be formatted |

### place

```mach
pub fun place(op: *Operation, r: *Request, identity: str, offline: bool) res[bool, mach.base.fail.Fail]
```

bring dep/\<id> to the files of `identity` unless it holds them already, recording on `r`
what it held and the release found at `identity`: the source writes them into a staging
directory beside dep/\<id>, which replaces dep/\<id> whole once they are in place, so a
failure leaves dep/\<id> as it was. the realized tree's own dep/ is dropped, since the root's
dep/ owns the flat closure

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `r` | the request, its source and selection |
| `identity` | the identity to realize |
| `offline` | fetch nothing |
| **returns** | whether dep/\<id> changed, err naming the failure |

### said

```mach
pub fun said(op: *Operation, reqs: *Vector[Request], before: *mach.manifest.load.Doc, also: *Vector[Request], unchanged: bool)
```

say what a command did to each dependency of the closure `reqs`, in closure order: a path
dependency's copy as its sync left it, and a git dependency's pin as moved from the pin
`before` held for it, the manifest as the command found it (nil for a command that moves no
pin), and otherwise from what dep/\<id> held. a request of `reqs` that left dep/\<id> as it
was takes what dep/\<id> held from its request in `also`, an earlier walk of the same command
that realized it (nil for none). a dependency neither moved is said unchanged when
`unchanged` asks

### stated_release

```mach
pub fun stated_release(op: *Operation, a: *std.allocator.Allocator, dir: str) res[str, mach.base.fail.Fail]
```

the release a realized tree at `dir` states, its manifest's `project.version` owned by `a`:
the release published at its pin, as resolution reads a release's version from its manifest

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `a` | allocates the version text, which the caller owns |
| `dir` | the realized tree |
| **returns** | the version text, "" when the manifest states none; err when it cannot be read |

### selector_of

```mach
pub fun selector_of(ref: str, range: str) mach.report.layout.Field
```

what a git dependency selects its pin by, as a result's field names it: its ref, or its
version range under `range`

### index

```mach
pub fun index(reqs: *Vector[Request], id: str) i64
```

the position of an identity among the requests

| Parameter | |
| :--- | :--- |
| `reqs` | the closure |
| `id` | the identity to find |
| **returns** | its index, -1 when no request has it |

### requests_dnit

```mach
pub fun requests_dnit(a: *std.allocator.Allocator, requests: *Vector[Request])
```

free every request and then the vector itself

| Parameter | |
| :--- | :--- |
| `a` | the allocator that owns the requests' strings |
| `requests` | the vector to release |

### declared

```mach
pub fun declared(s: *mach.session.Session, a: *std.allocator.Allocator, reqs: *Vector[Request], root: str, doc: *mach.manifest.load.Doc) err[mach.base.fail.Fail]
```

the root's own declarations in its manifest `doc`, appended to `reqs`

### root_pin

```mach
pub fun root_pin(root: *mach.manifest.load.Doc, id: str) str
```

the pin the root manifest `root` holds for identity `id`, "" when it holds none

### pin_record

```mach
pub fun pin_record(t: *toml.value.Table) bool
```

whether the root manifest's `[dep.<key>]` table holds a pin alone, pinning an identity the
root reaches but does not declare

### conflict_text

```mach
pub fun conflict_text(a: *std.allocator.Allocator, subject: *Request, x: *Request, y: *Request) res[str, mach.base.fail.Fail]
```

the example table is valid TOML as printed: values are escaped as the
manifest writer would write them

### preflight

```mach
pub fun preflight(op: *Operation, doc: *mach.manifest.load.Doc, reqs: *Vector[Request], walk: *Walk) err[mach.base.fail.Fail]
```

walk the closure the manifest `doc` declares into `reqs`, reading each dependency's manifest
from what dep/\<id> holds and a path dependency's from its source. a dependency a source
realizes that dep/\<id> does not hold is in the closure with nothing read past it. a walk that
realizes first brings each fixed selection the closure's own manifests declare to the
identity it chooses for it (`choose`), recorded as the request's pin

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `doc` | the root manifest |
| `reqs` | receives the closure, which the caller frees |
| `walk` | how the walk reads and moves fixed selections |
| **returns** | err naming the first failure |

### effects

```mach
pub fun effects(op: *Operation, reqs: *Vector[Request])
```

a note for each change made before a failure, which the caller shows after it

### root_id_of

```mach
pub fun root_id_of(doc: *mach.manifest.load.Doc) str
```

the id a root manifest that passed its schema check declares, which the schema requires, so
every chain a dependency command names starts with it

### key_text

```mach
pub fun key_text(t: *toml.value.Table, key: str) str
```

a string key as the dependency commands read it: absent reads as empty

### root_manifest

```mach
pub fun root_manifest(op: *Operation) res[mach.manifest.load.Doc, mach.base.fail.Fail]
```

the root project's manifest, held to every check the manifest makes before a dependency
command acts on it: it is the user's own, so unlike a dependency's it is never read past a
refusal

| Parameter | |
| :--- | :--- |
| `op` | the operation, on the project root |
| **returns** | the document, which the caller frees with doc_dnit; err when it cannot be read or is refused |

### parse_file

```mach
pub fun parse_file(a: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, p: str) res[mach.manifest.load.Doc, mach.base.fail.Fail]
```

read and parse a manifest file, naming the file when it is not valid TOML

| Parameter | |
| :--- | :--- |
| `a` | allocates the document, which the caller frees with doc_dnit |
| `sources` | the source map the file is registered in |
| `p` | the manifest path |
| **returns** | the document, err when it cannot be read or parsed |

