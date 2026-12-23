[mach](../README.md) / [host](README.md) / **glob**

# mach.host.glob

a file pattern beneath a root: a wildcard over one directory, or one recursive
`**` segment, expanded without following a link

Source: [`src/host/glob.mach`](../../../src/host/glob.mach)

Uses types from [`mach.base.fail`](../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Role`](#role) | `rec` | what a pattern is to the site expanding it, as its refusals name it |

| Functions | |
| :--- | :--- |
| [`shape_ok`](#shape_ok) | whether a pattern has an allowed shape: wildcards only in the last segment, which is not empty, no two adjacent there, and at most one `**` directory segment, right before it |
| [`expand`](#expand) | the files a pattern matches, appended to `out` as paths relative to `project_root`, in the order the directories list them |

---

## Types

### Role

```mach
pub rec Role {
    name:      str;
    entry:     str;
    directory: str;
    walked:    str;
}
```

what a pattern is to the site expanding it, as its refusals name it

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the pattern, as a refusal of an entry starts |
| `entry` | `str` | an entry the walk inspects, as an operation's role |
| `directory` | `str` | a directory the walk lists, as an operation's role |
| `walked` | `str` | a directory the walk enters, as a contained path check labels it |

## Functions

### shape_ok

```mach
pub fun shape_ok(pattern: str) bool
```

whether a pattern has an allowed shape: wildcards only in the last segment, which is not
empty, no two adjacent there, and at most one `**` directory segment, right before it

| Parameter | |
| :--- | :--- |
| `pattern` | the pattern, relative to its root |
| **returns** | true when the shape is allowed |

### expand

```mach
pub fun expand(alloc: *std.allocator.Allocator, role: *Role, project_root: str, pattern: str, out: *std.collections.vector.Vector[str]) err[mach.base.fail.Fail]
```

the files a pattern matches, appended to `out` as paths relative to `project_root`, in the order the directories list them.
a pattern with `**` walks every directory beneath the part before it, skipping dot directories,
and one without walks only the directory its last segment is in

| Parameter | |
| :--- | :--- |
| `alloc` | owns the paths appended to `out` |
| `role` | what the pattern is, as a refusal names it |
| `project_root` | the root the pattern is beneath |
| `pattern` | the pattern, its shape already checked by `shape_ok` |
| `out` | receives the matched paths, the caller's to free |
| **returns** | ok, or the refusal of a directory that cannot be read, a symlink or a special entry |

