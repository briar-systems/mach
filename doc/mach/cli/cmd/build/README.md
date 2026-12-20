[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / **build**

# mach.cli.cmd.build

`mach build` and `mach check`, and the planning of a selection other commands share

a project build makes one plan per selected profile and executes each, and an entry
build states its whole project on the command line. `mach check` plans the same cells,
of a project or an entry file, and runs only the front end, or under `--syntax` only
lexes and parses one source (`build/syntax.mach`). `mach clean` and `mach test` plan through
`plan_selection` and `plan_invocation`.

The directory's root module is [`mach.cli.cmd.build`](../build.md).

| Module | |
| :--- | :--- |
| [`syntax`](syntax.md) | `mach check --syntax`: one source lexed and parsed, and nothing more |

