# Migrating a project

`mach migrate <path> [--check]` moves a project from the previous major to the
current one. It rewrites the root project's `mach.toml`, then every source file
under its `[project].src`, and reports what it cannot rewrite. Each file it rewrites
is named on its own line.

- It is idempotent: a migrated project changes nothing.
- `--check` writes nothing and prints each change as a unified diff with no
  context lines, so CI can confirm a project is migrated. Each hunk header names
  the change's line numbers, and in the manifest, after the `@@`, the table it sits
  in, as `@@ -29,3 +29,3 @@ [target.darwin-aarch64]`. A source file's hunk header
  names only the line numbers. The output applies with
  `patch -p0` from the directory `mach migrate` ran in.
- It works on the root project only. Dependencies under `dep/` belong to other
  projects and are never edited, and one still on the previous major is reported.
- A project whose `[project] mach` is neither accepted by this mach nor on the
  previous major is refused, and nothing is written. A mach 6 project migrates
  with mach 7 first.
- The names no rule rewrites are checked before anything is written. A
  `[project].id` or a `[dep.<id>]` key this mach refuses is refused with its line
  in `mach.toml`, and the manifest and the source are left as they were.
- What no rule can rewrite exactly is reported with its file and line, and left as
  written, while the rest of the file is rewritten.
- Rules are data rows tagged with the major they migrate from. A release carries the
  rows of the major before it, and the next major deletes them.
- Only tokens of source, and an `asm` body's text outside its comments and literals,
  are read, so a comment or a string that spells an old form is left as written.

## Exit code

- `0`: the project is in this major's spelling, or was made so.
- `1`: under `--check`, a file would change. In either mode, the manifest or a
  source holds a form the migration reported and left as written, or a source could
  not be read as source, each one reported. A missing or invalid path, a
  `[project].id` or `[dep]` key the reader refuses, or a `[project] mach` that names
  a range this release does not migrate from also exits `1`, as for every command,
  with nothing written.
- `2` and `3`: an internal or environment failure, as for every command.

## From mach 7

Rewritten by `mach migrate`:

| 7 | 8 |
|---|---|
| `[project] mach` that only 7 admits, as `^7` | `^8`, the range `mach init` writes. A range 8 admits, as `>=7.17.0, <9`, is left as written |
| `lgdtw`, `lgdtd`, `lidtw`, `lidtd`, `sgdtw`, `sgdtd`, `sidtw`, `sidtd` in an x86 `asm` body | `lgdt`, `lidt`, `sgdt`, `sidt`, which take the addressing of the width they are read at |
| `ljmp sel, off`, `lcall sel, off` | `jmp sel:off`, `call sel:off` |
| `ljmp [m]`, `lcall [m]`, with or without a size word | `jmp far word [m]`, `call far word [m]` under `.code16` and `.code32`, `jmp far qword [m]`, `call far qword [m]` in 64-bit code |
| `jmp fword [m]`, `call fword [m]` | `jmp far dword [m]`, `call far dword [m]` |

Mach 7's masc took a width suffix only at the width it names and a far pair only
below `.code64`. It ignored a size word on `ljmp` and `lcall` through memory and
took the pointer's size from the code width, m16:16 under `.code32` as under
`.code16`. Each rewrite encodes the bytes the old spelling did, at the width it was
read at, so a `ljmp dword [m]` becomes `jmp far word [m]` under `.code32`. Write
`dword` by hand if m16:32 was meant. A mnemonic is matched in any case and written in lowercase.

Reported, and left for you to change:

| 7 | 8 |
|---|---|
| an `ljmp` or `lcall` whose operands are neither a `sel, off` pair nor a `[m]` it can see, such as a `{name}` | `jmp sel:off` or `jmp far word [m]`, with `dword` or `qword` by the pointer's offset |
| a `[dep]` git dependency with no `pin`, pinned by a gitlink | `pin` in `mach.toml`. Once migrated, run `mach dep update <path> --all` to write every pin, then remove the gitlinks (`git rm --cached dep/<id>`) and `.gitmodules`. `dep/` may then be left out of the repository |
| a `git` source that is no `https://` or `file://` URL: a local path, `ssh://`, `git://`, `http://` or git's `host:path` | a `path` dependency or a `file://` URL for a local directory, and an `https://` URL with a token for a private host, a choice only the author can make |
| `#[intrinsic("mirl", "ir", "atomic.sub", ...)]` | `atomic.add`, with each call passing the negated value |
| an `ext fun` parameter or result that is a tag, an array by value, or an integer wider than the C convention states (`u256` and `u512` everywhere, `u128` on Win64, arm64ec and wasm) | a type with a C meaning, as a pointer to it |

A git dependency with no pin is reported as `dep.unpinned` and a source that is no
URL as `manifest.invalid_value`, at the dependency's `git` key, and an `atomic.sub`
intrinsic as `op.unknown` at its name. `mach migrate` reads no types, so it counts the
`ext fun` declarations it read and names `mach check`, which refuses each one that
takes or returns a type with no C meaning as `ext.type`.

Changed with nothing to rewrite or report:

- A function or function type that states no `#[convention]` is called by mach's
  own convention. A symbol boundary keeps the platform's: `ext fun`, a function with
  `#[symbol]`, `#[export]`, `#[weak]` or `#[naked]`, and the entry. Mark every
  function type that C, the OS or firmware calls through as
  `#[convention("platform")]`. A platform signature that takes or returns a function
  type of mach's convention is refused as `convention.boundary`, and an override of
  a `#[weak]` default must state the default's convention (`convention.weak`).
  `MACH_CONVENTION_REPORT=1` notes each cast between a mach-convention function
  type and an address, as an audit aid. 7.17 accepts the attribute with no effect on
  code, so a source can be marked before it moves.
- `dep/<id>` holds plain files at the pin, and mach reads a git source itself, never
  running a `git` program. A path dependency's copy is its whole source directory
  except its top-level `.git`, `dep/` and work directory.
- `mach init` makes no repository unless `--git` asks for one, and `--lib`,
  `--no-deps` and `--no-git` are `--kind lib`, `--no-std` and the default.
- Each artifact's `--emit` views are a subtree of their own, so `ir/demo/main.mirl`
  is `ir/demo/demo/main.mirl`.
