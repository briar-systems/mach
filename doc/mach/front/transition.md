[mach](../README.md) / [front](README.md) / **transition**

# mach.front.transition

the forms of the previous major and the tables that carry a project across them

each form is refused, its diagnostic naming what this major spells. the asm tables are
what `mach migrate` rewrites with, and the next major deletes them

Source: [`src/front/transition.mach`](../../../src/front/transition.mach)

Uses types from [`mach.base.diagnostic.kind`](../base/diagnostic/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Form`](#form) | `def` |  |
| [`Row`](#row) | `rec` | one form |
| [`Operands`](#operands) | `def` |  |
| [`Mnemonic`](#mnemonic) | `rec` | an x86 mnemonic the previous major's masc spelled otherwise, and the one that encodes the same instruction at the width the previous major read it at |
| [`Word`](#word) | `rec` | an x86 operand word the previous major's masc wrote after one of a set of mnemonics, and the words that encode the same operand |

| Functions | |
| :--- | :--- |
| [`row`](#row-1) | the row of `form` |
| [`mnemonic_at`](#mnemonic_at) | the row of renamed mnemonic `i` |
| [`word_at`](#word_at) | the row of renamed operand word `i` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `CONDITION_U8` | `Form` | `0` | a condition of type u8 |
| `U1_AS_U8` | `Form` | `1` | a u1 under arithmetic, a shift, or a bitwise operator beside a wider operand |
| `OPERANDS_KEPT` | `Operands` | `0` | the operands are written as they were |
| `OPERANDS_JOINED` | `Operands` | `1` | a pair `sel, off` is written `sel:off` |
| `MNEMONIC_COUNT` | `usize` | `10` |  |
| `WORD_COUNT` | `usize` | `1` |  |

## Types

### Form

```mach
pub def Form: u8
```

### Row

```mach
pub rec Row {
    refusal: mach.base.diagnostic.kind.Kind;
    message: str;
    note:    str;
}
```

one form

| Field | Type | |
| :--- | :--- | :--- |
| `refusal` | `mach.base.diagnostic.kind.Kind` | the kind it is refused with |
| `message` | `str` | what the diagnostic says |
| `note` | `str` | the replacement it names |

### Operands

```mach
pub def Operands: u8
```

### Mnemonic

```mach
pub rec Mnemonic {
    from:     str;
    to:       str;
    operands: Operands;
}
```

an x86 mnemonic the previous major's masc spelled otherwise, and the one that encodes the
same instruction at the width the previous major read it at

| Field | Type | |
| :--- | :--- | :--- |
| `from` | `str` | the previous spelling, lowercase |
| `to` | `str` | this major's |
| `operands` | `Operands` | what becomes of the operands |

### Word

```mach
pub rec Word {
    after: [2]str;
    from:  str;
    to:    str;
}
```

an x86 operand word the previous major's masc wrote after one of a set of mnemonics, and
the words that encode the same operand

| Field | Type | |
| :--- | :--- | :--- |
| `after` | `[2]str` | the mnemonics it follows, lowercase |
| `from` | `str` | the previous word, lowercase |
| `to` | `str` | this major's words |

## Functions

### row

```mach
pub fun row(form: Form) *Row
```

the row of `form`

### mnemonic_at

```mach
pub fun mnemonic_at(i: usize) *Mnemonic
```

the row of renamed mnemonic `i`

### word_at

```mach
pub fun word_at(i: usize) *Word
```

the row of renamed operand word `i`

