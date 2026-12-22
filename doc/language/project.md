# mach project

`mach project` shows a project's `mach.toml` and changes it from the command
line. Every action takes the project's directory, or its `mach.toml`, as its
first operand, and every change goes through the same rules a build reads the
manifest by, so an edit that would leave a manifest no build loads is refused
before anything is written. The keys are described in [manifest.md](manifest.md).

```
mach project info   <path> [-t <target>] [-p <profile>]
mach project info   <path> <key>
mach project get    <path> <key>
mach project set    <path> <key>=<value>...
mach project unset  <path> <key>...
mach project add    <path> <section> <name> [--from <name>] [<key>=<value>...]
mach project remove <path> <section> <name>
mach project rename <path> <section> <old> <new>
mach project keys   <path> [section|key]
mach project edit   <path>
```

`mach info` and `mach info targets` describe the compiler and the targets it
builds for. `mach project info` describes one project.

## Keys

A key is spelled as `mach build --set` spells it, with the section and the
entry in front: `project.version`, `target.linux-x86_64.abi`,
`profile.release.passes.licm`, `artifact.app.targets`. A section alone
(`profile`) and an entry alone (`profile.release`) name the keys under them.
A key no row of the schema names is refused with `manifest.unknown_key`, and a
key a previous major removed with `manifest.removed_key`, naming what replaced
it.

## Showing

`mach project info <path>` shows the project: its id and version, the range of
compilers it states and whether the running one is in it, its root, source and
work directories, its targets with the host's marked, its profiles with the
default marked, its artifacts with the file each delivers for the default
target and profile, and its dependencies as [`mach dep list`](dependencies.md)
shows them.

```
id        app
version   0.1.0
mach      ^8, which admits this mach 8.14.0
root      .
src       src
work      out/linux-x86_64/debug

target        arch     sys    abi
linux-x86_64  x86_64   linux  sysv64   host
linux-arm64   aarch64  linux  aapcs64

profile
debug    default
release

artifact  kind  entry          targets  out
app       bin   bin/main.mach  *        out/linux-x86_64/debug/bin/app  default

dependency  selector  pin           state     source
std         ^10.3.0   2d888a65beda  realized  https://github.com/briar-systems/mach-std
```

`-t` and `-p` select a target and a profile as [`mach build`](build.md)
selects them, and the work directory and every artifact's file are resolved for
that target and profile, so a tool learns where `mach build <path> -t <target>
-p <profile>` writes each artifact without building it. An artifact that does
not build for the target delivers no file there, and its `out` is `-`. With `-p`
alone each artifact keeps the target it takes by default. A page lists one file
for each artifact, so a selection that names several targets or several
profiles, through globs or a repeated flag, is refused with
`selection.ambiguous`, and the page takes no `-a` and no `--all`. A key's page
resolves nothing, and `-t` or `-p` beside a key is refused with
`cli.flag_inapplicable`.

`mach project info <path> <key>` shows what each key it names means, its shape,
whether it is required, what it means left out, what the manifest writes for it,
and the values it admits where they are known. The admitted values are read
from the table the key sits in, so a target's `abi` lists the conventions its
`sys` and `arch` accept, and a `targets` list the targets the manifest declares.
A list that ends `or another` admits values beyond those listed.

```
key       target.linux-x86_64.env
means     the environment the system runs the target's programs under
shape     a non-empty string
rule      optional
absent    no environment
value     -
admits    gnu
```

`mach project keys <path> [section|key]` lists the same keys one a line, with
the value written for each (`-` where none is, `[table]` for a table) and the
values it admits below it. With no scope it lists the sections.

`mach project get <path> <key>` prints the value a key holds: a string as it
reads, unquoted, a list one element a line, any other value as the manifest
writes it, and a table one `<key> = <value>` line for each key it holds. A key
the manifest does not write is refused with `manifest.key_absent`, naming what
the key means left out.

## Changing

