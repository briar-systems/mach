[mach](../README.md) / [package](README.md) / **info**

# mach.package.info

info: one dependency in depth, as `mach dep info` shows it. a remote is read at a release, by
default its latest: the manifest it ships, its targets and dependencies. a dependency the
project declares adds the project's view: its selector, its pin and the state of its copy, the
closure's requirers of it, read from the manifests the closure realizes, and the manifest at
its pin. either way the releases published at its source are listed newest first, each judged
by the running compiler, by the root's range and by every other requirer's range, each check
made against the release directly rather than by solving again. what the source refuses to
take as a candidate is listed too, with why. every text is data: the command words it

Source: [`src/package/info.mach`](../../../src/package/info.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.manifest.operation`](../manifest/operation.md), [`mach.manifest.version`](../manifest/version.md), [`mach.package.closure`](closure.md), [`mach.package.list`](list.md).

| Type | | |
| :--- | :--- | :--- |
| [`Check`](#check) | `def` | how a check judged a release |
| [`Requirer`](#requirer) | `rec` | one project of the closure that requires the dependency |
| [`Release`](#release) | `rec` | one release published at the source |
| [`Ask`](#ask) | `rec` | what `mach dep info` asks |
| [`Info`](#info) | `rec` | one dependency in depth |

| Functions | |
| :--- | :--- |
| [`of`](#of) | one dependency in depth, as `ask` names it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `UNCHECKED` | `Check` | `0` | the check was not made: it has nothing to judge by, or an earlier check refused the release |
| `PASSED` | `Check` | `1` |  |
| `REFUSED` | `Check` | `2` |  |

## Types

### Check

```mach
pub def Check: u8
```

how a check judged a release

### Requirer

```mach
pub rec Requirer {
    id:      str;
    version: str;
    range:   str;
    admits:  opt[mach.manifest.version.Range];
    root:    bool;
}
```

one project of the closure that requires the dependency

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `str` | the requirer's project id |
| `version` | `str` | its `[project].version`, "" for the root |
| `range` | `str` | what it asks for: a version range, or the `ref` or `path` it selects by |
| `admits` | `opt[mach.manifest.version.Range]` | `range` parsed when it is a version range, none otherwise |
| `root` | `bool` | it is the root project |

### Release

```mach
pub rec Release {
    version:  str;
    commit:   str;
    time:     i64;
    mach:     str;
    compiler: Check;
    range:    Check;
    closure:  Check;
    excluded: str;
    detail:   str;
    refusers: Vector[usize];
    latest:   bool;
    pinned:   bool;
}
```

one release published at the source

| Field | Type | |
| :--- | :--- | :--- |
| `version` | `str` | its version, as its tag names it |
| `commit` | `str` | the commit it is published at |
| `time` | `i64` | when that commit was made, in seconds since the unix epoch |
| `mach` | `str` | the compiler range its manifest states, "" where it ships none that reads |
| `compiler` | `Check` | whether that range admits the running compiler |
| `range` | `Check` | whether the root's range admits it, UNCHECKED where the root selects by no range |
| `closure` | `Check` | whether every other requirer's range admits it, UNCHECKED where the compiler refuses it or the source takes it as no candidate |
| `excluded` | `str` | why the source takes it as no candidate, "" for a candidate |
| `detail` | `str` | what its manifest's load said, or nil |
| `refusers` | `Vector[usize]` | the index in `Info.requirers` of each requirer whose range refuses it |
| `latest` | `bool` | it is the highest release that is no pre-release and that the source takes as a candidate |
| `pinned` | `bool` | the project pins the dependency at its commit |

### Ask

```mach
pub rec Ask {
    url:      str;
    name:     str;
    version:  str;
    offline:  bool;
    releases: bool;
}
```

what `mach dep info` asks

| Field | Type | |
| :--- | :--- | :--- |
| `url` | `str` | the remote, for a dependency the project does not declare; nil otherwise |
| `name` | `str` | the dependency the project at the operation's root declares, nil for a remote |
| `version` | `str` | the release whose manifest is read, nil for the default |
| `offline` | `bool` | read nothing from a source |
| `releases` | `bool` | list the releases; the source is read only when they are, or a release is wanted |

### Info

```mach
pub rec Info {
    id:        str;
    source:    str;
    path:      bool;
    declared:  bool;
    selector:  str;
    selects:   str;
    pin:       str;
    pinned:    str;
    state:     str;
    release:   str;
    commit:    str;
    time:      i64;
    mach:      str;
    admitted:  bool;
    compiler:  str;
    read:      bool;
    targets:   Vector[mach.manifest.operation.TargetLine];
    deps:      Vector[mach.package.list.Row];
    requirers: Vector[Requirer];
    unread:    Vector[str];
    listed:    bool;
    releases:  Vector[Release];
}
```

one dependency in depth

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `str` | its project id |
| `source` | `str` | its git url, or the directory of a path dependency |
| `path` | `bool` | it is a path dependency, which has no releases |
| `declared` | `bool` | the project's view is held: `selector`, `pin`, `state` and `requirers` |
| `selector` | `str` | what the root declares it by: a version range, a `ref`, or "" where only a dependency of the root requires it |
| `selects` | `str` | what `selector` holds, `range` or `ref`, `selector` where it is "" |
| `pin` | `str` | the commit the project pins it at, "" for none |
| `pinned` | `str` | the release published at the pin, "" where none is or it is not known |
| `state` | `str` | its copy's state, as `mach dep list` reads it |
| `release` | `str` | the release whose manifest is read, "" where the manifest is the copy's |
| `commit` | `str` | that release's commit |
| `time` | `i64` | when that commit was made, in seconds since the unix epoch |
| `mach` | `str` | the compiler range the manifest read states, "" where none was read |
| `admitted` | `bool` | that range admits the running compiler |
| `compiler` | `str` | the running compiler's version |
| `read` | `bool` | a manifest was read, so `targets` and `deps` are its; false where the manifest the release ships is not read past its compiler range, or none is held |
| `targets` | `Vector[mach.manifest.operation.TargetLine]` | the targets the manifest declares |
| `deps` | `Vector[mach.package.list.Row]` | the dependencies it declares, with neither pin nor state |
| `requirers` | `Vector[Requirer]` | the projects of the closure that require it, the root first |
| `unread` | `Vector[str]` | the closure's projects whose copy cannot be read at its pin, missing, stale or unreadable, so whether they require the dependency is not known |
| `listed` | `bool` | the releases were listed |
| `releases` | `Vector[Release]` | every release published at the source, newest first |

## Functions

### of

```mach
pub fun of(op: *mach.package.closure.Operation, ask: *Ask) res[Info, mach.base.fail.Fail]
```

one dependency in depth, as `ask` names it

| Parameter | |
| :--- | :--- |
| `op` | the operation, on the project root when `ask.name` is given |
| `ask` | what is asked |
| **returns** | the dependency, or why it cannot be read |

