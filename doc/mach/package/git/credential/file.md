[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / [credential](README.md) / **file**

# mach.package.git.credential.file

file: mach's credentials file, credentials.toml in mach's config directory, apart from any other
setting so settings can be shared without secrets. a host is a table of its own:
  [host."github.com"]
  token = "..."
  user = "..."    # only for a host that needs a real user
where files have modes, a file other users can reach is refused, as ssh refuses a key

Source: [`src/package/git/credential/file.mach`](../../../../../src/package/git/credential/file.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`path`](#path) | the file's path into `out`, false when the host names no config directory |
| [`find`](#find), [`where`](#where) | |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NAME` | `str` | `"credentials.toml"` |  |

## Functions

### path

```mach
pub fun path(out: *u8) bool
```

the file's path into `out`, false when the host names no config directory

### find

```mach
pub fun find(a: *std.allocator.Allocator, t: *Target, out: *Credential) err[mach.base.fail.Fail]
```

### where

```mach
pub fun where(a: *std.allocator.Allocator, t: *Target, w: *std.io.writer.Writer)
```

