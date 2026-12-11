[mach](../README.md) / [package](README.md) / **source**

# mach.package.source

the source contract: where a dependency named by a url comes from. it has two halves,
each a table of operations a source member fills:

- Releases: the releases published at a url and the manifest each ships, which version
  resolution reads
- Checkouts: the identity a selector names at a url, and the files of an identity written
  into a directory, which `dep pull` realizes dep/\<id> from

an identity is the member's own name for one state of a source, opaque to everything else:
the closure engine records it as a manifest's `pin`, hands it back to the member that named
it, and compares two identities only for equality. a release is a version and the identity
it is published at, and a checkout is the files of an identity, nothing of the member's own
beside them. git is the member today: an identity is a full commit id and a release a
`v`-prefixed semver tag. a source served over http would list releases from an index, name
an identity by an archive's digest and unpack it into the same directory, filling the same
two tables. a selector beyond a release (a `ref`) is a source's own vocabulary, and a member
without one refuses it

Source: [`src/package/source.mach`](../../../src/package/source.mach)

Uses types from [`mach.manifest.model`](../manifest/model.md), [`mach.manifest.version`](../manifest/version.md).

| Type | | |
| :--- | :--- | :--- |
| [`Release`](#release) | `rec` | one release: its version (whose pre-release text borrows from `text`) and the identity it is published at, both owned by the list's allocator |
| [`Shipped`](#shipped) | `rec` | a release's manifest as resolution reads it: `manifest` when the release is a candidate, and otherwise `excluded` says why it is not one, its manifest not loading or naming another version, and `detail` is what the manifest's load said, or nil |
| [`Releases`](#releases) | `rec` | a member of the releases half of the source contract |
| [`Checkouts`](#checkouts) | `rec` | a member of the checkouts half of the source contract |

| Functions | |
| :--- | :--- |
| [`release_free`](#release_free) | free the strings a release owns |
| [`releases_dnit`](#releases_dnit) | free every release in a list and then the list itself |

---

## Types

### Release

```mach
pub rec Release {
    version:  mach.manifest.version.Version;
    text:     str;
    identity: str;
}
```

one release: its version (whose pre-release text borrows from `text`) and the identity it is
published at, both owned by the list's allocator

### Shipped

```mach
pub rec Shipped {
    manifest:   mach.manifest.model.Manifest;
    excluded:   str;
    detail:     str;
    mach:       str;
    mach_range: opt[mach.manifest.version.Range];
    time:       i64;
}
```

a release's manifest as resolution reads it: `manifest` when the release is a candidate,
and otherwise `excluded` says why it is not one, its manifest not loading or naming
another version, and `detail` is what the manifest's load said, or nil. releases excluded
for one reason are reported together, with the newest one's detail. `mach` is the compiler
range the release states, read before the schema the release may predate, "" where its
manifest is missing or not valid TOML. `mach_range` is that range parsed when the running
compiler is outside it, and none otherwise: resolution refuses the release by it, and
`manifest` is not read. `time` is when the release's commit was made, in seconds since the
unix epoch. the manifest is owned by the caller

### Releases

```mach
pub rec Releases {
    ctx:        ptr;
    list:       ListFn;
    shipped:    ShippedFn;
    release_of: ReleaseOfFn;
    close:      ReleasesCloseFn;
}
```

a member of the releases half of the source contract

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | the member's state, passed to every operation |
| `list` | `ListFn` | lists every release at a url |
| `shipped` | `ShippedFn` | reads the manifest a release ships |
| `release_of` | `ReleaseOfFn` | names the release at a url published at an identity |
| `close` | `ReleasesCloseFn` | releases the member |

### Checkouts

```mach
pub rec Checkouts {
    ctx:     ptr;
    select:  SelectFn;
    realize: RealizeFn;
    close:   CloseFn;
}
```

a member of the checkouts half of the source contract

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | the member's state, passed to every operation |
| `select` | `SelectFn` | names the identity a selector picks |
| `realize` | `RealizeFn` | writes the files of an identity into a directory |
| `close` | `CloseFn` | releases the member |

## Functions

### release_free

```mach
pub fun release_free(a: *std.allocator.Allocator, r: *Release)
```

free the strings a release owns

### releases_dnit

```mach
pub fun releases_dnit(a: *std.allocator.Allocator, list: *Vector[Release])
```

free every release in a list and then the list itself

| Parameter | |
| :--- | :--- |
| `a` | the allocator that owns the releases' strings |
| `list` | the list to release |

