[mach](../README.md) / [manifest](README.md) / **profile**

# mach.manifest.profile

the decoding of the `[profile.<name>]` tables, the rule of at most one default, and the
relaxations and passes a profile may name, as mirl states them

Source: [`src/manifest/profile.mach`](../../../src/manifest/profile.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md).

| Functions | |
| :--- | :--- |
| [`default_validate`](#default_validate) | more than one `default = true` profile is refused, pointing at the first `default` value and naming the others as related |
| [`profile_set`](#profile_set) | every key of a profile the table `sub` holds, decoded over `pf`: `optimize`, `debug`, `linker_relax`, `symbols`, `sections`, `unwind`, `relax`, `simd`, `fold`, `checks` and `allow` |
| [`parse_profiles`](#parse_profiles) | the `[profile.*]` tables; the schema check admits no manifest without one |
| [`profiles_check`](#profiles_check) | every profile's keys name what a build can hold, so a profile is refused where it is written whichever profile is selected: none names a relaxation mirl has no option for, or a pass that is no optimization pass of mirl's |
| [`passes_of`](#passes_of) | the passes a profile's `passes` table turns on or off, as mirl's setting numbers them, the setting off otherwise |
| [`floats_of`](#floats_of) | the float relaxations a profile's `relax` list names, as mirl's relaxation table reads them, refused where a name it holds no row for, or a repeated one, is written |

---

## Functions

### default_validate

```mach
pub fun default_validate(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, m: *Manifest) err[mach.base.fail.Fail]
```

more than one `default = true` profile is refused, pointing at the first
`default` value and naming the others as related

### profile_set

```mach
pub fun profile_set(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, sub: *toml.value.Table, lead: str, pf: *ProfileDef) err[mach.base.fail.Fail]
```

every key of a profile the table `sub` holds, decoded over `pf`: `optimize`, `debug`,
`linker_relax`, `symbols`, `sections`, `unwind`, `relax`, `simd`, `fold`, `checks` and `allow`. a key `sub` does not hold leaves `pf` as it is,
and `default`, which picks the profile a build selects, is read by the caller

| Parameter | |
| :--- | :--- |
| `alloc` | owns a refusal's text and the lists it decodes |
| `itn` | receives the strings |
| `sub` | the table |
| `lead` | the table's label in mach.toml, nil for a `--set` value |
| `pf` | the profile |
| **returns** | ok, or the refusal of a value its key does not take, or a refused allocation |

### parse_profiles

```mach
pub fun parse_profiles(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, t: *toml.value.Table, m: *Manifest) err[mach.base.fail.Fail]
```

the `[profile.*]` tables; the schema check admits no manifest without one

### profiles_check

```mach
pub fun profiles_check(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, m: *Manifest) err[mach.base.fail.Fail]
```

every profile's keys name what a build can hold, so a profile is refused where
it is written whichever profile is selected: none names a relaxation mirl has no
option for, or a pass that is no optimization pass of mirl's

| Parameter | |
| :--- | :--- |
| `a` | owns a refusal's text |
| `itn` | holds the manifest's names |
| `m` | the manifest, decoded |
| **returns** | ok, or the first refusal |

### passes_of

```mach
pub fun passes_of(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, c: *PassChoices) res[Optimise, mach.base.fail.Fail]
```

the passes a profile's `passes` table turns on or off, as mirl's setting numbers them, the setting off
otherwise. a key that names no optimization pass is refused where it is written, with the names it may give

### floats_of

```mach
pub fun floats_of(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, named: str, names: *NameList) res[mirl.pass.relaxation.Relaxations, mach.base.fail.Fail]
```

the float relaxations a profile's `relax` list names, as mirl's relaxation table reads
them, refused where a name it holds no row for, or a repeated one, is written

