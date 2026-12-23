[mach](../../../../README.md) / [package](../../../README.md) / [git](../../README.md) / [credential](../README.md) / [system](README.md) / **darwin**

# mach.package.git.credential.system.darwin

the macOS keychain, where git's osxkeychain helper keeps an internet password for the https
host, read with SecItemCopyMatching

Source: [`src/package/git/credential/system/darwin.mach`](../../../../../../src/package/git/credential/system/darwin.mach)

Uses types from [`mach.base.fail`](../../../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`find`](#find) | the keychain's internet password for the host, `out` left empty when it holds none |
| [`where`](#where) | the keychain item, as a refusal names it |

---

## Functions

### find

```mach
pub fun find(a: *std.allocator.Allocator, t: *Target, out: *Credential) err[mach.base.fail.Fail]
```

the keychain's internet password for the host, `out` left empty when it holds none

### where

```mach
pub fun where(a: *std.allocator.Allocator, t: *Target, w: *std.io.writer.Writer)
```

the keychain item, as a refusal names it

