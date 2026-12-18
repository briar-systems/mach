[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **migrate**

# mach.cli.cmd.migrate

`mach migrate`, which rewrites a project's manifest and source to this major's spelling

what no rule rewrites exactly is reported where it stands and left as written. under
`--check` nothing is written.

Source: [`src/cli/cmd/migrate.mach`](../../../../src/cli/cmd/migrate.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach migrate <path> [--check]` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COMMAND` | `std.args.Command` | `std_args.Command{...}` | `mach migrate` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach migrate` to beyond the parse |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach migrate <path> [--check]`

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | exit.OK when the project is in this major's spelling (or was made so), exit.USER when a file would change under --check, or in either mode when the manifest or a source holds a form the rewrite reported and left as written, or a source could not be read as one. otherwise the failure, with nothing written when the migrated manifest's `[project]` or `[dep]` is refused |

