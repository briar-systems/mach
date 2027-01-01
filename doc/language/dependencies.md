# Dependencies

How a project's dependencies are resolved, pinned and verified. A dependency is
declared by a `[dep.<id>]` table, whose keys are described in
[manifest.md](manifest.md#depid).

## Releases and resolution

A **release** of a git dependency is a tag `vX.Y.Z` (optionally
`vX.Y.Z-pre`) together with the `mach.toml` at that tag. A tag whose manifest
does not load, as an old tag's written for an earlier manifest schema, or whose
`[project].version` differs from the tag name is not a candidate. Resolution
sets it aside and keeps looking. When nothing fits, the error lists it among the
requirements (`gl 0.1.0 is not a candidate, because its mach.toml does not load
(unknown key 'name' in [project])`, or `..., because its [project].version does
not match the tag`), and several releases set aside for one reason share a line
(`28 releases of gl, 0.1.0 to 0.18.0, are not candidates, each because its
mach.toml does not load (in gl 0.18.0, unknown key 'name' in [project])`), so the
error never reads as one in the project's own `mach.toml`.

Resolution runs in `mach dep add`, `mach dep update` and `mach dep outdated`,
and in `mach init` when the std selection it declares is a range (below). **Builds never resolve.** They read
what `dep/` holds (see [What a build reads](#what-a-build-reads)) and hold it to
the closure's ranges and nothing more (see [Every range holds](#every-range-holds)),
and `mach dep verify` checks the rest (see [What `mach dep verify`
checks](#what-mach-dep-verify-checks)). For every identity in the
closure that some manifest selects by `version`, resolution picks one release
such that:

1. every requirer's range contains it;
2. its own `[project].mach` contains the running compiler;
3. the closure its own manifest implies also resolves.

A requirer is the root, a release resolution chose, or a dependency the root
reaches by `ref` or `path`. The last declares its range in the closure directly,
so two such dependencies naming one identity by range are two requirements of
the same problem, and the error names each by its chain, starting at the root
project's id (`app -> c requires b <1.2` for a root whose id is `app`). Every
chain and requirer in the messages below names the root by its id the same way.

Among the choices that satisfy all three, each identity takes the newest release
that every range the chosen closure states for it admits. A requirer is chosen
before what it requires, so a dependency's own newest release, or its pin, never
holds a requirer to an older release: the requirer takes its newest release and
its range then bounds the dependency. When two identities still compete, as when
each one's newest release rules out the other's, the requirer chosen first keeps
its newest, and the order the manifest declares them in decides nothing. The
result is written into the root manifest as pins, like any other pin (see [Pins
live in the manifest](#pins-live-in-the-manifest)). There is no lock file. `mach
dep update <path> <name>` takes `<name>`'s newest release and keeps every other
identity at its pinned release (the release its pin is) while that release still
fits, so an update moves as little as it can: what the new release requires
moves with it, and `<name>` is never held back to fit another identity's pin.
`--all` resolves from scratch. A pin the range no longer admits, as after the
range is raised past it, is re-pinned to the release resolution picks, and
`update` never keeps it.

A pin is a floor: `add`, `remove` and `update`, `--all` included, never move an
identity to a release older than its pin. When a requirer's newest release
would hold a dependency below its pin, the requirer takes its newest release
that leaves every pin at or above its floor. Moving a pin back is the author's
to ask for: a range the root (or a dependency it reaches by `ref` or `path`)
states that excludes the pinned release drops that identity's floor, and
`--lowest` drops every floor. When the floors leave no set of releases, the
refusal is `dep.unsatisfiable`, with a line for each floor that took part
(`app pins b at 1.4.0, and an update moves no pin back unless a range the root
states excludes it or --lowest asks`). A pin no release is published at is no
floor.

When nothing fits, the error lists every requirement that took part. When the
identity at fault is one the root does not declare itself, it also names how the
root can settle it. A root `version` only narrows what requirers ask for, so
ranges that never overlap are settled by a root `ref`, which overrides every
requirement on the identity. Here the root `app` declares `a` and `c`, which
disagree about `b`:

```
error[dep.unsatisfiable] no set of releases satisfies every requirement
    a 1.0.0 requires b ^2.0
    c 1.0.0 requires b ^1.2
    app requires a ^1.0.0
    app requires c ^1.0.0
  the root decides by selecting a ref, which overrides every requirement on the identity, for example
    [dep.b]
    git = "<url>"
    ref = "tag/<the release to use>"
```

When a pin floor is what nothing satisfies, the hint is a root `version` range
that leaves out the pinned release, which drops the floor. When the root already
declares the identity (`app requires b ^1.2` among the lines), the hint is left
off.

A release whose `[project].mach` does not accept the running compiler appears
as one of those lines (`b 2.0.0 requires mach ^8, and this is mach 7.0.0`). The
range is read before the rest of the release's manifest, so a release written
for another compiler shows this line, never one saying its `mach.toml` does not
load. A release that requires the root project itself is no candidate either
(`ring 0.2.0 requires app ^0.1.0, and app is the project being resolved`), and
when one takes part in the failure the refusal is `dep.cycle`, with no hint,
since the root declares no dependency on itself. Resolution never silently
settles for a lower release than the ranges allow.

What `mach dep add` writes:

- with `--git <url>` alone, `version = "^X.Y.Z"`, where `X.Y.Z` is the
  release resolution picked. The lower bound is the release actually tested
  when the dependency was added, and the caret follows the pre-1.0 rule;
- with `--range <range>`, that range;
- with `--ref <selector>`, that selector, as before.

`mach init` declares std at the selection the compiler that runs it states for
std, so it never searches every release. The selection is a version range,
written as the caret range of the newest release in it, or a ref, written as it
is. For mach 8 it is the `^11.19.0` release range, whose programs check the
processor as they start. std is an ordinary dependency, with no std-specific
command. `mach init --kind lib --no-std` declares no dependency and reads
nothing from the network (see [files.md](files.md#what-mach-init-does)). A tool
that needs the std for a given
compiler runs `mach init` and `mach dep pull` in a scratch project and takes
what resolution chose.

**Reaching a source.** mach reads a Git source itself, through
[mach-git](https://github.com/briar-systems/mach-git), and never runs a `git`
program. A source is an `https://` or a `file://` URL. `ssh://`, `git://`,
`host:path` and plain `http://` are refused, naming the transport they would
need. An `https://` source is verified against the host's trust anchors, which
[mach-tls](https://github.com/briar-systems/mach-tls) loads from where the OS
keeps them: the `ROOT` certificate store on Windows, `/etc/ssl/cert.pem` on
macOS, and a distribution's CA bundle on Linux. `SSL_CERT_FILE` names a PEM
bundle that replaces them on every OS. A host with no anchors refuses every
`https://` source as `dep.fetch`. Each source is opened once per command. A
host that cannot run mach-git, such as `wasi-wasm32`, reaches no source: every
command there behaves as under `--offline`, and `mach init --git` is refused.

**Private repositories.** An `https://` source is opened without a credential,
as git opens it. Only a source that answers 401 is opened again, once, with a
credential for its host, found in the first of these places that has one, and
looked for once per host in a command:

1. The variable `MACH_GIT_TOKEN_<HOST>`, where `<HOST>` is the host uppercased
   with `.` written as `_` and `-` as `__`, so `github.com` reads
   `MACH_GIT_TOKEN_GITHUB_COM` and `git-sr.ht` reads `MACH_GIT_TOKEN_GIT__SR_HT`,
   apart from the `MACH_GIT_TOKEN_GIT_SR_HT` of `git.sr.ht`. A host holding
   any other punctuation, an empty label or a label that starts or ends with `-`
   has no variable. A value holding a colon is its own `user:secret` pair.
   Earlier releases wrote `-` as `_`, so a variable set for a hyphenated host
   is renamed with `__`. A refusal for such a host says when only the old name
   is set.
2. mach's credentials file, `credentials.toml` in mach's config directory:
   `$XDG_CONFIG_HOME/mach`, else `~/.config/mach`, on Linux and macOS, and
   `%APPDATA%\mach` on Windows. It is edited by hand and holds credentials
   alone, so other settings can be shared without them. A host is a table
   holding a `token`, and a `user` for a host that needs a real one:

   ```toml
   [host."github.com"]
   token = "..."

   [host."git.example.com:8443"]
   user = "me"
   token = "..."
   ```

   A host with a port is matched with it. Where files have modes, a file other
   users can reach is refused, naming `chmod 600`, as ssh refuses a key.
3. git's stored credentials, read without running git: the files of git's
   `store` helper, `~/.git-credentials` and then `$XDG_CONFIG_HOME/git/credentials`
   (else `~/.config/git/credentials`), the Windows Credential Manager's generic
   credential `git:https://<host>`, and the macOS keychain's internet password
   for the host.

A token alone goes as HTTP basic authorization with the user `x-access-token`,
which GitHub, GitLab and Gitea accept. The credential reaches only a host that
asked for one, since no redirect is followed, and a public source never depends
on what any place holds. A source that still answers 401 or 403 is refused as
`dep.fetch`, naming the place whose credential it refused, or every place mach
looked in when it found none. A private repository named by `ssh://` or
`host:path` is reached by its `https://` URL and a credential instead.

**`--offline`.** `add`, `update` and `outdated` read candidates from each
dependency's repository: one listing of its tags per URL and command, shown on
the live line while it runs and logged under `-v` as a `fetch` line (see
[readout.md](readout.md#log-lines)), and the first time a release's manifest is
needed, every listed release's manifest at once, in two fetches, which every
later resolution in the same command reads again (`add` resolves the new range
and then the closure, init resolves std's range and then realizes it): the
listed tags' commits and trees with no file contents, then each release's
`mach.toml`. The cost follows the number of files in a release, not their size,
and a release that is no candidate costs nothing more on the network. A release
that ships no `mach.toml` is no candidate. When no release fits, releases
refused for the same reason are reported on one line with their count and
versions, the reason named at the newest. With `--offline` nothing is read from
a source: a command that needs a release listing, the identity a `tag/` or
`branch/` names now, or the files of a pin `dep/<id>` does not hold is refused,
naming the dependency and the source (`the releases of <url> are read from it,
and --offline reads nothing from it`). What `dep/` already holds still serves:
a pin `dep/<id>` holds is not fetched, its release is read from the manifest
there, and a `tag/` or `branch/` that has a pin keeps it.

A pin is realized by fetching its one commit at depth 1 and writing its tree
into a directory beside `dep/<id>`, which then replaces it. Nothing of git is
kept, and nothing is written outside `dep/`.

**`--lowest`.** `mach dep update <path> --all --lowest` picks the lowest
release every range accepts. A library's CI runs it in a scratch checkout and
then builds and tests, which proves the lower bounds it declares are honest.
Without that check, `^3.2.0` can quietly depend on something only 3.4 has. It
belongs in a release or manually dispatched job, never a scheduled one.

**`mach dep outdated <path>`** prints, for each version-selected identity, the
pinned release, the highest release resolution would pick now, and the highest
release published. A newer release held back by a range or by the compiler is
marked as such.

**`mach dep info`** shows one dependency in depth. `mach dep info <source>`
reads a remote the project need not declare: its manifest at its latest
release, the targets and dependencies it declares, and its releases newest
first, each with the compiler range it states and whether that range admits
the running compiler. `mach dep info <path> <name>` reads a dependency of the
project's closure and adds the project's view: how the root declares it, as
`range` or `ref` by the kind of its selector, its
pin and the state of its copy, who in the closure requires it and by what
range, and for each release whether the root's range holds it (`range`) and
whether every other requirer's range does (`closure`), each checked against
the release directly rather than by resolving again. A release a range
refuses, or that the source takes as no candidate (a manifest that is missing,
does not load or names another version than its tag), has a sentence under
the table saying why and who states it:

```
$ mach dep info . tls
id        tls
source    https://github.com/briar-systems/mach-tls
range     ^0.19.0
pin       0.19.2, commit d8f9c1c0e8fc
state     realized
mach      ^8, which admits this mach 8.10.0

...

required by  selector
mach         ^0.19.0   root
git 0.5.1    ^0.19.0
fetch 0.1.4  ^0.19.0

release  mach          compiler  range  closure
0.19.2   ^8            ok        ok     ok       pinned
0.19.1   >=7.17.0, <9  ok        ok     ok
0.19.0   ^7            refused   ok     -
33 older releases, shown with --all
```

`--targets`, `--deps`, `--requirers` and `--releases` show only those sections,
and combine. `--version <v>` reads that release's manifest. `--all` lists every
release, where the newest three, the pinned one and the one `--version` names
are listed otherwise. `--offline` reads nothing from a source: a declared
dependency answers from its copy and leaves its releases out, with a note. A
path dependency has no releases.

**No yanking.** A bad release that is otherwise compatible is fixed forward
with a new release. Nothing marks a published version as withdrawn. A
consumer that must avoid one raises its range's lower bound (`^3.2.1`).

**Forks.** Identity is the project id, not the URL. A root that declares a
fork's URL makes that fork the candidate source, so its `vX.Y.Z` tags compete
under the same ranges. A fork that wants to stay distinguishable tags
pre-releases (`v1.4.3-fork.1`), and a consumer opts in by naming the
pre-release in its range.

## Root declarations: narrowing and overriding

A root `version` for an identity **narrows**: it is intersected with every
requirer's range, and resolution and verification hold the pin to all of them.
A root `ref` or `path` **overrides**: the requirers' ranges and selectors for
that identity no longer apply. A range is therefore never widened silently, and
the escape hatch is one visible line in the root manifest.

An override is always reported. `mach dep pull`, `mach dep update` and `mach
dep add` print one note on stderr for each requirement a root declaration
replaced, whatever `--quiet` says, naming the identity, the root's winning
selection, the requirer chain and what that chain asked for:

```
note dependency 'std' is declared by the root as ref = "tag/v2.0.0", overriding
hedgeacme -> hedge -> std, which requires ref = "tag/v2.1.0". nothing checks that
'std' accepts the root's selection
```

A requirement that asks for exactly the root's selection is no override and is
not noted. `mach dep list` shows a table of each root declaration: its id, its
winning selection under `selector` (the `ref`, the `version` range or
`path`), its pin by its first 12
characters, its state (`realized`, `missing`, `stale` when `dep/<id>` holds
another identity than its pin, which `mach dep pull` restores, or `out of
range` for a `version` selection whose range excludes the pinned release, with
a note saying why, as `std is out of range: the pinned release 7.0.2 is outside
^8.0`) and its source, and under it every requirement it overrides (`overrides hedgeacme ->
hedge -> std, which requires ref = "tag/v2.1.0"`). A cell with nothing to show
reads `-`:

```
dependency  selector  pin           state     source
std         ^11.0.0   e0f0c11ebc45  realized  https://github.com/briar-systems/mach-std
``` `mach dep outdated` names the requirements of a chosen
release that a root or a fixed dependency overrides (`app declares b by ref
"branch/main", overriding app -> a 1.0.0 requires b ^1.2`).

An override is not checked against the requirers. Because the closure is flat,
a requirer's `use b.*` binds to whatever the root selected, even a major that
requirer was never built or tested against. Nothing proves the requirer supports
it: a passing build only shows that the code the build reached compiled, so it is
evidence and not a guarantee. `mach dep verify` prints a note for every edge an
override replaced, without failing (`note dependency 'b' is declared by the root as
ref = "tag/v2.0.0", overriding app -> a -> b, which requires version = "^1.2".
nothing checks that 'b' accepts the root's selection`). Treat each note as a claim to
confirm, by testing the requirer at that selection or by checking its own range.

## A release selects only releases

The rule follows how a manifest was reached, not where it sits:

- A dependency reached through a **release** (a `version` range or an exact
  `tag/`) may itself select dependencies only by `version` or `tag/`. A release
  is then reproducible from its tag, all the way down.
- A dependency reached through a `branch/` or `commit/` selection is in
  development, and its manifest may use any selector.

A release that breaks the rule is refused wherever it is reached. Resolution
stops when it reaches one (`error[dep.unreproducible] release v1.1.0 of a
selects dependency 'b' by branch/main, so it cannot be reproduced from its
tag. ...`), and `mach dep verify` refuses it, naming the chain and the
offending line:

```
error[dep.release_selector] app -> a is a release (ref = "tag/v1.1.0") whose manifest selects [dep.b] by ref = "branch/main", so it cannot be reproduced from its tag. declare [dep.b] in your root manifest, or have the dependency cut a release that selects it by `version` or an exact `tag/`
```

A root declaration of the offending identity lifts the rule for it. Once the
root declares `[dep.b]`, by any selector, the release's selector for `b` no
longer applies and resolution and verify accept the release. A root `ref` or
`path` declaration is noted as an override (above), and a root `version`
declaration is not noted.

`mach dep verify <path> --release` holds the project itself to the same rule,
so a library's release workflow catches the mistake before it tags the
release, not when its first consumer resolves it. A root `path` selection
breaks it as a `branch/` one does:

```
error[dep.release_selector] project 'app' is a release (checked by `mach dep verify --release`) whose manifest selects [dep.b] by ref = "branch/main", so it cannot be reproduced from its tag. select [dep.b] by `version` or an exact `tag/` before tagging
```

## Pins live in the manifest

The record of which identity a dependency is realized at is its **pin**, the
`pin` key of its `[dep.<id>]` table in the root manifest, which `mach dep add`
and `mach dep update` write and `mach dep pull` realizes. Nothing else records
a pin: there is no lock file and no repository metadata, so a project pins its
dependencies the same way whether it sits in a Git repository, in a
subdirectory of one, or in none. A file named `mach.lock` in the project root is
an unrelated file no command reads.

A pin is the identity the dependency's source realizes it at, opaque to
everything but that source. For a Git source it is a full commit id:

```toml
[dep.std]
git     = "https://github.com/briar-systems/mach-std"
version = "^11.0.0"
pin     = "e0f0c11ebc45d0d873631be79ccfefc2a09d21bf"
```

The root pins its whole closure, not only what it declares. An identity the
root reaches through another dependency is pinned by a table of the pin alone,
which declares nothing and is written and removed by `mach dep` as the closure
changes:

```toml
[dep.toml]
pin = "e11c85ddf11f451a12f8b96cb133771ade791049"
```

A version range is resolved for the whole closure, not for the root's own
declarations alone: a range a dependency declares, whether that dependency was
reached by a range, a `ref` or a `path`, is pinned in the root manifest by
`mach dep add` and `mach dep update`. When the root has no pin for the
identity yet, resolution starts from the declaring dependency's own pin for it,
so a dependency brings the pin it was tested with. `update --all` moves every
range to the highest release all of them admit, and a root declaration of the
same identity by `ref` or `path` overrides the range, noted as above. `pull`
refuses a dependency a source realizes when the root manifest holds no pin for
it, and names `mach dep update <root> <id>`, which pins it wherever in the
closure it is declared. A manifest with no pins at all, as one written before
pins moved into the manifest, is pinned whole by one `mach dep update <root>
--all`.

A pin moves only when `mach dep add` or `mach dep update` writes it. Editing a
`ref` or `version` by hand leaves the pin where it was: `pull` goes on
realizing the old pin, a `commit/` that is not the pin and a range the pinned
release is outside are refused by `verify`, and a `tag/` or `branch/`, which
`verify` cannot check, passes as it is. `mach dep update <root> <id>` reads the
edited selector and moves the pin to it.

`dep/<id>` holds the files of its pin and nothing of the source's own: no
`.git`, and a file `.mach-realized` naming the identity it holds, which is how
`pull` knows a directory is already at its pin and `verify` checks it. That file
records what `dep/<id>` holds and is never a pin: when it differs from the pin,
`pull` replaces the directory. Since `mach dep pull` rebuilds `dep/` from the
manifest alone, a project may commit `dep/` or leave it out of its repository;
`mach init` writes a `.gitignore` that leaves it out. A gitlink a project still
commits under `dep/` and its `.gitmodules` are read by no command: delete both
once the manifest holds its pins.

## The root owns the flat closure

The root's `dep/` holds every identity in its **transitive** closure, one
directory each, one level deep. The root manifest declares only what the root
uses directly (plus any override, below). A dependency's own dependencies reach
the root's `dep/` through closure computation and never need a declaration in
the consumer. A consumed dependency's own `dep/` is never initialized. A
package cloned on its own is a root and realizes its own flat `dep/`.

So with a root that declares `a`, and `a` that declares `b`, the layout is
`dep/a/` and `dep/b/`, and `a`'s `use b.*` resolves against the root's
`dep/b/`. `a`'s own `dep/`, whatever its source holds there, is left out when
`dep/a/` is realized.

## One identity, one pin

Identity is the project id, not the key and not the URL. One identity resolves
to exactly one pin per build, with no exception for majors: two majors of one
identity in one closure is a **clash**, not a case the build accommodates. The
diagnostic prints both requiring chains and the exact root declaration that
would resolve it:

```
error[dep.conflict] project id 'b' is reached with two different selections
    app -> a -> b requires git <url> @ tag/v1.0.0
    app -> c -> b requires git <url> @ tag/v2.0.0
  the root decides by declaring the identity itself, for example
    [dep.b]
    git = "<url>"
    ref = "tag/v2.0.0"
```

(`<url>` stands for the repository's source as mach reads it: the URL as
declared, or for a relative path the absolute path it names, which is also what
a root declaration of it may write.)

The root resolves by declaring the identity with a `ref`, which may point at
upstream or at a fork carrying the same id. A fork slots in without any
consumer source or manifest change, because identity is not the URL. Two
unrelated packages claiming one id is a collision and is rejected. URL
disagreement is a mirror, not a conflict: the root's declared URL wins, else the
first declaring path's. Verification compares pins, never URLs, so a source
spelled another way (a `.git` suffix, another host, a local mirror) verifies by
its pin alone.

## What a build reads

A build locates each dependency as the directory its key names under `dep/`
and reads its manifest. That is the whole of its dealing with dependencies: it
never fetches, never writes under `dep/`, runs no Git process, and checks no
pin and no selector but a version range (see [Every range
holds](#every-range-holds)). It builds what exists, so a stale dependency
surfaces as a build error, and `mach dep pull` brings it back to its pin. A dependency with
nothing realized, whether `dep/<id>` is absent or a directory holding no
`mach.toml`, as on a fresh clone of a project that leaves `dep/` out of its
repository or after a branch switch removed the files Git tracked there, is refused
naming that command (`error[dep.unrealized]
dependency 'std' is not checked out at './dep/std'. run `mach dep pull .``,
where the path is the project root as given). A build
also refuses a dependency whose `[project].id` is not its key, a cycle in the
manifests it reads (`dep.cycle`, one back to the project itself among them), and
a compiler outside any manifest's `[project].mach` (see
[Compiler range](manifest.md#compiler-range)).

A build shows the warnings of the project being built, never a dependency's
unless `--dep-warnings` asks, and then each dependency's under its own `allow`
and `#[expect]`. A dependency's errors always fail the build. See
[Whose warnings a build shows](manifest.md#whose-warnings-a-build-shows).

## Every range holds

A closure whose realized release of an identity is outside a version range that
a manifest of the closure states for it is refused, by `mach build` and every
command that builds (`run`, `test`, `check`), by `mach dep pull`, `mach dep
update` and `mach dep add` once they have realized it, and by `mach dep verify`,
all through the one check verify's item 6 describes:

```
error[dep.version_unmet] dependency 'vlib' is required by app -> vuse -> vlib at
version '^0.2.0', but the pinned release is 0.1.0. run `mach dep update <path>
vlib` for project 'app' to re-pin it, or declare the identity at the root to
override
```

The release is the `[project].version` the manifest under `dep/<id>` states, so
the check reads no source, and a path dependency is judged by its copy. The
root's ranges are held first, then each dependency's in closure order, and the
first one outside is named with the chain that states it. A root `ref` or `path`
overrides the requirers' ranges on its identity, so only the root's own are held
there, and a root `version` is held beside theirs. A dependency whose compiler
range refuses the running compiler is refused for that first, and nothing it
states is read. `pull` and `update` realize the closure all the same, so the
remedy runs against what `dep/` holds, and `update` refuses with
`dep.unsatisfiable` when no set of releases satisfies every range (see [Releases
and resolution](#releases-and-resolution)).

## What `mach dep verify` checks

`mach dep verify` locates the closure as a build does and checks, reading
nothing from any source, that:

1. every dependency is plain files, with no repository metadata and no
   symlink that leaves it (one that resolves, followed to its end, to the
   dependency's own directory or to an entry beneath it is allowed, and one
   that resolves anywhere else or to nothing is refused, at `pull` as at
   `verify`), and every dependency a source realizes holds its pin: the root
   manifest pins it, and its `.mach-realized` names that pin
   (`error[dep.ref_mismatch] dependency 'b' is realized at <identity>, not at
   its pin <pin>. run `mach dep pull <root>``);
2. its project id equals the directory name;
3. the closure computed from the realized manifests equals the set of
   directories under `dep/`: nothing missing, nothing extra, and no
   dependency's own `dep/` realized. A missing dependency is refused as a build
   refuses it;
4. there are no cycles, one back to the root among them (reported as the chain);
5. every realized manifest's `[project].mach` accepts the running compiler (see
   [Compiler range](manifest.md#compiler-range));
6. for every identity selected by `version`, the release its pin is, the
   `[project].version` its realized manifest states, is inside every
   requirer's range, the root's included, and every release in the closure
   selects only releases (see [A release selects only
   releases](#a-release-selects-only-releases));
7. no identity is pinned at two identities: the root and every project of the
   closure, a path dependency's source included, may record a pin for each Git
   dependency they select by a `ref`, and all records of one identity agree
   (`dependency 'b' is pinned at two identities, <pin> in <root>/mach.toml and
   <other> in <path>/mach.toml. pin it at one identity across the closure`).
   The first pin met, root first, is the one the others are compared with.

A pin outside a range names the requirer chain, the range, the pinned release
and a runnable remedy (`error[dep.version_unmet] dependency 'vb' is required
by app -> a -> vb at version '^1.2', but the pinned release is 1.1.0. run
`mach dep update <path> vb` for project '<root>' to re-pin it, or declare the
identity at the root to override`). For a range the root declares itself the
remedy ends `to re-pin it to the root's selection`, since nothing above the
root can override it. A `commit/` selector must name the pin itself
(`error[dep.ref_mismatch] dependency 'b' has exact commit ref 'commit/<id>',
required by app -> b, but its pin is '<other>'`, with the same remedies). A
`tag/` or `branch/` names an identity only its source can tell, so verify,
reading nothing from a source, checks neither: `mach dep update <path> <id>`
re-reads it and moves the pin. A root `ref` or `path` is the override for its
identity, so the requirers' selectors are not checked against its pin (the
override notes above name them).

`mach dep pull` brings each dependency a source realizes to its pin and
nothing more: a `dep/<id>` whose `.mach-realized` names the pin beside its
`mach.toml` is left as it is, and anything else there, a record left alone by a
branch switch among it, missing, holding another identity, or a directory
from before pins moved into the manifest, is replaced whole by the pin's files,
written beside it first so a failure leaves it as it was. A `dep/<id>` that is
a symlink or a file is refused and left as it is.

Each step prints a [result](readout.md#results) on stdout: the verb and the
dependency, then what was done as fields. A Git dependency names its selector,
its `range` for a `version` selection or its `ref`, then for a range the
`release` its pin is published at, as the manifest realized there states it,
and its `pin`. A path dependency names its `source` and `copy`. An update names
the release and the pin it moved from, as `release 0.19.1 -> 0.19.2`, and where
only one side is a release, that one. `mach dep update` and `mach dep add` name
the pin the manifest held before the command, so a pin the command moved is
`updated` even where `dep/<id>` already held the new one; `pull` names what
`dep/<id>` held. A Git dependency pull found already at its
pin prints `unchanged` with its selection and pin, so a pull with nothing to do
still names every dependency it checked:

```
realized std
  range    ^11.0.0
  release  10.7.0
  pin      195d5a43ff38
updated tls
  range    ^0.19.0
  release  0.19.1 -> 0.19.2
  pin      2cc244edd3c2 -> d8f9c1c0e8fc
updated yaml
  ref  tag/v0.3.0
  pin  1c484f5f57d9 -> 3a113d95e02e
unchanged crypto
  ref  tag/v1.4.0
  pin  2c564d948fbc
realized helper
  source  demo/../helper
  copy    made from its source
added [dep.helper]
```

A result names a pin by its first 12 characters, as `mach dep list` does.

`pull` refuses an identity pinned at two identities across the closure, as
verify's item 7 does, once it has realized the closure, so the dependencies
are there to re-pin.

`mach dep add` realizes a new dependency at its selection and writes its pin,
moving a `dep/<id>` already realized for a requirer to the selector the command
names, the way `mach dep update <path> <id>` moves it, so `add` never leaves a
dependency that `mach dep verify` refuses. A dependency added by `version` is
moved to the release resolution picks the same way. `mach dep remove` keeps
the pin of an identity the closure still reaches, as a table of the pin alone.
It leaves every directory under `dep/` in place. `--purge` deletes those the
removal orphans, the removed dependency's and each one it alone brought into the
closure.

A path dependency has no pin, so `mach dep pull` syncs its `dep/<id>` with the
declared `path` every time, and `mach dep update` does the same, once per
command. Unless `--quiet`, each says whether the copy was made, refreshed or
reused (`realized hedge` with `copy  made from its source`, its `source` the
project root joined with the declared `path`, when `dep/<id>` did not exist,
`copy  refreshed from its source`, or `copy  reused, it already matched its
source`), so a copy left from another checkout cannot pass unnoticed. `mach dep add` of a path dependency makes the copy once and says so
the same way. A build reads the copy as it is and never syncs it. A changed
`path` realizes the new source. A file the source no longer has is removed and
named, and a file whose content differs from the source is overwritten and named
(`replaced 'src/lib.mach' with its source's content`), so local edits to the
copy do not survive a pull. A `dep/<id>` that is a symlink is refused and left
as it is.

The copy is the whole source directory except three entries at its top: its
`.git`, its `dep/`, and the directory its manifest's `[project].work` opens
with (`out` for `out/{target.name}/{profile.name}`, and `out` when the manifest
names none). A project nested inside the source, any directory below its top
that holds a `mach.toml`, leaves out its `dep/` and its own manifest's work
directory the same way, so a library whose demos are projects that depend on it
through `path = "../.."` copies no demo's realized dependencies into another
demo's copy. Every nested `mach.toml` is read for its `work`, and one that is
not valid TOML refuses the pull, as the source's own manifest does. Nothing else
is left out: no ignore file is read and no git is asked, so a file the source
holds is copied whether or not a repository tracks it. A symlink anywhere in the
source is refused and the existing copy kept.

**Sources.** A `git` source is an `https://` or a `file://` URL. A URL of any
other scheme (`ssh://`, `git://`, `http://`), git's scp-like `host:path`, and a
local path, relative or absolute, are refused as `manifest.invalid_value` in
every manifest, the root's and each dependency's alike, naming what was written,
as is `mach dep add --git` given one. Local development side by side is what a `path` dependency
is for. A relative `path` is resolved against the directory of the manifest that
declares it, never against the directory `mach` runs in. The root's own
declarations resolve against the project root, so `mach dep add app vlib --path
../vlib` run from anywhere names the `vlib` beside `app`, and `add`, `pull`,
`update`, `outdated` and `verify` all read it the same way. A path dependency's
manifest is its source's, so a relative `path` it declares names a place beside
that source, not beside its copy under `dep/`.

A project root is identified by its own `mach.toml`, not by an enclosing git
repository, and `dep/<id>` is resolved relative to the project root. A project
nested inside an unrelated repository or without any repository builds, pins
and verifies the same way.

## Selection on `update`

`mach dep update` is the command that moves a pin, with `add` for the
dependency it adds. It moves a `branch/` selector to its source's current tip,
re-reads the commit a `tag/` names, and moves a `commit/` to the commit it
names, so an identity realized at a dependency's selection lands on the root's
declaration once the root declares one (`updated b`, its `ref` the selector and
its `pin` `<pin> -> <other>`). A `branch/` the command was not asked to move
keeps its pin. `<name>` is looked up in the whole dependency closure, so `mach
dep update <path> b` for an identity the root does not declare moves it to the
selector its requirers declare, and `--all` moves every selector in the
closure. Resolution reads a dependency selected by `ref` at the identity its
selector names, so a requirer that has just moved its selector is resolved
against the manifest it now selects. A name outside the closure is refused
(`dependency 'x' is not in the dependency closure`). For an identity reached by
more than one path, one rule decides: the root's selector wins if the root
declares the identity, otherwise agreement among the requirers is taken,
otherwise the command stops, prints both chains, and names the root
declaration that would decide (the diagnostic above). A consumed
dependency's own pin records a tested identity, read from its manifest. It is
not a compatibility floor. Compatibility is stated by ranges, and `update`
resolves every version-selected identity as described in [Releases and
resolution](#releases-and-resolution).

## Removed forms

Two shapes of a realized closure are refused by `pull`, `verify`, `add` and
`update`, and the first also by `build` and `check`:

- a **key that is not the project id**, a `[dep.<key>]` whose realized project
  declares a different id:
  `error[dep.id_mismatch] [dep.foo] realizes project 'std'. rename the table to
  [dep.std] and the directory to dep/std`, because the manifest key, the
  directory under dep/ and the project id are one name;
- a **nested realization**, a `dep/<id>/dep/<x>/mach.toml`: `error[dep.nested]
  dependency 'a' has a nested realization at dep/a/dep/b, which is never used.
  delete dep/a/dep`, because the root's dep/ owns the flat closure and a
  dependency's own dep/ is never realized. A directory under it holding no
  manifest is not a realization and passes. `pull` never makes one: a
  dependency is realized without its own `dep/`, and syncing a path
  dependency's copy with its source removes the nested `dep/` and names each
  path it removed.

A build checks neither (see [What a build reads](#what-a-build-reads)). It
binds a dependency's modules to the id its manifest declares and never reads a
dependency's own `dep/`, so `mach dep verify` is what catches these shapes.

Command-line usage (`pull`, `verify`, `add`, `update`, `remove`, `list`) is
documented by `mach help dep`.

A dependency's export surface, all a consumer sees, is its source module tree
(each module addressed by the dep's id and its source path), its
`export = true` link entries and library artifact, and the steps and artifacts
those demand. Nothing else in a dependency's manifest applies to consumers.


## See also

- [manifest.md](manifest.md#depid): the `[dep.<id>]` keys
- [build.md](build.md): what a build selects and reads
