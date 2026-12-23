[mach](../README.md) / [package](README.md) / **resolver**

# mach.package.resolver

dependency version resolution: PubGrub over the releases each identity lists

the algorithm is Weizenbaum's (2018), as in Dart's pub, over finite domains. an
identity's domain is its listed releases, so a set of versions is a bitset over them and
complement is exact. the running compiler is checked per release as its own
incompatibility, and a failure is explained from the derivation that proved it.

Source: [`src/package/resolver.mach`](../../../src/package/resolver.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.manifest.version`](../manifest/version.md), [`mach.package.source`](source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Need`](#need) | `rec` | `who` names the requirer a diagnostic attributes a root need to: the root itself ("" reads as the problem's root) or the chain of a dependency that declared the range, since every requirer's range takes part in the root's problem |
| [`ReleaseNeeds`](#releaseneeds) | `rec` | what a release asks for: the compiler range its manifest states ("" for none, and `mach_range` it parsed, none for none) and its dependencies selected by version range |
| [`Lock`](#lock) | `rec` | a preferred version, kept while it still satisfies every requirement (`update <name>`) |
| [`Fixed`](#fixed) | `rec` | an identity the root, or a dependency it reaches by ref or path, selects by ref or path: that selection overrides it, so no requirement on it takes part in resolution |
| [`Problem`](#problem) | `rec` | fixed identities take no part in resolution |
| [`Choice`](#choice) | `rec` | the release resolution selected for one identity, its texts owned by the caller's allocator |

| Functions | |
| :--- | :--- |
| [`resolve`](#resolve) | the selected release of every identity the root reaches, allocated in `a` |

---

## Types

### Need

```mach
pub rec Need {
    id:     str;
    url:    str;
    range:  str;
    admits: mach.manifest.version.Range;
    who:    str;
}
```

`who` names the requirer a diagnostic attributes a root need to: the root itself
("" reads as the problem's root) or the chain of a dependency that declared the
range, since every requirer's range takes part in the root's problem. `range` is the range
as written, "" for an identity the root adds with no range, and `admits` it parsed where it
entered, borrowing from it

### ReleaseNeeds

```mach
pub rec ReleaseNeeds {
    mach:       str;
    mach_range: opt[mach.manifest.version.Range];
    needs:      Vector[Need];
    excluded:   str;
    detail:     str;
}
```

what a release asks for: the compiler range its manifest states ("" for none, and
`mach_range` it parsed, none for none) and its
dependencies selected by version range. `excluded` is "" for a candidate and otherwise says
why the release is not one (its manifest does not load, or names another version): the
release is set aside and the reason explains a failure it takes part in, while a failure to
read the release at all is the NeedsFn's err and stops resolution. `detail` is what the
manifest's load said, or nil

### Lock

```mach
pub rec Lock {
    id:      str;
    version: str;
}
```

a preferred version, kept while it still satisfies every requirement (`update <name>`)

### Fixed

```mach
pub rec Fixed {
    id:  str;
    by:  str;
    who: str;
    own: bool;
}
```

an identity the root, or a dependency it reaches by ref or path, selects by ref or path: that
selection overrides it, so no requirement on it takes part in resolution. the resolver reads
the id alone

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `str` | the dependency identity |
| `by` | `str` | the selection as written, `ref "..."` or `path "..."` |
| `who` | `str` | the chain of the project that declares it, the root's id for the root |
| `own` | `bool` | whether the root declares it |

### Problem

```mach
pub rec Problem {
    root:        str;
    needs:       *Need;
    need_count:  u32;
    fixed:       *Fixed;
    fixed_count: u32;
    compiler:    str;
    lowest:      bool;
    locks:       *Lock;
    lock_count:  u32;
    floors:      *Need;
    floor_count: u32;
}
```

fixed identities take no part in resolution.
a floor is the release an identity is pinned at, `range` its version and `admits` the
releases below it, none of which resolution picks

### Choice

```mach
pub rec Choice {
    id:       str;
    url:      str;
    identity: str;
    version:  str;
    chain:    str;
}
```

the release resolution selected for one identity, its texts owned by the caller's allocator

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `str` | the dependency identity |
| `url` | `str` | the source it is listed at |
| `identity` | `str` | what the source publishes the release at, the pin it is realized from |
| `version` | `str` | the release's version text |
| `chain` | `str` | the projects from the root that require it, the root first and the dependency last |

## Functions

### resolve

```mach
pub fun resolve(a: *std.allocator.Allocator, src: *mach.package.source.Releases, needs: NeedsFn, needs_ctx: ptr,
    problem: *Problem) res[Vector[Choice], mach.base.fail.Fail]
```

the selected release of every identity the root reaches, allocated in `a`.
the solver's scratch arena grows from `a` and returns to it

