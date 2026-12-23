# Mach grammar (EBNF)

A formal grammar for the Mach dialect, written against the lexer
(`src/front/lexer.mach`, `src/front/token.mach`) and the parser
(`src/front/parser/`). Where the parser accepts more than a doc states, the
difference is called out inline.

The `keyword`, `punctuation`, `operator`, `binary-op`, `int-suffix`,
`float-suffix` and `type-constructor` productions and the precedence table are
written from the tables the compiler keeps: the reserved words in
`src/front/lexis.mach`, and the fixed spellings and `infix_precedence` in
`src/front/token.mach`. No test reads this page, so a change to one of those
tables is carried here by hand, as every other production is.

The tag productions (`tag-decl`, `tag-literal`, `sel-expr`, the `$cases`
sequence and the `.[desc]` projection) are the syntax of the tagged-value
contract; see [tag.md](tag.md) for the semantic restrictions the parser does
not enforce (guards, places, payload arity).

This is a reference grammar, not the parser's exact control flow. The
parser is a hybrid recursive-descent / Pratt climber that is
malformed-input tolerant (it recovers and continues rather than failing),
so some ambiguities the grammar leaves open are resolved operationally.
Those are noted.


## Meta-notation

| Notation        | Meaning                                              |
|-----------------|------------------------------------------------------|
| `::=`           | production definition                                |
| `\|`            | alternation                                          |
| `{ x }`         | zero or more repetitions of `x`                      |
| `[ x ]`         | optional `x` (zero or one)                           |
| `( x )`         | grouping                                             |
| `"abc"`         | a literal terminal (exact source characters)         |
| `'a'`           | a single literal character                           |
| `UPPER`         | a lexical token class (terminal produced by the lexer) |
| `lower`         | a grammar nonterminal                                |
| `(* ... *)`     | a note / annotation                                  |

