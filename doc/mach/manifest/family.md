[mach](../README.md) / [manifest](README.md) / **family**

# mach.manifest.family

the `[family.<name>]` tables: a set of artifacts that differ only in their entry

a family decodes as the artifact its members copy, with an `entry` glob relative to
`[project].src`. parsing reads no file, so a manifest read from a git object decodes its
families as written, and a load over the project's checkout realizes each family into one
member artifact per source the glob matches, named `<family>.<path>`, the path the
source's under the glob's root with `.mach` dropped

Source: [`src/manifest/family.mach`](../../../src/manifest/family.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md).

| Functions | |
| :--- | :--- |
| [`parse_families`](#parse_families) | decode every `[family.<name>]` table of `t` into `m.families`, nothing when there is none |
| [`realize`](#realize) | realize every family of `m` into its members, appended to `m.artifacts` in family order, each family's members ordered by path |

---

## Functions

### parse_families

```mach
pub fun parse_families(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, t: *toml.value.Table, m: *Manifest) err[mach.base.fail.Fail]
```

decode every `[family.<name>]` table of `t` into `m.families`, nothing when there is none.
each decodes as an artifact does, and its `entry` must be a source glob of an allowed shape
and its `out`, where its kind delivers one, must name `{member}`

| Parameter | |
| :--- | :--- |
| `alloc` | owns the family array, its entries and a refusal's text |
| `itn` | interns the names and paths |
| `t` | the manifest's root table |
| `m` | the manifest the families are set on, its artifacts already decoded |
| **returns** | ok, or the refusal of the first family that does not decode |

### realize

```mach
pub fun realize(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, m: *Manifest, root: str) err[mach.base.fail.Fail]
```

realize every family of `m` into its members, appended to `m.artifacts` in family order,
each family's members ordered by path. a member copies its family's definition and
borrows its arrays, and takes its own name, entry and member path. nothing changes for a
manifest already realized

| Parameter | |
| :--- | :--- |
| `alloc` | owns the grown artifact array and a refusal's text |
| `itn` | interns the names and paths |
| `m` | the manifest, parsed |
| `root` | the project's checkout, which holds `[project].src` |
| **returns** | ok; err when a glob cannot be walked, matches no source, or matches a source whose path makes no member name |

