[mach](../README.md) / [compile](README.md) / **backend**

# mach.compile.backend

the back half a build hands its lowered modules to: the target mirl readies once for the
build, on which compile/backend/compile has mirl compile each unit to mink's object in memory,
mink laying an object out in the target's format or reading one back, and mink linking objects
into an image. nothing here starts a process or writes a file between the stages

Source: [`src/compile/backend.mach`](../../../src/compile/backend.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.lower.context`](../lower/context.md), [`mach.target.assembled`](../target/assembled.md), [`mach.target.facts`](../target/facts.md), [`mach.target.resolved`](../target/resolved.md), [`mach.type.query.extent`](../type/query/extent.md).

| Type | | |
| :--- | :--- | :--- |
| [`Back`](#back) | `rec` | the back end a build opens once for its target, which sema and codegen both read |
| [`Laying`](#laying) | `rec` | how the target's link names the output section each input section is laid into, by mink's own layout rules, so a layout the artifact states is held to the sections the link lays out |
| [`Delaying`](#delaying) | `def` | how the target's image loads a library on the first call into it rather than at start |
| [`Plan`](#plan) | `rec` | the layout an artifact states its image, which mink lays out as a linker script would |
| [`Image`](#image) | `rec` | what the build states of the image it links, beyond its kind and format |
| [`Declares`](#declares) | `def` | where the build declares the link name `name`, nil where it declares none, read from `at` |
| [`Declarer`](#declarer) | `rec` | where the build declares a link name: the declaration of an `ext` the objects refer to by it, which a refusal of the name nothing defines points at |
| [`Stated`](#stated) | `rec` | where the build stated each option of the link it hands mink, a location of the source map its diagnostics read, so mink's refusal of an option points there |
| [`Entry`](#entry) | `rec` | a link entry the link reads |
| [`LinkRead`](#linkread) | `rec` | what a link read beyond the objects and the files it was handed by path, and the optional entry it found absent, which a later build that leaves the artifact standing warns of again |
| [`Linked`](#linked) | `rec` | a linked image and what its link read |

| Functions | |
| :--- | :--- |
| [`none`](#none) | a back half that compiles nothing, for a project with no target yet |
| [`init`](#init) | the back half of the resolved target `t` |
| [`merges`](#merges) | whether the objects the back half writes hold merged definitions (mink.model.merged), the copies of one a link keeps one of: false for a format masc writes none in |
| [`unlisted`](#unlisted) | the name of the mirl family that compiles the build when it writes no listing of its objects, none when it writes one |
| [`whole`](#whole) | whether the family that compiles the build takes an artifact's modules whole, as one unit whose one object the link takes, rather than each module apart |
| [`laying_init`](#laying_init) | a laying over the build's target, which lays types out as the back end's own does, drawn from `a` |
| [`dnit`](#dnit) | release what a back half opened and leave it compiling nothing, as none gives |
| [`machine`](#machine) | the machine lowering builds for, refused for a cell no owner assembles yet |
| [`refused_by_mink`](#refused_by_mink) | mink's failure `f` as mach's, after `lead` where it says what mink was doing, nil where mink's own words say it all: what mink does not do is the input's to change, an allocation it was refused is the machine's, in the allocator's words, and every other cause is the compiler's |
| [`input_refused_by_mink`](#input_refused_by_mink) | mink's refusal `f` of the inputs a link or a claim reads as mach's, in mink's words: a fault mink names its own is the compiler's, an allocation it was refused is the machine's, and every other cause is the input's to change |
| [`object_bytes`](#object_bytes) | the bytes of `o` laid out in the format the target's objects are written in, given back with sink.dnit |
| [`read_object`](#read_object) | the object the bytes of the file `file` hold, which owns the bytes, or mink's refusal to read one |
| [`object_bytes_with`](#object_bytes_with) | the bytes of `o` with the section `name` holding the `len` bytes at `data` added, laid out in the format the target's objects are written in; `o` is left as it was |
| [`lays_stack`](#lays_stack) | whether an image of `t` holds its main stack as a section of its own: an ELF or flat image no loader maps, so no loader gives it a stack and no header records one |
| [`stacks_below_base`](#stacks_below_base) | whether an image of `t` lays its main stack out in its own memory below its base, as its format's writer states, so the stack reserve the link is handed is where its data starts |
| [`stack_object`](#stack_object) | an object holding the image's stack, `size` zero-filled bytes in STACK_SECTION, kept by the link whether referenced or not, so a stated stack is always laid out |
| [`refers`](#refers) | whether `o` refers to the symbol `name` and leaves its definition to another object |
| [`section_bytes`](#section_bytes) | the bytes of the first section of `o` named `name`, nil and zero for none |
| [`section_names`](#section_names) | the names of the sections of `o` its producer named, borrowed from the object |
| [`laying`](#laying-1) | the laying of the target's link, none for a format whose link lays out no sections, as a SPIR-V module's gives each id its index, and refused for a format mink links no image of |
| [`laying_dnit`](#laying_dnit) | release a laying's output section names |
| [`laid_name`](#laid_name) | the name of the output section the link lays section `i` of `o` into, valid until the laying names another |
| [`section_count`](#section_count) | how many sections `o` holds |
| [`globals_in`](#globals_in) | the names of the data symbols `o` places in its sections named `name`, the globals they hold and not the marks a format adds, borrowed from the object |
| [`object_dnit`](#object_dnit) | release everything an object owns, mink's refusal to release dropped |
| [`object_emptied`](#object_emptied) | give back everything `o` owns and leave an empty object in its place, which its owner's release gives back again as nothing |
| [`symbol_count`](#symbol_count) | how many symbols `o` holds |
| [`exported`](#exported) | whether symbol `i` of `o` is one the object defines and links outside it |
| [`weakened`](#weakened) | a copy of `o` in which its definition of `name`, when it has a global one, yields to another as a weak definition; none when `o` defines no such symbol |
| [`archive_variant`](#archive_variant) | the variant mink writes a static library of the target's objects in, as its registry states it of the target's format |
| [`c_prefix`](#c_prefix) | the prefix the target's format gives a C symbol's name on its architecture, empty for none, as mink's registry states it |
| [`describes_claims`](#describes_claims) | whether the target's link makes a shared system library from the claim that names it, with no file, as a two-level namespace format does |
| [`delaying`](#delaying-1) | how the target's image loads a library on the first call into it, as mink's link of its format and its architecture state |
| [`takes_modules`](#takes_modules) | whether an import of the target's format names the module its host supplies it from, as a wasm module's does |
| [`symbol_name`](#symbol_name) | the name of symbol `i` of `o` |
| [`link_read_init`](#link_read_init) | an empty record of what a link read |
| [`link_read_dnit`](#link_read_dnit) | release the file names and the absent entry a link read record owns |
| [`link`](#link) | the image of `kind` in the target's format mink links from the `count` requests at `requests`, a library named by name found by mink's search, named `output_path` where its format records a name, its unreferenced sections left out with `gc`, laid out as `image` states, with what the link read |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `OBJECT_EXT` | `str` | `"o"` | the extension mach names the object files of its work directory by, whatever the format: mink reads an object by its bytes, never its name |
| `RECORD_SECTION` | `str` | `".mach.cache"` | the section an object carries mach's cache record in |
| `STACK_SECTION` | `str` | `".stack"` | the section an image no loader maps holds its main stack in, whose top std's entry reads through mink's bound name `__run_stop_.stack` |
| `STACK_ALIGN` | `u64` | `16` | the alignment the laid stack keeps its base and size at, the strictest any target's psABI asks of its stack pointer |
| `DELAYS_NONE` | `Delaying` | `0` | its format loads none so, as an ELF or Mach-O image |
| `DELAYS_NOT_JOINED` | `Delaying` | `1` | its format loads one so, and its architecture's images do not, as an ARM64EC image, which holds the code of an architecture it joins, delay loads no DLL |
| `DELAYS` | `Delaying` | `2` | its image loads one so, as a PE image of a single architecture |

## Types

### Back

```mach
pub rec Back {
    assembled: *mach.target.assembled.Assembled;
    machine:   mach.lower.context.Machine;
    target:    mink.catalog.target.Target;
    formats:   *mink.format.registry.Registry;
    prepared:  *mirl.target.compile.Prepared;
    laying:    *mach.type.query.extent.Laying;
    facts:     mach.target.facts.Facts;
}
```

the back end a build opens once for its target, which sema and codegen both read

| Field | Type | |
| :--- | :--- | :--- |
| `assembled` | `*mach.target.assembled.Assembled` | the target mirl assembled for the resolved target, nil before one is opened |
| `machine` | `mach.lower.context.Machine` | what lowering builds its units for, borrowing `assembled` |
| `target` | `mink.catalog.target.Target` | the target mink resolved, which a link is for |
| `formats` | `*mink.format.registry.Registry` | mink's format registry |
| `prepared` | `*mirl.target.compile.Prepared` | the target mirl made ready for the build, once, which every module's compile reads; on the heap, since it stays put until it is closed. nil before one is opened |
| `laying` | `*mach.type.query.extent.Laying` | what sema lays the build's types out by, over `machine`'s target. nil before one is opened |
| `facts` | `mach.target.facts.Facts` | what a program reads of the target while it compiles |

### Laying

```mach
pub rec Laying {
    rules: *Rules;
    arch:  *mink.catalog.arch.Arch;
    names: Interner;
}
```

how the target's link names the output section each input section is laid into, by mink's
own layout rules, so a layout the artifact states is held to the sections the link lays out

| Field | Type | |
| :--- | :--- | :--- |
| `rules` | `*Rules` | the layout rules of the format the target's images link as |
| `arch` | `*mink.catalog.arch.Arch` | the architecture the link is for |
| `names` | `Interner` | the output section names, owned |

### Delaying

```mach
pub def Delaying: u8
```

how the target's image loads a library on the first call into it rather than at start

### Plan

```mach
pub rec Plan {
    keep:          *str;
    keep_count:    usize;
    sections:      *str;
    section_count: usize;
    regions:       *Area;
    region_count:  usize;
    runs:          *Within;
    run_count:     usize;
    loads:         *Within;
    load_count:    usize;
    offsets:       *Offset;
    offset_count:  usize;
    size:          opt[u64];
    pad:           bool;
}
```

the layout an artifact states its image, which mink lays out as a linker script would

| Field | Type | |
| :--- | :--- | :--- |
| `sections` | `*str` | the output sections placed ahead of the rest, in order |
| `regions` | `*Area` | the memory regions |
| `runs` | `*Within` | the output sections that run in a region |
| `loads` | `*Within` | the output sections whose bytes load in a region other than the one they run in |
| `offsets` | `*Offset` | the output sections placed at an offset, one per `#[at]` offset |
| `size` | `opt[u64]` | the most bytes the image loads from its base, none for no ceiling |
| `pad` | `bool` | a flat image is padded with the fill to exactly its size |

### Image

```mach
pub rec Image {
    base:          opt[u64];
    subsystem:     opt[*mink.catalog.subsystem.Subsystem];
    libdirs:       *str;
    libdir_count:  usize;
    fwdirs:        *str;
    fwdir_count:   usize;
    stack_reserve: opt[u64];
    stack_commit:  opt[u64];
    symbols:       bool;
    headers:       bool;
    unwind:        bool;
    fold:          *mink.link.options.Folding;
    delayed:       *str;
    delayed_count: usize;
    plan:          *Plan;
    stated:        Stated;
    undefined:     Declarer;
}
```

what the build states of the image it links, beyond its kind and format

| Field | Type | |
| :--- | :--- | :--- |
| `base` | `opt[u64]` | the address the image is laid out from, none for the host's |
| `subsystem` | `opt[*mink.catalog.subsystem.Subsystem]` | the PE subsystem the image states, none for the host's |
| `libdirs` | `*str` | the directories a library named by name is searched in ahead of the system's |
| `libdir_count` | `usize` | how many |
| `fwdirs` | `*str` | the directories a framework is searched in, a framework a claim names before it is made from the claim |
| `fwdir_count` | `usize` | how many |
| `stack_reserve` | `opt[u64]` | the main stack's reserve, none for the format's default |
| `stack_commit` | `opt[u64]` | the main stack's commit, none for the format's default |
| `symbols` | `bool` | the image keeps its symbol table |
| `headers` | `bool` | an executable keeps its section header table |
| `unwind` | `bool` | the image keeps its unwind tables |
| `fold` | `*mink.link.options.Folding` | how far the link folds identical code |
| `delayed` | `*str` | the loader names of the libraries the image loads on the first call into one |
| `delayed_count` | `usize` | how many |
| `plan` | `*Plan` | the layout the artifact states, nil where it states none |
| `stated` | `Stated` | where the build stated each option it hands mink |
| `undefined` | `Declarer` | where the build declares a name the link may find nothing defines |

### Declares

```mach
pub def Declares: fun(ptr, str) mach.base.source.Location
```

where the build declares the link name `name`, nil where it declares none, read from `at`

### Declarer

```mach
pub rec Declarer {
    at:       ptr;
    declares: Declares;
}
```

where the build declares a link name: the declaration of an `ext` the objects refer to by it,
which a refusal of the name nothing defines points at

| Field | Type | |
| :--- | :--- | :--- |
| `at` | `ptr` | what `declares` reads, nil for a build that declares no name |
| `declares` | `Declares` | where `at` declares a name |

### Stated

```mach
pub rec Stated {
    kind:          mach.base.source.Location;
    target:        mach.base.source.Location;
    subsystem:     mach.base.source.Location;
    base:          mach.base.source.Location;
    size:          mach.base.source.Location;
    pad:           mach.base.source.Location;
    stack_reserve: mach.base.source.Location;
    stack_commit:  mach.base.source.Location;
    entry:         mach.base.source.Location;
    headers:       mach.base.source.Location;
    sections:      *mach.base.source.Location;
    regions:       *mach.base.source.Location;
    entries:       *Entry;
    entry_count:   usize;
    delayed:       *mach.base.source.Location;
    binder:        mach.base.source.Location;
}
```

where the build stated each option of the link it hands mink, a location of the source map
its diagnostics read, so mink's refusal of an option points there. a nil location where the
option was not written or names no place

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `mach.base.source.Location` | the output kind |
| `target` | `mach.base.source.Location` | the target |
| `subsystem` | `mach.base.source.Location` | the PE subsystem |
| `base` | `mach.base.source.Location` | the image base |
| `size` | `mach.base.source.Location` | the size ceiling |
| `pad` | `mach.base.source.Location` | the pad to the size ceiling |
| `stack_reserve` | `mach.base.source.Location` | the stack's reserve |
| `stack_commit` | `mach.base.source.Location` | the stack's commit |
| `entry` | `mach.base.source.Location` | the artifact's entry, the module the image's entry symbol is reached from |
| `headers` | `mach.base.source.Location` | whether an executable keeps its section header table |
| `sections` | `*mach.base.source.Location` | each section the plan places ahead of the rest, parallel to its sections |
| `regions` | `*mach.base.source.Location` | each memory region, parallel to the plan's regions, which the plan's runs and loads name |
| `entries` | `*Entry` | each link entry the link reads |
| `entry_count` | `usize` | how many `entries` holds |
| `delayed` | `*mach.base.source.Location` | where each delayed library's entry states its `load`, parallel to the image's delayed names |
| `binder` | `mach.base.source.Location` | where the first delayed entry states its `load`, which a link that defines no binder for the delayed libraries is refused at, nil where no entry is delayed |

### Entry

```mach
pub rec Entry {
    loader:  str;
    key:     str;
    at:      mach.base.source.Location;
    always:  bool;
    file:    bool;
    load_at: mach.base.source.Location;
}
```

a link entry the link reads

| Field | Type | |
| :--- | :--- | :--- |
| `loader` | `str` | the library's loader name or path, as the link is handed it |
| `key` | `str` | the entry's key |
| `at` | `mach.base.source.Location` | where the entry is stated |
| `always` | `bool` | the entry has the image load its library whether or not anything imports from it |
| `file` | `bool` | the entry names a file by its path, `loader` |
| `load_at` | `mach.base.source.Location` | where the entry states `load = "delayed"`, nil where it loads at start |

### LinkRead

```mach
pub rec LinkRead {
    files:    Vector[str];
    searched: bool;
    absent:   str;
}
```

what a link read beyond the objects and the files it was handed by path, and the optional
entry it found absent, which a later build that leaves the artifact standing warns of again

| Field | Type | |
| :--- | :--- | :--- |
| `files` | `Vector[str]` | each other file it read and no search found, by its identity, a copy the read owns |
| `searched` | `bool` | it read a file a search found, which no digest of the file's bytes stands for |
| `absent` | `str` | the system's optional entry symbol the link took and nothing defined, so the image is a module of its exports, a copy the read owns, nil for none |

### Linked

```mach
pub rec Linked {
    image: Sink;
    read:  LinkRead;
}
```

a linked image and what its link read

## Functions

### none

```mach
pub fun none() Back
```

a back half that compiles nothing, for a project with no target yet

### init

```mach
pub fun init(a: *std.allocator.Allocator, t: *mach.target.resolved.Target) res[Back, mach.base.fail.Fail]
```

the back half of the resolved target `t`

### merges

```mach
pub fun merges(b: *Back) bool
```

whether the objects the back half writes hold merged definitions (mink.model.merged), the
copies of one a link keeps one of: false for a format masc writes none in

### unlisted

```mach
pub fun unlisted(b: *Back) opt[str]
```

the name of the mirl family that compiles the build when it writes no listing of its objects, none when it writes one

### whole

```mach
pub fun whole(b: *Back) bool
```

whether the family that compiles the build takes an artifact's modules whole, as one unit
whose one object the link takes, rather than each module apart

### laying_init

```mach
pub fun laying_init(a: *std.allocator.Allocator, b: *Back) res[*mach.type.query.extent.Laying, mach.base.fail.Fail]
```

a laying over the build's target, which lays types out as the back end's own does, drawn from `a`

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, b: *Back)
```

release what a back half opened and leave it compiling nothing, as none gives

| Parameter | |
| :--- | :--- |
| `a` | the allocator the back half was opened with |
| `b` | the back half to release |

### machine

```mach
pub fun machine(b: *Back) res[*mach.lower.context.Machine, mach.base.fail.Fail]
```

the machine lowering builds for, refused for a cell no owner assembles yet

### refused_by_mink

```mach
pub fun refused_by_mink(a: *std.allocator.Allocator, lead: str, f: Fail) mach.base.fail.Fail
```

mink's failure `f` as mach's, after `lead` where it says what mink was doing, nil where mink's
own words say it all: what mink does not do is the input's to change, an allocation it was
refused is the machine's, in the allocator's words, and every other cause is the compiler's

### input_refused_by_mink

```mach
pub fun input_refused_by_mink(a: *std.allocator.Allocator, f: Fail) mach.base.fail.Fail
```

mink's refusal `f` of the inputs a link or a claim reads as mach's, in mink's words: a fault
mink names its own is the compiler's, an allocation it was refused is the machine's, and every
other cause is the input's to change

### object_bytes

```mach
pub fun object_bytes(b: *Back, a: *std.allocator.Allocator, o: *Object) res[Sink, mach.base.fail.Fail]
```

the bytes of `o` laid out in the format the target's objects are written in, given back with
sink.dnit

### read_object

```mach
pub fun read_object(b: *Back, a: *std.allocator.Allocator, file: str, bytes: Vector[u8]) res[Object, mach.base.fail.Fail]
```

the object the bytes of the file `file` hold, which owns the bytes, or mink's refusal to read one

### object_bytes_with

```mach
pub fun object_bytes_with(b: *Back, a: *std.allocator.Allocator, o: *Object, name: str, data: *u8, len: usize) res[Sink, mach.base.fail.Fail]
```

the bytes of `o` with the section `name` holding the `len` bytes at `data` added, laid out in
the format the target's objects are written in; `o` is left as it was

### lays_stack

```mach
pub fun lays_stack(t: *mach.target.resolved.Target) bool
```

whether an image of `t` holds its main stack as a section of its own: an ELF or flat image
no loader maps, so no loader gives it a stack and no header records one

### stacks_below_base

```mach
pub fun stacks_below_base(t: *mach.target.resolved.Target) bool
```

whether an image of `t` lays its main stack out in its own memory below its base, as its
format's writer states, so the stack reserve the link is handed is where its data starts

### stack_object

```mach
pub fun stack_object(b: *Back, a: *std.allocator.Allocator, size: u64) res[Object, mach.base.fail.Fail]
```

an object holding the image's stack, `size` zero-filled bytes in STACK_SECTION, kept by the
link whether referenced or not, so a stated stack is always laid out

### refers

```mach
pub fun refers(o: *Object, name: str) bool
```

whether `o` refers to the symbol `name` and leaves its definition to another object

### section_bytes

```mach
pub fun section_bytes(o: *Object, name: str, len: *usize) *u8
```

the bytes of the first section of `o` named `name`, nil and zero for none

### section_names

```mach
pub fun section_names(o: *Object, out: *Vector[View]) err[mach.base.fail.Fail]
```

the names of the sections of `o` its producer named, borrowed from the object

### laying

```mach
pub fun laying(b: *Back, a: *std.allocator.Allocator) res[opt[Laying], mach.base.fail.Fail]
```

the laying of the target's link, none for a format whose link lays out no sections, as a
SPIR-V module's gives each id its index, and refused for a format mink links no image of

### laying_dnit

```mach
pub fun laying_dnit(l: *Laying)
```

release a laying's output section names

| Parameter | |
| :--- | :--- |
| `l` | the laying to release |

### laid_name

```mach
pub fun laid_name(a: *std.allocator.Allocator, l: *Laying, o: *Object, i: usize) res[View, mach.base.fail.Fail]
```

the name of the output section the link lays section `i` of `o` into, valid until the
laying names another

### section_count

```mach
pub fun section_count(o: *Object) usize
```

how many sections `o` holds

### globals_in

```mach
pub fun globals_in(o: *Object, name: View, out: *Vector[View]) err[mach.base.fail.Fail]
```

the names of the data symbols `o` places in its sections named `name`, the globals they
hold and not the marks a format adds, borrowed from the object

### object_dnit

```mach
pub fun object_dnit(o: *Object)
```

release everything an object owns, mink's refusal to release dropped

| Parameter | |
| :--- | :--- |
| `o` | the object to release |

### object_emptied

```mach
pub fun object_emptied(o: *Object)
```

give back everything `o` owns and leave an empty object in its place, which its owner's
release gives back again as nothing

### symbol_count

```mach
pub fun symbol_count(o: *Object) usize
```

how many symbols `o` holds

### exported

```mach
pub fun exported(o: *Object, i: usize) bool
```

whether symbol `i` of `o` is one the object defines and links outside it

### weakened

```mach
pub fun weakened(a: *std.allocator.Allocator, o: *Object, name: str) res[opt[Object], mach.base.fail.Fail]
```

a copy of `o` in which its definition of `name`, when it has a global one, yields to
another as a weak definition; none when `o` defines no such symbol

### archive_variant

```mach
pub fun archive_variant(b: *Back, a: *std.allocator.Allocator) res[*Variant, mach.base.fail.Fail]
```

the variant mink writes a static library of the target's objects in, as its
registry states it of the target's format

### c_prefix

```mach
pub fun c_prefix(b: *Back, a: *std.allocator.Allocator) res[str, mach.base.fail.Fail]
```

the prefix the target's format gives a C symbol's name on its architecture, empty
for none, as mink's registry states it

### describes_claims

```mach
pub fun describes_claims(b: *Back, a: *std.allocator.Allocator) res[bool, mach.base.fail.Fail]
```

whether the target's link makes a shared system library from the claim that names it,
with no file, as a two-level namespace format does

### delaying

```mach
pub fun delaying(b: *Back, a: *std.allocator.Allocator) res[Delaying, mach.base.fail.Fail]
```

how the target's image loads a library on the first call into it, as mink's link of its format
and its architecture state

### takes_modules

```mach
pub fun takes_modules(b: *Back, a: *std.allocator.Allocator) res[bool, mach.base.fail.Fail]
```

whether an import of the target's format names the module its host supplies it from, as
a wasm module's does

### symbol_name

```mach
pub fun symbol_name(o: *Object, i: usize) View
```

the name of symbol `i` of `o`

### link_read_init

```mach
pub fun link_read_init(a: *std.allocator.Allocator) LinkRead
```

an empty record of what a link read

| Parameter | |
| :--- | :--- |
| `a` | the allocator its file names are kept in |
| **returns** | the record, released with link_read_dnit |

### link_read_dnit

```mach
pub fun link_read_dnit(a: *std.allocator.Allocator, r: *LinkRead)
```

release the file names and the absent entry a link read record owns

| Parameter | |
| :--- | :--- |
| `a` | the allocator the record was made with |
| `r` | the record to release |

### link

```mach
pub fun link(b: *Back, a: *std.allocator.Allocator, diags: *mach.base.diagnostic.DiagnosticStore, kind: *mink.catalog.output.Kind, requests: *Request, count: usize, output_path: str, gc: bool, image: *Image, threads: u32) res[Linked, mach.base.fail.Fail]
```

the image of `kind` in the target's format mink links from the `count` requests at `requests`, a library
named by name found by mink's search, named `output_path` where its format records a name, its
unreferenced sections left out with `gc`, laid out as `image` states, with what the link read.
mink's notes go to `diags`: a refused link's are notes of the refusal, which is reported there,
and a finished link's are warnings. its divisible steps run on `threads` threads, `a` shared
between them

