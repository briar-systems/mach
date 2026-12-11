[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / [credential](README.md) / **env**

# mach.package.git.credential.env

env: a token in MACH_GIT_TOKEN_\<HOST>, the host uppercased with every byte but a letter or a
digit written as `_`. a value holding a colon is its own `user:secret` pair

Source: [`src/package/git/credential/env.mach`](../../../../../src/package/git/credential/env.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`find`](#find), [`where`](#where) | |

---

## Functions

### find

```mach
pub fun find(a: *std.allocator.Allocator, t: *Target, out: *Credential) err[mach.base.fail.Fail]
```

### where

```mach
pub fun where(a: *std.allocator.Allocator, t: *Target, w: *std.io.writer.Writer)
```

