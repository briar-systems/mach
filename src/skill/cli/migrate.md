# mach migrate: moving a project from mach 7 to mach 8

`mach migrate .` rewrites the root project's `mach.toml` and every source under its `src`, and reports what it cannot rewrite. `--check` writes nothing and prints each change as a zero-context unified diff that `patch -p0` applies. It is idempotent. Exit 1 means a form was reported and left, or `--check` found changes.

- A mach 6 project migrates with mach 7 first.
- `dep/` is never edited. A dependency still on 7 is reported: migrate it in its own project. Names a dependency renamed are its own, so read its `MIGRATION.md`.
- Nothing is written when `[project] mach` is neither accepted by this compiler nor on major 7, or an id or `[dep]` key is one mach 8 refuses.

## Rewritten

| mach 7 | mach 8 |
|---|---|
| a `[project] mach` only 7 admits, as `^7` | `^8` (`>=7.17.0, <9` is left as written) |
| x86 `asm`: `lgdtw`, `lgdtd`, `lidtw`, `lidtd`, `sgdtw`, `sgdtd`, `sidtw`, `sidtd` | `lgdt`, `lidt`, `sgdt`, `sidt` |
| `ljmp sel, off`, `lcall sel, off` | `jmp sel:off`, `call sel:off` |
| `ljmp [m]`, `lcall [m]`, size word or not | `jmp far word [m]`, `call far word [m]` under `.code16` and `.code32`, `far qword` in 64-bit code |
| `jmp fword [m]`, `call fword [m]` | `jmp far dword [m]`, `call far dword [m]` |

Each rewrite encodes the same bytes. Mach 7 ignored a size word on `ljmp [m]`, so `ljmp dword [m]` under `.code32` becomes `far word`: write `far dword` by hand if a 32-bit offset was meant.

## Reported, yours to change

| Form | Change to |
|---|---|
| a git `[dep]` with no `pin`, held by a gitlink (`dep.unpinned`) | after migrating, `mach dep update . --all`, then `git rm --cached dep/<id>` and delete `.gitmodules` |
| a `git` source not `https://` or `file://` (`manifest.invalid_value`) | a `path` dependency or `file://` URL for a directory, `https://` with a token for a private host |
| the `atomic.sub` intrinsic (`op.unknown`) | `atomic.add` of the negated value at each call |
| an `ljmp` or `lcall` operand it cannot read, as `{name}` | `jmp sel:off` or `jmp far <size> [m]` |
| `ext fun` types with no C form (a tag, an array by value, too wide an integer) | a C type, as a pointer. `migrate` only counts the `ext fun`s, `mach check` refuses each bad one (`ext.type`) |

## Changed with no report

- A function or function type with no `#[convention]` now uses mach's own convention. `ext fun`, `#[symbol]`, `#[export]`, `#[weak]`, `#[naked]` and the entry keep the platform's. Mark every function type C, the OS or firmware calls through `#[convention("platform")]`. A mismatch at a platform boundary is `convention.boundary`, a `#[weak]` override that does not state the default's is `convention.weak`. `MACH_CONVENTION_REPORT=1` notes casts between a mach function type and an address. 7.17 accepts the attribute with no effect, so sources can be marked before moving.
- Pins are read from `mach.toml`, and mach reads git sources itself without running `git`. `dep/<id>` holds plain files.
- `mach init` makes no repository without `--git`. `--lib` is `--kind lib`, `--no-deps` is `--no-std`, `--no-git` is gone (the default).
- `--emit` views are per artifact: `ir/demo/main.mirl` is now `ir/<artifact>/demo/main.mirl`.
