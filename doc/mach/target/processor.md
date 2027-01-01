[mach](../README.md) / [target](README.md) / **processor**

# mach.target.processor

what the processor this compiler runs on has, in the names of masc's catalog

std asks the processor, or the system that answers for it, and masc says what each name
implies and which levels there are. nothing here decides what a build selects: a target
states that, and `--native` adds what is read here to it.

Source: [`src/target/processor.mach`](../../../src/target/processor.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Processor`](#processor) | `rec` | the processor's extensions |

| Functions | |
| :--- | :--- |
| [`read`](#read) | ask the processor |
| [`past`](#past) | the names of what the processor has past a selection |
| [`past_level`](#past_level) | the names of what the processor has past its level and the system's floor, as `past` gives them |

---

## Types

### Processor

```mach
pub rec Processor {
    held:    Selected;
    floor:   Selected;
    level:   *masc.core.extension.Level;
    partial: bool;
}
```

the processor's extensions

| Field | Type | |
| :--- | :--- | :--- |
| `held` | `Selected` | what a program may use: the floor of the system, and each extension the processor has with everything it implies |
| `floor` | `Selected` | the floor alone |
| `level` | `*masc.core.extension.Level` | the highest level of the catalog the processor is known to hold, nil for none |
| `partial` | `bool` | whether the system leaves some of it unanswered, so that the processor may have more than `held` and a higher level |

## Functions

### read

```mach
pub fun read(floor: *Selected) opt[Processor]
```

ask the processor

| Parameter | |
| :--- | :--- |
| `floor` | the closed selection every processor the system runs on has |
| **returns** | what it has, or none where the system has no way to ask |

### past

```mach
pub fun past(a: *std.allocator.Allocator, p: *Processor, than: *Selected) res[Vector[str], std.allocator.Error]
```

the names of what the processor has past a selection

| Parameter | |
| :--- | :--- |
| `a` | holds the vector, whose names are the catalog's own |
| `p` | the processor |
| `than` | the selection, of the same catalog |
| **returns** | the names in the catalog's order, or the allocator's refusal |

### past_level

```mach
pub fun past_level(a: *std.allocator.Allocator, p: *Processor) res[Vector[str], std.allocator.Error]
```

the names of what the processor has past its level and the system's floor, as `past` gives them

