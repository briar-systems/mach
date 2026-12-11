[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / [credential](README.md) / **finders**

# mach.package.git.credential.finders

finders: the places an https git source's credential is kept, asked in order, and the first
with a credential wins, so another place is one more row

Source: [`src/package/git/credential/finders.mach`](../../../../../src/package/git/credential/finders.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`find`](#find) | the credential for the source at `url`, empty when no finder has one |
| [`advise`](#advise) | what the source at `url` asking for authorization means, into `w`: that it refused `c`, the credential find gave it, naming that place, or every place mach looked in when `c` is empty |

---

## Functions

### find

```mach
pub fun find(a: *std.allocator.Allocator, url: str, out: *Credential) err[mach.base.fail.Fail]
```

the credential for the source at `url`, empty when no finder has one

### advise

```mach
pub fun advise(a: *std.allocator.Allocator, url: str, c: *Credential, w: *std.io.writer.Writer)
```

what the source at `url` asking for authorization means, into `w`: that it refused `c`, the
credential find gave it, naming that place, or every place mach looked in when `c` is empty

