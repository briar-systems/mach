[mach](../../README.md) / [package](../README.md) / [git](README.md) / **remotes**

# mach.package.git.remotes

remotes: the git sources one table reaches, each opened once through mach-git and kept until
the table closes. every https source runs on the pool's one fetch loop, so sources on one host
share one connection and one TLS session, however many the closure holds. an https source is verified against the host's trust anchors, which
mach-tls loads once from wherever the OS keeps them. a source is opened without a
credential, as git does, and only one that answers 401 is opened again with the credential
found for its host, looked for once per host

Source: [`src/package/git/remotes.mach`](../../../../src/package/git/remotes.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.session`](../../session.md).

| Type | | |
| :--- | :--- | :--- |
| [`Pool`](#pool) | `rec` |  |

| Functions | |
| :--- | :--- |
| [`init`](#init) | a pool with no remote opened and no release asked for, over the session `s` |
| [`dnit`](#dnit) | release the pool and every remote it opened |
| [`refused`](#refused) | the refusal of what mach-git reported reaching `url`, as `doing` words it |
| [`reach`](#reach) | the source at `url`, opened at its first use and kept for the table's life |
| [`object_id_valid`](#object_id_valid) | whether `id` is a full object id in one of git's formats, sha-1 or sha-256, lowercase hex |

---

## Types

### Pool

```mach
pub rec Pool {
    s:        *mach.session.Session;
    anchors:  tls.cert.bundle.Loaded;
    anchored: bool;
    loop:     *git.remote.Loop;
    opened:   Vector[*Opened];
    asked:    Vector[*Asked];
}
```

| Field | Type | |
| :--- | :--- | :--- |
| `s` | `*mach.session.Session` | the session, whose allocator holds every remote |
| `anchors` | `tls.cert.bundle.Loaded` | the trust anchors, loaded at the first https source |
| `anchored` | `bool` | whether anchors holds a loaded bundle |
| `loop` | `*git.remote.Loop` | the fetch loop every https source runs on, opened at the first, nil before it |
| `opened` | `Vector[*Opened]` | each source reached, by url |
| `asked` | `Vector[*Asked]` | each host a source asked for authorization, with what was found for it |

## Functions

### init

```mach
pub fun init(s: *mach.session.Session) Pool
```

a pool with no remote opened and no release asked for, over the session `s`

### dnit

```mach
pub fun dnit(p: *Pool)
```

release the pool and every remote it opened

### refused

```mach
pub fun refused(a: *std.allocator.Allocator, url: str, doing: str, e: git.error.Error) mach.base.fail.Fail
```

the refusal of what mach-git reported reaching `url`, as `doing` words it

### reach

```mach
pub fun reach(p: *Pool, url: str) res[*git.remote.Remote, mach.base.fail.Fail]
```

the source at `url`, opened at its first use and kept for the table's life

### object_id_valid

```mach
pub fun object_id_valid(id: str) bool
```

whether `id` is a full object id in one of git's formats, sha-1 or sha-256, lowercase hex

