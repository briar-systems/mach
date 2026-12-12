[mach](../README.md) / [front](README.md) / **token**

# mach.front.token

the tokens of the language: their kinds, fixed punctuation spellings and infix precedence

Source: [`src/front/token.mach`](../../../src/front/token.mach)

Uses types from [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Kind`](#kind) | `def` |  |
| [`Token`](#token) | `rec` | one token of a source |
| [`Spelling`](#spelling) | `rec` | a token the source spells with fixed punctuation |

| Functions | |
| :--- | :--- |
| [`make`](#make) | a token of `kind` covering `len` bytes from `offset` |
| [`spelling_at`](#spelling_at) | the fixed spelling that starts at `pos` in NUL-terminated `source`, the longest one, as a token |
| [`infix_precedence`](#infix_precedence) | the binding power of an infix operator token; 0 for every other kind, which is not an operator (a partition, enumerated by its test) |
| [`is_right_assoc`](#is_right_assoc) | whether an infix operator binds right to left, which only assignment does |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `KIND_IDENT` | `Kind` | `0` |  |
| `KIND_LIT_INT` | `Kind` | `1` |  |
| `KIND_LIT_FLOAT` | `Kind` | `2` |  |
| `KIND_LIT_CHAR` | `Kind` | `3` |  |
| `KIND_LIT_STR` | `Kind` | `4` |  |
| `KIND_LPAREN` | `Kind` | `5` |  |
| `KIND_RPAREN` | `Kind` | `6` |  |
| `KIND_LBRACE` | `Kind` | `7` |  |
| `KIND_RBRACE` | `Kind` | `8` |  |
| `KIND_LBRACKET` | `Kind` | `9` |  |
| `KIND_RBRACKET` | `Kind` | `10` |  |
| `KIND_SEMI` | `Kind` | `11` |  |
| `KIND_COLON` | `Kind` | `12` |  |
| `KIND_COMMA` | `Kind` | `13` |  |
| `KIND_DOT` | `Kind` | `14` |  |
| `KIND_QUESTION` | `Kind` | `15` |  |
| `KIND_AT` | `Kind` | `16` |  |
| `KIND_DOLLAR` | `Kind` | `17` |  |
| `KIND_PLUS` | `Kind` | `18` |  |
| `KIND_MINUS` | `Kind` | `19` |  |
| `KIND_STAR` | `Kind` | `20` |  |
| `KIND_SLASH` | `Kind` | `21` |  |
| `KIND_PERCENT` | `Kind` | `22` |  |
| `KIND_AMP` | `Kind` | `23` |  |
| `KIND_PIPE` | `Kind` | `24` |  |
| `KIND_CARET` | `Kind` | `25` |  |
| `KIND_TILDE` | `Kind` | `26` |  |
| `KIND_EQ` | `Kind` | `27` |  |
| `KIND_EQ_EQ` | `Kind` | `28` |  |
| `KIND_BANG` | `Kind` | `29` |  |
| `KIND_BANG_EQ` | `Kind` | `30` |  |
| `KIND_LT` | `Kind` | `31` |  |
| `KIND_LT_EQ` | `Kind` | `32` |  |
| `KIND_LT_LT` | `Kind` | `33` |  |
| `KIND_GT` | `Kind` | `34` |  |
| `KIND_GT_EQ` | `Kind` | `35` |  |
| `KIND_GT_GT` | `Kind` | `36` |  |
| `KIND_AMP_AMP` | `Kind` | `37` |  |
| `KIND_PIPE_PIPE` | `Kind` | `38` |  |
| `KIND_COLON_COLON` | `Kind` | `39` |  |
| `KIND_DOT_DOT_DOT` | `Kind` | `40` |  |
| `KIND_COLON_TILDE` | `Kind` | `41` |  |
| `KIND_ATTRIBUTE_OPEN` | `Kind` | `42` |  |
| `KIND_COLON_GT` | `Kind` | `43` |  |
| `KIND_ASM_HEAD` | `Kind` | `44` | an inline-asm block's head and body, each raw text the lexer hands on whole |
| `KIND_ASM_BODY` | `Kind` | `45` |  |
| `KIND_EOF` | `Kind` | `254` |  |
| `KIND_ERROR` | `Kind` | `255` |  |

## Types

### Kind

```mach
pub def Kind: u8
```

### Token

```mach
pub rec Token {
    span: mach.base.source.Span;
    kind: Kind;
}
```

one token of a source

| Field | Type | |
| :--- | :--- | :--- |
| `span` | `mach.base.source.Span` | where the token lies in the source |
| `kind` | `Kind` | what the token is |

### Spelling

```mach
pub rec Spelling {
    text: str;
    kind: Kind;
}
```

a token the source spells with fixed punctuation

## Functions

### make

```mach
pub fun make(kind: Kind, offset: usize, len: usize) Token
```

a token of `kind` covering `len` bytes from `offset`

| Parameter | |
| :--- | :--- |
| `kind` | the token's kind |
| `offset` | byte offset of the token in the source |
| `len` | byte length of the token |
| **returns** | the token |

### spelling_at

```mach
pub fun spelling_at(source: str, pos: usize) opt[Token]
```

the fixed spelling that starts at `pos` in NUL-terminated `source`, the longest one, as a token

### infix_precedence

```mach
pub fun infix_precedence(kind: Kind) u8
```

the binding power of an infix operator token; 0 for every other kind, which
is not an operator (a partition, enumerated by its test)

### is_right_assoc

```mach
pub fun is_right_assoc(kind: Kind) bool
```

whether an infix operator binds right to left, which only assignment does

| Parameter | |
| :--- | :--- |
| `kind` | the operator token's kind |
| **returns** | true for `=`, false for every other kind |

