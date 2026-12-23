[mach](../README.md) / [front](README.md) / **arms**

# mach.front.arms

the arms of statement `$if` chains a name is bound in, where name resolution cannot tell which
arm the build takes

a `$if` is no block: a name its taken arm binds stands in the block around the chain, and an arm
not taken binds nothing. where only type checking or an instance decides the chain, name
resolution binds every arm that may be taken and records here which arm each name came from. a use
after the chain then has a binding for each arm that may bind it, and the typing frame that
decided the chain picks among them (see mach.front.sema.binding).

Source: [`src/front/arms.mach`](../../../src/front/arms.mach)

Uses types from [`mach.base.fail`](../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`ArmId`](#armid) | `def` | an arm's slot in the table of a module's arms |
| [`Arm`](#arm) | `rec` | one arm of a chain that name resolution could not decide |
| [`Relation`](#relation) | `def` | what standing in one arm says about another |

| Functions | |
| :--- | :--- |
| [`add`](#add) | add an arm to the table `arms` |
| [`per_instance`](#per_instance) | whether instances of one function may differ in taking arm `id`, false for ARM_NIL |
| [`relation`](#relation-1) | what code standing in arm `at` knows of arm `other` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `ARM_NIL` | `ArmId` | `0xFFFFFFFF` | no arm: what stands in it is there however the chains are decided |
| `RELATION_HOLDS` | `Relation` | `0` | the other arm is taken wherever this one is |
| `RELATION_EXCLUDED` | `Relation` | `1` | the two are arms of one chain, so never both taken |
| `RELATION_OPEN` | `Relation` | `2` | the other arm may be taken or not |

## Types

### ArmId

```mach
pub def ArmId: u32
```

an arm's slot in the table of a module's arms

### Arm

```mach
pub rec Arm {
    parent:       ArmId;
    chain:        u32;
    branch:       u32;
    per_instance: bool;
}
```

one arm of a chain that name resolution could not decide

| Field | Type | |
| :--- | :--- | :--- |
| `parent` | `ArmId` | the arm the chain itself stands in, ARM_NIL for none |
| `chain` | `u32` | the chain's first arm, in the tree's comptime branch table |
| `branch` | `u32` | this arm, in the same table |
| `per_instance` | `bool` | a comptime parameter or a pack's count decides the chain or one around it, so two instances of the function may take different arms |

### Relation

```mach
pub def Relation: u8
```

what standing in one arm says about another

## Functions

### add

```mach
pub fun add(arms: *std.collections.vector.Vector[Arm], arm: Arm) res[ArmId, mach.base.fail.Fail]
```

add an arm to the table `arms`

| Parameter | |
| :--- | :--- |
| `arms` | the module's arms |
| `arm` | the arm |
| **returns** | its id, or the allocator's refusal |

### per_instance

```mach
pub fun per_instance(arms: *std.collections.vector.Vector[Arm], id: ArmId) bool
```

whether instances of one function may differ in taking arm `id`, false for ARM_NIL

### relation

```mach
pub fun relation(arms: *std.collections.vector.Vector[Arm], other: ArmId, at: ArmId) Relation
```

what code standing in arm `at` knows of arm `other`

| Parameter | |
| :--- | :--- |
| `arms` | the module's arms |
| `other` | the arm asked about, ARM_NIL for code in none |
| `at` | the arm the asking code stands in, ARM_NIL for none |
| **returns** | RELATION_HOLDS when `other` is `at` or stands around it, RELATION_EXCLUDED when a chain around both separates them, else RELATION_OPEN |

