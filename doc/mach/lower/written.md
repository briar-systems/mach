[mach](../README.md) / [lower](README.md) / **written**

# mach.lower.written

the language's own spellings of target instructions, which decide the `intrinsic` calls it refuses

mirl states what the ir knows each op of an own set as, in its own terms and with no word of
a language (`mirl.target.capability.Known`): the ir forms the target writes as the op, over
which values, or the part of a module's structure it is. this module holds the other half,
which only the language knows: which constructs write the operation of an ir form, in the
words a diagnostic says, and why an op no form writes is still not available. an `intrinsic`
of an op is refused where a construct writes its operation by emitting the op's form, so each
operation has one spelling, where the op is structure, which the language states by
declaration, and where the op is listed here as not available. the facts stay apart because
mirl serves front ends that are not mach, and mach's constructs are no fact of the ir

Source: [`src/lower/written.mach`](../../../src/lower/written.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Written`](#written) | `rec` | a construct of the language that writes the operation of an ir form over some values |
| [`Unavailable`](#unavailable) | `rec` | an op of a set no ir form writes that the language still has no use of, as one over a type it does not declare |
| [`Refusal`](#refusal) | `tag` | why the language refuses an `intrinsic` of an op |

| Functions | |
| :--- | :--- |
| [`structure_words`](#structure_words) | how the language states a part of a module's structure, which a refusal of an `intrinsic` of it says |
| [`refused`](#refused) | why an `intrinsic` of the op `op` of the set `set` is refused, none where it is not: `s` is the set in the target's catalog, which states what the ir knows the op as |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `WRITTEN_COUNT` | `usize` | `59` | the constructs that write an ir form's operation, the form a target op could also name |
| `WRITTEN` | `[59]Written` | `[59]Written{...}` |  |
| `UNAVAILABLE_COUNT` | `usize` | `21` | the ops not available to an `intrinsic`, each with its reason |
| `UNAVAILABLE` | `[21]Unavailable` | `[21]Unavailable{...}` |  |

## Types

### Written

```mach
pub rec Written {
    form:  Opcode;
    over:  Over;
    words: str;
    emits: bool;
}
```

a construct of the language that writes the operation of an ir form over some values

| Field | Type | |
| :--- | :--- | :--- |
| `form` | `Opcode` | the ir form |
| `over` | `Over` | the values it is over, as mirl's facts name them |
| `words` | `str` | the construct, as a diagnostic names it |
| `emits` | `bool` | whether the construct emits the form itself. one that writes the operation by another instruction, as `>` by a less-than with its operands exchanged, leaves an `intrinsic` of the form the only spelling of the instruction, so it is not refused |

### Unavailable

```mach
pub rec Unavailable {
    set: str;
    op:  str;
    why: str;
}
```

an op of a set no ir form writes that the language still has no use of, as one over a type
it does not declare

| Field | Type | |
| :--- | :--- | :--- |
| `set` | `str` | the instruction set, as a target op names it |
| `op` | `str` | the op |
| `why` | `str` | why it is not available, as a diagnostic says it |

### Refusal

```mach
pub tag Refusal: u8 {
    construct:   str;
    structure:   str;
    unavailable: str;
}
```

why the language refuses an `intrinsic` of an op

| Case | Payload | |
| :--- | :--- | :--- |
| `construct` | `str` | a construct writes the op's operation by its form, in these words |
| `structure` | `str` | the op is a part of a module's structure, which the language states as these words say |
| `unavailable` | `str` | the op is not available, for this reason |

## Functions

### structure_words

```mach
pub fun structure_words(k: mirl.target.capability.Structure) str
```

how the language states a part of a module's structure, which a refusal of an `intrinsic`
of it says

### refused

```mach
pub fun refused(s: *mirl.target.capability.OpSet, set: View, op: View) opt[Refusal]
```

why an `intrinsic` of the op `op` of the set `set` is refused, none where it is not: `s` is
the set in the target's catalog, which states what the ir knows the op as

