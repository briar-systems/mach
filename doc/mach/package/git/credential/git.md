[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / [credential](README.md) / **git**

# mach.package.git.credential.git

git: the credentials git's `store` helper keeps, read as files without running git, from
~/.git-credentials and then XDG_CONFIG_HOME/git/credentials. each line is a url,
`https://user:secret@host`, its user and secret percent-encoded, and the first line for the
source's host and port wins, as git reads them

Source: [`src/package/git/credential/git.mach`](../../../../../src/package/git/credential/git.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`find`](#find) | the credential of the first line of git's store files that names the host and port |
| [`where`](#where) | git's store files, as a refusal names them |

---

## Functions

### find

```mach
pub fun find(a: *std.allocator.Allocator, t: *Target, out: *Credential) err[mach.base.fail.Fail]
```

the credential of the first line of git's store files that names the host and port

### where

```mach
pub fun where(a: *std.allocator.Allocator, t: *Target, w: *std.io.writer.Writer)
```

git's store files, as a refusal names them

