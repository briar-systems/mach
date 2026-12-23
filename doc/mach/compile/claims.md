[mach](../README.md) / [compile](README.md) / **claims**

# mach.compile.claims

the link claims an object mach emits carries for whoever links it: one per
`[link.*]` requirement of the unit the object is compiled for, its own and
those its dependencies export, each classified as mach's own link classifies it. a
shared system library on a target whose link makes one from its claim is named by
its loader name as written, with the versions the entry states, and provides the
symbols the entry lists and each symbol the object refers to that a `#[library]`
pins to it, each with whether it is a function or a variable. an import module is
named by its name and provides its symbols the same way. any other library or
framework is named with its kind, and a file by its absolute path. mink adds them
as one section every image leaves out, so an archive of the objects carries them
to the link that takes it

Source: [`src/compile/claims.mach`](../../../src/compile/claims.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.project`](project.md), [`mach.manifest.link`](../manifest/link.md).

| Functions | |
| :--- | :--- |
| [`state`](#state) | add to `o` the claims of every link requirement of `p`'s unit, nothing for none |
| [`described`](#described) | whether the link takes the library or framework the requirement `req` names from its claim alone, on a target whose link makes one from its claim: a shared system library, which no file is looked for for, and a framework that states no directory, which the link makes from its claim unless a framework directory the command line gives holds it |
| [`references`](#references) | the hash of every name `o` refers to undefined, ascending and each once, which the pins its claims are stated from are found by |
| [`pins_digest`](#pins_digest) | the digest of every pin the claims of an object are stated from, in the order they were first pinned: a declaration may pin a name in a module the object's own does not import, so no key of the module covers them, and an object stands only while the pins of the names it refers to are those it was built under |
| [`pin`](#pin) | pin every import of `p`'s unit to its library, which each object's claims and the link read: those the declarations of the emitted modules name, then those the link entries list |

---

## Functions

### state

```mach
pub fun state(p: *mach.compile.project.Project, o: *Object) err[mach.base.fail.Fail]
```

add to `o` the claims of every link requirement of `p`'s unit, nothing for none

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `o` | the object |
| **returns** | ok, or the failure |

### described

```mach
pub fun described(req: *mach.manifest.link.LinkRequirement, describes: bool) bool
```

whether the link takes the library or framework the requirement `req` names from its claim
alone, on a target whose link makes one from its claim: a shared system library, which no file
is looked for for, and a framework that states no directory, which the link makes from its
claim unless a framework directory the command line gives holds it

| Parameter | |
| :--- | :--- |
| `req` | the requirement |
| `describes` | the target's link makes a library or framework from its claim |
| **returns** | true when it does |

### references

```mach
pub fun references(p: *mach.compile.project.Project, o: *Object, a: *std.allocator.Allocator, refs: **u64, count: *u32) err[mach.base.fail.Fail]
```

the hash of every name `o` refers to undefined, ascending and each once, which the pins its claims are stated from are
found by. a pin whose name's hash another name shares counts as referred to, both when the object is made and when its
record is read, which costs a rebuild and never keeps a stale object. none when `p`'s unit has no link entry, whose
objects claim nothing

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `o` | the object |
| `a` | the allocator the hashes are held in |
| `refs` | receives them, nil for none |
| `count` | receives how many |
| **returns** | ok, or the allocator's refusal |

### pins_digest

```mach
pub fun pins_digest(p: *mach.compile.project.Project, refs: *u64, count: u32, out: *[32]u8) err[mach.base.fail.Fail]
```

the digest of every pin the claims of an object are stated from, in the order they were first pinned: a
declaration may pin a name in a module the object's own does not import, so no key of the module covers
them, and an object stands only while the pins of the names it refers to are those it was built
under. all zero when `p`'s unit has no link entry, whose objects claim nothing

| Parameter | |
| :--- | :--- |
| `p` | the project, its imports pinned |
| `refs` | the names the object refers to (references) |
| `count` | how many |
| `out` | receives the digest |
| **returns** | ok, or the key's refusal |

### pin

```mach
pub fun pin(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

pin every import of `p`'s unit to its library, which each object's claims and the link read: those
the declarations of the emitted modules name, then those the link entries list. pinning again
changes nothing

| Parameter | |
| :--- | :--- |
| `p` | the project, its declarations' link names registered (declared.gather) |
| **returns** | ok, or the refusal of an import two declarations or two entries give to different libraries |

