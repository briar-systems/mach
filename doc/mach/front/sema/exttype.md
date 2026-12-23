[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **exttype**

# mach.front.sema.exttype

the types an `ext fun` takes and returns

a foreign function is called by the target's C convention, so each parameter and the result must
be a type C has: an integer of up to 64 bits, or 128 where the convention states one, a float, of
16 bits where C has one there, a pointer, a function, a vector, an `#[abi_type]`, or a record or
union of those. a tag has no C meaning, nor has an integer wider than the convention states or a
16-bit float where C has none, and C passes no array by value, so each is refused at the
declaration. an array is a C member of a record, so it is refused only as the parameter or result
itself. a `^` around any of these changes nothing C sees, so a secret type is judged as its base is

Source: [`src/front/sema/exttype.mach`](../../../../src/front/sema/exttype.mach)

Uses types from [`mach.front.ast.decl`](../ast/decl.md), [`mach.front.sema.context`](context.md).

| Functions | |
| :--- | :--- |
| [`check`](#check) | reports each parameter and the result of the `ext fun` `d` whose type has no C meaning |

---

## Functions

### check

```mach
pub fun check(sc: *mach.front.sema.context.SemaContext, d: *mach.front.ast.decl.Decl)
```

reports each parameter and the result of the `ext fun` `d` whose type has no C meaning

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `d` | the `ext fun` |

