[mach](../../README.md) / [package](../README.md) / [git](README.md) / **member**

# mach.package.git.member

member: git as a member of the source contract, its tables assembled from the parts beside
it. the closure engine opens a source's tables here and works through them, never naming git
itself

Source: [`src/package/git/member.mach`](../../../../src/package/git/member.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.package.report`](../report.md), [`mach.package.source`](../source.md), [`mach.session`](../../session.md).

| Functions | |
| :--- | :--- |
| [`checkouts`](#checkouts) | the checkouts table of git: an identity is a commit, realized as the files of its tree |
| [`releases`](#releases) | the releases table of git: a url's releases are its `v`-prefixed semver tags |

---

## Functions

### checkouts

```mach
pub fun checkouts(s: *mach.session.Session) res[mach.package.source.Checkouts, mach.base.fail.Fail]
```

the checkouts table of git: an identity is a commit, realized as the files of its tree

| Parameter | |
| :--- | :--- |
| `s` | the session; the table's state is allocated from it |
| **returns** | the table, released with its own `close` |

### releases

```mach
pub fun releases(s: *mach.session.Session, offline: bool, rep: *mach.package.report.Report) res[mach.package.source.Releases, mach.base.fail.Fail]
```

the releases table of git: a url's releases are its `v`-prefixed semver tags

| Parameter | |
| :--- | :--- |
| `s` | the session; the table's state is allocated from it |
| `offline` | list no release, since only the source holds them |
| `rep` | hears a line before a url's releases are read from the network, nil for none |
| **returns** | the table, released with its own `close`; err when git cannot be run |

