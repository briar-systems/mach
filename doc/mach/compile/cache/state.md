[mach](../../README.md) / [compile](../README.md) / [cache](README.md) / **state**

# mach.compile.cache.state

what the object cache holds of one project between its phases: the keys' shared inputs, the digests of the
objects the cell's builds wrote and how many modules it restored

the state is a field of the project, worked by mach.compile.cache alone.

Source: [`src/compile/cache/state.mach`](../../../../src/compile/cache/state.mach)

Uses types from [`mach.compile.cache.compiler`](compiler.md), [`mach.compile.cache.objects`](objects.md).

| Type | | |
| :--- | :--- | :--- |
| [`State`](#state) | `rec` | the object cache's state |

| Functions | |
| :--- | :--- |
| [`init`](#init) | the state of a project no load has keyed |
| [`dnit`](#dnit) | release the state |

---

## Types

### State

```mach
pub rec State {
    ready:      bool;
    config:     [32]u8;
    compiler:   mach.compile.cache.compiler.Identity;
    identified: bool;
    owners:     [32]u8;
    unsettled:  bool;
    hits:       u32;
    misses:     u32;
    written:    mach.compile.cache.objects.Store;
    link:       opt[[32]u8];
}
```

the object cache's state

| Field | Type | |
| :--- | :--- | :--- |
| `ready` | `bool` | the modules are keyed and `obj/` is read under those keys, until the next load |
| `config` | `[32]u8` | the configuration digest every key the load built shares |
| `compiler` | `mach.compile.cache.compiler.Identity` | the running compiler's identity, empty until it is asked for and on a host that has none, where no object is restored |
| `identified` | `bool` | the identity was asked for |
| `owners` | `[32]u8` | the digest of who owns each instance the modules share, once the build settled it, all zero where they share none |
| `unsettled` | `bool` | the build compiles something and shares instances, so every module is typed and who owns each shared instance is settled before the restored objects are held to it (compile/cache, owners_settled) |
| `hits` | `u32` | how many objects were restored |
| `misses` | `u32` | how many objects were looked for and not restored |
| `written` | `mach.compile.cache.objects.Store` | the digests of the objects the cell's builds wrote into `obj/` |
| `link` | `opt[[32]u8]` | the digest of the link configuration the build published, which the link's key reads, none before the build publishes one and where the link takes an input found by name, whose file no key covers |

## Functions

### init

```mach
pub fun init(a: *std.allocator.Allocator) State
```

the state of a project no load has keyed

| Parameter | |
| :--- | :--- |
| `a` | the allocator the written digests are held in |
| **returns** | the state, released with `dnit` |

### dnit

```mach
pub fun dnit(st: *State)
```

release the state

| Parameter | |
| :--- | :--- |
| `st` | the state |

