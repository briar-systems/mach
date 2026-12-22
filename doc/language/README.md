# Mach language reference

Per-element reference docs. Each file covers one language component.
Read the index below or follow `see also` links to navigate.

This directory is the reference for the Mach language. Each file is a focused
doc with grammar, examples, and neighboring links. Start from the index below.

## Files and structure

- [files.md](files.md) - extensions, the `src/bin/` / `src/lib/` entry conventions
- [modules.md](modules.md) - module tree, path separator, shadow-module pattern
- [use.md](use.md) - imports
- [fwd.md](fwd.md) - re-exports

## Declarations

- [visibility.md](visibility.md) - `pub` and `ext` modifiers
- [attributes.md](attributes.md) - attributes, `#[<name>]`, and where each one applies
- [gpu.md](gpu.md) - the GPU attributes: pipeline stages, the shader interface, target handles and instructions
- [def.md](def.md) - type alias
- [rec.md](rec.md) - record
- [uni.md](uni.md) - raw union
- [tag.md](tag.md) - tagged value
- [fun.md](fun.md) - function
- [ext-fun.md](ext-fun.md) - external function
- [val-var.md](val-var.md) - immutable and mutable bindings
- [test.md](test.md) - test declaration and the mach test workflow
- [variadics.md](variadics.md) - variadic packs (va: ..., $each, va.len, va...)

## Values and types

- [literals.md](literals.md) - numeric, char, string
- [types.md](types.md) - primitive grammar, compound types, tag types and the std failure tags
- [secrecy.md](secrecy.md) - the ^ secret qualifier, flow typing, gates, :>T
- [operators.md](operators.md) - arithmetic, bitwise, comparison, logical, pointer, cast
- [expressions.md](expressions.md) - construction, access, calls, generic instantiation, `sel`

## Control flow

- [statements.md](statements.md) - if/or, for, ret, brk, cnt, fin, blocks, payload guards

## Comptime channel

- [comptime.md](comptime.md) - channel overview
- [comptime-mach.md](comptime-mach.md) - $mach.* compiler-owned namespace
- [comptime-intrinsics.md](comptime-intrinsics.md) - the `$<name>(...)` intrinsics and `$each`
- [comptime-control.md](comptime-control.md) - $if / $or

## Low-level

- [asm.md](asm.md) - inline assembly
- [policy.md](policy.md) - compiler vs stdlib boundary

## Diagnostics

- [diagnostics.md](diagnostics.md) - diagnostic keys, the code registry and its never-reused rule
- [report-records.md](report-records.md) - `--report json` and `--report lines`, the versioned record schema
- [readout.md](readout.md) - what `-v` and `-vv` show for build, check and test, on which stream, and when

## Formal grammar

- [grammar.md](grammar.md) - full EBNF grammar of the implemented dialect,
  derived from the lexer and parser

## Conventions

- [documentation.md](documentation.md) - docstring style for functions,
  types, modules, and values
- A ```` ```mach ```` block on these pages, in [the guide](../guide) and in the skills
  `mach skill` prints is a whole program or module, and it compiles.
  ```` ```mach fragment ```` marks a block that is not one and is not compiled, and
  ```` ```mach error <text> ```` a block whose compile fails with `<text>`. A block showing
  several files starts each with `# file: src/<path>.mach`, in a project whose id is
  `example`. In a ```` ```mach ```` block a line `# wrong: <line> -> <key>` says that
  `<line>`, in place of the line above it, is refused with the diagnostic `<key>`.
  `.github/scripts/doc-examples.py` holds the blocks to all of this.

## Build system

- [manifest.md](manifest.md) - the `mach.toml` manifest reference
- [project.md](project.md) - `mach project`, which shows and changes a manifest from the command line
- [dependencies.md](dependencies.md) - how dependencies are resolved, pinned and verified
- [build.md](build.md) - which targets, profiles and artifacts a command builds
- [ir-output.md](ir-output.md) - `--emit ir` and `--emit ir-opt`, which write mirl's text of each module before and after its passes
- `mach --help` and `mach help <command>` - the command-line reference

The supported, stable surface of the compiler is the command line, the
manifest schema, and the protocol `mach lsp` serves. Everything under
`src/` is internal, the editor API (`mach.editor`) included, which the
language server in this repository is the one caller of. Source API authors can mark deprecated declarations with
[`#[deprecated]`](attributes.md#deprecated--deprecatedstr--source-use-notice), which warns on external use.

## Migration

- [migrate.md](migrate.md) - `mach migrate` and the changes from 7 to 8