`set` writes keys, each operand one `<key>=<value>`. The value is read as
`--set` reads it: a string-shaped key and an [address](manifest.md#addresses)
take it as written, and any other reads it as a TOML value, so
`optimize=true` is a boolean and `targets=["linux-x86_64"]` a list. A key whose
values are known is refused a value it does not admit, before the manifest is
checked:

```
error[manifest.invalid_value] profile.release.simd does not admit 'fast'. it admits scalarize, require
```

A list key also takes `<key>+=<value>`, which appends one element, and
`<key>-=<value>`, which takes one out. Appending an element the list already
holds changes nothing and says so. Setting `profile.<name>.default` or
`artifact.<name>.export` to `true` takes the key off every other entry that
writes it, since one entry holds it, and says so.

`unset` takes keys out, so each means what it means left out. A key the
manifest does not write is refused, and so is a required key, by the same
refusal a build gives for the manifest that lacks it.

`add` declares an entry of a section, as `add . profile bench`, with the keys
after its name written into it. `--from <name>` starts it as a copy of another
entry of the section, less any key only one entry may write true, as a
profile's `default`, which stays with the entry it was copied from and is noted. A name the section already declares is refused with
`manifest.duplicate_entry`. `add . dep <id>` writes the `[dep.<id>]` table and
fetches nothing, where [`mach dep add`](dependencies.md) resolves, fetches and
pins.

`remove` takes an entry out. An entry another key names, a target an artifact's
`targets` lists or an artifact another's `need` lists, is refused with
`manifest.referenced`, naming each key and the `set` that takes the name out of
it. A template naming an artifact as `{artifact.<id>.out}`, in a step or a
`[link.<name>]` table, counts too, and is named for an edit by hand. So does a
`need` naming a family's members.

`rename` renames an entry and rewrites every key that names it, saying which,
the `{artifact.<id>.out}` templates of the manifest among them. A family is
renamed with the member names a `need` or a template spells. An `#[embed]` path
in a source is not part of the manifest and is not rewritten.
A dependency is not renamed, since its name is the project id its own manifest
states.

An edit changes the text in place: a key keeps its line, a new key goes after
the last key of its table, indented and aligned as its neighbours, and a new
table after the last table of its section. A comment above a key or a table
goes with it when it is taken out, and every other comment stays where it is.
An action takes several operands in order and writes once, so either all of
them land or none does. A manifest written in a shape the edit cannot follow,
as a table split across inline and header forms, is refused with
`manifest.manual_edit`, naming the key to change by hand. A `mach.toml` that
changed on disk while the action ran is refused with `manifest.raced`, and left as it is.

A refusal of the manifest as an action leaves it points into the edited text,
which is not on disk, so it names the file `mach.toml (as edited, not written)`,
cites the line as it stands in that text, and shows the line itself:

```
$ mach project add . profile x --dry-run
error[manifest.missing_required] mach.toml: [profile.x] is missing required key 'optimize'. a profile declares optimize, debug and simd
   @ ./mach.toml (as edited, not written):70:1
70 | [profile.x]
   | ^^^^^^^^^^^
```

### `--dry-run`

Every action that changes the manifest takes `--dry-run`, which checks the
change as it would check a write, prints it as a unified diff, and writes
nothing:

```
$ mach project set . profile.release.debug=true profile.release.passes.licm=false --dry-run
@@ -18,1 +18,1 @@ [profile.release]
-debug = false
+debug = true
@@ -19,0 +20,1 @@ [profile.release]
+passes.licm = false
```

A change that leaves the text as it is prints `unchanged`.

## Editing in a terminal

`mach project edit <path>` opens the manifest in a terminal ui: the sections on
the left, with each section of entries opening to its entries, and on the
right every key of the selected section or entry, its value, or for a key the
manifest does not write what leaving it out means. A key left out is dimmed,
and a required key left out is marked `missing`. The line under them shows the
selected key's value in full and what the key is.

The arrows move within a pane, and left and right move between them as a file
browser does: right or enter on an entry goes to its keys, right on a section
of entries opens it, left closes it, and left or escape in the keys goes back.
Page up and down, home and end move by pages and to the ends. Escape backs out
one level: a dialog, then the keys, then the editor itself. Tab moves between
the panes too. Each action has a letter, and the bar at the bottom names the
letters that apply where the focus is. The ctrl chords and function keys other
programs use for the same actions work as aliases, and `?` or f1 lists every
key with its aliases by where it applies. In a text field or a picker the
letters type, and the bar names only that dialog's keys.

| key | aliases | action | the command it is |
|---|---|---|---|
| enter | | edit the selected key: a boolean turns over, a key with a closed set of values opens a picker, a list a checklist that stays open until escape, with a last row for a value beyond them where the list takes one, a table of booleans a checklist of its members, and any other key a text field completing from the values the key admits. typing narrows a picker or a checklist, and the text stays as values are checked | `set <key>=<value>`, `<key>+=<value>`, `<key>-=<value>` |
| u | backspace, delete in the keys | take the selected key out | `unset <key>` |
| a | ctrl+n, f7, insert | add an entry to the selected section | `add <section> <name> <key>=<value>...` |
| c | f5 | copy the selected entry | `add <section> <name> --from <entry>` |
| r | f2 | rename the selected entry | `rename <section> <old> <new>` |
| d | delete in the sections, f8 | remove the selected entry, after a confirm | `remove <section> <name>` |
| w | ctrl+s | show the edits as a diff, and write them on `y` | the edits, written once |
| / | | find a section, entry or key by any part of its name, and select it | |
| ? | f1 | the key reference | |
| q | ctrl+q, f10, escape in the sections | quit, asking first only when there are edits not written | |

A new entry has its required keys filled where the manifest and the catalogs
give them: a target named as a `<sys>-<arch>` the catalog spells takes that
system and architecture and their default calling convention, a list that
admits `*` takes `["*"]`, a key with a default takes it, a closed set with
none its first value, a flag false, and an artifact whose kind has a usual
place its `out`, as `mach init` writes it. What was filled is named, and the
command shown carries it as `<key>=<value>` operands. The required keys
nothing fills are then asked for in turn, escape passing over one.

Every action is one of the actions above, and the bar above the keys shows the
`mach project` command it is, so nothing is done in the ui that the command
line cannot do. An action a key or a section refuses is shown with its refusal
on one line and changes nothing. The edits are held until written, and the
manifest as edited is checked after each one: a manifest no build would load
is shown with the refusal, and writing refuses until an edit puts it right. The
ui waits for a key, a resize or a signal and does nothing between them. A
signal that ends the process, or closing the terminal, puts the terminal back
as it was and ends with the signal's status.

Where no terminal ui can be drawn (standard input or output is not a
terminal, `TERM` is `dumb`, the console refuses VT sequences, or the target has
no terminal), `edit` opens `mach.toml` in the editor `VISUAL` names, else
`EDITOR`. The variable is shell text run through the host shell, as git runs
it: `/bin/sh -c` on unix and `%ComSpec% /s /c` on windows, with the manifest's
path appended as one quoted word. So `VISUAL="'/opt/my editor/bin/ed' --wait"`
names a program whose path holds a space and passes it an argument. On windows
a manifest path holding `"` or `%` cannot be quoted for cmd.exe and is refused
with `project.editor`. When the
editor exits 0 the manifest is checked as a build reads it. A refusal is shown
and `edit` asks whether to reopen the editor or discard the edit, which puts
the manifest back as it was read and ends with `project.edit_discarded`. An
editor that cannot be started or does not exit 0 also leaves the manifest as it
was, refused with `project.editor`. With neither variable set, `edit` is
refused with `project.edit_unavailable`, naming why no ui can be drawn.

## Records

Under `--report json` and `--report lines`, `info` writes one `project` record,
and `info <key>`, `keys` and `get` one `key` record a key. A change writes its
result and each note as a note record of `manifest.edited` and
`manifest.note`, and under `--dry-run` the diff as the message of the
`manifest.edited` note. The records are described in
[report-records.md](report-records.md#project-records).

## The library

Each action is an operation of `mach.manifest.operation`, over a `Project`
opened from its root: `set`, `extend`, `reduce`, `unset`, `add`, `remove` and
`rename` change the text the project holds, `check` reads it as a build would,
and `commit` checks it and writes it, or returns the diff for a dry run.
`reading`, `describe` and `summary` are the readings `get`, `keys` and `info`
render. `mach dep add` and `mach dep remove` write the manifest through the
same operations.

## See also

- [manifest.md](manifest.md): every key, its shape and its rules
- [dependencies.md](dependencies.md): `mach dep`, which resolves and fetches what `[dep.<id>]` declares
- [report-records.md](report-records.md): the records `--report json` and `lines` write
