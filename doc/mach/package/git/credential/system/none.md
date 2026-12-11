[mach](../../../../README.md) / [package](../../../README.md) / [git](../../README.md) / [credential](../README.md) / [system](README.md) / **none**

# mach.package.git.credential.system.none

a host whose own credential store mach does not read

Source: [`src/package/git/credential/system/none.mach`](../../../../../../src/package/git/credential/system/none.mach)

Uses types from [`mach.base.fail`](../../../../base/fail.md).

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

