# mach reports: --report json and lines, and exit codes

`--report json` writes one JSON object per stderr line (NDJSON), `--report lines` the same records as tab-separated fields. Records change only with `schema`, the human text in any release. The flag changes no exit code.

- Every line mach writes to stderr is a record, the last one `summary`. Output a build step or test writes itself is not a record.
- Human results (`built`, `realized`, `formatted`) are not written: read the summary's `built`.
- Pages and listings become records, one per table row, with stdout left empty. Stdout keeps only a run program's output, `skill` and `help` text, and `fmt`'s source or diff.
- Skip a record type or member you do not know, and accept an unknown `origin`: additions are compatible.

| From | `record` values |
|---|---|
| any command | `diagnostic`, `summary`, `version` |
| `test` | `run_start`, `test`, `run_end`, `skip`, `case` (`--list`, adds `object`) |
| a failed cell, `clean` | `removed` |
| `info` | `host`, `target` |
| `project info`, `get`, `keys` | `project`, `project_target`, `profile`, `artifact`, `dependency`, `override`, `key` |
| `dep list`, `outdated`, `info` | `dependency`, `override`, `outdated`, `dep_info`, `project_target`, `requirer`, `release` |
| `check --declassified` | `declassified` |
| `build --plan`, `--passes` | `plan`, `plan_unit`, `remark` |
| `-v`, then `-vv` adds | `unit`, `phase`, `counter`, `growth`, then `phase_item`, `fact` |

## diagnostic

Compile errors, command and manifest refusals and notes are all this record.

```json
{"schema":4,"record":"diagnostic","severity":"error","code":"name.unresolved","message":"unresolved identifier `helpr`","origin":"resolve","primary":{"file":"src/calc.mach","line":8,"column":9,"end_line":8,"end_column":14,"byte_start":109,"byte_end":114},"related":[],"notes":[],"help":["did you mean `helper`?"],"fixes":[{"label":"replace with `helper`","edits":[{"file":"src/calc.mach","line":8,"column":9,"end_line":8,"end_column":14,"byte_start":109,"byte_end":114,"replacement":"helper"}]}]}
```

| Member | Meaning |
|---|---|
| `severity` | `error`, `warning`, `note` |
| `code` | the key. Match on this, never on `message` |
| `origin` | `build load resolve sema lower codegen link test`. Absent for command-line refusals and notes |
| `primary` | a span, or `null` (command-line, dependency and target-skip refusals, every note) |
| `related` | spans each with a `label` (string or `null`): a previous definition, the other candidates |
| `notes`, `help` | strings, in order |
| `fixes` | `{label, edits}`, each edit a span plus `replacement`. Apply by replacing its bytes. Edits of one fix never overlap. Often empty |

A span is `file` (relative to the project root, absolute outside it), `line`, `column` (1-based, UTF-8 bytes), `end_line`, `end_column` (exclusive), `byte_start`, `byte_end` (0-based, exclusive). A manifest refusal points into the `mach.toml` that made the claim (a dependency's at `dep/<id>/mach.toml`), a `--set` refusal at `--set:1:<col>`.

A note is a diagnostic with `severity: "note"`, its `code` one of `dep.note`, `dep.effect` (each change a failed `dep` command had made), `dep.realized`, `project.created`, `manifest.edited` (the diff under `--dry-run`), `manifest.note`, `migrate.note`.

## test run

```json
{"schema":4,"record":"run_start","tests":3}
{"schema":4,"record":"test","name":"app.calc#is_even__three","module":"app.calc","file":"src/calc.mach","line":19,"index":1,"target":"linux-x86_64","profile":"debug","outcome":"exit","cause":null,"code":3,"timeout_ns":0,"duration_ns":441595,"exe":"./out/linux-x86_64/debug/test/app/app","output":"./out/linux-x86_64/debug/test/app/log/1.log","origin":"test"}
{"schema":4,"record":"run_end","passed":1,"failed":1,"skipped":1,"total":3,"duration_ns":1063992,"mismatch":1,"infrastructure_failure":0,"resource_exhaustion":0,"timed_out":0,"origin":"test"}
{"schema":4,"record":"skip","target":"linux-aarch64","profile":"debug","reason":"not native to this host"}
```

- `outcome`: `pass`, `skip` (status 77), `exit` (status in `code`), `signal`, `timeout`, `spawn` (launch refused, why in `cause`), `other`.
- Rerun one test with `<exe> <index>`. `output` is a failed test's captured log, else `null`.
- Test records have no severity, so a failing run reports `errors: 0`. Read the summary's `outcome` or `exit_code` and the `run_end` counts.

## summary

```json
{"schema":4,"record":"summary","errors":0,"warnings":0,"notes":0,"outcome":"success","exit_code":0,"time_us":135757,"built":[{"artifact":"app","kind":"bin","out":"./out/linux-x86_64/debug/bin/app","modules":56,"rebuilt":0,"bytes":54488,"time_us":135757}]}
```

- `errors`, `warnings`, `notes` count the diagnostic records before it.
- `outcome` is `success` (exit 0), `failure` or `interrupted`, the last with `event` (as `SIGINT`).
- `built` (with `time_us`) has one entry per unit built, absent when none was. `out` is absent where a unit wrote no output, `bytes` where the output is not one file. A dependency's `artifact` is `<owner>.<artifact>`.

`removed` has `path`, plus `artifact`, `target`, `profile` when a build removed it.

## lines encoding

The record type bare, then `key=value` fields, tab-separated. Nested members join with `.` (`primary.line=8`). Each array element repeats the key. Empty arrays and `null` members are left out. Tab, newline and backslash in a value are `\t`, `\n`, `\\`.

```text
diagnostic	schema=4	severity=error	code=name.unresolved	message=unresolved identifier `helpr`	origin=resolve	primary.file=src/calc.mach	primary.line=8	help=did you mean `helper`?	fixes.label=replace with `helper`	fixes.edits.replacement=helper
summary	schema=4	errors=1	warnings=0	notes=0	outcome=failure	exit_code=1
```

`awk -F'\t' '$1=="diagnostic"'` selects every diagnostic.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | success, warnings included. `test`: every test that ran passed or skipped, or there were none |
| `1` | a refusal: usage, manifest, compile error, failed or timed-out test, nothing runnable in a test run, a difference under `fmt --check` or `migrate --check` |
| `2` | internal compiler failure (`compiler.internal`), or a test the harness could not run or judge |
| `3` | environment failure, as an unwritable directory |
| `124` | `mach run` passed its `--timeout` |
| `128+n` | stopped by signal n, 130 for SIGINT |

Several cells exit with the worst (2, then 3, then 1). `mach run` otherwise exits with the program's status.