Whitespace and comments may appear between any two tokens (see
[Lexical grammar](#lexical-grammar)); they are not shown in the
productions below.


## Lexical grammar

### Tokens

The lexer (`lexer.mach`) emits these token kinds (`token.mach`):

```ebnf
token ::= IDENT
        | LIT_INT | LIT_FLOAT | LIT_CHAR | LIT_STR
        | punctuation
        | operator
        | ASM_HEAD | ASM_BODY    (* the raw head and body of an inline-assembly block *)
        | EOF
        | ERROR    (* emitted for an unexpected character, see below *)

punctuation ::= "(" | ")" | "{" | "}" | "[" | "]"
              | ";" | ":" | "," | "." | "?" | "@" | "$"
              | "#["    (* attribute-open: "#" immediately followed by "[" *)
              | "::" | ":~" | ":>" | "..."

operator ::= "+" | "-" | "*" | "/" | "%"
           | "&" | "|" | "^" | "~"
           | "=" | "==" | "!" | "!="
           | "<" | "<=" | "<<"
           | ">" | ">=" | ">>"
           | "&&" | "||"
```

Notes:
- There is **no dedicated keyword token**. Keywords are ordinary `IDENT`
  tokens; the parser recognizes them contextually by their text
  (`at_kw` / `eat_kw` in `parser/state.mach`). The same applies to the
  primitive type names and `nil`.
- Every multi-character spelling above lexes by maximal munch. A leading `:`
  lexes as `::`, `:~` or `:>` before a bare `:`, so `expr:~Type` is one cast,
  never `:` then `~`. `:^` is not a token, so the annotation colon in
  `k: ^[32]u8` or `k:^[32]u8` stays `:` then `^`, and `k: >T` is still `:` then
  `>`. `:>` can never take a bare `:` away from an existing
  program: `>` neither begins an expression nor begins a type, so a `:`
  immediately followed by `>` was a syntax error in every position.
- The lexer recognizes the standalone characters `=`, `!`, `<`, `>`, `&`,
  `|` and the two-character forms above. There is no `+=`, `-=`, etc.
  Compound assignment does not exist.
- `ERROR` (`KIND_ERROR`) is a real token kind the lexer emits for a byte that
  begins no token: the byte is recorded in the sibling error buffer (see
  [Unexpected characters](#unexpected-characters)), a one-byte `ERROR` token is
  pushed, and lexing continues. `EOF` (`KIND_EOF`) terminates every stream. Neither
  appears in a well-formed production; they are listed here for completeness.
- `ASM_HEAD` and `ASM_BODY` (`KIND_ASM_HEAD`, `KIND_ASM_BODY`) are the two raw-text
  tokens the lexer emits for an `asm` block at the start of a statement (see
  [Inline assembly](#inline-assembly)).

### Identifiers and keywords

```ebnf
IDENT       ::= ident-start { ident-char }
ident-start ::= 'a'..'z' | 'A'..'Z' | '_'
ident-char  ::= ident-start | '0'..'9'
```

The reserved keywords (matched as `IDENT` text by the parser) are:

```ebnf
keyword ::= "asm" | "brk" | "cnt" | "def" | "each" | "error" | "ext" | "fin"
          | "for" | "fun" | "fwd" | "if" | "in" | "nil" | "or" | "pub"
          | "rec" | "ret" | "sel" | "tag" | "test" | "uni" | "use" | "val"
          | "var"
```

`nil` is an expression literal and `sel` is a prefix expression operator.
`asm` is the one keyword the lexer reads: where a statement begins, followed on its
line by a word, it opens an inline-assembly block whose head and body are raw text (see
[Inline assembly](#inline-assembly)).
`each`, `error` and `in` are recognized only in the comptime forms that spell
them (`$each x in ...`, `$error(...)`; see [Statements](#statements)). The
rest are statement, declaration, or type introducers. Note these are *contextual*: nothing in the lexer prevents a
binding or field from being named after one, but the parser will treat the
keyword in its keyword position. The operand-less statement keywords `brk`
and `cnt` are keywords only in their bare form (`brk;` / `cnt;`); the same
word followed by anything else is an ordinary identifier, so `cnt = x;` is an
assignment to a variable named `cnt`. The primitive type names
([types.md](types.md#primitive-scalars)) are *not* keywords. They are ordinary
identifiers resolved by name later.

### Integer literals

```ebnf
LIT_INT  ::= dec-int | hex-int | bin-int | oct-int

dec-int  ::= digit { digit | "_" } [ int-suffix ]
hex-int  ::= "0x" { "_" } hex-digit { hex-digit | "_" } [ int-suffix ]
bin-int  ::= "0b" { "_" } ( "0" | "1" ) { "0" | "1" | "_" } [ int-suffix ]
oct-int  ::= "0o" { "_" } oct-digit { oct-digit | "_" } [ int-suffix ]

int-suffix ::= "u8" | "u16" | "u32" | "u64" | "u128"
             | "i8" | "i16" | "i32" | "i64" | "i128"

digit     ::= '0'..'9'
hex-digit ::= digit | 'a'..'f' | 'A'..'F'
oct-digit ::= '0'..'7'
```

A leading `0x` / `0b` / `0o` selects the base; the suffix is scanned on any
non-float integer literal regardless of base. The lexer scans the digit
run, then, when the token is not a float, takes a trailing `u`, `i` or
`f` with the digits after it into the same token, so a suffix that names
no integer type (`7u7`, `1f32`) is refused as `literal.malformed` rather than
lexed as a number followed by an identifier. Underscores are permitted as
digit separators in every base, anywhere after the base prefix, first and
last included (`0x_1F`, `1_`). A prefix with no digit after it (`0x`) is
refused as `literal.malformed` too. A suffix is the spelling of the type the
literal has; see [literals.md](literals.md#typed-suffixes).

### Float literals

```ebnf
LIT_FLOAT ::= digit { digit | "_" }
              ( frac [ exponent ] | exponent )
              [ float-suffix ]

frac        ::= "." digit { digit | "_" }
exponent    ::= ( "e" | "E" ) [ "+" | "-" ] digit { digit | "_" }
float-suffix ::= "f16" | "bf16" | "f32" | "f64"
```

A token is a float when it has a fractional part (`.` followed by a digit)
and/or a scientific exponent. The `.` must be immediately followed by a
digit, otherwise it lexes as a separate `.` token (so `1.field` is
`1` `.` `field`, not a float).

### Char and string literals

```ebnf
LIT_CHAR ::= "'" char-body "'"
LIT_STR  ::= '"' { str-char } '"' | ml-line { newline { " " | "\t" } ml-line }
ml-line  ::= "\\" { any-char-except-newline }   (* "\\" is two backslash characters *)
```

The lexer captures the raw span between the quotes and treats `\` as an
escape that consumes the next character (so an escaped quote does not
terminate the literal). Escape decoding happens once, as the parser
scans the literal (`char_scan` and `str_scan` in `src/front/literal.mach`).
The recognized escapes are:

```
escapes:  \n  \t  \r  \\  \'  \"  \0  \xHH
```

A quoted string literal is single-line (see [literals.md](literals.md)): the lexer
scans from the opening `"` to the next unescaped `"`, stopping at an
unescaped newline or EOF. A multiline string is one token from its first
`\\` through the end of the last line whose first text is `\\`. Its value is
each line's text after its `\\`, read with no escapes, the lines joined by
`\n` with none after the last. A line break of `\r\n` joins as `\n`, and a line
that starts otherwise, a blank line or a comment, ends the token. A char literal scans likewise to the next `'`. An
unterminated `'` or `"` (the scan hits a newline or EOF first) is a lexer
error but still produces a token span covering the rest of that line.

### Comments and whitespace

```ebnf
comment    ::= "#" { any-char-except-newline }   (* but "#[" is ATTR_OPEN, not a comment *)
whitespace ::= " " | "\t" | "\n" | "\r"
```

`#` begins a line comment that runs to (but not including) the next
newline, **unless** it is immediately followed by `[`, which opens a
attribute (`#[`, `KIND_ATTRIBUTE_OPEN`; see [Attributes](#attributes)).
A literal comment that begins `#[` therefore needs a separating space
(`# [...]`). There is no block-comment form. Whitespace and comments separate
tokens and are otherwise discarded.

### Unexpected characters

The lexer has no fall-through quote or reserved class: any byte that begins
none of the token forms above is an **unexpected character**. The lexer
records it, emits an `ERROR` token (`KIND_ERROR`) for it, and continues. The
token is one byte long, except that a run of non-ASCII bytes is one token and
one error. A control byte (below `0x20`, other than the tab and line breaks
above, or `0x7f`) is refused as `source.control_char`. Every other such byte
is refused as `source.unexpected_char`. A non-ASCII byte (`0x80` and above)
reads `this character is not allowed. source text must be ASCII`, and a
printable ASCII byte that begins no token, such as the backtick or a lone
backslash, reads `this character begins no token`.

A UTF-8 byte order mark at the start of a source file or of `mach.toml` is not
skipped. It is one error that names it, `source.unexpected_char` in a source and
`toml.malformed` in a manifest, and the rest of a source is read as usual.

The backtick `` ` `` is not a token: it is an unexpected character wherever it
appears, refused as `source.unexpected_char`. `#[` is the two-byte attribute-open token (`KIND_ATTRIBUTE_OPEN`) that
opens an attribute (see [Attributes](#attributes) below).


## Module

A source file is a single module: a sequence of declarations.

```ebnf
module ::= { decl }
```


## Attributes

Zero or more leading `#[...]` attribute clauses may appear before any
declaration, before a tag case, and before an `asm` statement. Each clause is a
attribute name, optionally followed by a parenthesized argument list of comptime
expressions.

```ebnf
attribute      ::= "#[" attribute-name [ "(" [ expr { "," expr } [ "," ] ] ")" ] "]"
attribute-name ::= IDENT { "." IDENT }   (* no space around a "." *)
attributed-decl ::= { attribute } decl
```

- Attributes attach to the **immediately following** declaration and do not
  bleed across declarations.
- Clauses may appear on the same line (space-separated) or one per line.
- The argument list is optional; a bare `#[naked]` carries no arguments.
- A dotted name is one name only where nothing stands between its words, as in
  `#[gpu.stage("compute")]`. Only the GPU set is dotted.
- Every argument is a constant expression: a number is an integer, and every
  name, mode or path is a string. No attribute takes a bare word.
- Arguments are comptime expressions (not types): `$size_of(T)` is a valid
  argument; `T` as a raw type name is not. A layout intrinsic is accepted on both
  a global's `align` and a record/union type's, see [attributes.md](attributes.md).
- The attribute set is closed: the parser decodes each name to the attribute it
  names, and sema refuses a name that names none (`attribute.unknown`). The set,
  and where each attribute applies, is in [attributes.md](attributes.md#applicability).
- Attributes stand on module-level declarations, on tag cases, and as
  `#[noreturn]` on an `asm` statement (see [Inline assembly](#inline-assembly)).
  Every other attribute before a local statement is refused by name
  (`attribute.misplaced`), and the statement after it is read as if it stood
  bare.
- `#[...]` is the only attribute surface; a backtick is an unexpected
  character.


## Declarations

```ebnf
decl ::= comptime-decl
       | flags ( use-decl
               | fwd-decl
               | fun-decl
               | rec-decl
               | uni-decl
               | tag-decl
               | bind-decl
               | def-decl
               | test-decl )

flags ::= { "pub" | "ext" }          (* any order, any count; deduped to a bitfield *)
```

Not every declaration takes every flag. The parser refuses a flag a declaration
does not take at the flag, and the declaration is read as if it stood without
it:

| declaration | `pub` | `ext` |
|---|---|---|
| `use` | refused, `use.pub` | refused, `use.ext` |
| `fwd` | refused, `fwd.pub` | refused, `fwd.ext` |
| `test` | refused, `test.pub` | refused, `test.ext` |
| `def`, `rec`, `uni`, `tag` | taken | refused, `def.ext`, `rec.ext`, `uni.ext`, `tag.ext` |
| `fun`, `val`, `var` | taken | taken |

A leading `$` at declaration scope routes to `comptime-decl` *before*
flags are parsed (so `$if` / `$`-directives cannot carry `pub`/`ext`).

### `use` and `fwd`

```ebnf
use-decl ::= "use" [ IDENT ":" ] dotted-path ";"
fwd-decl ::= "fwd" [ IDENT ":" ] dotted-path ";"

dotted-path ::= IDENT { "." IDENT }
```

`use` imports; `fwd` re-exports. Neither takes a flag (see the table above):
`fwd` always publishes and imports nothing foreign, and a `use` is a private
import of a module.

### `def` - type alias

```ebnf
def-decl ::= "def" IDENT [ ":" type ] ";"
```

The parser accepts a `def` with no type. Sema refuses it as `def.no_type`
unless an attribute defines the type, `handle` or `abi_type` (see
[attributes.md](attributes.md)).

### `rec` and `uni`

```ebnf
rec-decl ::= "rec" IDENT [ generic-params ] field-block
uni-decl ::= "uni" IDENT [ generic-params ] field-block

field-block ::= "{" { typed-name ";" } "}"
```

`rec` is a struct (sequential layout); `uni` is a raw union (overlapping
layout). Both may be generic and both share the same field-block grammar.

### `tag` - tagged value

```ebnf
tag-decl ::= "tag" IDENT [ generic-params ] ":" discriminator "{" { tag-case ";" } "}"

discriminator ::= type      (* sema admits u8, u16, u32 and u64 *)

tag-case ::= { attribute } IDENT [ ":" type ]
```

`tag` defines a discriminated aggregate value with one active case at any time.
Each case specifies a name and either one payload type or no payload, and may
carry attributes of its own (see [attributes.md](attributes.md#applicability)).
The discriminator type is mandatory and must be able to number every case. A
tag with no `:` and discriminator is refused by the parser as
`tag.no_discriminator`.

### `fun` - function

```ebnf
fun-decl ::= "fun" IDENT [ generic-params ] param-list [ type ] ( block | ";" )
```

- A `{ ... }` block is a defined function; a bare `;` is a forward/external
  signature (used with `ext`, see [ext-fun.md](ext-fun.md)).
- The optional `type` between the parameter list and the body is the return
  type. Its absence (the next token is `{` or `;`) means no return value.

```ebnf
param-list ::= "(" [ params ] ")"

params ::= typed-name { "," typed-name } [ "," pack-param ] [ "," ]
         | typed-name { "," typed-name } [ "," c-variadic ]
         | pack-param [ "," ]

pack-param ::= IDENT ":" "..."
c-variadic  ::= "..."

typed-name ::= [ "$" ] IDENT ":" type
```

- A trailing `name: ...` declares a **comptime variadic pack parameter**
  (`TYPE_KIND_PACK`). A pack is already unrolled at compile time, so a `$` before
  its name is refused at the `$` with `pack.comptime`. It must be the last parameter, and a parameter after it is
  refused as `pack.not_last`, ``a variadic pack `...` must be the last parameter``.
- A trailing **bare** `...` declares a **C-variadic** signature: the preceding
  parameters are the fixed arity and a call may pass further arguments, placed by
  the target's C variadic rules (see
  [ext-fun.md](ext-fun.md#c-variadic-imports)). It is accepted only on an `ext`
  declaration and only after at least one fixed parameter (`ext fun f(...)` is
  refused as `variadic.no_fixed_param`). On any other
  declaration a bare `...` is not a parameter and the parser reports the
  missing parameter name (`syntax.expected_name`). A comptime variadic pack is a
  named parameter (`va: ...`). (A function *pointer type* also carries `...`; see
  `fun-type-params` below.)
- A leading `$` on a `typed-name` marks it a **comptime value parameter**. It is
  accepted on function parameters only, and a `$` on a named `rec` or `uni` field
  is refused as `syntax.expected_name`, ``a field takes no `$` comptime marker``.

### `val` / `var` - bindings

```ebnf
val-decl  ::= "val" IDENT ":" type [ "=" expr ] ";"
var-decl  ::= "var" IDENT ":" type [ "=" expr ] ";"
bind-decl ::= val-decl | var-decl
```

`val` is immutable, `var` mutable. The type annotation is mandatory for both
(see [val-var.md](val-var.md)), and the parser rejects a binding with no
`: type` as `binding.untyped`. A `val` requires an initializer unless it is an
`ext` import or carries `#[embed(...)]`, and the parser refuses one without as
`binding.val_uninitialized`. A `var` may omit it and is
zero-initialized. A `val`/`var` may also appear as a
local statement (see [Statements](#statements)).

### `test`

```ebnf
test-decl ::= "test" IDENT block
```

A `test` carries a name and a block body. The name lives in the module's test namespace, apart from every other declaration (see [test.md](test.md#grammar)).

### Generic parameters

```ebnf
generic-params ::= "[" [ IDENT { "," IDENT } [ "," ] ] "]"
```

A bracketed list of bare type-parameter names with no constraints. An empty
`[]` is accepted.


## Comptime declarations and directives

A `$` at declaration scope is either a comptime `$if` chain or a `$error`
directive. Any other `$` form there declares nothing and is refused with
`syntax.expected_decl`.

```ebnf
comptime-decl ::= comptime-if-decl | comptime-directive

comptime-if-decl ::= "$" "if" "(" expr ")" decl-branch-body
                     { "$" "or" "(" expr ")" decl-branch-body }
                     [ "$" "or" decl-branch-body ]

decl-branch-body ::= "{" { decl } "}"

comptime-directive ::= expr-no-assign ";"   (* begins "$" "error", as $error("msg"); *)
```

- `comptime-directive` is a `$error("msg");` call, as the statement form is.
  Per-declaration codegen properties are written as `#[...]` attributes (see [attributes.md](attributes.md)); a directive takes
  no `=`, so a stray one after the target is a parse error at the directive's
  `;`. The target is parsed at a binding power above assignment so that `=`
  is never swallowed into the expression.
- `expr-no-assign` is `expr` parsed with the assignment operator excluded
  at the top level (binding power >= 2; see [Expressions](#expressions)). It
  still begins with the leading `$` because the first prefix atom is a
  `comptime-ident`.

The `$if` chain also exists as a **statement** form with the same shape but
a statement-list body (see [Statements](#statements)).


## Types

```ebnf
type ::= secret-type
       | ptr-type
       | array-type
       | fun-type
       | rec-type
       | uni-type
       | constructed-type
       | field-type
       | named-type

secret-type     ::= "^" type
ptr-type        ::= "*" type
array-type      ::= "[" [ expr | "_" ] "]" type
constructed-type ::= "$" type-constructor "(" type ")"
type-constructor ::= "pointee_of" | "discriminant_of"
field-type      ::= IDENT "." "type"
named-type      ::= dotted-path [ type-args ]
type-args       ::= "[" [ type { "," type } [ "," ] ] "]"

fun-type ::= "fun" "(" [ fun-type-params ] ")" [ type ]
fun-type-params ::= type { "," type } [ "," [ "..." ] ]

rec-type ::= "rec" anon-field-block
uni-type ::= "uni" anon-field-block
anon-field-block ::= "{" { IDENT ":" type ";" } "}"
```

Notes:
- `^T` marks `T` as carrying secret data for the constant-time guarantee.
  It is a prefix qualifier binding to the type immediately to its
  right, so it nests with `*` and `[N]` in any order (`*^u8`, `^*u8`,
  `[N]^u8`). The grammar accepts it in every type position. Its flow-typing
  semantics - the secrecy lattice and join, the leakage-model gates, and the
  welded-storage pointer rules - are enforced by sema and documented in
  [secrecy.md](secrecy.md).
- `*T` is a pointer; the untyped pointer type is the primitive name `ptr`
  (an ordinary `named-type`, not its own syntax).
- `$pointee_of(T)` is the type a typed reference `*U` refers to, and
  `$discriminant_of(T)` the discriminator type of a tag. Each is a type
  **constructor** rather than an intrinsic call, which is what lets it nest
  inside another intrinsic's operand and inside a generic argument list. An
  operand of the wrong kind is refused by sema with its own cause, see
  [comptime-intrinsics.md](comptime-intrinsics.md).
- `...` is not a type. Written where a type is expected it is refused as
  `syntax.expected_type`. A variadic pack is spelled only by `pack-param`.
- `f.type` is a field descriptor's own type inside a `$each` body, and is
  a type spelling in its own right so a constructor can take one
  (`$pointee_of(f.type)`). `type` is contextual, not a keyword: a module or record
  member genuinely named `type` still reads as a path (`mod.type.T`, `mod.type[A]`).
- `[N]T` is a fixed-length array; `N` is a full expression (a comptime
  constant), including `$size_of(T)` / `$align_of(T)`, see
  [comptime-intrinsics.md](comptime-intrinsics.md). Nesting (`[N][M]T`) falls out
  of the recursion.
- `[_]T` is an inferred array length: the length is not written but taken
  from elsewhere. It is legal only as the type of an array literal
  (`[_]T{...}`), as the annotation of a `val` or `var` initialized by an array
  literal, where the length is the literal's element count, or by a string
  literal, where it is the literal's byte count, and on a `val`
  carrying `#[embed(...)]`, where it is the embedded file's byte count. A
  `val` or `var` annotation may wrap it in a secret (`^[_]u8`). Anywhere
  else, including nested in another type (`*[_]u8`), it is rejected with
  `array.inferred_length`. See [types.md](types.md#inferred-length-_t) and
  [attributes.md](attributes.md#embedstr--compile-time-file-embedding).
- `[]T` is a run-time array, a GPU storage buffer's trailing array whose length
  only the bound buffer knows. It is legal only as the last field of a record,
  and a record ending in one only as a `gpu.storage` binding. Anywhere else it
  is rejected with `array.runtime.place`. See
  [types.md](types.md#run-time-array-t).
- `named-type` covers both plain names (`i64`, `Point`) and generic
  instantiations (`Pair[i64, u8]`, `Map[str, u32]`). The dotted path allows
  module-qualified names (`core.Thing`).
- A `fun(...)` type's return type is optional; it is omitted when the next
  token cannot begin a type (`{`, `;`, `,`, `)`, `]`, `=`, EOF).
- `fun`-type parameter lists carry a `variadic` flag via a trailing `...`,
  mirroring `fun` declarations. As there, at least one fixed parameter must
  precede it: `fun(...) i32` is refused by the parser as
  `variadic.no_fixed_param`.
- Anonymous inline `rec {...}` / `uni {...}` types use a field block whose
  entries do **not** accept the leading `$` comptime marker.

There is **no `?T` option-type sugar and no special Result keyword sugar in the grammar.**
`?` is exclusively the prefix address-of operator (below). The std failure tags
`res[T, E]`, `opt[T]`, and `err[E]` are ordinary `named-type` generic
instantiations of declarations imported from `std.types.result`, `std.types.option` and `std.types.error`; the parser
and the compiler know nothing of the three names.


## Expressions

Expressions are a Pratt climber over a primary (prefix + postfix) grammar.

```ebnf
expr ::= prefix { postfix } { binary-op prefix { postfix } }
```

(The braces above are illustrative. The real binding is precedence-driven,
see the precedence table.)

### Prefix (atoms and unary)

```ebnf
prefix ::= LIT_INT | LIT_FLOAT | LIT_CHAR | LIT_STR
         | "nil"
         | IDENT
         | comptime-ident
         | typed-literal
         | tag-literal
         | array-literal
         | sel-expr
         | unary-op prefix { postfix }
         | "(" expr ")"

sel-expr ::= "sel" prefix { postfix }

comptime-ident ::= "$" IDENT

unary-op ::= "-"      (* numeric negation *)
           | "!"      (* logical not *)
           | "~"      (* bitwise not *)
           | "?"      (* address-of *)
           | "@"      (* dereference *)
```

- A unary operator binds its operand as `prefix` followed by any postfix
  chain, so `@p.field` and `?arr[i]` apply member/index *inside* the unary.
- `sel` binds the same way and requires the result to be a member access or
  a descriptor projection (`sel r.ok`, `sel v.[c]`), so `sel r.ok && r.ok > 3`
  parses as `(sel r.ok) && (r.ok > 3)`. Any other operand is a parse error,
  `sel.not_a_case`
  (`` `sel` tests one case of a place. write `sel place.case` or `sel place.[case]` ``).
- `(expr)` is a plain grouping; there is no tuple form.

### Postfix

```ebnf
postfix ::= call-args
          | generic-call
          | generic-instance
          | index
          | member
          | project
          | cast

call-args    ::= "(" [ call-arg { "," call-arg } [ "," ] ] ")"
call-arg     ::= expr [ "..." ]     (* trailing "..." makes it a va... spread *)
generic-call ::= type-args call-args        (* callee[T, U](args) *)
generic-instance ::= type-args              (* f[T]: names an instance as a value *)
index        ::= "[" expr [ "," expr ] "]"  (* x[i], or the range x[start, count] *)
member       ::= "." IDENT
project      ::= "." "[" expr "]"          (* v.[f]: comptime field projection *)
cast         ::= ( "::" | ":~" ) type
              | ":>" type                  (* secret-qualifier strip cast *)
```

`::` is a value conversion and `:~` a same-size bit reinterpret; see
[operators.md](operators.md#cast). `::` and `:~` may add the
`^` secret qualifier to a value but never drop it, and never add it to a pointer's target. `:>` is the only downgrade: it strips `^` from the
operand's type, producing a new public value ([secrecy.md](secrecy.md)).
Its target type is required and names the operand's stripped public type. A bare
`:>` is a parse error (`syntax.expected_type`), and `:>` never reinterprets storage.

`:^` is not a token: `x:^u32` lexes as `x`, `:`, `^`, `u32`, the postfix
chain stops at the colon, and the enclosing statement reports its own
terminator error there. All casts bind as postfix.

The second `expr` of an `index` makes it a range: `count` elements or lanes from
`start` ([operators.md](operators.md#range)). `count` is a length, never an end
index.

Disambiguating a postfix `[`: the bracket may open a generic argument list
(`callee[T, U](args)`, or `f[T]` naming an instance as a value) or be an index
(`obj[idx]`, a range `obj[start, count]`, or the index of an index-then-call
`callee[idx](args)`). The two
grammars overlap (a bare name is both a type and a value), so the parser cannot
decide locally. It probes the payload against both grammars, and the same four
outcomes apply whether or not a `(` follows the `]`:
- reads cleanly **only** as a type list (`*T`, `[N]T`, a list of three or more,
  or a nested generic like `res[bool, ParseError]`) -> generic arguments.
- reads cleanly **only** as an expression (`i + 1`, `f(x)`, a literal, or a
  range with such a part like `p[i, 4]`) -> an index, so `table[0]()` and
  `table[i + 1]()` are index-then-call.
- reads cleanly as **both** (a bare identifier, a dotted path, a generic
  application like `v[k]`, or two of those separated by a comma like `v[a, b]`)
  -> the decision is deferred to name resolution, which
  picks by the object's resolved kind. In **callee** position a value (or any
  non-name callee, e.g. an index/call result) makes `[x]` an index, while a
  function, type, or imported name takes `[x]` as a type argument. In **value**
  position the predicate is narrower (only a name that resolves to a *function
  declaration* takes type arguments), because with no `(` to key on every
  subscript in the language reaches this path, and `mod.ARR[i]` must stay an
  index. So `table[i]()` calls the indexed function pointer, `make[T]()`
  instantiates the generic, and `make[T]` names that instance as a value. A
  two-part payload follows the same rule: `v[a, b]` on a value is a range, and
  `f[T, U]` on a generic is its type arguments, in either position.
- reads cleanly as **neither** -> the committing index parse reports the error
  (never a silent wrong parse). In value position, a payload that is a type and
  nothing else has no index reading to fall back on, and is reported against the
  object instead.
- The struct-literal `Name[T]{...}` form is recognized at the **prefix**
  stage (`typed-literal`) and never reaches postfix.

### Literals with a type prefix

```ebnf
typed-literal ::= named-type "{" [ member-init { "," member-init } [ "," ] ] "}"
tag-literal   ::= named-type ( "." IDENT | "." "[" expr "]" ) "{" [ member-init { "," member-init } [ "," ] ] "}"
array-literal ::= array-type "{" [ expr { "," expr } [ "," ] ] "}"

member-init ::= IDENT ":" expr | expr
```

- `typed-literal` is a record or union literal: a named type (optionally
  generic) followed by a brace-delimited initializer list, where each member is a
  `field: value` pair (`Point{ x: 1, y: 2 }`, `Pair[i64, u8]{ left: 5, right: 6u8 }`).
  Numeric vector types use positional expressions, as in `f32x4{1.0, 2.0, 3.0, 4.0}`.
- `tag-literal` names the type, the case and the payload (`Reply.value{42}`,
  `Reply.empty{}`, `res[i64, E].ok{42}`). The payload is positional and exactly
  one; a payloadless case takes empty braces. The descriptor form `T.[case]{...}`
  names the case through a comptime case descriptor bound by `$each` and obeys
  the same single-case rule after specialization. The parser commits to a
  literal via a lookahead (`Name (.Name)* ([...])? (.Name | .[...])? {`); where
  the head reads as `A.b` the resolver decides whether `b` is a case name or the
  final segment of a type path. The parser accepts named, positional and bare
  initializers in every literal; sema enforces that a tag literal carries at
  most one positional payload and a record literal names its fields.
- `array-literal` is `[N]T{ e0, e1, ... }`, an array type followed by a
  brace-delimited positional element list.

### Operator precedence

From `token.infix_precedence` / `token.is_right_assoc`. Higher binds
tighter; all binary operators are left-associative **except** `=`
(assignment), which is right-associative. Unary prefix operators and the
postfix chain (call/index/member/cast) bind tighter than every binary
operator.

| Prec | Operators              | Assoc  | Meaning                         |
|------|------------------------|--------|---------------------------------|
| 11   | `*` `/` `%`            | left   | multiply, divide, remainder     |
| 10   | `+` `-`               | left   | add, subtract                   |
| 9    | `<<` `>>`             | left   | shift left / right              |
| 8    | `<` `<=` `>` `>=`     | left   | relational                      |
| 7    | `==` `!=`             | left   | equality                        |
| 6    | `&`                   | left   | bitwise and                     |
| 5    | `^`                   | left   | bitwise xor                     |
| 4    | `\|`                  | left   | bitwise or                      |
| 3    | `&&`                  | left   | logical and (short-circuit)     |
| 2    | `\|\|`                | left   | logical or (short-circuit)      |
| 1    | `=`                   | right  | assignment                      |

```ebnf
binary-op ::= "*" | "/" | "%" | "+" | "-"
            | "<<" | ">>"
            | "<" | "<=" | ">" | ">="
            | "==" | "!="
            | "&" | "^" | "|"
            | "&&" | "||"
            | "="
```

Assignment is an expression (precedence 1), not a statement form; an
assignment statement is just an expression statement whose top operator is
`=`.


## Statements

```ebnf
stmt ::= block
       | if-stmt
       | for-stmt
       | ret-stmt
       | brk-stmt
       | cnt-stmt
       | fin-stmt
       | asm-stmt
       | local-decl-stmt
       | comptime-if-stmt
       | comptime-each-stmt
       | comptime-directive-stmt
       | expr-stmt

block ::= "{" { stmt } "}"

if-stmt ::= "if" "(" expr ")" block { or-arm } [ or-else ]
or-arm  ::= "or" "(" expr ")" block
or-else ::= "or" block

for-stmt ::= "for" [ "(" expr ")" ] block      (* no condition => infinite loop *)

ret-stmt ::= "ret" [ expr ] ";"
brk-stmt ::= "brk" ";"
cnt-stmt ::= "cnt" ";"
fin-stmt ::= "fin" block                         (* defer: runs block at enclosing-block exit *)

local-decl-stmt ::= bind-decl                    (* a "val"/"var" used as a statement *)

expr-stmt ::= expr ";"

comptime-if-stmt ::= "$" "if" "(" expr ")" stmt-branch-body
                     { "$" "or" "(" expr ")" stmt-branch-body }
                     [ "$" "or" stmt-branch-body ]
stmt-branch-body ::= "{" { stmt } "}"

comptime-each-stmt ::= "$" "each" IDENT "in" expr stmt-branch-body

comptime-directive-stmt ::= expr-no-assign ";"   (* begins "$" "error", as $error("msg"); *)
```

`$each` is a compile-time unroll: the body is duplicated once per element of
the sequence, which must be `$fields(T)`, `$cases(T)`, a variadic pack
identifier, or a comptime-constant array `val` (see
[comptime-intrinsics.md](comptime-intrinsics.md)). `in` is a contextual keyword.
The sequence is read with no `typed-literal`, since a `Name {` there is the name
followed by the body.

Notes:
- `if` / `or`: the `or` chain models both `else if` (`or (cond) { ... }`)
  and `else` (`or { ... }`). Arms are parsed greedily; an `or` with a
  condition continues the chain, an `or` without one terminates it. Each
  arm body is a block.
- `fin { ... }` registers a block to run when the enclosing block exits,
  block-scoped (see [statements.md](statements.md) for the exit
  rules). The body must be a block. The bare `fin stmt;` form is rejected with
  `syntax.expected_token` (`expected '{' to open 'fin' body`).
- `comptime-if-stmt` is the statement-scope `$if`/`$or` chain (the
  declaration-scope variant is under [Comptime](#comptime-declarations-and-directives)).
  A `$` begins this form when the next token is the keyword `if`, a
  `$each` when it is `each`, and a `comptime-directive-stmt` when it is
  `error`. Any other leading `$` at statement position is parsed as an
  `expr-stmt` whose first atom is a `comptime-ident`.
- `comptime-directive-stmt` is read as the declaration-scope
  `comptime-directive` is: an expression at a binding power above assignment,
  so a stray `=` after the call is refused where the `;` is expected.
- A module-scope declaration keyword (`def`, `rec`, `uni`, `tag`, `fun`, `ext`,
  `use`, `fwd`, `test`) followed by a name where a statement begins is refused
  at the keyword (`syntax.expected_expr`), and the whole declaration is skipped.

### Inline assembly

```ebnf
asm-stmt ::= { attribute } "asm" asm-head "{" asm-body "}"
```

- The one attribute an `asm` statement takes is `#[noreturn]`: the block never
  falls through to the statement after it (see
  [attributes.md](attributes.md#noreturn--control-never-comes-back)). It takes no
  arguments, and one written with them is refused as `attribute.arity`. Any other
  attribute before the statement is refused as `attribute.misplaced`.
- `asm` beginning a statement is always an `asm-stmt`. A statement begins at the
  start of a file or a body, after `;`, `{` or `}`, and after the `]` that closes a
  attribute, and there the lexer reads
  `asm` followed on its line by a word as a block: `asm-head` and `asm-body` are each
  one token of raw text. `asm` elsewhere is an ordinary identifier.
- `asm-head` is the mandatory **selection of masc's**: raw text from after `asm` to
  the `{` on the same line, handed to masc unchanged (see [asm.md](asm.md)), with
  the blanks around it left out. A `;` or the line's end before any `{` also ends
  the head, and the statement is then refused as `syntax.expected_token`. A
  statement that begins with `asm` and no head, as `asm { ... }`, is rejected as
  `asm.isa_missing`.
- `asm-body` is **raw text**, not a token grammar: the lexer takes the source
  between the opening `{` and the `}` that closes it and hands it to the backend
  verbatim. That `}` is found in the source dialect of the one instruction set of
  masc's whose catalog reads the head, whatever the target and whether or not
  `$if` keeps the block, so a brace inside the dialect's comments (`#` on x86 and
  RISC-V, `//` on aarch64, `;;` on WebAssembly), strings or character constants
  neither opens nor closes the body, and every other brace balances. A head no
  set reads, or more than one reads, is refused with `asm.head`, and a body never
  closed with `asm.unterminated`. Local substitution uses `{name}` references
  inside the body, outside its comments and literals. Operand direction and
  clobbers are inferred from the instruction stream, so there is no operand or
  clobber list.

```ebnf
asm-head ::= (* raw source text to the "{", ";" or end of its line; masc's selection syntax *)
asm-body ::= (* raw source text, brace-balanced in the head's dialect; not tokenized *)
```


## Comptime surface (syntactic forms)

These are not separate grammar productions. They reuse `comptime-ident`,
`call-args`, and `member`, and are listed here as the recognized comptime
shapes. Which names the compiler answers is a semantic concern.

```ebnf
comptime-ident ::= "$" IDENT                       (* $size_of, $mach, $type_of, ... *)

intrinsic-call ::= comptime-ident call-args         (* $size_of(T), $fields(T), $type_of(e) *)
mach-read      ::= comptime-ident { member }        (* $mach.build.sys, $mach.arch.x86_64 *)
```

- An intrinsic call is a `comptime-ident` callee with `call-args`. The set of
  intrinsics is closed, and each is documented in
  [comptime-intrinsics.md](comptime-intrinsics.md).
- An intrinsic that takes a type parses its **first argument with the `type`
  production**, not the expression grammar, so the whole type language is
  spellable there: `$fields(Box[T])`, `$size_of(Pair[A, B])`, `$size_of(*T)`,
  `$size_of([4]u16)`, `$size_of(^u32)`, `$fields(mod.Rec)`. Every other argument
  is an ordinary expression. `$offset_of`'s second is a bare field name resolved
  against the record or tag payload case. `$type_of(e)` takes a value expression
  and produces a comptime type value.
- A **type comparison** operand (`$type_of(x) == Name`) is the one type spelling
  read with the expression grammar, because the comparison is only recognizable
  once both sides are parsed. Only a bare name or `module.Name` is available
  there; a generic instance is not.
- `$mach.*` reads are a `comptime-ident` followed by a `.`-member chain. They
  appear in `$if` conditions and as comptime initializers.
- A bare **directive** `$<name>(args);` (e.g. `$error("msg");`) is the
  `comptime-directive` declaration form above.

The `$mach.*` tag/path set is closed and documented in
[comptime-mach.md](comptime-mach.md); this grammar treats every `$ident`
and `.`-chain off it uniformly.

### Field projection (`v.[f]`)

`v.[f]` is a postfix form that projects the field described by a comptime
field descriptor `f` (bound by a `$each f in $fields(T)` loop) off an
instance `v`. Syntactically: `.` followed immediately by `[expr]`. It is
disambiguated from a regular member access `v.name` by the `[` lookahead:
`.` then `[` = projection; `.` then `IDENT` = member.


## See also

- [literals.md](literals.md): literal forms and escapes
- [types.md](types.md): type semantics
- [operators.md](operators.md): operator semantics and precedence prose
- [expressions.md](expressions.md): expression composition
- [statements.md](statements.md): control-flow semantics
- [fun.md](fun.md): function declarations, generics, variadics, comptime params
- [comptime-control.md](comptime-control.md): `$if` / `$or`
- [comptime-mach.md](comptime-mach.md): `$mach.*` namespace
- [asm.md](asm.md): inline assembly
