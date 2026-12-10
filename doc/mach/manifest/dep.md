[mach](../README.md) / [manifest](README.md) / **dep**

# mach.manifest.dep

the decoding of the `[dep.<name>]` tables

a dependency names exactly one source, `git` or `path`. a git dependency selects by
`ref` or by a `version` range, never both, and no dependency may share the project's id.
a git dependency may carry the `pin` its source realizes it at. a table holding a `pin`
alone declares nothing: it is the pin the project holds for an identity its closure
reaches through another dependency, and the dependency manager reads it from the text

Source: [`src/manifest/dep.mach`](../../../src/manifest/dep.mach)

Uses types from [`mach.base.diagnostic.kind`](../base/diagnostic/kind.md), [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md).

| Functions | |
| :--- | :--- |
| [`git_url`](#git_url) | whether a `git` value is a URL git fetches from: `scheme://...`, `file://` included, or git's scp-like `[user@]host:path`, a colon before any slash after a host of more than one character, since git reads a single letter there as a drive |
| [`git_path_refused`](#git_path_refused) | the refusal of a `git` value that names a local path, as `k`, `named` saying where it is written |
| [`parse_deps`](#parse_deps) | decode every `[dep.<name>]` table of `t` that declares a dependency into `m.deps`, nothing when there is none |

---

## Functions

### git_url

```mach
pub fun git_url(spelled: str) bool
```

whether a `git` value is a URL git fetches from: `scheme://...`, `file://` included, or git's scp-like
`[user@]host:path`, a colon before any slash after a host of more than one character, since git reads a single
letter there as a drive. a local path, relative or absolute, is none

### git_path_refused

```mach
pub fun git_path_refused(a: *std.allocator.Allocator, k: mach.base.diagnostic.kind.Kind, named: str) mach.base.fail.Fail
```

the refusal of a `git` value that names a local path, as `k`, `named` saying where it is written

### parse_deps

```mach
pub fun parse_deps(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, t: *toml.value.Table, m: *Manifest) err[mach.base.fail.Fail]
```

decode every `[dep.<name>]` table of `t` that declares a dependency into `m.deps`, nothing
when there is none. a table holding a `pin` alone is checked and declares nothing

| Parameter | |
| :--- | :--- |
| `alloc` | owns the dependency array and a refusal's text |
| `itn` | interns the names, sources and selectors |
| `t` | the manifest's root table |
| `m` | the manifest the dependencies are set on, its `id` already decoded |
| **returns** | ok, or the refusal of the first dependency that does not decode |

