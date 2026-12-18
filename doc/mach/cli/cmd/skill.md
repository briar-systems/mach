[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **skill**

# mach.cli.cmd.skill

`mach skill`: the agent skills this compiler carries (`mach.skill`). with no topic, the core
skill and the index of topics; with a topic, that topic; with `--export <dir>`, every skill
written as an agent skill directory, `<dir>/<name>/SKILL.md` with `name` and `description`
frontmatter, for an agent that reads skills from files

Source: [`src/cli/cmd/skill.mach`](../../../../src/cli/cmd/skill.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach skill`: the core skill and the index, one topic, or with `--export` every skill written under a directory |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COMMAND` | `std.args.Command` | `std_args.Command{...}` | `mach skill` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach skill` to beyond the parse |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach skill`: the core skill and the index, one topic, or with `--export` every skill written
under a directory

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | exit.OK, or a user failure for an unknown topic or a topic beside `--export`, or the write that failed |

