[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **info**

# mach.cli.cmd.info

`mach info`: the version and the host target, or with `targets` every target a build can be made
for, as a page for a person or, under `--report json` and `--report lines`, as the `host` and
`target` records (doc/language/report-records.md)

Source: [`src/cli/cmd/info.mach`](../../../../src/cli/cmd/info.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach info`: print "mach \<version>" and the host target this binary resolves for the machine it runs on, or with the verb `targets` every target a build can be made for; any other verb is an error |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COMMAND` | `std.args.Command` | `std_args.Command{...}` | `mach info` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach info` to beyond the parse |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach info`: print "mach \<version>" and the host target this binary resolves for the
machine it runs on, or with the verb `targets` every target a build can be made for; any other
verb is an error. under `--report json` and `--report lines` the page is a `host` record and
the listing a `target` record a row, in place of the text

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | exit.OK, or a user failure for a usage error, or a host resolution failure |

