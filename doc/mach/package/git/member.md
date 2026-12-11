[mach](../../README.md) / [package](../README.md) / [git](README.md) / **member**

# mach.package.git.member

member: git as a member of the source contract, and every other use mach makes of mach-git.
the closure engine opens a source's tables here and works through them, never naming git
itself. both members export the same functions

Source: [`src/package/git/member.mach`](../../../../src/package/git/member.mach)

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `checkouts` | `fun` | [`mach.package.git.member.reached.checkouts`](member/reached.md#checkouts) or [`mach.package.git.member.absent.checkouts`](member/absent.md#checkouts) | the checkouts table of git: an identity is a commit, realized as the files of its tree |
| `releases` | `fun` | [`mach.package.git.member.reached.releases`](member/reached.md#releases) or [`mach.package.git.member.absent.releases`](member/absent.md#releases) | the releases table of git: a url's releases are its `v`-prefixed semver tags |
| `repository` | `fun` | [`mach.package.git.member.reached.repository`](member/reached.md#repository) or [`mach.package.git.member.absent.repository`](member/absent.md#repository) | make `root` an empty git repository on `branch` |

