[mach](../../README.md) / [package](../README.md) / [git](README.md) / **checkout**

# mach.package.git.checkout

checkout: the git half of the source contract that names an identity and realizes it. an
identity is a full commit id. a selector is a `ref` (`branch/`, `tag/` or `commit/`), read
from the source's refs without fetching anything, and an identity is realized by fetching
that one commit's tree through mach-git straight into the directory it is realized in, which
then holds nothing of git's

Source: [`src/package/git/checkout.mach`](../../../../src/package/git/checkout.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.package.git.remotes`](remotes.md).

| Functions | |
| :--- | :--- |
| [`select`](#select) | the identity `ref` names at `url`: a commit as written, and a tag or a branch as the source lists it now, a tag peeled to the commit it names |
| [`commit_text`](#commit_text) | an object id as its lowercase hex, owned by `a` |
| [`realize`](#realize) | write the tree of commit `identity` at `url` into `dir`, which is empty or absent |

---

## Functions

### select

```mach
pub fun select(p: *mach.package.git.remotes.Pool, id: str, url: str, ref: str, offline: bool) res[str, mach.base.fail.Fail]
```

the identity `ref` names at `url`: a commit as written, and a tag or a branch as the
source lists it now, a tag peeled to the commit it names

| Parameter | |
| :--- | :--- |
| `p` | the sources the table reaches, whose session's allocator owns the answer |
| `id` | the dependency a refusal names |
| `url` | the source |
| `ref` | the selector |
| `offline` | refuse a tag or a branch, which only the source can name |
| **returns** | the full commit id, owned by the session's allocator |

### commit_text

```mach
pub fun commit_text(a: *std.allocator.Allocator, value: *git.id.Id) res[str, mach.base.fail.Fail]
```

an object id as its lowercase hex, owned by `a`

### realize

```mach
pub fun realize(p: *mach.package.git.remotes.Pool, id: str, url: str, identity: str, dir: str, offline: bool) err[mach.base.fail.Fail]
```

write the tree of commit `identity` at `url` into `dir`, which is empty or absent

| Parameter | |
| :--- | :--- |
| `p` | the sources the table reaches |
| `id` | the dependency a refusal names |
| `url` | the source |
| `identity` | the full commit id, refused when it is anything else |
| `dir` | the directory the files are written into |
| `offline` | refuse, since only the source holds the commit |
| **returns** | err naming the failure |

