[mach](../README.md) / [manifest](README.md) / **domain**

# mach.manifest.domain

the values a manifest key admits where it is edited, read from what states them

a domain is a function of the place a key is edited in: the whole manifest as it stands and
the table the key belongs to. a target's `abi` reads that table's `arch`, `sys` and `env`
against mink's catalog, an artifact's `targets` the targets the manifest declares, a
profile's `passes` mirl's pass rows. each domain derives its choices from the table its
parser reads, and never keeps a list of its own. a domain is closed when nothing outside its
choices is admitted, and open when its choices are suggestions or it cannot know them, as a
dependency's `version` cannot without the network.

Source: [`src/manifest/domain.mach`](../../../src/manifest/domain.mach)

Uses types from [`mach.base.fail`](../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Place`](#place) | `rec` | where a key is edited |
| [`Choice`](#choice) | `rec` | one value a key admits |
| [`Domain`](#domain) | `rec` | the values a key admits at a place |
| [`Of`](#of) | `def` | what a key's row names to answer its domain: the choices the key admits at `place`, appended to `out`, which arrives open and empty |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an open domain with no choices, its storage held by `a` |
| [`admits`](#admits) | whether a domain admits `value`: any value of an open domain, else one of its choices |
| [`offers`](#offers) | whether a domain offers a value among its choices, open or closed |
| [`target_sys`](#target_sys) | a target's `sys`: every system mink's catalog spells a target of |
| [`target_arch`](#target_arch) | a target's `arch`: every architecture the table's `sys` runs, or every one the catalog spells while the table names no system |
| [`target_abi`](#target_abi) | a target's `abi`: the calling conventions of its system and architecture under its environment |
| [`target_env`](#target_env) | a target's `env`: the environments its system runs its architecture under |
| [`target_code_model`](#target_code_model) | a target's `code_model`: the models its host offers under its environment and convention |
| [`target_format`](#target_format) | a target's `of`: the object formats its system writes |
| [`target_facts`](#target_facts) | a target's `facts`: the optional facts its host offers, as mink's catalog lists them for the host its system, architecture, environment and convention select |
| [`declared_targets`](#declared_targets) | an artifact's or a family's `targets`: `*` for every declared target, and each one by name |
| [`declared_links`](#declared_links) | an artifact's or a family's `link`: the `[link.<name>]` tables the manifest declares |
| [`declared_needs`](#declared_needs) | an artifact's `need`: the artifacts and steps the manifest declares, as `artifact.<name>` and `step.<name>` |
| [`declared_steps`](#declared_steps) | a step's `need`: the steps the manifest declares, as `step.<name>` |
| [`simd`](#simd) | a profile's `simd`: the modes the profile decoder reads |
| [`fold`](#fold) | a profile's `fold`: the folding modes mink's link takes |
| [`passes`](#passes) | the keys of a profile's `passes`: the optimization passes mirl schedules |
| [`warnings`](#warnings) | a profile's `allow`: every warning key a profile can silence |
| [`kind`](#kind) | an artifact's `kind`: what mink's output catalog spells a product as |
| [`linkage`](#linkage) | an artifact's or a family's `linkage`: the linkages mink's output catalog names an executable by, the default marked where every target the table builds for defaults to the same one |
| [`relaxations`](#relaxations) | a profile's `relax`: the departures from exact semantics mirl's relaxation table lists |
| [`subsystem`](#subsystem) | an artifact's `subsystem`: the PE subsystems mink's catalog holds, the console the default |
| [`boolean`](#boolean) | a boolean key: false and true |
| [`link_systems`](#link_systems) | a link entry's `sys`: `*`, then every system the catalog spells |
| [`link_arches`](#link_arches) | a link entry's `arch`: `*`, then every architecture the catalog spells |
| [`link_abis`](#link_abis) | a link entry's `abi`: `*`, then every calling convention of a target the catalog spells |
| [`link_kind`](#link_kind) | a link entry's `kind`: what a system library named by a bare name must be, shared the default |
| [`link_include`](#link_include) | a link entry's `include`: always the default, or only while a live import references it |
| [`link_load`](#link_load) | a link entry's `load`: eager the default, or on the first call into the DLL |
| [`region_access`](#region_access) | a region's `access`: each set of the letters r, w and x in their usual order |
| [`source_entries`](#source_entries) | an artifact's or a family's `entry`: every Mach source file under the project's source directory, as a path beneath it |

---

## Types

### Place

```mach
pub rec Place {
    root:    str;
    doc:     *toml.value.Table;
    table:   *toml.value.Table;
    section: str;
    name:    str;
}
```

where a key is edited

| Field | Type | |
| :--- | :--- | :--- |
| `root` | `str` | the project directory, which a domain over the project's files reads |
| `doc` | `*toml.value.Table` | the whole manifest as it stands, which a domain over other tables reads |
| `table` | `*toml.value.Table` | the table the key belongs to, nil while the manifest does not write it |
| `section` | `str` | the root key the table is under, such as "target", "" for the document root |
| `name` | `str` | the entry the table is under `section`, "" for a section such as `[project]` |

### Choice

```mach
pub rec Choice {
    name:    str;
    default: bool;
}
```

one value a key admits

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the value as a manifest writes it, borrowed from the domain's source, the place's document or the domain's allocator |
| `default` | `bool` | the key takes it when the manifest leaves the key out |

### Domain

```mach
pub rec Domain {
    closed:  bool;
    choices: Vector[Choice];
}
```

the values a key admits at a place. a key of an array of strings admits each element from the
choices, and a key of a table of booleans each key of the table

| Field | Type | |
| :--- | :--- | :--- |
| `closed` | `bool` | nothing but a choice is admitted; open, the choices are suggestions or unknown |
| `choices` | `Vector[Choice]` | the choices, in the order their source lists them |

### Of

```mach
pub def Of: fun(*Place, *Domain) err[mach.base.fail.Fail]
```

what a key's row names to answer its domain: the choices the key admits at `place`, appended
to `out`, which arrives open and empty. a domain that cannot read what it depends on, such as
a target's `abi` before its `arch` is written, leaves `out` open and empty

## Functions

### init

```mach
pub fun init(a: *std.allocator.Allocator) Domain
```

an open domain with no choices, its storage held by `a`

### admits

```mach
pub fun admits(d: *Domain, value: str) bool
```

whether a domain admits `value`: any value of an open domain, else one of its choices

### offers

```mach
pub fun offers(d: *Domain, value: str) bool
```

whether a domain offers a value among its choices, open or closed

### target_sys

```mach
pub fun target_sys(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a target's `sys`: every system mink's catalog spells a target of

### target_arch

```mach
pub fun target_arch(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a target's `arch`: every architecture the table's `sys` runs, or every one the catalog spells
while the table names no system

### target_abi

```mach
pub fun target_abi(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a target's `abi`: the calling conventions of its system and architecture under its environment

### target_env

```mach
pub fun target_env(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a target's `env`: the environments its system runs its architecture under

### target_code_model

```mach
pub fun target_code_model(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a target's `code_model`: the models its host offers under its environment and convention

### target_format

```mach
pub fun target_format(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a target's `of`: the object formats its system writes

### target_facts

```mach
pub fun target_facts(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a target's `facts`: the optional facts its host offers, as mink's catalog lists them for the
host its system, architecture, environment and convention select. open and empty until
those resolve

### declared_targets

```mach
pub fun declared_targets(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

an artifact's or a family's `targets`: `*` for every declared target, and each one by name

### declared_links

```mach
pub fun declared_links(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

an artifact's or a family's `link`: the `[link.<name>]` tables the manifest declares

### declared_needs

```mach
pub fun declared_needs(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

an artifact's `need`: the artifacts and steps the manifest declares, as `artifact.<name>` and
`step.<name>`. open, since an entry may select by a glob

### declared_steps

```mach
pub fun declared_steps(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a step's `need`: the steps the manifest declares, as `step.<name>`. open, since an entry may
select by a glob

### simd

```mach
pub fun simd(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a profile's `simd`: the modes the profile decoder reads

### fold

```mach
pub fun fold(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a profile's `fold`: the folding modes mink's link takes

### passes

```mach
pub fun passes(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

the keys of a profile's `passes`: the optimization passes mirl schedules

### warnings

```mach
pub fun warnings(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a profile's `allow`: every warning key a profile can silence. open, since an entry may name a
family of keys

### kind

```mach
pub fun kind(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

an artifact's `kind`: what mink's output catalog spells a product as

### linkage

```mach
pub fun linkage(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

an artifact's or a family's `linkage`: the linkages mink's output catalog names an executable
by, the default marked where every target the table builds for defaults to the same one

### relaxations

```mach
pub fun relaxations(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a profile's `relax`: the departures from exact semantics mirl's relaxation table lists

### subsystem

```mach
pub fun subsystem(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

an artifact's `subsystem`: the PE subsystems mink's catalog holds, the console the default

### boolean

```mach
pub fun boolean(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a boolean key: false and true

### link_systems

```mach
pub fun link_systems(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a link entry's `sys`: `*`, then every system the catalog spells

### link_arches

```mach
pub fun link_arches(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a link entry's `arch`: `*`, then every architecture the catalog spells

### link_abis

```mach
pub fun link_abis(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a link entry's `abi`: `*`, then every calling convention of a target the catalog spells

### link_kind

```mach
pub fun link_kind(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a link entry's `kind`: what a system library named by a bare name must be, shared the default

### link_include

```mach
pub fun link_include(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a link entry's `include`: always the default, or only while a live import references it

### link_load

```mach
pub fun link_load(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a link entry's `load`: eager the default, or on the first call into the DLL

### region_access

```mach
pub fun region_access(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

a region's `access`: each set of the letters r, w and x in their usual order. open, since the
letters may be written in any order

### source_entries

```mach
pub fun source_entries(p: *Place, d: *Domain) err[mach.base.fail.Fail]
```

an artifact's or a family's `entry`: every Mach source file under the project's source
directory, as a path beneath it. open, since the file may be one not yet written

