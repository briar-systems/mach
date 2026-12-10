[mach](../../README.md) / [package](../README.md) / [git](README.md) / **checkout**

# mach.package.git.checkout

checkout: the git half of the source contract that names an identity and realizes it. an
identity is a full commit id. a selector is a `ref` (`branch/`, `tag/` or `commit/`), read
from the source's advertised refs without fetching anything, and an identity is realized by
fetching that one commit into a scratch repository and writing its tree into the directory
it is realized in, which then holds nothing of git's

Source: [`src/package/git/checkout.mach`](../../../../src/package/git/checkout.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.package.git`](../git.md), [`mach.session`](../../session.md).

| Functions | |
| :--- | :--- |
| [`select`](#select) | the identity `ref` names at `url`: a commit as written, and a tag or a branch as the source advertises it now, a tag peeled to the commit it names |
| [`realize`](#realize) | write the tree of commit `identity` at `url` into `dir`, which exists and is empty: the commit is fetched alone into a fresh scratch repository, or with every branch and tag when the source refuses a fetch by commit, as a git bundle or a local repository can, and the scratch is removed once the tree is written |

---

## Functions

### select

```mach
pub fun select(s: *mach.session.Session, gi: *mach.package.git.Inspector, id: str, url: str, ref: str, offline: bool) res[str, mach.base.fail.Fail]
```

the identity `ref` names at `url`: a commit as written, and a tag or a branch as the
source advertises it now, a tag peeled to the commit it names

| Parameter | |
| :--- | :--- |
| `s` | the session, whose allocator owns the answer |
| `gi` | the inspector whose git lists the source's refs |
| `id` | the dependency a refusal names |
| `url` | the source |
| `ref` | the selector |
| `offline` | refuse a tag or a branch, which only the source can name |
| **returns** | the full commit id, owned by the session's allocator |

### realize

```mach
pub fun realize(s: *mach.session.Session, gi: *mach.package.git.Inspector, id: str, url: str, identity: str, dir: str, offline: bool) err[mach.base.fail.Fail]
```

write the tree of commit `identity` at `url` into `dir`, which exists and is empty: the
commit is fetched alone into a fresh scratch repository, or with every branch and tag when
the source refuses a fetch by commit, as a git bundle or a local repository can, and the
scratch is removed once the tree is written

| Parameter | |
| :--- | :--- |
| `s` | the session |
| `gi` | the inspector whose git fetches and writes |
| `id` | the dependency a refusal names |
| `url` | the source |
| `identity` | the full commit id, refused when it is anything else |
| `dir` | the directory the files are written into |
| `offline` | refuse, since only the source holds the commit |
| **returns** | err naming the failure |

