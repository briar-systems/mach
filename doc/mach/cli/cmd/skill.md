[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **skill**

# mach.cli.cmd.skill

`mach skill`: the agent skills this compiler carries (`mach.skill`). with no topic, the core
skill, with a topic, that topic, and with `<topic>/<reference>`, that reference. a skill ends
with the index of its references, and the core with the index of topics too. with
`--export <dir>`, every skill is written as an agent skill directory for an agent that reads
skills from files: `<dir>/<name>/SKILL.md`, with `name` and `description` frontmatter, and its
references under `<dir>/<name>/references/`

Source: [`src/cli/cmd/skill.mach`](../../../../src/cli/cmd/skill.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach skill`: the core skill, one topic, one reference, or with `--export` every skill written under a directory |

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

`mach skill`: the core skill, one topic, one reference, or with `--export` every skill written
under a directory

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | exit.OK, or a user failure for an unknown topic or reference or a topic beside `--export`, or the write that failed |

