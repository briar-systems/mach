[mach](../README.md) / [tool](README.md) / **migrate**

# mach.tool.migrate

a project written for the previous major, rewritten into this one's spelling,
which `mach migrate` applies

a renamed spelling is data its owner already holds: an x86 mnemonic or operand
word the previous major's masc spelled otherwise is a row of the transition
table's. so a name a later major retires is migrated by the row that retires it,
and no rule here spells one

what changed meaning rather than spelling has no owner's row, so its rule here
names what it reads: `[project].mach` for the range. what no rule can rewrite
exactly is reported where it stands and left as written: a `git` source that is
no URL, a git dependency the manifest does not pin, and an `atomic.sub` intrinsic

the rules are rows themselves, each tagged with the major it migrates from. a
release carries the rows of the major before it: 9.0.0 deletes every row tagged
7 and adds its own

Source: [`src/tool/migrate.mach`](../../../src/tool/migrate.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Dependency`](#dependency) | `rec` | a dependency in the root project's closure, as `mach migrate` reads it |
| [`Seen`](#seen) | `rec` | what the walks over a project's sources saw that no rule rewrites, reported once they end |

| Functions | |
| :--- | :--- |
| [`manifest`](#manifest) | a manifest's text in this major's spelling |
| [`on_previous_major`](#on_previous_major) | whether a `[project].mach` range stands on the major this release migrates from and this compiler does not admit it, as a range spanning both majors is admitted |
| [`dependencies`](#dependencies) | each dependency in the closure of the manifest `text`, whose project is at `root`, as dep/ holds it: its own `[dep]`, then each `[dep]` of a manifest dep/ holds for one, which the flat closure places in dep/ beside it |
| [`source`](#source) | a source's text in this major's spelling: each x86 mnemonic and operand word the transition table renames, in a block x86's masc reads |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FROM_MAJOR` | `u32` | `7` | the major this release migrates from |

## Types

### Dependency

```mach
pub rec Dependency {
    id:    str;
    range: str;
}
```

a dependency in the root project's closure, as `mach migrate` reads it

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `str` | its key under `[dep]` |
| `range` | `str` | its `[project].mach`, nil when dep/ holds no manifest for it |

### Seen

```mach
pub rec Seen {
    externs: usize;
}
```

what the walks over a project's sources saw that no rule rewrites, reported once they end

| Field | Type | |
| :--- | :--- | :--- |
| `externs` | `usize` | the `ext fun` declarations, whose types `mach check` holds to the C convention |

## Functions

### manifest

```mach
pub fun manifest(a: *std.allocator.Allocator, text: str, diags: *mach.base.diagnostic.DiagnosticStore) res[str, mach.base.fail.Fail]
```

a manifest's text in this major's spelling. a text that is not TOML is refused, and one
already in this spelling comes back unchanged

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text |
| `text` | the manifest's text |
| `diags` | receives what a rule leaves as written, nil to report nothing |
| **returns** | the rewritten text, owned by `a` |

### on_previous_major

```mach
pub fun on_previous_major(range: str) bool
```

whether a `[project].mach` range stands on the major this release migrates from and this
compiler does not admit it, as a range spanning both majors is admitted

### dependencies

```mach
pub fun dependencies(a: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, root: str, text: str, out: *Vector[Dependency]) err[mach.base.fail.Fail]
```

each dependency in the closure of the manifest `text`, whose project is at `root`, as dep/
holds it: its own `[dep]`, then each `[dep]` of a manifest dep/ holds for one, which the
flat closure places in dep/ beside it

| Parameter | |
| :--- | :--- |
| `a` | owns what `out` holds |
| `sources` | receives the text of each dependency's manifest dep/ holds |
| `root` | the project's directory |
| `text` | its manifest's text |
| `out` | receives the dependencies |

### source

```mach
pub fun source(a: *std.allocator.Allocator, text: str, diags: *mach.base.diagnostic.DiagnosticStore, seen: *Seen) res[str, mach.base.fail.Fail]
```

a source's text in this major's spelling: each x86 mnemonic and operand word the transition
table renames, in a block x86's masc reads. only tokens and a block's text outside its
comments and literals are read, so a comment or a string that spells one is left as written

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text |
| `text` | the source's text |
| `diags` | receives the lexer's diagnostics of a text that is not source, and one for each form the rewrite leaves as written, beside a text it still rewrites |
| `seen` | receives what the walk saw for the command to report |
| **returns** | the rewritten text, owned by `a`, reported when the text has lexical errors, or the lexer's refusal |

