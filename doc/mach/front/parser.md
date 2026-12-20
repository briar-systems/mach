[mach](../README.md) / [front](README.md) / **parser**

# mach.front.parser

the parser's entry: one token stream parsed into a syntax tree, handed back only when
the parse completed. its docstrings are linted by name resolution, for the project's
own modules only. `check_text` is the syntax check on its own, a text lexed and parsed
with nothing kept

Source: [`src/front/parser.mach`](../../../src/front/parser.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.ast`](ast.md), [`mach.front.lexer`](lexer.md), [`mach.front.parser.state`](parser/state.md), [`mach.report.phase`](../report/phase.md).

| Functions | |
| :--- | :--- |
| [`parse`](#parse) | the names the tree holds are interned in `names`, which must outlive it |
| [`check_text`](#check_text) | lex and parse `text` as one module and keep nothing, which is the whole of a syntax check |

---

## Functions

### parse

```mach
pub fun parse(tokens: *mach.front.lexer.TokenStream, out: *mach.front.ast.Ast, names: *mach.base.intern.Interner, diags: *mach.base.diagnostic.DiagnosticStore) res[mach.report.phase.PhaseStatus, mach.front.parser.state.ParseFail]
```

the names the tree holds are interned in `names`, which must outlive it

### check_text

```mach
pub fun check_text(a: *std.allocator.Allocator, text: str, file_id: mach.base.source.FileId, diags: *mach.base.diagnostic.DiagnosticStore) err[mach.base.fail.Fail]
```

lex and parse `text` as one module and keep nothing, which is the whole of a syntax check. the
lexical diagnostics, then the syntactic ones, go to `diags`, and a lexical error does not stop
the parse, as it does not in a module load

| Parameter | |
| :--- | :--- |
| `a` | scratch for the tokens, the tree and its names, all released before the return |
| `text` | the module's source |
| `file_id` | the file the diagnostics are placed in |
| `diags` | receives the diagnostics |
| **returns** | ok once the parse ran to the end, whatever it reported, and err for one that stopped: an already reported failure past the nesting limit, or the internal failure otherwise |

