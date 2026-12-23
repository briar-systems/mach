[mach](../../README.md) / [front](../README.md) / [comptime](README.md) / **overlay**

# mach.front.comptime.overlay

a union constant's member it does not write, read through the bytes the member it does write
lays down: little-endian at the offsets the build's layout gives, as lowering lays the global
out, with padding and every byte past the written member zero

Source: [`src/front/comptime/overlay.mach`](../../../../src/front/comptime/overlay.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.front.comptime.deep`](deep.md), [`mach.session.stores`](../../session/stores.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.query.extent`](../../type/query/extent.md).

| Functions | |
| :--- | :--- |
| [`read`](#read) | member type `ty` of the union literal `node` of `store`, read from the bytes the literal writes |

---

## Functions

### read

```mach
pub fun read(store: *mach.front.comptime.deep.Store, node: mach.front.comptime.deep.Node, ty: mach.type.kind.TypeId, to: *mach.front.comptime.deep.Store, s: *mach.session.stores.Stores,
    laying: *mach.type.query.extent.Laying) res[opt[mach.front.comptime.deep.Node], mach.base.fail.Fail]
```

member type `ty` of the union literal `node` of `store`, read from the bytes the literal writes

| Parameter | |
| :--- | :--- |
| `store` | the store the union literal is a node of |
| `node` | the union literal |
| `ty` | the type of the member read |
| `to` | the store its value is built in, which may be `store` |
| `s` | the stores holding the type store |
| `laying` | what the build lays its types out by, nil where it opened no target |
| **returns** | the member's node in `to`, none when a byte it reads holds an address or a leaf with no compile-time value, or reads as no value of its type, such as a tag code no case has |

