[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **project**

# mach.cli.cmd.project

`mach project`: a project's manifest shown and changed from the command line, each action a
thin reading of its operands into the operations of mach.manifest.operation, rendered as a page
for a person or, under `--report json` and `--report lines`, as the `project` and `key` records
(doc/language/report-records.md)

Source: [`src/cli/cmd/project.mach`](../../../../src/cli/cmd/project.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach project`: open the project the first operand names and run one action on it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `INFO` | `std.args.Command` | `std_args.Command{...}` | `mach project info` |
| `GET` | `std.args.Command` | `std_args.Command{...}` | `mach project get` |
| `SET` | `std.args.Command` | `std_args.Command{...}` | `mach project set` |
| `UNSET` | `std.args.Command` | `std_args.Command{...}` | `mach project unset` |
| `ADD` | `std.args.Command` | `std_args.Command{...}` | `mach project add` |
| `REMOVE` | `std.args.Command` | `std_args.Command{...}` | `mach project remove` |
| `RENAME` | `std.args.Command` | `std_args.Command{...}` | `mach project rename` |
| `KEYS` | `std.args.Command` | `std_args.Command{...}` | `mach project keys` |
| `EDIT` | `std.args.Command` | `std_args.Command{...}` | `mach project edit` |
| `COMMAND` | `std.args.Command` | `std_args.Command{...}` | `mach project`, which takes one of its actions |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what every action refuses: nothing beyond its own flags |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach project`: open the project the first operand names and run one action on it

| Parameter | |
| :--- | :--- |
| `cx` | the call, its action read and its operands counted |
| **returns** | exit.OK, the code a rendered failure maps to, or the failure the action refused with |

