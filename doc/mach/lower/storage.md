[mach](../README.md) / [lower](README.md) / **storage**

# mach.lower.storage

storage choices for one expression, never inherited by its children

Source: [`src/lower/storage.mach`](../../../src/lower/storage.mach)

Uses types from [`mach.lower.value`](value.md).

| Type | | |
| :--- | :--- | :--- |
| [`Outcome`](#outcome) | `tag` | where an aggregate result lives |
| [`Request`](#request) | `rec` | the caller offers storage and the expression reports its choice |

| Functions | |
| :--- | :--- |
| [`read`](#read) | request a value with no destination |
| [`offer`](#offer) | offer a destination when it is safe to initialize directly |
| [`take`](#take) | claim compatible storage once for the result of this expression |
| [`borrow`](#borrow) | record an unmarked read from the original place |

---

## Types

### Outcome

```mach
pub tag Outcome: u8 {
    temporary;
    borrowed;
    built;
}
```

where an aggregate result lives

| Case | Payload | |
| :--- | :--- | :--- |
| `temporary` |  | ordinary evaluation |
| `borrowed` |  | the original place remains readable until consumption |
| `built` |  | the expression initialized its destination |

### Request

```mach
pub rec Request {
    borrow:      bool;
    destination: opt[mach.lower.value.Value];
    outcome:     Outcome;
}
```

the caller offers storage and the expression reports its choice

| Field | Type | |
| :--- | :--- | :--- |
| `borrow` | `bool` | the caller can consume the original place directly |
| `destination` | `opt[mach.lower.value.Value]` | fresh storage available to the expression |
| `outcome` | `Outcome` | the choice made by the expression |

## Functions

### read

```mach
pub fun read(borrow: bool) Request
```

request a value with no destination

| Parameter | |
| :--- | :--- |
| `borrow` | whether reading in place is valid |
| **returns** | a fresh request |

### offer

```mach
pub fun offer(req: *Request, slot: mach.lower.value.Value, allowed: bool)
```

offer a destination when it is safe to initialize directly

| Parameter | |
| :--- | :--- |
| `req` | request for this expression |
| `slot` | storage to initialize |
| `allowed` | whether the caller permits direct construction |

### take

```mach
pub fun take(req: *Request, ty: Type) opt[mach.lower.value.Value]
```

claim compatible storage once for the result of this expression

| Parameter | |
| :--- | :--- |
| `req` | request for this expression, nil for ordinary evaluation |
| `ty` | result type |
| **returns** | the destination if claimed |

### borrow

```mach
pub fun borrow(req: *Request) bool
```

record an unmarked read from the original place

| Parameter | |
| :--- | :--- |
| `req` | request for this expression, nil for ordinary evaluation |
| **returns** | whether to use the place directly |

