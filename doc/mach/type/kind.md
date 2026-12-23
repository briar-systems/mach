[mach](../README.md) / [type](README.md) / **kind**

# mach.type.kind

type ids and the kinds of type the type table holds

a `TypeId` is a type's index in the type table, with two reserved values for no type and the
error type. a new kind is appended after the last, the catalog of `mach.type.prim` decides
which kinds are primitive, and `TYPE_KIND_COUNT` bounds them.

Source: [`src/type/kind.mach`](../../../src/type/kind.mach)

| Type | | |
| :--- | :--- | :--- |
| [`TypeId`](#typeid) | `def` | the identity of one type in the type table |
| [`TypeKind`](#typekind) | `def` |  |

| Functions | |
| :--- | :--- |
| [`id`](#id) | the type id of a table index |
| [`index`](#index) | the table index a type id names |
| [`same`](#same) | whether two type ids name the same type |
| [`is_nil`](#is_nil) | whether `t` is the reserved id for no type |
| [`is_error`](#is_error) | whether `t` is the reserved id of the error type |
| [`is_arrayed`](#is_arrayed) | whether a type of kind `k` is an array of any sort, a fixed, an open or a run-time one, which mach.type.arrayed gives the element type of |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TYPE_NIL` | `TypeId` | `0xFFFFFFFF` |  |
| `TYPE_ERROR` | `TypeId` | `0xFFFFFFFE` |  |
| `TABLE_INDEX_TEXT` | `str` | `"type table index out of bounds"` | an index the type table issued no longer names a slot: a defect, never an input fault |
| `TYPE_U8` | `TypeKind` | `0` |  |
| `TYPE_U16` | `TypeKind` | `1` |  |
| `TYPE_U32` | `TypeKind` | `2` |  |
| `TYPE_U64` | `TypeKind` | `3` |  |
| `TYPE_I8` | `TypeKind` | `4` |  |
| `TYPE_I16` | `TypeKind` | `5` |  |
| `TYPE_I32` | `TypeKind` | `6` |  |
| `TYPE_I64` | `TypeKind` | `7` |  |
| `TYPE_F32` | `TypeKind` | `8` |  |
| `TYPE_F64` | `TypeKind` | `9` |  |
| `TYPE_PTR` | `TypeKind` | `10` |  |
| `TYPE_POINTER` | `TypeKind` | `11` |  |
| `TYPE_ARRAY` | `TypeKind` | `12` |  |
| `TYPE_FUN` | `TypeKind` | `13` |  |
| `TYPE_REC` | `TypeKind` | `14` |  |
| `TYPE_UNI` | `TypeKind` | `15` |  |
| `TYPE_GENERIC_PARAM` | `TypeKind` | `16` |  |
| `TYPE_INSTANCE` | `TypeKind` | `17` |  |
| `TYPE_PACK` | `TypeKind` | `18` |  |
| `TYPE_SECRET` | `TypeKind` | `19` |  |
| `TYPE_VECTOR` | `TypeKind` | `20` |  |
| `TYPE_HANDLE` | `TypeKind` | `21` |  |
| `TYPE_ABI` | `TypeKind` | `22` |  |
| `TYPE_TAG` | `TypeKind` | `23` |  |
| `TYPE_CASE_SELECTOR` | `TypeKind` | `24` |  |
| `TYPE_U128` | `TypeKind` | `25` | the 128-bit integers are appended kinds: the catalog, never the numbering, decides what is primitive |
| `TYPE_I128` | `TypeKind` | `26` |  |
| `TYPE_F16` | `TypeKind` | `27` | IEEE binary16, appended like the 128-bit integers |
| `TYPE_U256` | `TypeKind` | `28` | the 256 and 512-bit integers and the 1-bit u1, appended like the 128-bit integers |
| `TYPE_I256` | `TypeKind` | `29` |  |
| `TYPE_U512` | `TypeKind` | `30` |  |
| `TYPE_I512` | `TypeKind` | `31` |  |
| `TYPE_U1` | `TypeKind` | `32` |  |
| `TYPE_RUNTIME_ARRAY` | `TypeKind` | `33` | an array whose element count the program sets at run time, `[]T`, appended like the 128-bit integers |
| `TYPE_BF16` | `TypeKind` | `34` | bfloat16, appended like the 128-bit integers |
| `TYPE_OPEN_ARRAY` | `TypeKind` | `35` | an array whose length is known only once a type parameter is, `[$size_of(T)]u8` in a generic's field or signature, appended like the 128-bit integers |
| `TYPE_FORMULA` | `TypeKind` | `36` | the expression an open array's length is, over the types it measures |
| `TYPE_KIND_COUNT` | `u32` | `TYPE_FORMULA::u32 + 1` | one past the last kind, so an appended kind takes over this reference |

## Types

### TypeId

```mach
pub def TypeId: u32
```

the identity of one type in the type table

### TypeKind

```mach
pub def TypeKind: u8
```

## Functions

### id

```mach
pub fun id(index: u32) TypeId
```

the type id of a table index

| Parameter | |
| :--- | :--- |
| `index` | the index in the type table |
| **returns** | the id naming it |

### index

```mach
pub fun index(t: TypeId) u32
```

the table index a type id names

| Parameter | |
| :--- | :--- |
| `t` | the id |
| **returns** | its index in the type table |

### same

```mach
pub fun same(left: TypeId, right: TypeId) bool
```

whether two type ids name the same type

| Parameter | |
| :--- | :--- |
| `left` | one id |
| `right` | the other id |
| **returns** | true when they are equal |

### is_nil

```mach
pub fun is_nil(t: TypeId) bool
```

whether `t` is the reserved id for no type

| Parameter | |
| :--- | :--- |
| `t` | the id |
| **returns** | true for TYPE_NIL |

### is_error

```mach
pub fun is_error(t: TypeId) bool
```

whether `t` is the reserved id of the error type

| Parameter | |
| :--- | :--- |
| `t` | the id |
| **returns** | true for TYPE_ERROR |

### is_arrayed

```mach
#[inline("always")]
pub fun is_arrayed(k: TypeKind) bool
```

whether a type of kind `k` is an array of any sort, a fixed, an open or a run-time one, which
mach.type.arrayed gives the element type of

