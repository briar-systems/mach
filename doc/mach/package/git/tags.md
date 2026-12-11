[mach](../../README.md) / [package](../README.md) / [git](README.md) / **tags**

# mach.package.git.tags

tags: the git half of the source contract that lists releases. a release is a
`v`-prefixed semver tag at a url, published at the commit it names, listed once per url
through mach-git. the first manifest read at a url brings every listed release's manifest at
once, in two fetches whatever the number or size of the releases: the listed commits with
their trees and no file contents, then each release's mach.toml. offline, nothing reaches
the network, so no release is listed

Source: [`src/package/git/tags.mach`](../../../../src/package/git/tags.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.package.git.remotes`](remotes.md), [`mach.package.report`](../report.md), [`mach.package.source`](../source.md), [`mach.session`](../../session.md).

| Type | | |
| :--- | :--- | :--- |
| [`Remotes`](#remotes) | `rec` | `rep` hears a line before each url's releases are read from the network, nil for none |

| Functions | |
| :--- | :--- |
| [`init`](#init) | open a releases table over git |
| [`dnit`](#dnit) | release the table |
| [`releases`](#releases) | every `v`-prefixed semver tag at a url as a release, listed once per url and kept |
| [`release_of`](#release_of) | the release of `url` published at commit `commit`, as its version text owned by the caller, or an owned "" when no release tag names that commit: a pin is a commit, and resolution deals in releases |
| [`shipped`](#shipped) | the manifest a release ships, read with every other release's manifest at its url |

---

## Types

### Remotes

```mach
pub rec Remotes {
    s:        *mach.session.Session;
    pool:     mach.package.git.remotes.Pool;
    listings: Vector[*Listing];
    offline:  bool;
    rep:      *mach.package.report.Report;
}
```

`rep` hears a line before each url's releases are read from the network, nil for none

## Functions

### init

```mach
pub fun init(s: *mach.session.Session, offline: bool, rep: *mach.package.report.Report) Remotes
```

open a releases table over git

| Parameter | |
| :--- | :--- |
| `s` | the session, whose allocator holds the table's state |
| `offline` | refuse every listing, reaching no network |
| `rep` | hears a line before a url's releases are read from the network, nil for none |
| **returns** | the table, released with dnit |

### dnit

```mach
pub fun dnit(c: *Remotes)
```

release the table

### releases

```mach
pub fun releases(ctx: ptr, url: str, out: *Vector[mach.package.source.Release]) err[mach.base.fail.Fail]
```

every `v`-prefixed semver tag at a url as a release, listed once per url and kept

| Parameter | |
| :--- | :--- |
| `ctx` | the table, a *Remotes |
| `url` | the source url |
| `out` | receives the releases, their strings owned by the session's allocator |
| **returns** | err when the tags cannot be listed or a release cannot be kept |

### release_of

```mach
pub fun release_of(c: *Remotes, url: str, commit: str) res[str, mach.base.fail.Fail]
```

the release of `url` published at commit `commit`, as its version text owned by the
caller, or an owned "" when no release tag names that commit: a pin is a commit, and
resolution deals in releases

### shipped

```mach
pub fun shipped(ctx: ptr, url: str, rel: *mach.package.source.Release) res[mach.package.source.Shipped, mach.base.fail.Fail]
```

the manifest a release ships, read with every other release's manifest at its url

| Parameter | |
| :--- | :--- |
| `ctx` | the table, a *Remotes |
| `url` | the source url |
| `rel` | the release |
| **returns** | the manifest, owned by the caller, or why the release is no candidate when it ships no manifest, its manifest is not valid TOML, states a compiler range the running compiler is outside of, does not load or names another version, err when the manifests cannot be fetched |

