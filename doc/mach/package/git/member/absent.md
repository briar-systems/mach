[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / [member](README.md) / **absent**

# mach.package.git.member.absent

git where the host cannot run mach-git: every source is out of reach, as under `--offline`,
so what dep/ already holds still serves and anything else is refused, and no repository is
made

Source: [`src/package/git/member/absent.mach`](../../../../../src/package/git/member/absent.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md), [`mach.package.report`](../../report.md), [`mach.package.source`](../../source.md), [`mach.session`](../../../session.md).

| Functions | |
| :--- | :--- |
| [`checkouts`](#checkouts), [`releases`](#releases), [`repository`](#repository) | |

---

## Functions

### checkouts

```mach
pub fun checkouts(s: *mach.session.Session) res[mach.package.source.Checkouts, mach.base.fail.Fail]
```

### releases

```mach
pub fun releases(s: *mach.session.Session, offline: bool, rep: *mach.package.report.Report) res[mach.package.source.Releases, mach.base.fail.Fail]
```

### repository

```mach
pub fun repository(s: *mach.session.Session, root: str, branch: str) err[mach.base.fail.Fail]
```

