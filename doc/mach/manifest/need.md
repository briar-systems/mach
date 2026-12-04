[mach](../README.md) / [manifest](README.md) / **need**

# mach.manifest.need

the need graph. every step and artifact is a node, and each `need` entry is
an edge from its declaration to every other declaration of a category it may
need whose name the entry selects. one walker follows the edges: it refuses a
cycle wherever it meets one, and orders what it visits after what each needs,
for validation and planning alike

Source: [`src/manifest/need.mach`](../../../src/manifest/need.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md).

| Type | | |
| :--- | :--- | :--- |
| [`Node`](#node) | `rec` | one declaration of the graph: entry `index` of its category's tables |
| [`Walk`](#walk) | `rec` | a walk of the need graph of one manifest |

| On `Node` | |
| :--- | :--- |
| [`step_node`](#step_node) | the node of the step at `index` of the manifest's steps |

| On `Walk` | |
| :--- | :--- |
| [`walk_init`](#walk_init) | a walk of `m` with every node unvisited, released with `walk_dnit` |
| [`walk_dnit`](#walk_dnit) | release what a walk owns, its order included |
| [`visit`](#visit) | visit `n` and every declaration its `need` reaches, adding each to `order` after what it needs; reaching a declaration again while its own visit is open is a cycle, refused at the first edge of the cycle with the others related |

| Functions | |
| :--- | :--- |
| [`is_glob`](#is_glob) | whether a pattern holds a wildcard: `*` matches any run of bytes, `?` any one byte |
| [`glob_matches`](#glob_matches) | whether `pat` matches all of `name`, `*` matching any run of bytes and `?` any one |
| [`member_pattern`](#member_pattern) | whether `pattern`, an artifact name pattern, could select a member of some family of `m`: it names `<family>.` and more, or a glob of it could match such a name |
| [`selects`](#selects) | whether the `need` entry `entry` selects the declaration of category `c` named `name` |
| [`validate`](#validate) | the rules every `need` entry holds to: it selects a category its declaration may need, by name or pattern; it selects at least one other declaration; it does not name its own declaration exactly; and no chain of entries cycles |

| Constants | |
| :--- | :--- |
| [`CATEGORY_STEP`](#constants) | a `[step.<name>]` |
| [`CATEGORY_ARTIFACT`](#constants) | an `[artifact.<name>]` |

---

## Node

```mach
pub rec Node {
    category: Category;
    index:    u32;
}
```

one declaration of the graph: entry `index` of its category's tables

### step_node

```mach
pub fun step_node(index: u32) Node
```

the node of the step at `index` of the manifest's steps

## Walk

```mach
pub rec Walk {
    alloc: *std.allocator.Allocator;
    itn:   *mach.base.intern.Interner;
    m:     *Manifest;
    state: *u8;
    trail: *Edge;
    total: usize;
    depth: u32;
    order: Vector[Node];
}
```

a walk of the need graph of one manifest

| Field | Type | |
| :--- | :--- | :--- |
| `state` | `*u8` | per node, 0 unvisited, 1 open on the walk, 2 done |
| `trail` | `*Edge` | the edges from the walk's start to the node it is at |
| `depth` | `u32` | how many of `trail` are followed |
| `order` | `Vector[Node]` | the nodes done, each after every node it needs |

### walk_init

```mach
pub fun walk_init(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, m: *Manifest) res[Walk, mach.base.fail.Fail]
```

a walk of `m` with every node unvisited, released with `walk_dnit`

| Parameter | |
| :--- | :--- |
| `alloc` | owns the walk's state, trail and order |
| `itn` | resolves the names `need` entries select |
| `m` | the manifest walked, which must outlive the walk |
| **returns** | the walk, or the refused allocation |

### walk_dnit

```mach
pub fun walk_dnit(w: *Walk)
```

release what a walk owns, its order included

### visit

```mach
pub fun visit(w: *Walk, n: Node) err[mach.base.fail.Fail]
```

visit `n` and every declaration its `need` reaches, adding each to `order`
after what it needs; reaching a declaration again while its own visit is open
is a cycle, refused at the first edge of the cycle with the others related

## Functions

### is_glob

```mach
pub fun is_glob(s: str) bool
```

whether a pattern holds a wildcard: `*` matches any run of bytes, `?` any one byte

### glob_matches

```mach
pub fun glob_matches(pat: str, name: str) bool
```

whether `pat` matches all of `name`, `*` matching any run of bytes and `?` any one

### member_pattern

```mach
pub fun member_pattern(itn: *mach.base.intern.Interner, m: *Manifest, pattern: str) bool
```

whether `pattern`, an artifact name pattern, could select a member of some family of `m`:
it names `<family>.` and more, or a glob of it could match such a name

| Parameter | |
| :--- | :--- |
| `itn` | resolves the family names |
| `m` | the manifest |
| `pattern` | the name pattern, the part of a `need` entry after `artifact.` |

### selects

```mach
pub fun selects(itn: *mach.base.intern.Interner, entry: mach.base.intern.StrId, c: Category, name: mach.base.intern.StrId) bool
```

whether the `need` entry `entry` selects the declaration of category `c` named `name`

### validate

```mach
pub fun validate(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, m: *Manifest) err[mach.base.fail.Fail]
```

the rules every `need` entry holds to: it selects a category its declaration
may need, by name or pattern; it selects at least one other declaration; it
does not name its own declaration exactly; and no chain of entries cycles.
artifacts are checked before steps, and each refusal points at its entry. a
manifest whose families are not yet realized has their entries checked for
their form, and an entry that could select only members waits for the members

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `CATEGORY_STEP` | `Category` | `0` | a `[step.<name>]` |
| `CATEGORY_ARTIFACT` | `Category` | `1` | an `[artifact.<name>]` |

