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
| `INFO` | `std.args.Command` | `std_args.Command{name: "info", aliases: args.NO_WORDS, help: "show the project, or what a key means and admits", usage: "<path> [key]", flags: Slice[*std_args.Flag]{data: ?READ_FLAGS[0], size: 2}, commands: args.NO_COMMANDS, operand_min: 1, operand_max: 2, passthrough: false}` | `mach project info` |
| `GET` | `std.args.Command` | `std_args.Command{name: "get", aliases: args.NO_WORDS, help: "print the value a key holds", usage: "<path> <key>", flags: Slice[*std_args.Flag]{data: ?READ_FLAGS[0], size: 2}, commands: args.NO_COMMANDS, operand_min: 2, operand_max: 2, passthrough: false}` | `mach project get` |
| `SET` | `std.args.Command` | `std_args.Command{name: "set", aliases: args.NO_WORDS, help: "set keys, or add to and take from lists with += and -=", usage: "<path> <key>=<value>...", flags: Slice[*std_args.Flag]{data: ?WRITE_FLAGS[0], size: 4}, commands: args.NO_COMMANDS, operand_min: 2, operand_max: std_args.OPERANDS_ANY, passthrough: false}` | `mach project set` |
| `UNSET` | `std.args.Command` | `std_args.Command{name: "unset", aliases: args.NO_WORDS, help: "remove keys, so each takes its default", usage: "<path> <key>...", flags: Slice[*std_args.Flag]{data: ?WRITE_FLAGS[0], size: 4}, commands: args.NO_COMMANDS, operand_min: 2, operand_max: std_args.OPERANDS_ANY, passthrough: false}` | `mach project unset` |
| `ADD` | `std.args.Command` | `std_args.Command{name: "add", aliases: args.NO_WORDS, help: "add an entry to a section, with its keys", usage: "<path> <section> <name> [--from <name>] [<key>=<value>...]", flags: Slice[*std_args.Flag]{data: ?ADD_FLAGS[0], size: 5}, commands: args.NO_COMMANDS, operand_min: 3, operand_max: std_args.OPERANDS_ANY, passthrough: false}` | `mach project add` |
| `REMOVE` | `std.args.Command` | `std_args.Command{name: "remove", aliases: args.NO_WORDS, help: "remove an entry no other entry names", usage: "<path> <section> <name>", flags: Slice[*std_args.Flag]{data: ?WRITE_FLAGS[0], size: 4}, commands: args.NO_COMMANDS, operand_min: 3, operand_max: 3, passthrough: false}` | `mach project remove` |
| `RENAME` | `std.args.Command` | `std_args.Command{name: "rename", aliases: args.NO_WORDS, help: "rename an entry and every key that names it", usage: "<path> <section> <old> <new>", flags: Slice[*std_args.Flag]{data: ?WRITE_FLAGS[0], size: 4}, commands: args.NO_COMMANDS, operand_min: 4, operand_max: 4, passthrough: false}` | `mach project rename` |
| `KEYS` | `std.args.Command` | `std_args.Command{name: "keys", aliases: args.NO_WORDS, help: "list the keys a section, an entry or a key holds", usage: "<path> [section\|key]", flags: Slice[*std_args.Flag]{data: ?READ_FLAGS[0], size: 2}, commands: args.NO_COMMANDS, operand_min: 1, operand_max: 2, passthrough: false}` | `mach project keys` |
| `EDIT` | `std.args.Command` | `std_args.Command{name: "edit", aliases: args.NO_WORDS, help: "edit the manifest in a terminal ui, or in $VISUAL or $EDITOR", usage: "<path>", flags: Slice[*std_args.Flag]{data: ?EDIT_FLAGS[0], size: 1}, commands: args.NO_COMMANDS, operand_min: 1, operand_max: 1, passthrough: false}` | `mach project edit` |
| `COMMAND` | `std.args.Command` | `std_args.Command{name: "project", aliases: args.NO_WORDS, help: "show and change the project manifest", usage: "", flags: Slice[*std_args.Flag]{data: ?READ_FLAGS[0], size: 2}, commands: Slice[*std_args.Command]{data: ?ACTIONS[0], size: ACTIONS_N}, operand_min: 0, operand_max: 0, passthrough: false}` | `mach project`, which takes one of its actions |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{refused: args.NO_FLAGS, refusal: "", conflicts: args.NO_CONFLICTS}` | what every action refuses: nothing beyond its own flags |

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

