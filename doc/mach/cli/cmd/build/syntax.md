[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / [build](README.md) / **syntax**

# mach.cli.cmd.build.syntax

`mach check --syntax`: one source lexed and parsed, and nothing more

the operand is a source file or `-` for standard input. no project, source root or target is
read, so the check holds the text to the grammar alone: a name that resolves nowhere or a type
that does not match passes here and fails a full `mach check`. the diagnostics are the ones a
full check reports for the same text, under the same load origin, in every `--report` format.

Source: [`src/cli/cmd/build/syntax.mach`](../../../../../src/cli/cmd/build/syntax.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md), [`mach.cli.args`](../../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach check --syntax <file>\|-`: lex and parse the operand's text and report what the two found |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FLAG` | `std.args.Flag` | `std_args.Flag{...}` | `--syntax`, which makes `mach check` this check |
| `STREAM_OPERAND` | `str` | `"-"` | the operand spelling that names stdin, as `mach fmt` spells it |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach check --syntax <file>|-`: lex and parse the operand's text and report what the two found

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | exit.OK when the text parses with no error, exit.USER when it reports one, and err for a flag this check does not take, an operand it cannot read, or a parse that failed internally |

