# Shader interface variables, built-ins and block layout

## Built-ins

`#[gpu.builtin("name")]` on a module variable.

| Name | Type | Access | Stage |
|---|---|---|---|
| `position` | `f32x4` | write | vertex |
| `point_size` | `f32` | write | vertex |
| `vertex_index`, `instance_index` | `u32` | read | vertex |
| `frag_coord` | `f32x4` | read | fragment |
| `frag_depth` | `f32` | write | fragment |
| `global_invocation`, `local_invocation`, `workgroup_id`, `num_workgroups` | `u32x3` | read | compute |
| `local_invocation_index` | `u32` | read | compute |
| `subgroup_size`, `subgroup_invocation` | `u32` | read | every (SPIR-V 1.3+) |
| `subgroup_id`, `num_subgroups` | `u32` | read | compute (SPIR-V 1.3+) |

Integer built-ins also take `i32`/`i32x3`. An unknown name is `attribute.argument`. A wrong type, or a use from another stage (directly or through a call), is `spirv.interface`.

### `gpu.depth(mode)`

A fragment stage that reaches `frag_depth` replaces the depth. `gpu.depth` promises which way it moves, so the device keeps its early depth test. `"greater"`: never less than the rasterized depth. `"less"`: never greater. `"unchanged"`: equal.

```mach
#[gpu.builtin("frag_depth")] var depth: f32;
#[gpu.builtin("frag_coord")] var coord: f32x4;

#[gpu.stage("fragment")]
#[gpu.depth("less")]
fun march() {
    depth = coord[2] * 0.5;
}
```

It needs a fragment stage on the same function (`attribute.requires`), and another mode is `attribute.argument`. The promise is not checked, and breaking it makes the depth test undefined.

## Block layout

- A block has mach's natural layout with explicit member offsets. A vector aligns to 2x its lane for 2 lanes, 4x for 3 or 4.
- Storage and push blocks follow std430-shaped rules, so `[8]f32` is fine.
- Uniform blocks follow std140-shaped rules under `vulkan1.0` and `1.1`, where any array of elements narrower than 16 bytes is `spirv.interface`. Under `1.2`, `1.3` and no `env` they follow the storage rules.
- From `vulkan1.1` (relaxed layout) a vector may sit at any multiple of its lane size that stays within one 16-byte line.
- `rec { a: f32; b: f32; c: f32; d: f32x2; }` puts `d` at 12, which std430 refuses. Pad it, or declare `facts = ["scalarBlockLayout"]` in the target.
- `#[packed]` on a block is `attribute.conflict`.

## Storage, push, spec, shared and run-time arrays

```mach
# wrong: #[gpu.storage(1, 0, "readonly", "writeonly")] var other: Field; -> attribute.argument

rec Field { values: [256]u32; }
rec Log   { count: u32; items: []u32; }     # []T: last field of a gpu.storage block only
rec Push  { scale: u32; }

#[gpu.storage(0, 0, "readonly")]  var src: Field;
#[gpu.storage(0, 1, "writeonly")] var dst: Field;
#[gpu.storage(0, 2, "coherent")]  var log: Log;
#[gpu.push] var push: Push;
#[gpu.spec(1)] var flip: u32 = 0;           # no boolean spec constant: a flag is a u32
#[gpu.shared]                               # zero at stage start
var tile: [64]u32;
# wrong: var tile: [64]u32 = [64]u32{}; -> attribute.conflict
# wrong: val tile: [64]u32 = [64]u32{}; -> attribute.misplaced
#[gpu.builtin("local_invocation")] var lid: u32x3;

#[intrinsic("spirv", "core", "OpControlBarrier")]
fun barrier(execution: u32, memory: u32, semantics: u32);
# the member operand is the index of the []T field
#[intrinsic("spirv", "core", "OpArrayLength")]
fun length(of: *Log, member: u32) u32;
#[intrinsic("spirv", "core", "OpAtomicIAdd")]
fun bump(p: *u32, scope: u32, semantics: u32, v: u32) u32;

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    val i: u32 = lid[0];
    tile[i] = src.values[i] * push.scale;
    barrier(2, 2, 0x108);
    val v: u32 = tile[(i + flip) % 64];
    dst.values[i] = v;
    # wrong: src.values[i] = v; -> assign.readonly_storage
    # wrong: push.scale = v; -> assign.readonly_storage
    # wrong: dst.values[i] = dst.values[0]; -> read.writeonly_storage
    val slot: u32 = bump(?log.count, 1, 0x48, 1);
    # wrong: val slot: u32 = bump(?src.values[0], 1, 0x48, 1); -> spirv.readonly_store
    if (slot < length(?log, 1)) {
        log.items[slot] = v;
    }
}
```

| Qualifier | Meaning | Violation |
|---|---|---|
| `"readonly"` | nothing writes it (`NonWritable`) | store: `assign.readonly_storage`. A writing atomic: `spirv.readonly_store` |
| `"writeonly"` | nothing reads it (`NonReadable`) | read: `read.writeonly_storage`. A load through its address: `spirv.writeonly_load` |
| `"coherent"` | writes are visible across workgroups | none. Combines with either |

- `"readonly"` with `"writeonly"`, or an unknown qualifier, is `attribute.argument`.
- Storing a whole element or taking an address is no read. Writing one lane of a vector reads the vector, so in a writeonly binding store it whole.
- An unwritten buffer is emitted `NonWritable` anyway. `"readonly"` makes an accidental write, which would quietly require `vertexPipelineStoresAndAtomics`, an error.
- A push block is read-only. An entry point uses at most one (`spirv.interface`), and different stages may each use their own.

### `gpu.shared`

- Under `vulkan1.3` the consumer zeroes it, otherwise the compiler emits a zeroing prologue and barrier.
- Reached from a vertex or fragment stage it is `spirv.interface`.

### `gpu.spec`

- Scalar integer or float only (`attribute.misplaced`). The optimizer never folds it.
- Two spec vars with one id in a module are `spirv.interface`.
- On a CPU target it is an ordinary global.

### Run-time arrays `[]T`

| Misuse | Key |
|---|---|
| not the last field, a local or parameter, behind `*[]T` | `array.runtime.place` |
| the record used as a value: copied, assigned whole, passed, `$size_of`, stepped `p[1]` | `array.runtime.value` |
| bound by anything but `gpu.storage` | `array.runtime.binding` |
| used on a CPU target | `array.runtime.target` |

Indexes into `[]T` are never bounds-checked. `[0]T` is not a run-time array.

## `gpu.coherent` on a record

The `"coherent"` qualifier reaches only its own binding. For memory reached through a physical pointer, put the attribute on the record type.

```mach
rec Inner { flag: u32; }

#[gpu.coherent]
rec Table { slots: [64]u32; inner: Inner; }

rec Jobs { table: *Table; }
#[gpu.storage(0, 0, "readonly")] var jobs: Jobs;
#[gpu.builtin("global_invocation")] var gid: u32x3;

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    val i: u32    = gid[0] % 64;
    val t: *Table = jobs.table;     # physical pointer read from the buffer
    t.slots[i]   = i;               # a write to the Table, not to `jobs`
    t.inner.flag = t.slots[0];      # coherent: the path goes through Table
}
```

- Every load and store whose path goes through a `Table` is coherent: members, indexes, lanes, whole copies, and records without the attribute nested in it.
- A pointer to a member leaves that behind: through `?t.inner` an access is coherent only if `Inner` carries the attribute too, and through `?t.slots` never.
- It orders nothing, so racing writers still need atomics. It takes no arguments, is `attribute.misplaced` on anything but a `rec`, and does nothing on CPU targets.
