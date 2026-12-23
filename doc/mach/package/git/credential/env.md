[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / [credential](README.md) / **env**

# mach.package.git.credential.env

env: a token in MACH_GIT_TOKEN_\<HOST>, the host uppercased with `.` written as `_` and `-` as
`__`, so no two hosts share a variable. a host that cannot be spelled that way has none. a
value holding a colon is its own `user:secret` pair

Source: [`src/package/git/credential/env.mach`](../../../../../src/package/git/credential/env.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`find`](#find) | the token the host's variable holds, `out` left empty when it has none |
| [`where`](#where) | the variable of the host, and, where only the one its `-` was once spelled with is set, why that one is not read |

---

## Functions

### find

```mach
pub fun find(a: *std.allocator.Allocator, t: *Target, out: *Credential) err[mach.base.fail.Fail]
```

the token the host's variable holds, `out` left empty when it has none

### where

```mach
pub fun where(a: *std.allocator.Allocator, t: *Target, w: *std.io.writer.Writer)
```

the variable of the host, and, where only the one its `-` was once spelled with is set, why
that one is not read

