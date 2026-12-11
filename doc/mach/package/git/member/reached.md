[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / [member](README.md) / **reached**

# mach.package.git.member.reached

git's tables where the host can reach a source through mach-git, assembled from the parts
under package/git

Source: [`src/package/git/member/reached.mach`](../../../../../src/package/git/member/reached.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md), [`mach.package.report`](../../report.md), [`mach.package.source`](../../source.md), [`mach.session`](../../../session.md).

| Functions | |
| :--- | :--- |
| [`checkouts`](#checkouts) | the checkouts table of git: an identity is a commit, realized as the files of its tree |
| [`releases`](#releases) | the releases table of git: a url's releases are its `v`-prefixed semver tags |
| [`repository`](#repository) | make `root` an empty git repository on `branch` |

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
| **returns** | the table, released with its own `close` |

### repository

```mach
pub fun repository(s: *mach.session.Session, root: str, branch: str) err[mach.base.fail.Fail]
```

make `root` an empty git repository on `branch`

