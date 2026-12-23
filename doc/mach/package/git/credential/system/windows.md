[mach](../../../../README.md) / [package](../../../README.md) / [git](../../README.md) / [credential](../README.md) / [system](README.md) / **windows**

# mach.package.git.credential.system.windows

the windows credential manager, where git's credential helpers keep the generic credential
`git:https://<host>`. the secret is UTF-16 when it holds a zero byte, as cmdkey and git's
wincred write it, and UTF-8 otherwise, as git credential manager writes it

Source: [`src/package/git/credential/system/windows.mach`](../../../../../../src/package/git/credential/system/windows.mach)

Uses types from [`mach.base.fail`](../../../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`find`](#find) | the generic credential for the host and port, `out` left empty when there is none |
| [`where`](#where) | the generic credential, as a refusal names it |

---

## Functions

### find

```mach
pub fun find(a: *std.allocator.Allocator, t: *Target, out: *Credential) err[mach.base.fail.Fail]
```

the generic credential for the host and port, `out` left empty when there is none

### where

```mach
pub fun where(a: *std.allocator.Allocator, t: *Target, w: *std.io.writer.Writer)
```

the generic credential, as a refusal names it

