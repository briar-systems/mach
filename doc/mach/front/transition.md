[mach](../README.md) / [front](README.md) / **transition**

# mach.front.transition

the tables that carry a project from the previous major to this one: what `mach migrate`
rewrites with. the next major deletes them

Source: [`src/front/transition.mach`](../../../src/front/transition.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Operands`](#operands) | `def` | what a renamed mnemonic's operands become |
| [`Mnemonic`](#mnemonic) | `rec` | an x86 mnemonic the previous major's masc spelled otherwise, and the one that encodes the same instruction at the width the previous major read it at |
| [`Word`](#word) | `rec` | an x86 operand word the previous major's masc wrote after one of a set of mnemonics, and the words that encode the same operand |

| Functions | |
| :--- | :--- |
| [`mnemonic_at`](#mnemonic_at) | the row of renamed mnemonic `i` |
| [`word_at`](#word_at) | the row of renamed operand word `i` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `OPERANDS_KEPT` | `Operands` | `0` | the operands are written as they were |
| `OPERANDS_FAR` | `Operands` | `1` | a far target: a pair `sel, off` is written `sel:off`, and a pointer in memory states `far` and the size of its offset, which the previous major took from the code width |
| `MNEMONIC_COUNT` | `usize` | `10` | how many mnemonics were renamed |
| `WORD_COUNT` | `usize` | `1` | how many operand words were renamed |

## Types

### Operands

```mach
pub def Operands: u8
```

what a renamed mnemonic's operands become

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

