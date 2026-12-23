[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / **credential**

# mach.package.git.credential

credential: what every place an https git source's authorization is kept agrees on. each
place is one Finder, and the table that asks them in order is credential.finders

The directory's root module is [`mach.package.git.credential`](../credential.md).

| Module | |
| :--- | :--- |
| [`env`](env.md) | env: a token in MACH_GIT_TOKEN_\<HOST>, the host uppercased with `.` written as `_` and `-` as `__`, so no two hosts share a variable |
| [`file`](file.md) | file: mach's credentials file, credentials.toml in mach's config directory, apart from any other setting so settings can be shared without secrets |
| [`finders`](finders.md) | finders: the places an https git source's credential is kept, asked in order, and the first with a credential wins, so another place is one more row |
| [`git`](git.md) | git: the credentials git's `store` helper keeps, read as files without running git, from ~/.git-credentials and then XDG_CONFIG_HOME/git/credentials |
| [`system`](system.md) |  |

| Directory | |
| :--- | :--- |
| [`system/`](system/README.md) |  |

