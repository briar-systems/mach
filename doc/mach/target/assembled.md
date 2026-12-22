[mach](../README.md) / [target](README.md) / **assembled**

# mach.target.assembled

the target mirl assembles from a resolved target

mirl assembles a target from the target mink resolved, masc's check of its baseline and
the output kind under build, reading no text, and opens the build the target's added
extensions select over it. the tuple of the target's parts names the modules built for it

Source: [`src/target/assembled.mach`](../../../src/target/assembled.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.target.resolved`](resolved.md).

| Type | | |
| :--- | :--- | :--- |
| [`Assembled`](#assembled) | `rec` | the target mirl assembled for a resolved target and the build basis its added extensions opened, which lowering lays types out under and compilation adds the added names to |

| Functions | |
| :--- | :--- |
| [`tuple_of`](#tuple_of) | the tuple a resolved target names its owners' parts by |
| [`carried`](#carried) | whether a target spelled `s` can be built for: mirl carries its architecture under a calling convention one of its hosts accepts |
| [`isa_at`](#isa_at) | the instruction set at `i` that a target spelled `s` offers, none past the last: the ones it names (`baseline.named_at`), led for a target that names no default by its floor, marked as the default |
| [`lists`](#lists) | whether the mirl family that serves targets of mink's architecture `arch` writes masc's listing of the objects it makes, which `--emit asm` reads |
| [`handle_kind`](#handle_kind) | the row mirl's catalog states for the handles an architecture's targets mint under the name `kind`, as `spirv.image` |
| [`assemble`](#assemble) | the target mirl assembles for `t`, with the build its added extensions select opened |
| [`added`](#added) | the names the target adds over its baseline |
| [`basis_of`](#basis_of) | the build basis the added extensions opened, none for a target that states no baseline |
| [`dnit`](#dnit) | give back an assembled target, its basis and its record |

---

## Types

### Assembled

```mach
pub rec Assembled {
    tuple:      Tuple;
    target:     mirl.target.record.Target;
    basis:      mirl.target.basis.Basis;
    based:      bool;
    names:      *str;
    count:      usize;
    facts:      *str;
    fact_count: usize;
}
```

the target mirl assembled for a resolved target and the build basis its added
extensions opened, which lowering lays types out under and compilation adds the
added names to

| Field | Type | |
| :--- | :--- | :--- |
| `tuple` | `Tuple` | the five parts the target was assembled from, which name its modules |
| `names` | `*str` | the names of masc's catalog the target adds over its baseline, a copy the assembly owns |
| `count` | `usize` | how many |
| `facts` | `*str` | the facts the target declares, a copy the assembly owns, which the target's mink resolution in `target` borrows |
| `fact_count` | `usize` | how many |

## Functions

### tuple_of

```mach
pub fun tuple_of(t: *mach.target.resolved.Target) Tuple
```

the tuple a resolved target names its owners' parts by

### carried

```mach
pub fun carried(a: *std.allocator.Allocator, s: mink.catalog.target.Spec) bool
```

whether a target spelled `s` can be built for: mirl carries its architecture under a calling
convention one of its hosts accepts. mink's catalog spells rows for another reason too, an
architecture or convention mirl has no machine for, and a target naming one assembles to none.
each environment and convention the hosts accept is resolved and assembled with no baseline,
so only the machine and the convention are judged: a refusal past them (a baseline or code
model the target states) leaves the row buildable

| Parameter | |
| :--- | :--- |
| `a` | scratch for each assembly, given back before it answers |
| `s` | the system and architecture |

### isa_at

```mach
pub fun isa_at(a: *std.allocator.Allocator, s: mink.catalog.target.Spec, i: usize) opt[mink.catalog.target.Choice]
```

the instruction set at `i` that a target spelled `s` offers, none past the last: the ones it
names (`baseline.named_at`), led for a target that names no default by its floor, marked as
the default. the floor is an instruction set the target's default convention accepts, so the
list's default always builds, though such a target must still state one

### lists

```mach
pub fun lists(arch: *mink.catalog.arch.Arch) bool
```

whether the mirl family that serves targets of mink's architecture `arch` writes masc's listing
of the objects it makes, which `--emit asm` reads. the architecture's machine decides the family,
so no target of it need assemble. false where mirl has no machine for it or no one family serves
it, as no target of it is built

### handle_kind

```mach
pub fun handle_kind(arch: str, kind: str) opt[*mirl.target.capability.Minted]
```

the row mirl's catalog states for the handles an architecture's targets mint under the name `kind`,
as `spirv.image`. the architecture's machine states it, so no target of it need be selected

| Parameter | |
| :--- | :--- |
| `arch` | the architecture, as a `#[handle]` names it |
| `kind` | the kind's name, qualified by the architecture |
| **returns** | its row, none where mirl has no machine for the architecture or mints no such kind |

### assemble

```mach
pub fun assemble(a: *std.allocator.Allocator, t: *mach.target.resolved.Target) res[*Assembled, mach.base.fail.Fail]
```

the target mirl assembles for `t`, with the build its added extensions select
opened. given back by dnit

### added

```mach
pub fun added(x: *Assembled) Slice[str]
```

the names the target adds over its baseline

### basis_of

```mach
pub fun basis_of(x: *Assembled) opt[*mirl.target.basis.Basis]
```

the build basis the added extensions opened, none for a target that states no baseline

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, x: *Assembled)
```

give back an assembled target, its basis and its record

| Parameter | |
| :--- | :--- |
| `a` | the allocator `assemble` was given |
| `x` | the assembled target, freed here |

