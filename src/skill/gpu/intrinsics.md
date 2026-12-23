# SPIR-V instructions through #[intrinsic]

`#[intrinsic("spirv", set, name)]` on a bodyless `fun` makes every call that instruction, inline. The sets are `"core"` (`Op*` names) and `"GLSL.std.450"` (`Sqrt`, `Normalize`, `FMix`, `Length`, `SMin`, `UClamp`, ...). `dot` is core `OpDot`. The `mach-shader` library already declares most.

## Declaring one

- The parameters are the operands in order and the return type is the result type. No result, no return type.
- The parameter count is checked at the declaration, called or not (`op.operand_count`).
- Typed instructions are also checked there (`op.signature`): result and operands match the first operand's type, signedness matches the name (`UMin` over `i32` is refused), and vector or scalar shape is fixed (`Length` returns a scalar). A structure result is a `rec` (`FrexpStruct` gives `rec { m: f32; e: i32; }`).
- A truth result (`OpIsNan`, `OpAny`, `OpGroupNonUniformElect`) is an integer or integer vector holding 1 or 0. `bool` (`u1`) also works.
- A pointer operand (`Frexp`'s out, atomics) takes its storage class from the argument, and a store through it writes that binding.
- On another target the declaration is inert, so a called bodyless one is undefined at link. A body makes it portable: CPU targets run the body, SPIR-V the instruction.
- The target `"mirl"` names a compiler operation every target lowers (`popcnt`, `clz`, `fsqrt`, ...), not only GPUs.

Refused at each call with `op.unknown`, whose message names what to write instead (an uncalled declaration builds):

- operator, cast, access, load, store and call instructions (`OpIAdd`, `OpFMul`, `OpIEqual`, `OpBitcast`, `OpConvert*`, `OpAccessChain`, `OpLoad`, `OpFunctionCall`, ...)
- types, constants, decorations, control flow (`OpBranch`, `OpPhi`, `OpReturn`, ...) and entry points
- matrix instructions (`OpTranspose`, `OpMatrixTimesVector`, `Determinant`, `MatrixInverse`), `OpUndef`, untyped pointers, `OpCopyLogical`. Write matrix maths over vectors or cooperative matrices

Allowed, since no construct writes them: `OpSelect`, `OpAll`, `OpAny`, `OpBitCount`, `OpVectorShuffle`, `OpIsNan`, `OpLogical*`, `OpFOrdGreaterThan`, `OpIAddCarry`, `OpCopyObject`, derivatives (`OpDPdx`, `OpFwidth`).

## Discarding a fragment

```mach
#[intrinsic("spirv", "core", "OpTerminateInvocation")]
fun discard();

#[gpu.input(0)]  var alpha:  f32;
#[gpu.output(0)] var colour: f32x4;

#[gpu.stage("fragment")]
fun main() {
    if (alpha < 0.5) {
        discard();
    }
    colour = f32x4{1.0, 1.0, 1.0, alpha};
}
```

| Instruction | Effect | Needs |
|---|---|---|
| `OpTerminateInvocation` | ends the invocation and the block, so code after it is not compiled | below `vulkan1.3`, `SPV_KHR_terminate_invocation` in `ext` (`spirv.capability`) |
| `OpKill` | the same shape | nothing, any `env` |
| `OpDemoteToHelperInvocation` | keeps running for its neighbours' derivatives | `vulkan1.3` |

## Barriers and atomics

```mach
rec Counter { n: u32; hits: [64]u32; }
#[gpu.storage(0, 0)] var counter: Counter;
#[gpu.builtin("local_invocation_index")] var lane: u32;

#[intrinsic("spirv", "core", "OpAtomicIAdd")]
fun atomic_add(p: *u32, scope: u32, semantics: u32, v: u32) u32;
#[intrinsic("spirv", "core", "OpControlBarrier")]
fun barrier(execution: u32, memory: u32, semantics: u32);

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    var mine: u32 = 0;
    val slot: u32 = atomic_add(?counter.n, 1, 0x48, 1);    # device scope, acq-rel | uniform memory
    # wrong: val slot: u32 = atomic_add(?mine, 1, 0x48, 1); -> spirv.capability
    # wrong: val slot: u32 = atomic_add(?counter.n, 1, lane, 1); -> op.operand_not_constant
    # wrong: val slot: u32 = atomic_add(?counter.n, 1, 0x10, 1); -> op.operand_value
    barrier(2, 2, 0x108);                                  # workgroup, workgroup, acq-rel | workgroup memory
    counter.hits[lane] = slot + mine;
}
```

- Scopes: 1 Device, 2 Workgroup, 3 Subgroup, 4 Invocation, 5 QueueFamily (Vulkan memory model only). `Device` under that model, which `vulkan1.3` selects, needs `VulkanMemoryModelDeviceScope`.
- Semantics bits: 0x2 Acquire, 0x4 Release, 0x8 AcquireRelease, 0x40 UniformMemory, 0x100 WorkgroupMemory, 0x800 ImageMemory. The Vulkan memory model adds 0x2000 MakeAvailable, 0x4000 MakeVisible, 0x8000 Volatile. SequentiallyConsistent (0x10) is refused.
- Scope and semantics are constants.
- Atomics work on storage buffers, `gpu.shared`, physical-pointer memory and image texels (`OpImageTexelPointer`), not on locals or plain module vars. 32-bit integer ones are core, 64-bit ones need `Int64Atomics`, float add, min and max need `AtomicFloat32AddEXT` and its kin.
- A `"readonly"` binding admits only an atomic load, a `"writeonly"` one only a store.
- A control barrier must be reached in uniform control flow, which is not checked.

## Subgroups

`OpGroupNonUniform*` instructions take scope 3 first and need SPIR-V 1.3 (`vulkan1.1` up, else `spirv.capability`). `Elect` needs nothing more, every other family its `ext` entry, named like the family (`GroupNonUniformArithmetic`, `...Ballot`, `...Vote`, `...Clustered`, `...Shuffle`, `...ShuffleRelative`, `...Quad`). Arithmetic ones then take a `GroupOperation`: 0 Reduce, 1 InclusiveScan, 2 ExclusiveScan, 3 ClusteredReduce followed by a constant power-of-two cluster size.

```mach
#[intrinsic("spirv", "core", "OpGroupNonUniformIAdd")]
fun subgroup_add(scope: u32, operation: u32, v: u32) u32;

rec Totals { v: [64]u32; }
#[gpu.storage(0, 0)] var totals: Totals;
#[gpu.builtin("local_invocation_index")] var lane: u32;

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    totals.v[lane] = subgroup_add(3, 0, lane);
}
```
