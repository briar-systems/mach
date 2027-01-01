[mach](../../README.md) / [front](../README.md) / [comptime](README.md) / **deep**

# mach.front.comptime.deep

the deep value of a constant: an array, record or case literal with every member evaluated, an
address as the symbol it points into, and a leaf that has no compile-time value kept with its
refusal. a value is a shape and a payload. the shape is everything about it but the data of its
scalar leaves: its kind, its type, a record's field names, an array's element count, a scalar's
value kind and width, and the shapes of its members, each at its offset in the payload. the
payload is the data of its scalar leaves, in member order, each at the width its shape states.
a store holds the shapes and payloads of one module's values: equal shapes are held once, so a
table of records costs one shape per distinct form and its data bytes, and a member's payload
lies inside its aggregate's. a node names a value of a store by its shape and where its payload
starts, and a value names a node of the store of the module with that stable id

Source: [`src/front/comptime/deep.mach`](../../../../src/front/comptime/deep.mach)

Uses types from [`mach.base.diagnostic.kind`](../../base/diagnostic/kind.md), [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.comptime.failure`](failure.md), [`mach.front.comptime.value`](value.md), [`mach.type`](../../type.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.remap`](../../type/remap.md).

| Type | | |
| :--- | :--- | :--- |
| [`NodeKind`](#nodekind) | `def` | what a node of a constant's value is |
| [`Refusal`](#refusal) | `rec` | what reading a leaf with no compile-time value gives, and where that leaf is |
| [`Symbol`](#symbol) | `rec` | the module-level function, `val` or `var` an address points into: its declaration `decl` in the module with stable id `module`, which name it in every module that reads it, and the type `ty` it is declared with, which its declaration in a module that reads it states |
| [`Node`](#node) | `rec` | a value of a store: its shape, and the offset of its payload in the store's bytes |
| [`Shape`](#shape) | `rec` | the form of a value apart from its scalar data |
| [`Member`](#member) | `rec` | a member of an aggregate value |
| [`Store`](#store) | `rec` | the shapes and payloads of one module's constant values |
| [`Projection`](#projection) | `rec` | what projecting a member out of a node found |
| [`Element`](#element) | `rec` | what indexing an array node found |

| Functions | |
| :--- | :--- |
| [`is_none`](#is_none) | whether a node is the node of no value |
| [`same`](#same) | whether two nodes name the same value of one store |
| [`init`](#init) | an empty store, every table drawn from `alloc` |
| [`dnit`](#dnit) | release a deep store; a nil store holds nothing |
| [`copy`](#copy) | an owned copy of `s`, every node naming in it what it names in `s` |
| [`remap`](#remap) | the ids `s` holds rewritten to where a merge put them, every node naming what it named |
| [`shape_at`](#shape_at) | the shape of a node |
| [`node_ref`](#node_ref) | the value a value names: node `node` of the store of the module with stable id `module`, read at type `ty` |
| [`node_of`](#node_of) | the node a value of kind CT_KIND_NODE names |
| [`hint_member`](#hint_member) | the shape member `ord`, named `name`, of a value of shape `hint` has: what a builder expects of the same member of the next value it builds of that form |
| [`scalar_add`](#scalar_add) | the scalar `v` of type `ty`; `hint` is the shape the builder expects it to have, which a column of a table shares from row to row, so it is taken without a lookup when it fits |
| [`refused_add`](#refused_add) | a leaf of type `ty` with no compile-time value, which gives `r` when read |
| [`aggregate_add`](#aggregate_add) | an array or a record or case literal of type `ty` with the members `members[0 .. len]`, each a node of `s`: the case `head` selects, and an array's declared element count |
| [`union_add`](#union_add) | a union literal of type `ty` writing the members `members[0 .. len]`, each a node of `s` |
| [`image_add`](#image_add) | a union of type `ty` read from the bytes of another constant |
| [`linked_add`](#linked_add) | the integer of type `ty` the link fixes: the address node `plus` with `addend` added, less the address node `minus` where there is one, each a node of `s` |
| [`address_add`](#address_add) | the address of `symbol` of type `ty`, then of the place the steps `steps[0 .. len]` reach |
| [`member`](#member-1) | member `ord` of the aggregate or address `n`, which holds more than `ord` members |
| [`member_at`](#member_at) | member `ord` of an array or literal node, checked |
| [`image`](#image) | the bytes of the image `n`, as many as its shape's `size`, valid until the store next grows |
| [`scalar`](#scalar) | the value of the scalar `n` |
| [`refusal_of`](#refusal_of) | the evaluation failure a refused leaf gives |
| [`value`](#value) | the value a scalar node holds, or the refusal a refused one gives; an aggregate has no value of its own, and an address or an integer of addresses has none until the program is linked |
| [`read`](#read) | what reading node `node` of module `module`'s store gives: a scalar's value, a refused leaf's or an address's refusal, or the aggregate itself as a value naming it |
| [`project`](#project) | member `name` of a record, union or case literal: a record's or union's field, or a case literal's payload when `name` is the case it holds |
| [`element`](#element-1) | element `index` of an array node |
| [`refused_within`](#refused_within) | the first leaf under `node` that has no compile-time value, none when every leaf has one |
| [`instances_within`](#instances_within) | the instances of generic functions whose addresses lie under `node`, added to `out` |
| [`numbers_only`](#numbers_only) | whether every leaf under `node` is an integer or a float: no leaf without a compile-time value, no address or integer of addresses, and no string, which points at bytes of its own |
| [`clone`](#clone) | node `node` of `from` with everything under it, added to `to`, which is another store: its shape and those under it, and its payload |
| [`zero_defined`](#zero_defined) | whether `ty` has a zero: every type the type store holds does, an unresolved or error type does not |
| [`zero_node`](#zero_node) | the zero of `ty` in `s`, which a member a literal leaves out holds: a record, union or array with no members, a scalar zero, or a tag's first declared case over the zero of its payload |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NODE_SCALAR` | `NodeKind` | `0` | a value the evaluator holds whole |
| `NODE_ARRAY` | `NodeKind` | `1` | an array literal: its elements, in order |
| `NODE_LITERAL` | `NodeKind` | `2` | a record or case literal: the case its head selects, STR_NIL for a record, then its named fields as written and its positional elements |
| `NODE_REFUSED` | `NodeKind` | `3` | a leaf that has no compile-time value, with the refusal reading it gives |
| `NODE_ADDRESS` | `NodeKind` | `4` | the address of `symbol`, then of the place its members step to: a field, named, or an element, unnamed, each a scalar holding its ordinal at the type it steps into |
| `NODE_LINKED` | `NodeKind` | `5` | an integer the link fixes: its members the address added, a scalar holding the constant added as an i64's bits, and where it has a third the address taken away |
| `NODE_IMAGE` | `NodeKind` | `6` | a union read from the bytes of another constant: its payload is every byte of it, which each of its members reads as its own type |
| `NONE` | `Node` | `Node{...}` | the node of no value |
| `NO_SHAPE` | `u32` | `0xFFFFFFFF` | no shape a builder expects of a value |
| `PROJECT_MEMBER` | `ProjectionKind` | `1` |  |
| `PROJECT_UNSELECTED` | `ProjectionKind` | `2` | a case literal holding another case, `head` |
| `PROJECT_NO_PAYLOAD` | `ProjectionKind` | `3` | a case literal holding the case but no payload for it |
| `PROJECT_OMITTED` | `ProjectionKind` | `4` | a record literal that leaves the field out, which holds its zero |
| `PROJECT_OVERLAID` | `ProjectionKind` | `5` | a union literal that writes another member, or a union read from bytes, whose bytes the member read reinterprets |
| `OVERLAID_MSG` | `str` | `"this union member reads bytes that hold an address or no value of its type, which have no compile-time value"` |  |
| `ELEMENT_MEMBER` | `ElementKind` | `1` |  |
| `ELEMENT_OMITTED` | `ElementKind` | `2` | an index the array declares but its literal leaves out, which holds its zero |
| `ELEMENT_PAST_END` | `ElementKind` | `3` |  |
| `INDEX_PAST_END_MSG` | `str` | `"this index is past the end of the constant it reads"` |  |
| `ZERO_UNKNOWN_MSG` | `str` | `"the zero of this field's type is not known"` |  |
| `SCRATCH_MODULE` | `u32` | `0xFFFFFFFF` | the module index a scratch store of zeros answers to when a node of it is read as a value |
| `INSTANCE_MODULE` | `u32` | `0xFFFFFFFE` | the module index the store of the instance being typed or lowered answers to: the values its body builds belong to the instance, not to any module |

## Types

### NodeKind

```mach
pub def NodeKind: u8
```

what a node of a constant's value is

### Refusal

```mach
pub rec Refusal {
    kind:    mach.front.comptime.failure.EvalFailKind;
    diag:    mach.base.diagnostic.kind.Kind;
    message: mach.base.intern.StrId;
    at:      mach.base.source.Location;
}
```

what reading a leaf with no compile-time value gives, and where that leaf is

### Symbol

```mach
pub rec Symbol {
    module:   u32;
    decl:     u32;
    canon:    mach.base.intern.StrId;
    function: bool;
    ty:       mach.type.kind.TypeId;
    instance: mach.type.kind.TypeId;
}
```

the module-level function, `val` or `var` an address points into: its declaration `decl` in
the module with stable id `module`, which name it in every module that reads it, and the type
`ty` it is declared with, which its declaration in a module that reads it states. `instance` is the
instance of a generic function it names, its signature and type arguments as one type instance, nil
where the declaration is named as it stands

### Node

```mach
pub rec Node {
    shape: u32;
    at:    u32;
}
```

a value of a store: its shape, and the offset of its payload in the store's bytes

### Shape

```mach
pub rec Shape {
    kind:      NodeKind;
    width:     u8;
    signed:    bool;
    refuses:   bool;
    instances: bool;
    overlaid:  bool;
    uniform:   bool;
    ty:        mach.type.kind.TypeId;
    head:      mach.base.intern.StrId;
    first:     u32;
    len:       u32;
    declared:  u32;
    size:      u32;
    hash:      u64;
    value:     mach.front.comptime.value.CTValue;
    refusal:   Refusal;
    symbol:    Symbol;
}
```

the form of a value apart from its scalar data

| Field | Type | |
| :--- | :--- | :--- |
| `width` | `u8` | a scalar's payload is the low `width` bytes of its value's data, the bytes above them filled from its top bit when `signed` and with zero when not |
| `refuses` | `bool` | a refused leaf lies within it |
| `instances` | `bool` | an address of an instance of a generic function lies within it, so code that lowers the value asks for that instance |
| `overlaid` | `bool` | a union literal, whose members share its bytes, so a member it does not write reads the bytes of the one it does |
| `uniform` | `bool` | an array whose members all have the shape `first`, member `i` at `i` times its size; any other aggregate's members are the slots `first .. first + len` |
| `declared` | `u32` | an array's declared element count, of which `len` are held and the rest are zero |
| `size` | `u32` | the bytes of its payload |
| `value` | `mach.front.comptime.value.CTValue` | a scalar's value with its data zero |

### Member

```mach
pub rec Member {
    name: mach.base.intern.StrId;
    node: Node;
}
```

a member of an aggregate value

### Store

```mach
pub rec Store {
    shapes:     std.collections.vector.Vector[Shape];
    slots:      std.collections.vector.Vector[Slot];
    bytes:      std.collections.vector.Vector[u8];
    identities: std.collections.vector.Vector[Identity];
    # the last shape added under each fingerprint, which an equal shape reuses
    known: std.collections.map.Map[u64, u32];
    # the zero of each type built in this store, which every reader of that zero shares
    zeros: std.collections.map.Map[mach.type.kind.TypeId, Node];
}
```

the shapes and payloads of one module's constant values

| Field | Type | |
| :--- | :--- | :--- |
| `shapes` | `std.collections.vector.Vector[Shape]` | every distinct shape, a node's `shape` indexing it |
| `slots` | `std.collections.vector.Vector[Slot]` | the members of every aggregate shape that is not uniform |
| `bytes` | `std.collections.vector.Vector[u8]` | the payloads, a node's `at` indexing it |
| `identities` | `std.collections.vector.Vector[Identity]` | every payload in `bytes` that holds an id, by where it starts |

### Projection

```mach
pub rec Projection {
    kind: ProjectionKind;
    node: Node;
    head: mach.base.intern.StrId;
}
```

what projecting a member out of a node found

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `ProjectionKind` | which PROJECT_ case it is |
| `node` | `Node` | the member's node, set only for PROJECT_MEMBER |
| `head` | `mach.base.intern.StrId` | the case a case literal holds, STR_NIL for a record |

### Element

```mach
pub rec Element {
    kind: ElementKind;
    node: Node;
}
```

what indexing an array node found

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `ElementKind` | which ELEMENT_ case it is |
| `node` | `Node` | the element's node, set only for ELEMENT_MEMBER |

## Functions

### is_none

```mach
pub fun is_none(n: Node) bool
```

whether a node is the node of no value

| Parameter | |
| :--- | :--- |
| `n` | the node |
| **returns** | true for NONE |

### same

```mach
pub fun same(l: Node, r: Node) bool
```

whether two nodes name the same value of one store

| Parameter | |
| :--- | :--- |
| `l` | first node |
| `r` | second node |
| **returns** | true when their shapes and payload offsets are equal |

### init

```mach
pub fun init(alloc: *std.allocator.Allocator) Store
```

an empty store, every table drawn from `alloc`

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator the store grows from until dnit |
| **returns** | the store |

### dnit

```mach
pub fun dnit(s: *Store)
```

release a deep store; a nil store holds nothing

### copy

```mach
pub fun copy(s: *Store, alloc: *std.allocator.Allocator) res[Store, mach.base.fail.Fail]
```

an owned copy of `s`, every node naming in it what it names in `s`

| Parameter | |
| :--- | :--- |
| `s` | the store, which is not written |
| `alloc` | the allocator the copy is held in |
| **returns** | the copy, released with `dnit`, or the refused allocation |

### remap

```mach
pub fun remap(s: *Store, r: *mach.type.remap.Remap) err[mach.base.fail.Fail]
```

the ids `s` holds rewritten to where a merge put them, every node naming what it named

| Parameter | |
| :--- | :--- |
| `s` | the store |
| `r` | where the merged layer's ids landed |
| **returns** | ok, or the refused allocation, after which the store is only released |

### shape_at

```mach
pub fun shape_at(s: *Store, n: Node) *Shape
```

the shape of a node

| Parameter | |
| :--- | :--- |
| `s` | the store that holds the node |
| `n` | the node, which must not be NONE |
| **returns** | a pointer into the store's shapes, valid until the store next grows |

### node_ref

```mach
pub fun node_ref(module: u32, node: Node, ty: u32) mach.front.comptime.value.CTValue
```

the value a value names: node `node` of the store of the module with stable id `module`, read
at type `ty`

### node_of

```mach
pub fun node_of(v: mach.front.comptime.value.CTValue) Node
```

the node a value of kind CT_KIND_NODE names

### hint_member

```mach
pub fun hint_member(s: *Store, hint: u32, ord: u32, name: mach.base.intern.StrId) u32
```

the shape member `ord`, named `name`, of a value of shape `hint` has: what a builder expects of
the same member of the next value it builds of that form. NO_SHAPE when `hint` is none or holds
no such member

### scalar_add

```mach
pub fun scalar_add(s: *Store, ty: mach.type.kind.TypeId, v: mach.front.comptime.value.CTValue, hint: u32) res[Node, mach.base.fail.Fail]
```

the scalar `v` of type `ty`; `hint` is the shape the builder expects it to have, which a column of
a table shares from row to row, so it is taken without a lookup when it fits

### refused_add

```mach
pub fun refused_add(s: *Store, ty: mach.type.kind.TypeId, r: Refusal) res[Node, mach.base.fail.Fail]
```

a leaf of type `ty` with no compile-time value, which gives `r` when read

### aggregate_add

```mach
pub fun aggregate_add(s: *Store, kind: NodeKind, ty: mach.type.kind.TypeId, head: mach.base.intern.StrId, declared: u32, members: *Member, len: u32, hint: u32) res[Node, mach.base.fail.Fail]
```

an array or a record or case literal of type `ty` with the members `members[0 .. len]`, each a
node of `s`: the case `head` selects, and an array's declared element count. `hint` is the shape
the builder expects it to have, taken without a lookup when it fits

### union_add

```mach
pub fun union_add(s: *Store, ty: mach.type.kind.TypeId, members: *Member, len: u32, hint: u32) res[Node, mach.base.fail.Fail]
```

a union literal of type `ty` writing the members `members[0 .. len]`, each a node of `s`

### image_add

```mach
pub fun image_add(s: *Store, ty: mach.type.kind.TypeId, data: *u8, len: u32) res[Node, mach.base.fail.Fail]
```

a union of type `ty` read from the bytes of another constant

| Parameter | |
| :--- | :--- |
| `s` | the store it is added to |
| `ty` | the union's type |
| `data` | its bytes, padding included, which are copied |
| `len` | how many bytes the union holds |
| **returns** | the image node, or the failure of growing the store |

### linked_add

```mach
pub fun linked_add(s: *Store, ty: mach.type.kind.TypeId, plus: Node, addend: Node, minus: opt[Node]) res[Node, mach.base.fail.Fail]
```

the integer of type `ty` the link fixes: the address node `plus` with `addend` added, less the
address node `minus` where there is one, each a node of `s`

### address_add

```mach
pub fun address_add(s: *Store, ty: mach.type.kind.TypeId, symbol: Symbol, steps: *Member, len: u32) res[Node, mach.base.fail.Fail]
```

the address of `symbol` of type `ty`, then of the place the steps `steps[0 .. len]` reach

### member

```mach
pub fun member(s: *Store, n: Node, ord: u32) Member
```

member `ord` of the aggregate or address `n`, which holds more than `ord` members

### member_at

```mach
pub fun member_at(s: *Store, n: Node, ord: u32) opt[Member]
```

member `ord` of an array or literal node, checked

| Parameter | |
| :--- | :--- |
| `s` | the store |
| `n` | the node |
| `ord` | the member's ordinal |
| **returns** | the member, or none when the node is no array or literal or holds no member `ord` |

### image

```mach
pub fun image(s: *Store, n: Node) *u8
```

the bytes of the image `n`, as many as its shape's `size`, valid until the store next grows

### scalar

```mach
pub fun scalar(s: *Store, n: Node) mach.front.comptime.value.CTValue
```

the value of the scalar `n`

### refusal_of

```mach
pub fun refusal_of(itn: *mach.base.intern.Interner, r: Refusal) mach.front.comptime.failure.EvalFail
```

the evaluation failure a refused leaf gives

| Parameter | |
| :--- | :--- |
| `itn` | the interner the refusal's message is an id in |
| `r` | the refusal |
| **returns** | the failure, its message borrowed from the interner |

### value

```mach
pub fun value(s: *Store, itn: *mach.base.intern.Interner, node: Node) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the value a scalar node holds, or the refusal a refused one gives; an aggregate has no
value of its own, and an address or an integer of addresses has none until the program is linked

### read

```mach
pub fun read(s: *Store, itn: *mach.base.intern.Interner, module: u32, node: Node) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

what reading node `node` of module `module`'s store gives: a scalar's value, a refused leaf's
or an address's refusal, or the aggregate itself as a value naming it

### project

```mach
pub fun project(s: *Store, node: Node, name: mach.base.intern.StrId) Projection
```

member `name` of a record, union or case literal: a record's or union's field, or a case literal's
payload when `name` is the case it holds

### element

```mach
pub fun element(s: *Store, node: Node, index: u64) Element
```

element `index` of an array node

### refused_within

```mach
pub fun refused_within(s: *Store, node: Node) opt[Node]
```

the first leaf under `node` that has no compile-time value, none when every leaf has one

### instances_within

```mach
pub fun instances_within(s: *Store, node: Node, out: *std.collections.vector.Vector[Symbol]) err[mach.base.fail.Fail]
```

the instances of generic functions whose addresses lie under `node`, added to `out`. it reads
shapes alone, so a uniform array asks its first element, and one instance may be added twice

| Parameter | |
| :--- | :--- |
| `s` | the store that holds the node |
| `node` | the node |
| `out` | what each instance's symbol is appended to |
| **returns** | the failure of growing `out`, if any |

### numbers_only

```mach
pub fun numbers_only(s: *Store, node: Node) bool
```

whether every leaf under `node` is an integer or a float: no leaf without a compile-time value,
no address or integer of addresses, and no string, which points at bytes of its own. it reads
shapes alone, so a uniform array asks its first element. an image's bytes hold no address either

### clone

```mach
pub fun clone(to: *Store, from: *Store, node: Node) res[Node, mach.base.fail.Fail]
```

node `node` of `from` with everything under it, added to `to`, which is another store: its
shape and those under it, and its payload. the copy recurses as deep as the shape nests, so it
asks for stack before it descends and refuses a value nested deeper (`nesting`), which the node
that asked reports. a failure leaves `to` as it was

### zero_defined

```mach
pub fun zero_defined(types: *mach.type.TypeInterner, ty: mach.type.kind.TypeId) bool
```

whether `ty` has a zero: every type the type store holds does, an unresolved or error type does not

### zero_node

```mach
pub fun zero_node(s: *Store, types: *mach.type.TypeInterner, pointer_width: u32, ty: mach.type.kind.TypeId) res[Node, mach.base.fail.Fail]
```

the zero of `ty` in `s`, which a member a literal leaves out holds: a record, union or array
with no members, a scalar zero, or a tag's first declared case over the zero of its payload.
It is built the first time it is asked for and shared by every later reader, so `s` holds at
most one per distinct type. The tag's field table must be ready, and a tag with no cases is
an internal failure. A failure leaves `s` as it was.

