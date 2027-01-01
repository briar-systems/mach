[mach](../README.md) / [target](README.md) / **baseline**

# mach.target.baseline

a target's baseline: the selection of masc's catalog for its instruction set the
target stands on before the extensions it adds, spelled as masc spells one (an
isa string such as `rv32imc` on riscv)

masc reads and spells the selection, closes it over the catalog's implications
and says whether the architecture enters it, so mach states none of the grammar

Source: [`src/target/baseline.mach`](../../../src/target/baseline.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Head`](#head) | `rec` | masc's answer on a selection an `asm` head names |

| Functions | |
| :--- | :--- |
| [`preferred`](#preferred) | the instruction set a new project and a build of one file state for a target that names none, nil to leave it to the system's floor |
| [`spells`](#spells) | whether masc's catalog for mink's architecture `arch` spells a selection, as riscv's isa strings do, so a target of it takes a `baseline` |
| [`entered_by`](#entered_by) | mink's architecture of the first instruction set whose masc catalog reads `spelling` as a selection its architecture enters, nil when none does, as an isa written as the selection it meant names its architecture |
| [`named_at`](#named_at) | the instruction set at `i` that a target spelled `s` names, none past the last: mink's choices first, its host's floor marked as the default and then its family's grammar base and levels for the architecture, then each level of masc's catalog for the architecture that the architecture enters and mink did not name |
| [`extension_at`](#extension_at) | the name at `i` of an extension of masc's catalog for mink's architecture `arch`, as `--ext` and a manifest's `ext` take it, nil past the last and for an architecture masc has no catalog for |
| [`head_read`](#head_read) | whether a head of `spelling` names a selection masc's set for the architecture called `arch` reads, states no execution state past the one that architecture enters at, and is one the architecture enters |

---

## Types

### Head

```mach
pub rec Head {
    refused: str;
    note:    str;
}
```

masc's answer on a selection an `asm` head names

| Field | Type | |
| :--- | :--- | :--- |
| `refused` | `str` | why the head is refused, nil when it is not |
| `note` | `str` | what to write instead, nil for none |

## Functions

### preferred

```mach
pub fun preferred(s: mink.catalog.target.Spec) str
```

the instruction set a new project and a build of one file state for a target that names none, nil
to leave it to the system's floor

### spells

```mach
pub fun spells(arch: *mink.catalog.arch.Arch) bool
```

whether masc's catalog for mink's architecture `arch` spells a selection, as
riscv's isa strings do, so a target of it takes a `baseline`

### entered_by

```mach
pub fun entered_by(a: *std.allocator.Allocator, spelling: str) *mink.catalog.arch.Arch
```

mink's architecture of the first instruction set whose masc catalog reads
`spelling` as a selection its architecture enters, nil when none does, as an
isa written as the selection it meant names its architecture

### named_at

```mach
pub fun named_at(a: *std.allocator.Allocator, s: mink.catalog.target.Spec, i: usize) opt[mink.catalog.target.Choice]
```

the instruction set at `i` that a target spelled `s` names, none past the last: mink's choices
first, its host's floor marked as the default and then its family's grammar base and levels for
the architecture, then each level of masc's catalog for the architecture that the architecture
enters and mink did not name. the list is what `--isa` and a manifest's `isa` take by name, and
a family whose grammar reads an ISA string takes any it spells besides. the list a target offers,
with the floor of one that names no default, is `assembled.isa_at`

### extension_at

```mach
pub fun extension_at(arch: *mink.catalog.arch.Arch, i: usize) str
```

the name at `i` of an extension of masc's catalog for mink's architecture `arch`, as `--ext` and
a manifest's `ext` take it, nil past the last and for an architecture masc has no catalog for

### head_read

```mach
pub fun head_read(a: *std.allocator.Allocator, arch: str, spelling: str) Head
```

whether a head of `spelling` names a selection masc's set for the architecture called
`arch` reads, states no execution state past the one that architecture enters at, and is
one the architecture enters. masc reads the spelling, so mach holds none of its names

