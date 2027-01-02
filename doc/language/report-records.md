# Report records

Every command takes `--report <human|json|lines>`, or `--report=json`, and
`mach` takes it before the command word too, as every long option that takes a value accepts it
after `=` in its own word.
`human`, the default, is the text shown in [diagnostics.md](diagnostics.md) and
[readout.md](readout.md).
`json` writes everything the command reports as records, JSON objects one per line of
stderr (NDJSON), for editors, CI and other tools, and `lines` writes the same
records in a tab-separated encoding for line tools ([below](#the-lines-encoding)):
each diagnostic, a failure
raised outside the compiler's diagnostics (a manifest, dependency, build-step,
link or command-line refusal) included, each [note](#notes) a command writes, each test result under `mach test`, the build
readout under `-v` and `-vv`, every page and listing a command shows, as the host and the targets `mach info` shows, a project's page and a dependency's, each path a failed build or `mach clean` [removed](#removal-records), and a closing summary. The records are the contract: the human text may change from
release to release, and a record changes only under the
[stability rule](#stability). The flag changes no exit code.

```
mach check . --report json
```

A bare `--report` or any other value is refused with
`error[cli.flag_value]`, in human text since no format has been chosen. `-v`
and `-vv` write the [readout](readout.md) as [readout records](#readout-records).

## The stream

- Records go to stderr, one per line, in the order the human rendering shows
  the same reports. The results the human rendering writes to stdout are not
  written, and neither is a page, a table or a listing: each is written as
  records in its place, and stdout stays empty. A page is a record of its own
  for what it says of the whole, then one record for each row of each of its
  tables, so a row is never folded into another record. A list that is part of
  one row, as a target's environments or a key's choices, stays a member of
  the row's record.
- Stdout keeps only what a command exists to print: a program `mach run` runs,
  the text `mach skill` and `mach help` show, and the source or diff `mach fmt`
  writes to stdout.
- Every line mach writes to stderr is a record, a JSON object on a line of its
  own, and the last one is the [summary](#the-summary-record). Output a build
  step or a test writes itself is not mach's and is not a record.
- The text is ASCII. A non-ASCII character in a message, a label or a path is
  written as a `\u` escape, and a byte that is not valid UTF-8 as `\ufffd`,
  the escape of U+FFFD, so every line is valid UTF-8 and valid JSON.
- Under `json` and `lines` the live line is not drawn, and the counts a `failed`
  result gives are the summary's. Under `-v` a `unit` record opens every unit,
  as the text names the unit's target and profile on its result.

## A record

```json
{"schema":4,"record":"diagnostic","severity":"error","code":"name.unresolved","message":"unresolved identifier `helpr`","origin":"resolve","primary":{"file":"src/bin/main.mach","line":5,"column":9,"end_line":5,"end_column":14,"byte_start":84,"byte_end":89},"related":[],"notes":[],"help":["did you mean `helper`?"],"fixes":[{"label":"replace with `helper`","edits":[{"file":"src/bin/main.mach","line":5,"column":9,"end_line":5,"end_column":14,"byte_start":84,"byte_end":89,"replacement":"helper"}]}]}
```

A type error in a generic instance, whose primary span covers two lines and
whose related site is in another file:

```json
{"schema":4,"record":"diagnostic","severity":"error","code":"operator.operand_mismatch","message":"operands `u8` and `i64` have different types. cast one operand with `::` so both have one type","origin":"sema","primary":{"file":"src/bin/main.mach","line":6,"column":17,"end_line":7,"end_column":16,"byte_start":103,"byte_end":131},"related":[{"file":"src/lib.mach","line":2,"column":9,"end_line":2,"end_column":14,"byte_start":41,"byte_end":46,"label":"in this generic body, checked against this instance's type arguments"}],"notes":[],"help":[],"fixes":[]}
```

| Member | Type | Meaning |
|---|---|---|
| `schema` | integer | the schema version, `4` |
| `record` | string | the record type, `"diagnostic"`, a [failure](#failures) included |
| `severity` | string | `"error"`, `"warning"` or `"note"` |
| `code` | string | the diagnostic's key from the [registry](diagnostics.md#the-registry), such as `name.unresolved`; the stable identity of the kind |
| `message` | string | the primary text; its wording may change, the `code` does not |
| `origin` | string | the phase that produced the diagnostic, see [Origins](#origins); absent when mach cannot attribute it |
| `primary` | span or `null` | where the diagnostic points; `null` for a diagnostic with no location, such as `target.skipped` |
| `related` | array of span | other sites the diagnostic names, each span with a `label`: a string, or `null` for a site shown without one |
| `notes` | array of string | the notes, in order, including a related site's label when mach cannot locate that site |
| `help` | array of string | the help lines, in order |
| `fixes` | array of fix | the suggested fixes, in order |

A **fix** is an object with a `label` (string, what the fix does) and `edits`,
an array of spans each with a `replacement` string: applying a fix replaces
the bytes of every one of its edits with that edit's replacement. The edits of
one fix never overlap. A fix is carried here and offered by the language server,
and the human rendering does not print it.

### Spans

A span is an object:

| Member | Type | Meaning |
|---|---|---|
| `file` | string | the source file: relative to the project root for a file inside it, absolute for a file outside it, in the host's path spelling |
| `line` | integer | the line of the span's first byte, from 1 |
| `column` | integer | the column of the span's first byte, from 1, counted in UTF-8 bytes |
| `end_line` | integer | the line of the position just past the span's last byte |
| `end_column` | integer | the column of that position, from 1, in UTF-8 bytes |
| `byte_start` | integer | the byte offset of the span's first byte in the file, from 0 |
| `byte_end` | integer | the byte offset just past its last byte |

The end is exclusive, as in the Language Server Protocol: a span of `helpr` at
line 5 column 9 ends at line 5 column 14. An empty span has its end equal to
its start. A column counts bytes, not characters, so a tool that needs UTF-16
columns converts from the line's text. `line` and `column` are the position
the human rendering shows after `@`.

### Origins

| Origin | Produced by |
|---|---|
| `build` | build configuration: the manifest's target, profile and artifact selection, and build steps |
| `load` | loading and parsing the module closure, and `$if` gates decided while loading |
| `resolve` | name resolution, `use`, exports and visibility |
| `sema` | type checking, including a declaration's unfulfilled `#[expect]` |
| `lower` | lowering to IR and the optimizer |
| `codegen` | code generation and the constant-time validation of emitted code, and `vector.scalarize` |
| `link` | linking an executable or library |
| `test` | the test runner of `mach test`: running the collected tests |

A report takes the origin of the part of the compiler whose work raised it,
whichever part asked for that work, and a diagnostic and a failure follow the
same rule: a failure in lowering is `lower` even when code generation asked for
the lowering. A report raised outside that work, by the build driving a phase,
takes the phase the build was in.

A key names a rule, not a phase, so one key can arrive from two origins:
`secret.branch` is `sema` when the type checker finds it and `codegen` when
the constant-time validator does.

## Failures

A failure raised outside the compiler's diagnostics is a diagnostic record, as
the human rendering shows it as a diagnostic: the snippet at its place, its
related places and its notes. Its `severity` is `"error"`, its `code` the
failure's key, its `notes` the lines the failure carries, in order, and its
`help` is empty. A refusal of a dependency's manifest carries one note naming
the chain of projects from the root that reaches the dependency, such as
`"reached through app -> lib"`. A failure met while cleaning up after the
failure is a note on it, such as `"cleanup also failed: cannot remove the build
step staging area '...' (permission denied)"`, and so is a later check of a
build step that also failed, such as `"the step also failed: ..."`. The
`message` is always the primary failure's own text.

```json
{"schema":4,"record":"diagnostic","severity":"error","code":"link.input_invalid","message":"the link does not define the entry symbol `_start`. an image takes its entry symbol from a module its artifact's entry reaches, so write a `use` of the module that defines it in that entry, or a `#[testing] use` where only the tests need one, as a library's do","origin":"link","primary":{"file":"mach.toml","line":43,"column":9,"end_line":43,"end_column":24,"byte_start":622,"byte_end":637},"related":[],"notes":[],"help":[],"fixes":[]}
```

`primary` is the span in the file that caused the failure, or `null` when no
file did. A manifest refusal points into the `mach.toml` that made the claim it
refuses: a value it rejects, the key token of a name or key it rejects, the
table a required key is missing from, or the start of the file when a required
table is missing from it. A dependency's refusal points into the
dependency's own manifest, not the root that imported it. Its `file` follows
the rule for every span, so a dependency's manifest is `dep/libx/mach.toml`,
and `dep\libx\mach.toml` on Windows. The human rendering shows the same place
after the headline, as `@ <file>:<line>:<column>` and the snippet, naming the
file by the path it was read at, as it names a source file.

```json
{"schema":4,"record":"diagnostic","severity":"error","code":"version.invalid_range","message":"mach.toml: [project].mach = \"^x\" is not a valid range. expected a number (clause 1)","origin":"build","primary":{"file":"mach.toml","line":4,"column":8,"end_line":4,"end_column":12,"byte_start":46,"byte_end":50},"related":[],"notes":[],"help":[],"fixes":[]}
```

A refusal raised later from the parsed manifest, while a build is laid out or
its steps run, points at the entry that caused it the same way:

- a path template that does not expand, at its value: `[project].work`, an
  artifact's `out`, a local link's `path`, and a step's `argv`, `env`, `in` and
  `out` entries
- a step output under a directory the compiler owns, at the output
- a local link found neither among the step outputs nor on disk, at its `path`
- an artifact that does not build for the selected target, at its `targets`
- no artifact building for the selected target, at every artifact's `targets`

A refusal between several entries points at the first and lists the others in
`related`, each with a `null` label:

- two steps declaring one output, or two artifacts writing one path, at the
  first claim
- more than one `default = true` profile or artifact, at the first
  `default` value
- a selection several declarations could satisfy (`native` matching several
  targets, several profiles or artifacts with none marked default), at
  the first candidate's table key
- `native` matching no declared target, at the first declared target's table key,
  the other declared targets related
- a cycle among `need` entries, at the entry of its first edge, the entries of
  the other edges related

The human rendering shows each related place with its own `@` line and
snippet after the primary's. A target or profile named on the command line that the manifest does
not declare is caused by no entry in it, so its refusal has no `primary`.

```json
{"schema":4,"record":"diagnostic","severity":"error","code":"need.cycle","message":"mach.toml: step.a -> step.b -> step.a","origin":"build","primary":{"file":"mach.toml","line":67,"column":9,"end_line":67,"end_column":17,"byte_start":1007,"byte_end":1015},"related":[{"file":"mach.toml","line":73,"column":9,"end_line":73,"end_column":17,"byte_start":1075,"byte_end":1083,"label":null}],"notes":[],"help":[],"fixes":[]}
```

`origin` names the phase the failure came from, by the rule of
[Origins](#origins): `build` for the manifest, dependency resolution and build
steps, the phase whose work raised a failure inside the compiler, and `test` for
the test runner. A
refusal of the command line itself, such as an unknown flag or a project path
that names nothing, has no `origin`. A flag's value the build checks against
the project is refused by the build and carries `build`: a `-w` that is not a
relative path inside the project root (`cli.output_path`), or a `-t` or `-p`
the manifest does not declare (`selection.unknown`).

## Notes

A note says what a command did or found, without failing it, and is a diagnostic
record with `severity` `"note"`, its `code` the note's key, a `null`
`primary` and no `origin`. The human rendering writes a note that reports what a
command did as that command's result, as `mach init` writes `created` for
`project.created` and `realized` for `dep.realized`, and any other note as
`note <message>`.

| `code` | Written by |
|---|---|
| `dep.note` | a dependency command as it works: an overridden requirement, a directory left under `dep/`, a copy or checkout that stopped part way |
| `dep.effect` | a dependency command that failed, once for each change it made before the failure, after the failure's record |
| `project.created` | `mach init`, for the project it made and the id it chose |
| `dep.realized` | `mach init`, for each dependency it declared and realized, naming the pin it realized |
| `manifest.edited` | `mach project`, for the change it made to `mach.toml`, or under `--dry-run` would make, holding the diff |
| `manifest.note` | `mach project`, for each thing a change did beyond what it was asked, as a reference it rewrote or a `default` it took off another entry |
| `migrate.note` | `mach migrate`, for a dependency it did not migrate and the `ext fun` declarations it read as written |

```json
{"schema":4,"record":"diagnostic","severity":"note","code":"project.created","message":"created project 'app'","primary":null,"related":[],"notes":[],"help":[],"fixes":[]}
{"schema":4,"record":"diagnostic","severity":"note","code":"dep.realized","message":"realized dependency 'std' @ a78d528f4b89","primary":null,"related":[],"notes":[],"help":[],"fixes":[]}
```

## Test records

Under `mach test` a run is records too, in place of its results and its
`test.failed` diagnostics.
Each (target, profile) whose tests run opens with a `run_start` record, writes
a `test` record per test in the order the tests finish, and closes with a
`run_end` record. A (target, profile) whose tests were built and not run is a
`skip` record, and under `--list` each collected test is a `case` record.

```json
{"schema":4,"record":"run_start","tests":4}
{"schema":4,"record":"test","name":"app.bin.main#passes","module":"app.bin.main","file":"src/bin/main.mach","line":9,"index":0,"target":"linux-x86_64","profile":"debug","outcome":"pass","cause":null,"code":0,"timeout_ns":0,"duration_ns":459535,"exe":"./out/linux-x86_64/debug/test/app/app","output":null,"origin":"test"}
{"schema":4,"record":"test","name":"app.bin.main#fails_on_purpose","module":"app.bin.main","file":"src/bin/main.mach","line":13,"index":1,"target":"linux-x86_64","profile":"debug","outcome":"exit","cause":null,"code":3,"timeout_ns":0,"duration_ns":641207,"exe":"./out/linux-x86_64/debug/test/app/app","output":"./out/linux-x86_64/debug/test/app/log/1.log","origin":"test"}
{"schema":4,"record":"test","name":"app.bin.main#skips_here","module":"app.bin.main","file":"src/bin/main.mach","line":17,"index":2,"target":"linux-x86_64","profile":"debug","outcome":"skip","cause":null,"code":77,"timeout_ns":0,"duration_ns":803249,"exe":"./out/linux-x86_64/debug/test/app/app","output":null,"origin":"test"}
{"schema":4,"record":"test","name":"app.parser#rejects_trailing_comma","module":"app.parser","file":"src/parser.mach","line":5,"index":3,"target":"linux-x86_64","profile":"debug","outcome":"pass","cause":null,"code":0,"timeout_ns":0,"duration_ns":964561,"exe":"./out/linux-x86_64/debug/test/app/app","output":null,"origin":"test"}
{"schema":4,"record":"run_end","passed":2,"failed":1,"skipped":1,"total":4,"duration_ns":1574518,"mismatch":1,"infrastructure_failure":0,"resource_exhaustion":0,"timed_out":0,"origin":"test"}
{"schema":4,"record":"skip","target":"linux-aarch64","profile":"debug","reason":"not native to this host"}
```

A `test` or `case` record names its test with these members:

| Member | Type | Meaning |
|---|---|---|
| `name` | string | the test's qualified name |
| `module` | string | the module that declares it |
| `file` | string | the source file, spelled as a span's `file` is |
| `line` | integer | the line of its declaration, from 1 |
| `index` | integer | its index in the dispatcher, the argument a rerun passes |
| `target` | string or `null` | the target it ran for |
| `profile` | string or `null` | the profile it ran under |

A `test` record adds how it ended:

| Member | Type | Meaning |
|---|---|---|
| `outcome` | string | `"pass"`, `"skip"`, `"exit"`, `"signal"`, `"timeout"`, `"spawn"` or `"other"` |
| `cause` | string or `null` | what refused its launch, as the system said it, when its outcome is `"spawn"` and the refusal was the system's, otherwise `null` |
| `code` | integer | its exit code, or `0` when it has none |
| `timeout_ns` | integer | the bound it exceeded in nanoseconds when its outcome is `"timeout"`, otherwise `0` |
| `duration_ns` | integer | how long it ran, in nanoseconds |
| `exe` | string | the dispatcher that ran it |
| `output` | string or `null` | the file holding its captured output, kept for a test that failed |
| `origin` | string | `"test"` |

A `case` record adds `object`, the test object that holds the test. Unlike
`file`, the paths `exe`, `output` and `object` are spelled from the project
path the command was given, as a `built` object's `out` is: `mach test .`
writes `./out/...`, and `mach test app` from the parent writes `app/out/...`.
A `skip` record carries `target`, `profile` and `reason`. `run_start` carries `tests`,
the run's count, and `run_end` the run's totals: `passed`, `failed`, `skipped`,
`total`, `duration_ns`, `timed_out` and the count of each failure class:
`mismatch` for a test that exited non-zero or died of a signal,
`infrastructure_failure` for one the harness could not launch or judge, and
`resource_exhaustion` for one stopped at its time bound. A test
that skipped (exit 77, see [test.md](test.md#semantics)) has the outcome
`"skip"` and counts in `skipped`, neither passed nor failed.

None of these records carries a `severity` or counts in a summary total. The
summary's `outcome` and `exit_code` say whether a test failed.

## Info records

Under `mach info` the page is one `host` record, and under `mach info targets`
the table is one `target` record a row, in the table's order. The text is not
written. Both are read from the catalog the text is written from, so a record
says what its row of the table says, with no cell to cut and no mark to read.

```json
{"schema":4,"record":"host","mach":"8.14.0","name":"linux-x86_64","sys":"linux","arch":"x86_64","env":null,"abi":"sysv64","isa":"cmov,cx8,x87,fxsr,osfxsr,mmx,sce,sse,sse2","code_model":"small","linkage":"static","object":"elf","processor":"x86-64-v3","extensions":["sep","rdtscp","clflush","prefetchw","xsaveopt","xsavec","pku","rdpid","clflushopt","clwb","rdrand","rdseed","adx","aes","pclmul","sha","vaes","vpclmulqdq","sse4a","monitorx","clzero","rdpru"],"partial":false}
```

```
host	schema=4	mach=8.14.0	name=linux-x86_64	sys=linux	arch=x86_64	abi=sysv64	isa=cmov,cx8,x87,fxsr,osfxsr,mmx,sce,sse,sse2	code_model=small	linkage=static	object=elf	processor=x86-64-v3	extensions=sep	extensions=rdtscp	extensions=clflush	extensions=prefetchw	extensions=xsaveopt	extensions=xsavec	extensions=pku	extensions=rdpid	extensions=clflushopt	extensions=clwb	extensions=rdrand	extensions=rdseed	extensions=adx	extensions=aes	extensions=pclmul	extensions=sha	extensions=vaes	extensions=vpclmulqdq	extensions=sse4a	extensions=monitorx	extensions=clzero	extensions=rdpru	partial=false
```

A **host** record is the compiler's version and the target the host resolves to,
each part as the target took it:

| Member | Type | Meaning |
|---|---|---|
| `mach` | string | the compiler's version |
| `name` | string | the host as `-t` takes it, `<sys>-<arch>` |
| `sys` | string | its system |
| `arch` | string | its architecture |
| `env` | string or `null` | its environment, `null` for a host that states none |
| `abi` | string or `null` | its calling convention, `null` where its architecture names none |
| `isa` | string or `null` | the instruction set it stands on, whole as `--isa` takes it, `null` where its system states none |
| `code_model` | string or `null` | its code model, `null` where the host offers none |
| `linkage` | string or `null` | how an executable is linked for it, `null` where the host runs none |
| `object` | string | its object format |
| `processor` | string or `null` | the highest level this machine's processor has, as `--isa` takes it, `null` where no level is known to hold |
| `extensions` | array of string, or `null` | the extensions it has past that level and past `isa`, which `--native` adds |
| `partial` | boolean or `null` | whether the system leaves some of it unanswered, so that the processor may have more. All three are `null` where the system has no way to ask |

A **target** record is one target a build can be made for and what a target
spelled so accepts:

```json
{"schema":4,"record":"target","name":"wasi-wasm32","sys":"wasi","arch":"wasm32","envs":[{"default":true,"name":"preview1","linkages":[{"default":true,"name":"static","abi":null}]}],"abis":[{"default":true,"name":"basic"}],"code_models":[],"needs_isa":false,"isas":[{"default":true,"name":"wasm1"},{"default":false,"name":"wasm2"},{"default":false,"name":"wasm3"}],"exts":["mutable-globals","sign-ext","nontrapping-fptoint","multivalue","bulk-memory-opt","bulk-memory","call-indirect-overlong","reference-types","simd128","tail-call","extended-const","multimemory","memory64","exception-handling","relaxed-simd","function-references","gc","atomics"],"views":["ir","ir-opt"]}
```

| Member | Type | Meaning |
|---|---|---|
| `name` | string | the target as `-t` takes it, `<sys>-<arch>` |
| `sys` | string | its system, as a manifest's `sys` names it |
| `arch` | string | its architecture, as a manifest's `arch` names it |
| `envs` | array of choice | the environments a target of the row can take, each with its `linkages` |
| `abis` | array of choice | the calling conventions it accepts |
| `code_models` | array of choice | the code models it accepts, empty where it has none |
| `needs_isa` | boolean | whether the target must name its instruction set, with `--isa` or a manifest's `isa`: `true` where its system bounds the machine not at all |
| `isas` | array of choice | the instruction sets it takes by name: the floor of its system first and the default, then the base its family's ISA grammar spells for the architecture, then each level of its catalogs the architecture enters, as `x86-64-v3`, `armv9-a`, `rv64gc` or `rva23u64`. Where `needs_isa` is `true` the first is the target's floor, the lowest instruction set its first convention accepts, and is the default: its first named isa where that convention accepts it, else that isa with what the convention requires added, as `armv8-a+fp+simd` for `freestanding-aarch64`. The target must still name it. A family with an ISA grammar, as RISC-V's, takes any selection the grammar spells besides, as `rv32imac`, so its list is not every value `--isa` takes |
| `exts` | array of string | the extensions `--ext` and a manifest's `ext` take for the architecture, each by the name masc's catalog gives it. The catalog also takes a level's name and an alias of an extension, which the list does not repeat |
| `views` | array of string | the views `--emit` writes for it, in the order `--emit` lists them: `ir` and `ir-opt` everywhere, and `asm` only where the family of mirl that compiles for it writes masc's listing, which `wasm32` and `spirv` do not |

A **choice** is an object, one value of a part of the target:

| Member | Type | Meaning |
|---|---|---|
| `default` | boolean | whether the target takes this choice when it names none. No choice of a list is the default where the target must name one, as `linux-riscv32` must name its calling convention. `isas` is the exception: a target that must name its instruction set marks its floor, the lowest its first convention accepts |
| `name` | string or `null` | the choice as its flag and its manifest key take it: `--env` and `env`, `--abi` and `abi`, `--isa` and `isa`, `--code-model` and `code_model`, `--linkage` and `linkage`. `null` only in `envs`, for the hosts that state no environment, which a target takes by naming none, so that element is always the default |
| `linkages` | array of choice | in `envs` only: how an executable may be linked under the environment, empty where the target runs no executable there, as `vulkan-spirv` runs none |
| `abi` | string or `null` | in `linkages` only: the calling convention the linkage holds under. `null` where the environment's linkages are the same whatever the convention. Where they follow the convention, each convention lists its own linkages and marks its own default, so a tool keeps the linkages whose `abi` is `null` or the convention it chose |

`abis`, `isas` and `code_models` are the row's, read with nothing narrowed, and
`linkages` those of each environment, as the table lists them. A floor is the
instruction set a system's hosts stand on, spelled whole as `--isa` takes it,
so a default element of `isas` may be a list of extensions rather than a
level's name. A boolean is `true` or `false` in both encodings. Under `lines`
every choice opens with its `default`, which is never left out, so each
`envs.default` opens an environment and each `envs.linkages.default` after it a
linkage of that environment, and each element of a list of strings is a member
of its own:

```
target	schema=4	name=wasi-wasm32	sys=wasi	arch=wasm32	envs.default=true	envs.name=preview1	envs.linkages.default=true	envs.linkages.name=static	abis.default=true	abis.name=basic	needs_isa=false	isas.default=true	isas.name=wasm1	isas.default=false	isas.name=wasm2	isas.default=false	isas.name=wasm3	exts=mutable-globals	exts=sign-ext	exts=nontrapping-fptoint	exts=multivalue	exts=bulk-memory-opt	exts=bulk-memory	exts=call-indirect-overlong	exts=reference-types	exts=simd128	exts=tail-call	exts=extended-const	exts=multimemory	exts=memory64	exts=exception-handling	exts=relaxed-simd	exts=function-references	exts=gc	exts=atomics	views=ir	views=ir-opt
```

A target that runs no executable and has no code model, as `vulkan-spirv`,
gives each environment an empty `linkages` and an empty `code_models`.

## Project records

Under `mach project info` the page is a `project` record, then a
`project_target` record for each declared target, a `profile` record for each
profile, an `artifact` record for each artifact and a `dependency` record for
each dependency, each followed by an `override` record for every requirement it
replaces, in the order the text lists them. Under `mach project info <key>`,
`mach project keys` and `mach project get` each key is one `key` record, in the
order the text lists them. `get` writes a record for each key the manifest
writes at or under the key it names. The text is not written. A change made by
`set`, `unset`, `add`, `remove` or `rename` is a `manifest.edited` note, and
each thing it did beyond what it was asked, as a reference it rewrote, a
`manifest.note` note. Under `--dry-run` the `manifest.edited` note's message
holds the diff.

```json
{"schema":4,"record":"project","id":"app","version":"0.1.0","mach":"^8","compiler":"8.14.0","admitted":true,"root":".","src":"src","work":"out/linux-x86_64/debug"}
{"schema":4,"record":"project_target","name":"linux-x86_64","arch":"x86_64","sys":"linux","abi":"sysv64","host":true}
{"schema":4,"record":"profile","name":"debug","default":true,"optimize":false,"debug":true}
{"schema":4,"record":"profile","name":"release","default":false,"optimize":true,"debug":false}
{"schema":4,"record":"artifact","name":"app","kind":"bin","entry":"bin/main.mach","targets":["*"],"out":"out/linux-x86_64/debug/bin/app","default":true}
{"schema":4,"record":"dependency","name":"std","version":"^11.0.0","pin":"e0f0c11ebc45","state":"realized","source":"https://github.com/briar-systems/mach-std"}
```

```
project	schema=4	id=app	version=0.1.0	mach=^8	compiler=8.14.0	admitted=true	root=.	src=src	work=out/linux-x86_64/debug
project_target	schema=4	name=linux-x86_64	arch=x86_64	sys=linux	abi=sysv64	host=true
profile	schema=4	name=debug	default=true	optimize=false	debug=true
```

A **project** record is the project as its manifest and the running compiler
read it:

| Member | Type | Meaning |
|---|---|---|
| `id` | string | the project id |
| `version` | string | the project's version |
| `mach` | string | the range of compilers `[project].mach` states |
| `compiler` | string | the running compiler's version |
| `admitted` | boolean | whether the range holds the running compiler |
| `root` | string | the project's root, as the command was given it |
| `src` | string | the source directory under the root |
| `work` | string | the work directory for the target and profile `-t` and `-p` select, the default ones where neither is given |

A **project_target** record is one target a manifest declares, under `mach
project info` and `mach dep info`. It is a target of the manifest, where a
`target` record of `mach info targets` is one of the catalog:

| Member | Type | Meaning |
|---|---|---|
| `name` | string | the target's table key |
| `arch` | string | its architecture |
| `sys` | string | its system |
| `abi` | string | its calling convention |
| `host` | boolean | whether it is the target the host resolves to |

A **profile** record is one profile: `name`, `default` (whether a command with
no `-p` takes it), `optimize` and `debug`.

An **artifact** record is one artifact: `name`, `kind`, `entry`, `targets`, the
target names it lists as written, `out`, the file it delivers for the target
and profile `-t` and `-p` select (the default ones where neither is given),
`null` where it delivers none there, and `default`, whether a command with no
`-a` builds it.

A **dependency** record is one declared dependency, under `mach project info`,
`mach dep list` and, for what a manifest declares, `mach dep info`:

| Member | Type | Meaning |
|---|---|---|
| `name` | string | the dependency's id |
| `version` | string | the range or the `ref` it is declared by, `-` for a path |
| `pin` | string or `null` | the pin the manifest holds, by its first 12 characters, `-` for none; `null` under `mach dep info`, which reads a manifest of a release |
| `state` | string or `null` | `realized`, `missing`, `stale`, `out of range`, `unreadable` or `invalid`; `null` where `pin` is |
| `source` | string | its git url or its path |

An **override** record follows the `dependency` record of a root declaration
by `ref` or `path` for each requirement of the same identity it replaces:
`dependency`, the declaration's name, `chain`, the requirer that asked, and
`asked`, what it asked for.

```json
{"schema":4,"record":"key","key":"target.linux-x86_64.abi","shape":"string","rule":"required","description":"the calling convention the target's code follows","absent":null,"written":true,"value":"\"sysv64\"","closed":true,"choices":[{"name":"sysv64","default":true}]}
```

A **key** record is one key of the schema at one place in the manifest:

| Member | Type | Meaning |
|---|---|---|
| `key` | string | the key, spelled as `mach project` and `--set` take it |
| `shape` | string | what it holds: `string`, `integer`, `boolean`, `strings`, `table`, `section`, `entries`, `address` or `booleans` |
| `rule` | string | `required`, `optional`, `derived` or `removed` |
| `description` | string or `null` | what the key states |
| `absent` | string or `null` | what an optional key means left out, `null` for any other |
| `written` | boolean | whether the manifest writes the key |
| `value` | string or `null` | the value as the manifest writes it, a TOML literal, `null` where it writes none or opens a table with a header or dotted keys |
| `closed` | boolean | whether `choices` is every value the key admits there. `false` where it admits others too, or where its values are not known and `choices` is empty |
| `choices` | array of choice | the values the key admits at its place, each a `name` and whether it is the `default` the key takes left out |

## Dependency records

`mach dep list` writes a `dependency` record for each declaration and an
`override` record for each requirement one replaces, as
[project records](#project-records) describes. `mach dep outdated` writes an
`outdated` record for each version-selected identity: `name`, `pinned`, the
release its pin is (`-` for none, `unknown` when it cannot be read),
`compatible`, the highest release this compiler and every range accept,
`latest`, the highest release published, and `held`, whether `latest` is held
back. `mach dep verify` writes no record beyond its diagnostics and the summary.

Under `mach dep info` the page is a `dep_info` record, then a `project_target`
and a `dependency` record for each target and dependency the manifest it read
declares, a `requirer` record for each project of the closure that requires the
dependency, and a `release` record for each release the table lists.

```json
{"schema":4,"record":"dep_info","id":"tls","source":"https://github.com/briar-systems/mach-tls","path":false,"version":"^0.19.0","pin":"d8f9c1c0e8fc140564a1f2226a3986b9dc6a94c0","pinned":"0.19.2","state":"realized","release":null,"commit":null,"time":null,"mach":"^8","compiler":"8.14.0","admitted":true}
{"schema":4,"record":"requirer","name":"fetch","version":"0.1.4","range":"^0.19.0","root":false}
{"schema":4,"record":"release","version":"0.19.0","commit":"ed4a6a0422368bfe286aec1ca2e0be1b1d9d1455","time":1796944417,"mach":"^7","compiler":false,"range":true,"closure":null,"reason":"0.19.0 states mach ^7, which does not admit this mach 8.14.0","stated_by":[],"candidate":true,"latest":false,"pinned":false}
```

A **dep_info** record is the dependency and the manifest read, at the release
`--version` names, by default the latest for a remote and the pin for a
declared dependency:

| Member | Type | Meaning |
|---|---|---|
| `id` | string or `null` | the dependency's project id, `null` where no manifest was read |
| `source` | string | its git url, or a path dependency's source directory |
| `path` | boolean | whether it is a path dependency, which has no releases |
| `version` | string or `null` | what the root declares it by, a range or a `ref`; `null` for a remote, or where only a dependency of the root requires it |
| `pin` | string or `null` | the commit the project pins it at, whole; `null` for none |
| `pinned` | string or `null` | the release published at the pin, `null` where none is or the releases were not read |
| `state` | string or `null` | its copy's state, as `mach dep list` gives it; `null` for a remote |
| `release` | string or `null` | the release whose manifest was read, `null` where the manifest is the copy's |
| `commit` | string or `null` | that release's commit |
| `time` | integer or `null` | when that commit was made, in seconds since the Unix epoch |
| `mach` | string or `null` | the compiler range the manifest read states |
| `compiler` | string | the running compiler's version |
| `admitted` | boolean | whether that range holds the running compiler. A manifest it does not hold is not read past it, and has no targets or dependencies |

A **requirer** record is one project of the resolved closure that requires the
dependency: `name`, its id, `version`, its own version (`null` for the root),
`range`, what it asks for, a version range or the `ref` or `path` it selects by,
and `root`, whether it is the root.

A **release** record is one release published at the source, newest first:

| Member | Type | Meaning |
|---|---|---|
| `version` | string | its version, as its tag names it |
| `commit` | string | the commit it is published at |
| `time` | integer | when that commit was made, in seconds since the Unix epoch |
| `mach` | string or `null` | the compiler range its manifest states |
| `compiler` | boolean or `null` | whether that range holds the running compiler; `null` where it ships no manifest that reads |
| `range` | boolean or `null` | whether the root's declared range holds it; `null` where the root declares none |
| `closure` | boolean or `null` | whether every other requirer's range holds it, each checked against the release directly; `null` where the compiler refuses it, it is no candidate, or a project of the closure is not at its pin, which a sentence under the table names |
| `reason` | string or `null` | why it cannot be taken, one sentence naming each constraint and who states it; `null` where nothing refuses it |
| `stated_by` | array of string | the requirers whose ranges refuse it |
| `candidate` | boolean | whether the source takes it as a candidate: `false` for a release whose manifest is missing, does not load, or names another version than its tag |
| `latest` | boolean | whether it is the highest candidate that is no pre-release |
| `pinned` | boolean | whether the project pins the dependency at its commit |

Without `--all` the table lists the newest three releases, the pinned one and
the one `--version` names, and the records are those rows.

## Build plan records

Under `mach build --plan` the plan is a `plan` record, `root`, `project` and the
count of `units`, then a `plan_unit` record for each selected cell, with what
the text writes of it: `index`, `artifact`, `kind`, `target`, `profile`,
`goal`, `owner` (`null` for the project's own), `isa`, `os`, `abi`, `optimize`,
`passes` (each a `name` and whether it is `on`), `checks`, `entry`, `out`,
`obj`, `views` (each a `name` and its `dir`), `requires`, `dep_requires`,
`dep_steps`, `steps`, `links` (each `from`, one of `manifest`, `export`,
`file`, `framework` and `library`, and its `text`), `phases` and `configured`.

## Other records

Under `mach check --declassified` each declassification is a `declassified`
record: `file`, `line`, `column`, `function` and `secret`, the type it
declassifies. `mach --version` writes a `version` record, `mach`, the
compiler's version.

Under `mach build --passes` each [remark](readout.md#remarks) is a `remark`
record, after the build's other records:

```json
{"schema":4,"record":"remark","kind":"hoist","cause":"fact","fact":"apart","function":"arena.bench.neural_net.update_weights","message":"this load runs on every trip of its loop, because a store in the loop may write the bytes it reads","file":"src/bench/neural_net.mach","line":78,"column":14,"byte":1840,"against":{"file":"src/bench/neural_net.mach","line":81,"column":9,"byte":1960},"parameter":"n","help":"if no store through another pointer writes the bytes read through `n`, promise it on the function with `#[param(\"n\", \"apart\")]`"}
```

| Member | Meaning |
|---|---|
| `kind` | the optimization: `hoist` for a load that runs on every trip of its loop, `vectorize` for a loop left scalar, `divide` for a division by a value the same on every trip, `nest` for a loop around another in a `#[vectorize("uneven")]` function, whether its trips run side by side or not |
| `cause` | `fact` where a fact is missing, `shape` where no pass handles the loop's shape, `cost` where the cost model favored the scalar code, null for a nest whose trips run side by side |
| `fact` | the missing fact, `apart` for bytes a load reads that a store may write, `power_of_two` for a divisor or `float_regroup` for a float sum or product a loop carries, null for another cause |
| `function` | the symbol of the function holding what the remark is about |
| `message` | what the remark says, with the shape or the compared costs for those causes |
| `file`, `line`, `column`, `byte` | where what the remark is about is, a load, a loop's test or a division, the line and column from 1 and the column in bytes, `byte` the offset from 0 |
| `against` | where the code that stands in the way is, the store a load's bytes may be written by or the operation a loop's shape is refused for, as `file`, `line`, `column` and `byte`, null where there is none or mirl states no place for it |
| `parameter` | the parameter the fact is about: the one whose `#[param("<name>", "apart")]` would free the load, or the divisor, null where no parameter carries it, or the store writes through the same one |
| `help` | a suggestion specific to this decision, null for a nest whose trips run side by side |

## Readout records

Under `-v` the [readout](readout.md) is written as records, each when its event
arrives: a `phase` record for each log line the human text writes, and for each
part of code generation, which the human text shows only in the `-vv` recap, and
a `counter` record for each of the unit's totals. Under `-vv` the records of the
items, the target's facts and each module's counters are added. Times are
integer microseconds.

```json
{"schema":4,"record":"unit","verb":"building","artifact":"demo","target":"linux-x86_64","profile":"debug"}
{"schema":4,"record":"phase","name":"target","count":1,"unit":"target","time_us":14936}
{"schema":4,"record":"phase","name":"load","count":55,"unit":"modules","time_us":55735,"slowest":"std.types.string","slowest_us":1374}
{"schema":4,"record":"phase","name":"lower","parent":"codegen","count":1,"unit":"object","time_us":266,"threads":16}
{"schema":4,"record":"phase","name":"other","time_us":4347}
```

A **unit** record opens each unit, before its rows. It is written for every
unit, as the text names every unit's target and profile on its result. It names the target the unit resolved to
whether `-t` selected it or the host's default did, here a project with no
`[target]` table, whose one target is `native`:

```json
{"schema":4,"record":"unit","verb":"building","artifact":"records","target":"native","profile":"debug"}
```

```
unit	schema=4	verb=building	artifact=records	target=native	profile=debug
```

| Member | Type | Meaning |
|---|---|---|
| `verb` | string | what the unit does, `"building"` or `"checking"` |
| `artifact` | string | the artifact the unit builds |
| `target` | string | the target the unit builds for, by its declared name |
| `profile` | string | the profile, absent when the unit names none |

A **phase** record is a phase, or a part of one, closing:

| Member | Type | Meaning |
|---|---|---|
| `name` | string | the phase's label: `steps`, `target`, `load`, `cache`, `resolve`, `sema`, `codegen`, its parts `prepare`, `lower`, `verify`, `passes`, `select`, `alloc`, `frame`, `emit`, `layout`, `encode` and `write`, `link`, or `other` for the time no row accounts for |
| `parent` | string | the phase this one is a part of, `"codegen"` for its parts; absent for a phase of its own |
| `count` | integer | what the phase processed; absent for `other` |
| `unit` | string | the noun the count is in, singular for a count of one: `"steps"` for the `steps` row, `"modules"` for the front end's rows and `cache`, `"objects"` for `codegen` and its parts, `"target"` for the `target` row, and for the `link` row `"binary"` for an executable, `"archive"` for a static library and `"library"` for a shared one |
| `time_us` | integer | the phase's time |
| `bytes` | integer | the size of the `link` row's output, present when it linked one |
| `threads` | integer | the threads its time is added up over, present only when more than one; such a row is not part of the unit's wall time |
| `dropped` | integer | the modules it dropped as target-gated, present only when any |
| `slowest` | string | under `-vv`, the slowest of its items, present when it had two or more |
| `slowest_us` | integer | that item's time, present with `slowest` |

The slowest item is on the phase record rather than on an item, since it is
only known when the phase closes.

Under `-vv` a **phase_item** record is each item a phase processed, written as
it finishes, before its phase's record: a module, a build step under `steps`, or
a stage of the `cache` row such as `module keys`. A module's code generation is
an item of each part that timed it, which the human text adds up into one
`codegen` line for the module:

```json
{"schema":4,"record":"phase_item","phase":"load","name":"std.print","time_us":422}
```

| Member | Type | Meaning |
|---|---|---|
| `phase` | string | the label of the phase, or the part of one, that processed it |
| `name` | string | the module, file, step or stage |
| `time_us` | integer | its time |

Under `-v` a **counter** record is the unit's total of a counter, written once per unit
after the rows of the phase that counted it (a test build's after its test objects' rows,
the total covering its modules and test objects), and under `-vv` one is also written for each module,
named by it, as its step finishes. A counter whose total is zero, such as every
counter of a unit whose objects all came from the cache, writes no total record,
while a module's record is written with its value even when that is zero:

```json
{"schema":4,"record":"counter","counter":"ir instrs","name":"demo.bin.main","value":11}
{"schema":4,"record":"counter","counter":"ir instrs","value":11}
```

| Member | Type | Meaning |
|---|---|---|
| `counter` | string | the counter's label: `functions`, `ir instrs`, `verify runs`, `heap blocks`, `heap bytes`, `heap peak`, `selected instrs`, `allocated instrs`, `alloc rounds` |
| `name` | string | the module, absent for the unit's total |
| `value` | integer | its value; a total is the sum over modules, and for `heap peak` the most any module reached |

Under `-vv` a **fact** record is a fact of the unit's target, written after the
`target` phase's record, one per fact, as `-vv` lists them beneath its log line:

```json
{"schema":4,"record":"fact","key":"abi","value":"sysv64"}
```

| Member | Type | Meaning |
|---|---|---|
| `key` | string | the fact: `isa`, `sys`, `env`, `abi`, `code_model`, `linkage` or `object` |
| `value` | string | its value, as the target resolved it |

Under `-v` a **growth** record is a growing cycle of instances, written each time its
instance count doubles:

```json
{"schema":4,"record":"growth","module":"app.bin.main","members":"peel","instances":32}
```

| Member | Type | Meaning |
|---|---|---|
| `module` | string | the module that declares the templates on the cycle |
| `members` | string | the templates on the cycle, comma separated |
| `instances` | integer | the instances of the cycle the module being checked has made so far |

A unit's `built` line is not a record of its own: it is carried by the
[summary record](#the-summary-record).

## Removal records

A **removed** record is a path a command removed, written once the removal is
done. A build writes one for each path a failed or blocked cell took from an
earlier build ([When one cell fails](build.md#when-one-cell-fails)), after the
cell's diagnostics, and `mach clean` one for each path it removed. A path that
held nothing writes none. The path is spelled as a `built` object's `out` is,
from where the command was run:

```json
{"schema":4,"record":"removed","path":"./out/linux-x86_64/debug/bin/app","artifact":"app","target":"linux-x86_64","profile":"debug"}
{"schema":4,"record":"removed","path":"./out/linux-x86_64/debug/obj"}
```

```
removed	schema=4	path=./out/linux-x86_64/debug/bin/app	artifact=app	target=linux-x86_64	profile=debug
```

| Member | Type | Meaning |
|---|---|---|
| `path` | string | the file or tree removed |
| `artifact` | string | for a build, the artifact whose output it was; absent under `mach clean` |
| `target` | string | for a build, the cell's target, by its declared name; absent under `mach clean` |
| `profile` | string | for a build, the cell's profile; absent under `mach clean` or when the cell names none |

## The summary record

Every run ends with one summary record, the last line on stderr:

```json
{"schema":4,"record":"summary","errors":1,"warnings":0,"notes":0,"outcome":"failure","exit_code":1}
```

| Member | Type | Meaning |
|---|---|---|
| `errors` | integer | the diagnostic records before it with severity `"error"` |
| `warnings` | integer | those with severity `"warning"` |
| `notes` | integer | those with severity `"note"` |
| `outcome` | string | `"success"` when the command exits 0, `"interrupted"` when an interrupt stopped it, otherwise `"failure"` |
| `event` | string | when the outcome is `"interrupted"`, what stopped it: `"SIGINT"`, `"SIGTERM"` or `"SIGHUP"`, or on Windows `"Ctrl+C"`, `"Ctrl+Break"`, `"console close"` or `"service stop"`; absent otherwise |
| `exit_code` | integer | the command's exit code |
| `time_us` | integer | the wall time of every unit that built, added up; absent when none did |
| `built` | array | one object per unit that built, in order; absent when none did |

An interrupted command writes nothing after the interrupt arrives, neither the
records its stopped operations would make of it nor any output on stdout, and
ends with the summary record alone (the counts are of the records written
before it):

```json
{"schema":4,"record":"summary","errors":0,"warnings":0,"notes":0,"outcome":"interrupted","event":"SIGINT","exit_code":130}
```

The human text ends the same way, with the single line `interrupted by SIGINT`.

A `built` object has the unit's `artifact` (string, the `[artifact.X]` name, as
the `unit` record names it, `<owner>.<artifact>` for a dependency's), its
`kind` (string, the artifact's `kind` as the manifest spells it: `bin`,
`static`, `shared`, `object` or `module`, the artifact's under `mach test` too,
whose `out` is the test executable), `out` (string, absent when the unit wrote no
output, as a `--list` run's), `modules` (integer), `rebuilt` (integer, the units
the build compiled code for rather than taking from the object cache), `bytes`
(integer, present when the output is one file: an executable, a static or shared
library or a finished module, never an `object` artifact's objects) and `time_us`
(integer).

```json
{"schema":4,"record":"summary","errors":0,"warnings":0,"notes":0,"outcome":"success","exit_code":0,"time_us":262071,"built":[{"artifact":"demo","kind":"bin","out":"demo/out/linux-x86_64/debug/bin/demo","modules":51,"rebuilt":1,"bytes":52040,"time_us":262071}]}
```

A static library, and `mach test -a archive --list`, which links nothing and so has no `out`:

```json
{"schema":4,"record":"summary","errors":0,"warnings":0,"notes":0,"outcome":"success","exit_code":0,"time_us":48814,"built":[{"artifact":"archive","kind":"static","out":"./out/j2/lib/calc.a","modules":1,"rebuilt":1,"bytes":3640,"time_us":48814}]}
{"schema":4,"record":"summary","errors":0,"warnings":0,"notes":0,"outcome":"success","exit_code":0,"time_us":48183,"built":[{"artifact":"archive","kind":"static","modules":1,"rebuilt":1,"time_us":48183}]}
```

```
summary	schema=4	errors=0	warnings=0	notes=0	outcome=success	exit_code=0	time_us=48409	built.artifact=archive	built.kind=static	built.out=./out/l2/lib/calc.a	built.modules=1	built.rebuilt=1	built.bytes=3640	built.time_us=48409
summary	schema=4	errors=0	warnings=0	notes=0	outcome=success	exit_code=0	time_us=47618	built.artifact=archive	built.kind=static	built.modules=1	built.rebuilt=1	built.time_us=47618
```

## The lines encoding

`--report lines` writes exactly the records `json` writes, in the same order on
the same stream, in another encoding; the fields of each record are the ones
this page lists. A record is one line: its `record` value bare, then every
other member as `key=value` in the record's order, each part separated by one
tab. A member of a nested object is keyed by the path to it joined with `.`
(`primary.line=12`), each element of an array repeats the array's key
(`notes=first` then `notes=second`, `related.file=a` per related site), so an
empty array writes nothing, and a `null` member is left out. A boolean is written `true` or `false`. In a value a tab, a newline and a backslash are
written `\t`, `\n` and `\\`, so every tab on a line is a separator. Nothing is
quoted, padded or aligned, and `awk -F'\t' '$1=="test"'` selects every test
record.

```
diagnostic	schema=4	severity=error	code=name.unresolved	message=unresolved identifier `helpr`	origin=resolve	primary.file=src/bin/main.mach	primary.line=5	primary.column=9	primary.end_line=5	primary.end_column=14	primary.byte_start=84	primary.byte_end=89	help=did you mean `helper`?	fixes.label=replace with `helper`	fixes.edits.file=src/bin/main.mach	fixes.edits.line=5	fixes.edits.column=9	fixes.edits.end_line=5	fixes.edits.end_column=14	fixes.edits.byte_start=84	fixes.edits.byte_end=89	fixes.edits.replacement=helper
run_end	schema=4	passed=2	failed=1	skipped=1	total=4	duration_ns=1374916	mismatch=1	infrastructure_failure=0	resource_exhaustion=0	timed_out=0	origin=test
summary	schema=4	errors=0	warnings=0	notes=0	outcome=failure	exit_code=1	time_us=102176	built.artifact=app	built.kind=bin	built.out=./out/linux-x86_64/debug/test/app/app	built.modules=28	built.rebuilt=0	built.bytes=36408	built.time_us=102176
```

## Stability

- Every record carries `"schema": 4`. Schema 4 writes the rows of a page as
  records of their own: the `project` record drops `targets`, `profiles`,
  `artifacts` and `deps`, which are the `project_target`, `profile`,
  `artifact` and `dependency` records after it, and `mach dep list`, `mach dep
  outdated`, `mach build --plan` and `mach check --declassified` write records
  in place of their text. Schema 3 drops the `run_end` members
  `unsupported`, `target_unavailable` and `invalid_injection`, which no run ever
  counted. Schema 2 wrote a failure as a diagnostic record, where schema 1 wrote
  it as a `"failure"` record.
- **Compatible changes keep the version:** a new member in a record or a span,
  a new record type, and a new value of an enumerated member (`severity`,
  `origin`, `record`). A tool ignores members it does not know, skips records
  whose `record` it does not know, and accepts an `origin` it does not know.
- **Any other change bumps the version:** removing or renaming a member,
  changing its type or meaning, or changing the span convention.
- A diagnostic or failure `code` keeps its meaning for good, under the rules of the
  [registry](diagnostics.md#the-registry).

## See also

- [diagnostics.md](diagnostics.md): keys, the registry and its never-reused rule
- [readout.md](readout.md): what `-v` and `-vv` show, on which stream, and when
- [test.md](test.md#json-output): the records of a test run
