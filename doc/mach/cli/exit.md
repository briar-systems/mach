[mach](../README.md) / [cli](README.md) / **exit**

# mach.cli.exit

the exit codes of `mach`, and the code each failure and each build outcome maps to

Source: [`src/cli/exit.mach`](../../../src/cli/exit.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.build.outcome`](../build/outcome.md).

| Functions | |
| :--- | :--- |
| [`of`](#of) | the exit code a failure maps to |
| [`outcome_code`](#outcome_code) | map a build outcome's severity to the process exit code, an unknown severity reported to stderr |
| [`worst`](#worst) | the worse of two shared codes, as a run over several cells reports them: INTERNAL over ENVIRONMENT over USER over OK |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `OK` | `i64` | `0` | the command did what it was asked |
| `USER` | `i64` | `1` | the invocation or the input the user controls is wrong: a bad flag, a rejected manifest or source, a failure already reported through diagnostics |
| `INTERNAL` | `i64` | `2` | the compiler failed, whatever the input: a bug |
| `ENVIRONMENT` | `i64` | `3` | the machine refused: storage, or a file, directory, process or network operation failed |
| `TIMEOUT` | `i64` | `124` | `mach run` stopped the program at its --timeout: 124, as the `timeout` command reports it, and apart from ENVIRONMENT so a script can tell the two apart |

## Functions

### of

```mach
pub fun of(f: mach.base.fail.Fail) i64
```

the exit code a failure maps to

| Parameter | |
| :--- | :--- |
| `f` | the failure |
| **returns** | USER for reported and user failures, ENVIRONMENT for environment, INTERNAL for internal |

### outcome_code

```mach
pub fun outcome_code(bo: *mach.build.outcome.BuildOutcome) i64
```

map a build outcome's severity to the process exit code, an unknown severity reported to stderr

| Parameter | |
| :--- | :--- |
| `bo` | the outcome |
| **returns** | the shared exit code of the severity, INTERNAL for one outside the catalog |

### worst

```mach
pub fun worst(a: i64, b: i64) i64
```

the worse of two shared codes, as a run over several cells reports them: INTERNAL over ENVIRONMENT
over USER over OK

| Parameter | |
| :--- | :--- |
| `a` | one code |
| `b` | the other |
| **returns** | the worse of the two, `a` when they rank alike |

