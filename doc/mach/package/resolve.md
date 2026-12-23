[mach](../README.md) / [package](README.md) / **resolve**

# mach.package.resolve

resolve: version resolution over a project's closure. every identity the closure reaches
through a version range resolves together against the releases its source publishes
(resolver.mach). an identity the root or a fixed edge selects by ref or path is fixed, and a
requirement on it is overridden

Source: [`src/package/resolve.mach`](../../../src/package/resolve.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.manifest.load`](../manifest/load.md), [`mach.package.closure`](closure.md), [`mach.package.resolver`](resolver.md).

| Type | | |
| :--- | :--- | :--- |
| [`Resolution`](#resolution) | `rec` | notes are the lines a command prints unless --quiet: an --offline resolution, and each requirement a root `ref` or `path` overrides |
| [`OutdatedRow`](#outdatedrow) | `rec` | one version-selected identity as `mach dep outdated` shows it: the release its pin is ("-" for none or a pin no release is published at, "unknown" when it cannot be read), the highest this compiler and every range accept, and the highest published |
| [`Outdated`](#outdated) | `rec` | what `mach dep outdated` shows: the resolution's notes, whether any identity selects releases by version, and a row for each that does |

| Functions | |
| :--- | :--- |
| [`pick_index`](#pick_index) | the position of an identity among a resolution's picks |
| [`pinned_release`](#pinned_release) | the release the root manifest `doc` pins identity `r` at, as its version text owned by the session's allocator, or an owned "" when no release is published at the pin: the version the manifest in dep/\<id> states when dep/\<id> holds the pin, and otherwise the release the source publishes at it |
| [`held_locks`](#held_locks) | the release each version-selected identity of the closure `doc` reaches is pinned at, but `unlocked`'s, read before a command moves anything so that it moves no dependency it was not asked to: a pin whose release cannot be read, or at which no release is published, refuses the command |
| [`pinned_floors`](#pinned_floors) | the release each version-selected identity of the closure `doc` reaches is pinned at, as `held_locks` reads it, the floor no update moves the identity below |
| [`held_dnit`](#held_dnit) | release the locks `held_locks` read |
| [`versions`](#versions) | resolve every identity the closure reaches through a version range: the root's own ranges and every range a dependency reached by a ref or a path declares, read from the same closure walk `pull` realizes |
| [`outdated`](#outdated-1) | each version-selected identity's pinned release, the highest this compiler and every range accept, and the highest release published |

---

## Types

### Resolution

```mach
pub rec Resolution {
    picks:  Vector[mach.package.resolver.Choice];
    ranged: bool;
    notes:  Vector[str];
}
```

notes are the lines a command prints unless --quiet: an --offline resolution, and each
requirement a root `ref` or `path` overrides

### OutdatedRow

```mach
pub rec OutdatedRow {
    id:         str;
    pinned:     str;
    compatible: str;
    latest:     str;
}
```

one version-selected identity as `mach dep outdated` shows it: the release its pin is ("-"
for none or a pin no release is published at, "unknown" when it cannot be read), the highest this compiler and every range accept, and the highest published

### Outdated

```mach
pub rec Outdated {
    notes:  Vector[str];
    ranged: bool;
    rows:   Vector[OutdatedRow];
}
```

what `mach dep outdated` shows: the resolution's notes, whether any identity selects
releases by version, and a row for each that does

## Functions

### pick_index

```mach
pub fun pick_index(picks: *Vector[mach.package.resolver.Choice], id: str) i64
```

the position of an identity among a resolution's picks

| Parameter | |
| :--- | :--- |
| `picks` | the chosen releases |
| `id` | the identity to find |
| **returns** | its index, -1 when resolution picked no release for it |

### pinned_release

```mach
pub fun pinned_release(op: *mach.package.closure.Operation, r: *mach.package.closure.Request, walk: *mach.package.closure.Walk) res[str, mach.base.fail.Fail]
```

the release the root manifest `doc` pins identity `r` at, as its version text owned by the
session's allocator, or an owned "" when no release is published at the pin: the version the
manifest in dep/\<id> states when dep/\<id> holds the pin, and otherwise the release the source
publishes at it. a pin whose release cannot be read is refused, naming the dependency and
keeping the failure's kind, since leaving it unlocked would let the command move a
dependency it was not asked to move

### held_locks

```mach
pub fun held_locks(op: *mach.package.closure.Operation, doc: *mach.manifest.load.Doc, unlocked: str, offline: bool, out: *Vector[mach.package.resolver.Lock]) err[mach.base.fail.Fail]
```

the release each version-selected identity of the closure `doc` reaches is pinned at, but
`unlocked`'s, read before a command moves anything so that it moves no dependency it was not
asked to: a pin whose release cannot be read, or at which no release is published, refuses
the command. an identity the manifest pins nothing for holds nothing

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `doc` | the manifest as it stands before the command |
| `unlocked` | the identity the command may move, nil for none |
| `offline` | fetch nothing |
| `out` | receives each lock, its id and version owned, freed by `held_dnit` |
| **returns** | ok, or the refusal naming the dependency whose pin's release cannot be read |

### pinned_floors

```mach
pub fun pinned_floors(op: *mach.package.closure.Operation, doc: *mach.manifest.load.Doc, offline: bool, out: *Vector[mach.package.resolver.Lock]) err[mach.base.fail.Fail]
```

the release each version-selected identity of the closure `doc` reaches is pinned at, as
`held_locks` reads it, the floor no update moves the identity below. a pin at which no
release is published is no floor

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `doc` | the manifest as it stands before the command |
| `offline` | fetch nothing |
| `out` | receives each floor, freed by `held_dnit` |
| **returns** | ok, or the refusal naming the dependency whose pin's release cannot be read |

### held_dnit

```mach
pub fun held_dnit(op: *mach.package.closure.Operation, held: *Vector[mach.package.resolver.Lock])
```

release the locks `held_locks` read

### versions

```mach
pub fun versions(op: *mach.package.closure.Operation, doc: *mach.manifest.load.Doc, lowest: bool, held: *Vector[mach.package.resolver.Lock],
    floors: *Vector[mach.package.resolver.Lock], unlocked: str, added: str, root_notes: bool, walk: *mach.package.closure.Walk) res[Resolution, mach.base.fail.Fail]
```

resolve every identity the closure reaches through a version range: the root's
own ranges and every range a dependency reached by a ref or a path declares,
read from the same closure walk `pull` realizes. an identity the root or such a
dependency selects by ref or path is fixed, and a requirement on it is
overridden. `held`, read by `held_locks` before the command moved anything, keeps each
pinned version-selected identity where it is, and nil locks nothing. an identity with no pin
yet is seeded by the pin of the dependency declaring it, when one exists and the range
admits it, so a dependency pulls its own tested pin in

`floors`, read by `pinned_floors`, keeps each pinned identity at or above its pinned release,
and nil holds none: a floor is dropped under `lowest`, and for an identity a range the root
or a dependency it reaches by ref or path states excludes its pinned release

`added` names an identity `doc` declares only to have it resolved, with no range of its own:
the root needs any release of it, whatever range its table holds. nil for none

`root_notes` names the root's own overrides of a chosen release's requirements too. a
command that pulls the closure afterwards leaves them to the pull, which names every
requirement the root overrides

### outdated

```mach
pub fun outdated(op: *mach.package.closure.Operation, doc: *mach.manifest.load.Doc, offline: bool) res[Outdated, mach.base.fail.Fail]
```

each version-selected identity's pinned release, the highest this compiler and every range
accept, and the highest release published

