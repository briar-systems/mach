# Mach GPU and shaders

A shader is ordinary Mach built for a `spirv` target into a SPIR-V module. Stages are functions marked `#[gpu.stage]`, and everything a stage reads or writes is a module-level variable carrying one `gpu.` role attribute. There are no shader keywords, no built-in maths functions and no `layout(...)` qualifiers.

## Rules first

**A stage takes no parameters and returns nothing.** Inputs and outputs are module-level variables. Its entry-point name is the function's own bare name.
```mach fragment
#[gpu.stage("compute")] fun main() {}
# wrong: #[gpu.stage("compute")] fun main(x: u32) {} -> spirv.stage_signature
# wrong: #[gpu.stage("geometry")] -> attribute.argument
```
The stages are `"vertex"`, `"fragment"` and `"compute"`. No other stage exists.

**Every GPU attribute is dotted.** The v6 spellings are refused, and the message names the replacement (`mach migrate` rewrites them).
```mach fragment
#[gpu.input(0)] var colour: f32x4;
# wrong: #[input(0)] var colour: f32x4; -> attribute.unknown
# wrong: #[op("spirv", "GLSL.std.450", "Sqrt")] -> attribute.unknown
```

**Uniform, storage and push blocks are a `rec`, even for one value.** Wrap a scalar in a one-field record.
```mach fragment
rec Gain { v: f32; }
#[gpu.uniform(0, 0)] var gain: Gain;
# wrong: #[gpu.uniform(0, 0)] var gain: f32; -> attribute.misplaced
# wrong: #[gpu.push(0, 0)] var params: Params; -> attribute.arity
```
`gpu.push` takes no arguments, because a push block has no set or binding.

**`sqrt`, `sin`, `dot`, `normalize` and `mix` are not built in.** Import them from the mach-shader library, or declare one with `#[intrinsic]` (see "Intrinsics"). An instruction an operator already writes is never an intrinsic, and a call of one is refused (the declaration alone builds).
```mach fragment
#[intrinsic("spirv", "GLSL.std.450", "Sqrt")]
fun sqrt(x: f32) f32;
# wrong: add(x, 1) where #[intrinsic("spirv", "core", "OpIAdd")] fun add(a: u32, b: u32) u32; -> op.unknown
```

**Built-ins have fixed types and stages.** `global_invocation` is `u32x3` (or `i32x3`), not `uint`, and a fragment stage cannot reach it, even through a function it calls.
```mach fragment
#[gpu.builtin("global_invocation")] var gid: u32x3;
# wrong: #[gpu.builtin("global_invocation")] var gid: u32; -> spirv.interface
```

**A compute stage has no outputs.** It writes `gpu.storage` buffers.
```mach fragment
# wrong: #[gpu.output(0)] var o: f32x4; written by a compute stage -> spirv.interface
```

**No recursion.** SPIR-V has no call stack, so a function that a stage reaches and that reaches itself is refused. Write a loop.
```mach fragment
# wrong: fun spin(n: u32) u32 { ret spin(n + 1); } -> spirv.recursion
```

**Textures and samplers are handles bound at module level.** Such a handle is never a local, a field, or an array element, so there are no descriptor arrays. Pass the binding itself, or a pointer to it.
```mach fragment
colour = sample(albedo, uv);
# wrong: val s: Sampler2D = albedo; -> handle.storage
# wrong: #[gpu.sampler(0, 0)] var albedo: [4]Sampler2D; -> handle.storage
```

**A specialization constant is a `var` with an initializer, and it is never comptime.** It cannot be an array length or a comptime operand. Storing to it or taking its address is refused.
```mach fragment
#[gpu.spec(0)] var tile: u32 = 64;
# wrong: #[gpu.spec(0)] val tile: u32 = 64; -> attribute.misplaced
# wrong: #[gpu.spec(0)] var tile: u32; -> attribute.requires
# wrong: tile = 32; -> assign.readonly_storage
# wrong: var a: [tile]u32; -> array.length_not_const
```

**The compiler never repacks a block.** A block keeps mach's own layout. Where that breaks the layout rules of the block's class (std140 or std430), the build is refused, not silently padded. Pad the record yourself.

**`mach check` does not run the SPIR-V rules.** `spirv.*` and `op.*` refusals (stage signature, recursion, capability, built-in stage and type, intrinsic typing) come only from `mach build`. The attribute, role and assignment refusals do appear in `mach check`. Build a shader before trusting it, then run `spirv-val --target-env <env>` on the `.spv`.

**Run-time checks cannot be on for a shader target.** SPIR-V has no trap that ends execution, so `checks = true`, `--checks` or `--set checks=true` is refused with `target.unsupported_op`. A profile that leaves `checks` out builds.
```toml
# wrong: checks = true in a profile a shader target builds under -> target.unsupported_op
```

**64-bit, f16 and 8/16-bit types in shared memory need device features.** These are named in the target's `ext`. Without the feature, the build is refused with `spirv.capability`, naming it.
```mach fragment
rec Out { v: f64; }   # needs ext = ["Float64"] on the target
# wrong: an f64 a stage reaches, with no Float64 in ext -> spirv.capability
```

## Project setup

```toml
[target.linux-x86_64]
arch = "x86_64"
sys  = "linux"
abi  = "sysv64"

[target.gpu]
arch = "spirv"
sys  = "vulkan"
abi  = "shader"
env  = "vulkan1.3"
# ext = ["Float64", "Int64"]   # optional device features the consumer enables

[artifact.roots]
kind    = "module"
entry   = "shader/roots.mach"
out     = "{project.work}/shader/roots{artifact.suffix}"
targets = ["gpu"]

[artifact.app]
kind    = "bin"
entry   = "bin/main.mach"
out     = "{project.work}/bin/app{artifact.suffix}"
targets = ["linux-x86_64"]
need    = ["artifact.roots"]
```

- A shader artifact's `kind` is `"module"`. Its entry, and every module the entry reaches (dependencies and generic instances included), compiles into one SPIR-V module. `{artifact.suffix}` is `.spv`.
- The module holds only what its stages reach. A function, binding or value that no stage reaches emits nothing and needs no capability.
- A `module` with no stage is refused with `link.input_invalid` ("a module that names its own entry points holds none"). A module may hold several stages.
- `kind = "object"` makes a library module instead. It keeps `Linkage` and exports every non-entry function, and no Vulkan consumer takes it as it is. `static`, `shared` and `bin` are refused for a spirv target.
- A `bin` beside a shader must list its machine targets by name. With `targets = ["*"]`, building `-t gpu` refuses it with `artifact.kind_unsupported`.
- A project that declares only GPU targets has no host target, so every command needs `-t gpu`. Otherwise it fails with `selection.no_host_target`.
- `mach test` on a shader target builds the module, runs no test, and exits 1 with `target.not_runnable`.

| `env` | SPIR-V | Adds to the bound |
|---|---|---|
| `vulkan1.0` | 1.0 | Vulkan 1.0 set, GLSL450 memory model only |
| `vulkan1.1` | 1.3 | subgroup ops, 16-bit storage, variable pointers |
| `vulkan1.2` | 1.5 | 8-bit storage, descriptor indexing, Vulkan memory model, physical pointers |
| `vulkan1.3` | 1.6 | demote to helper, integer dot product. Selects `VulkanMemoryModel`, `PhysicalStorageBufferAddresses` and zero-initialised workgroup memory |
| absent | 1.6 | no bound: everything `vulkan1.3` selects plus every optional device feature |

Optional device features go in `ext`, each named by its SPIR-V capability:

| Feature | `ext` name |
|---|---|
| `u64`/`i64`, `f64`, `f16`, 8- and 16-bit arithmetic | `Int64`, `Float64`, `Float16`, `Int8`, `Int16` |
| a cooperative matrix of `bf16` | `BFloat16CooperativeMatrixKHR` and `SPV_KHR_bfloat16` |
| 8- and 16-bit scalars in a storage buffer | `StorageBuffer8BitAccess`, `StorageBuffer16BitAccess` |
| 8- and 16-bit scalars in a uniform block | `UniformAndStorageBuffer8BitAccess`, `UniformAndStorageBuffer16BitAccess` |
| 8- and 16-bit scalars in a push block | `StoragePushConstant8`, `StoragePushConstant16` |
| 16-bit scalars in a stage input or output (8-bit ones are refused) | `StorageInputOutput16` |
| 64-bit atomics | `Int64Atomics` |
| subgroup families beyond `Elect` | `GroupNonUniformVote`, `GroupNonUniformArithmetic`, `GroupNonUniformClustered`, `GroupNonUniformBallot`, `GroupNonUniformShuffle`, `GroupNonUniformShuffleRelative`, `GroupNonUniformQuad` |
| passing a storage-buffer pointer to a function | `VariablePointersStorageBuffer` |
| passing part of a `gpu.shared` var to a function | `VariablePointers` |
| scalar block layout (no 16-byte rules) | `scalarBlockLayout` in the target's `facts`, not `ext` |
| Vulkan memory model and physical pointers below 1.3 | `VulkanMemoryModel`, `PhysicalStorageBufferAddresses` |

Without the needed `ext` entry, an 8- or 16-bit local or module scalar is carried in 32 bits and needs nothing. An 8- or 16-bit member of an aggregate, or a narrow array in module memory, keeps its width and needs `Int8` or `Int16`. In a project, `env` and `ext` live only in the `[target.<name>]` table: `--ext`, `--env` and `-k` are entry-file flags, refused on a project build with `cli.flag_inapplicable`, and `--set` cannot set `env` (`cli.flag_value`). Declare a second target table for another environment.

### Building and validating

```sh
mach build . -t gpu                            # every shader artifact
mach build . -t gpu -a roots                   # one
mach build . -t linux-x86_64                   # the host app, building its needed shaders first
spirv-val --target-env vulkan1.3 out/gpu/debug/shader/roots.spv
mach build shader.mach --target vulkan-spirv --env vulkan1.3 -k module -o out/shader.spv   # one file, no project
```

`vulkan-spirv` is the built-in target name for an entry build (see `mach info targets`). An entry build has no std: a file that `use`s `std` fails with `use.unresolved` unless given `--source std=<dir>`, so build such a shader in a project. `--ext <name>` adds a device feature to an entry build. With `debug = true` the module carries names and source lines, so validation layers and capture tools report them.

### Families: one module per source file

```toml
[family.shader]
kind    = "module"
entry   = "shader/**/*.mach"
out     = "{project.work}/shader/{member}.spv"
targets = ["gpu"]

[artifact.app]
kind    = "bin"
entry   = "bin/main.mach"
out     = "{project.work}/bin/app{artifact.suffix}"
targets = ["linux-x86_64"]
need    = ["artifact.shader.*"]
```

- `entry` is a glob under `src`, ending in `.mach`. A wildcard is allowed only in the last segment, right after an optional `**` segment. Any other shape is `glob.shape`.
- A member's path is the source path below the glob root, without `.mach`. `src/shader/post/tint.mach` is member `shader.post/tint`, built to `.../shader/post/tint.spv`.
- `out` must name `{member}`. A family takes every artifact key except `export`, and its `need` is every member's.
- New files join with no manifest edit. Errors: an entry that matches nothing, a family and an artifact with the same name, and a member path segment outside ASCII letters, digits, `_` and `-`.
- Select members with `-a 'shader.post/*'`. Require them with `need = ["artifact.shader.*"]` or `"artifact.shader.post/*"`.

### Embedding a compiled module in the host program

```mach fragment
#[embed("{artifact.shader.roots.out}")]
val ROOTS: [_]u8;

#[embed("{artifact.shader.post/tint.out}")]
val TINT: [_]u8;
```

- The embedding artifact must `need` the shader. Otherwise the build fails with `embed.path_template` ("names an artifact this artifact does not need").
- A template path resolves against the project root. `{artifact.<id>.out}` is the only template allowed in `#[embed]`.
- The bytes are aligned to 4 for a SPIR-V module, so `(?ROOTS)::*u32` reads the words in place with no `#[align]`. `$length_of(ROOTS)` is the byte count. Hand the pointer and length to the graphics API (see `mach skill ffi`).
- A required artifact that targets several targets has no single `out`, and naming it is an error.
- `mach check` builds nothing. Checking an embedder on a tree that has never been built reports the missing output. Run `mach build` first.
- A dependency's shaders travel to consumers only through its `export = true` library artifact's `need`. Its artifact `out` must begin with `{project.work}`.

## Stages

```mach
#[gpu.input(0)] var in_position: f32x4;
#[gpu.input(1)] var in_colour:   f32x4;
#[gpu.output(0)] var out_colour: f32x4;
#[gpu.builtin("position")] var position: f32x4;
#[gpu.builtin("vertex_index")] var vertex: u32;

#[gpu.stage("vertex")]
fun vert() {
    val shade: f32 = (vertex % 3)::f32 * 0.5;
    position   = in_position * f32x4{0.5, 0.5, 1.0, 1.0};
    out_colour = in_colour + f32x4{shade, shade, shade, 0.0};
}

#[gpu.input(0)] var frag_in:  f32x4;
#[gpu.output(0)] var frag_out: f32x4 = f32x4{0.0, 0.0, 0.0, 1.0};

#[gpu.stage("fragment")]
fun frag() {
    frag_out = frag_in;
}
```

- A producer's `gpu.output(n)` feeds the next stage's `gpu.input(n)`. An integer or 64-bit fragment input is emitted `Flat`.
- A stage has only the outputs it reaches. An output a stage never names is absent from that stage, so nothing is written to that location.
- Control flow is ordinary: `if`/`or`, `for`, `brk`, `cnt` and early `ret` all compile to structured SPIR-V.
- Calls, generics, comptime parameters, records and tags passed by value, and functions from other modules or dependencies all work.

### `gpu.workgroup(x, y, z)`

```mach
rec Out { v: [64]f32; }
#[gpu.storage(0, 0)] var out: Out;
#[gpu.builtin("global_invocation")] var gid: u32x3;
#[gpu.spec(0)] var tile: u32 = 64;

#[gpu.stage("compute")]
#[gpu.workgroup(tile, 1, 1)]
fun main() {
    val i: u32 = gid[0] % tile;
    out.v[i] = out.v[i] * 2.0;
}
```

- The arguments are comptime integers or names of `u32`/`i32` `#[gpu.spec]` vars. A plain var is refused with `attribute.not_constant`.
- It needs `#[gpu.stage("compute")]` on the same function. Without it, or on another stage, the build fails with `attribute.requires`. When omitted, the size is `(1, 1, 1)`.
- In every `env` but `vulkan1.3` and none, a spec-sized workgroup becomes a module-wide `WorkgroupSize` built-in. Compute stages in one module that size differently, with at least one sized through a spec var, are then refused. Give them one size or separate modules.

### `gpu.depth(mode)`

A fragment stage that reaches `frag_depth` writes depth (`DepthReplacing`). `gpu.depth` promises which way the depth moves, so the device keeps its early depth test.

| Mode | Written depth is |
|---|---|
| `"greater"` | never less than the rasterized depth |
| `"less"` | never greater |
| `"unchanged"` | the rasterized depth |

```mach
#[gpu.builtin("frag_depth")] var depth: f32;
#[gpu.builtin("frag_coord")] var coord: f32x4;

#[gpu.stage("fragment")]
#[gpu.depth("less")]
fun march() {
    depth = coord[2] * 0.5;
}
```

It requires a fragment stage on the same function (`attribute.requires`), and an unknown mode is `attribute.argument`. The compiler does not check the promise. Breaking it makes the depth test undefined.

## Interface variables

A role applies only to a module-level `val`/`var`. A variable carries exactly one role, and a second one is `attribute.conflict`.

| Attribute | The variable is | Initializer |
|---|---|---|
| `gpu.input(n)` | varying from the previous stage at location `n` | refused (`attribute.conflict`) |
| `gpu.output(n)` | varying to the next stage | allowed: its start value, zero if absent |
| `gpu.builtin("name")` | pipeline value (table below) | refused if read, allowed if written |
| `gpu.uniform(set, binding)` | read-only `rec` block | refused |
| `gpu.storage(set, binding, quals...)` | read-write `rec` buffer, or a storage image | refused |
| `gpu.sampler(set, binding)` | sampled image, sampler or uniform texel buffer handle | refused |
| `gpu.push` | read-only push-constant `rec` block | refused |
| `gpu.spec(id)` | specialization constant, scalar int or float `var` | required (`attribute.requires`) |
| `gpu.shared` | compute workgroup memory, `var` only, zero at stage start | refused (`attribute.conflict`) |

An input is a `var`, and `val` with no initializer is `binding.val_uninitialized`. Two bindings may share a set and binding without complaint.

| Built-in | Type | Dir | Stage |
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

Integer built-ins also accept `i32`/`i32x3`. An unknown name is `attribute.argument`. A wrong type, or use from a stage outside the row (directly or through a call), is `spirv.interface`.

### Blocks and layout

- Each block keeps mach's natural layout, and member offsets are emitted explicitly. Vectors align to 2x their lane for 2 lanes, and 4x for 3 or 4 lanes.
- `gpu.storage` and `gpu.push` follow std430-shaped rules. `[8]f32` is fine.
- `gpu.uniform` follows std140-shaped rules under `vulkan1.0`/`1.1`, so any array of elements narrower than 16 bytes is refused with `spirv.interface`. Under `vulkan1.2`, `1.3` and no `env`, uniforms follow the storage rules.
- From `vulkan1.1` (relaxed layout), a vector may sit at any multiple of its lane size that stays within one 16-byte line.
- `rec { a: f32; b: f32; c: f32; d: f32x2; }` puts `d` at 12, which std430 refuses. Pad it, or declare the `scalarBlockLayout` fact.
- `#[packed]` on a block is refused with `attribute.conflict`.

### Storage qualifiers

```mach
rec Field { values: [256]f32; }
rec Frame { texels: [256]f32x4; }
rec Counters { done: u32; }

#[gpu.storage(0, 0, "readonly")]  var src:      Field;
#[gpu.storage(0, 1, "writeonly")] var dst:      Frame;
#[gpu.storage(0, 2, "coherent")]  var counters: Counters;
#[gpu.builtin("global_invocation")] var gid: u32x3;

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    val i: u32 = gid[0] % 256;
    val v: f32 = src.values[i];
    dst.texels[i] = f32x4{v, v, v, 1.0};
    counters.done = i;
}
```

| Qualifier | Meaning | Violation |
|---|---|---|
| `"readonly"` | nothing writes it (`NonWritable`) | store: `assign.readonly_storage`. Atomic that writes: `spirv.readonly_store` |
| `"writeonly"` | nothing reads it (`NonReadable`) | read: `read.writeonly_storage`. Load followed through its address: `spirv.writeonly_load` |
| `"coherent"` | writes visible across workgroups | none. It combines with either of the others |

- `"readonly"` together with `"writeonly"`, or an unknown qualifier, is `attribute.argument`.
- Storing a whole element or taking an address counts as no read. Writing one lane of a vector in a writeonly binding reads the vector, so it is refused. Store the whole vector.
- Without the qualifier, an unwritten buffer is still emitted `NonWritable`. The qualifier turns an accidental write, which would quietly cost `vertexPipelineStoresAndAtomics`, into an error.
- A push block is always read-only, and a store to it is `assign.readonly_storage`. Only one push block may be used per entry point (`spirv.interface`), but different stages may each use their own.

### `gpu.coherent` on a record

The `"coherent"` qualifier reaches only its own binding. To make memory reached through a physical pointer coherent, give the record type the attribute:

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
    t.slots[i]   = i;               # coherent, and a write to the Table, not to `jobs`
    t.inner.flag = t.slots[0];      # coherent: the path goes through Table
}
```

- Every load and store whose access path goes through a `Table` is coherent. That includes members, indexes, single lanes, whole-record copies, and records without the attribute nested inside it.
- A pointer taken to a member leaves coherence behind: through `?t.inner`, an access is coherent only if `Inner` also carries it, and through `?t.slots` it never is.
- It orders nothing, so racing writers still need atomics. It takes no arguments. On anything but a `rec` it is `attribute.misplaced`. It does nothing on CPU targets.

### `gpu.shared` workgroup memory

```mach
rec Out { v: [64]u32; }
#[gpu.storage(0, 0)] var out: Out;
#[gpu.builtin("local_invocation")] var lid: u32x3;
#[gpu.shared] var tile: [64]u32;

#[intrinsic("spirv", "core", "OpControlBarrier")]
fun barrier(execution: u32, memory: u32, semantics: u32);

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    val i: u32 = lid[0];
    tile[i] = i * i;
    barrier(2, 2, 0x108);   # workgroup, workgroup, acquire-release | workgroup memory
    out.v[i] = tile[(i + 1) % 64] + 1;
}
```

- It is always zero at stage start. Under `vulkan1.3` the consumer zeroes it, and otherwise the compiler emits a zeroing prologue and barrier. Hence no initializer is allowed.
- On a `val` it is `attribute.misplaced`. Reached from a vertex or fragment stage, it is `spirv.interface`.

### Specialization constants

- A spec constant is a scalar integer or float, and anything else is `attribute.misplaced`. There is no boolean spec constant, so write a flag as `u32` (4 bytes, like `VkBool32`).
- The optimizer never folds it. Two spec vars with one id in one module are `spirv.interface`.
- On a CPU target it is an ordinary global.

### Run-time arrays `[]T`

Only the last field of a record bound by `gpu.storage` may be `[]T`. Read the length with `OpArrayLength`, where the member operand is the index of that last field.

```mach
rec Particles { count: u32; items: []f32x4; }
#[gpu.storage(0, 0)] var particles: Particles;

#[intrinsic("spirv", "core", "OpArrayLength")]
fun length(p: *Particles, member: u32) u32;

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    particles.count    = length(?particles, 1);
    particles.items[0] = f32x4{0.0, 0.0, 0.0, 1.0};
}
```

| Misuse | Key |
|---|---|
| `[]T` not last, local, parameter, behind `*[]T` | `array.runtime.place` |
| record ending in `[]T` used as a value: copied, assigned whole, passed, `$size_of`, stepped `p[1]` | `array.runtime.value` |
| bound by anything but `gpu.storage` | `array.runtime.binding` |
| used on a CPU target | `array.runtime.target` |

Indexes into `[]T` are never bounds-checked. `[0]T` is not a run-time array.

## Handles: images, samplers and cooperative matrices

A handle is a bodyless `def` with `#[handle("spirv", constructor, operands...)]`.

```mach
#[handle("spirv", "image", f32, "2D", 0, 0, 0, 1, "Unknown")]
def Texture2D;
#[handle("spirv", "sampled_image", Texture2D)]
def Sampler2D;
#[handle("spirv", "sampler")]
def Sampler;

#[intrinsic("spirv", "core", "OpImageSampleImplicitLod")]
fun sample(s: Sampler2D, uv: f32x2) f32x4;
#[intrinsic("spirv", "core", "OpSampledImage")]
fun combine(t: Texture2D, s: Sampler) Sampler2D;

#[gpu.sampler(0, 0)] var albedo: Sampler2D;
#[gpu.sampler(0, 1)] var base:   Texture2D;
#[gpu.sampler(0, 2)] var linear: Sampler;
#[gpu.input(0)]  var uv:     f32x2;
#[gpu.output(0)] var colour: f32x4;

fun through(s: *Sampler2D, at: f32x2) f32x4 {
    ret sample(@s, at);
}

#[gpu.stage("fragment")]
fun main() {
    colour = through(?albedo, uv) + sample(combine(base, linear), uv);
}
```

- The `image` operands follow `OpTypeImage` order: texel scalar type (`f32`, `i32`, `u32`, `i64`, `u64`), `Dim` (`"1D"`, `"2D"`, `"3D"`, `"Cube"`, `"Buffer"`, `"SubpassData"`), `Depth` (0 or 1, or 2 for unknown), `Arrayed`, `MS`, `Sampled` (1 = sampled, 2 = storage) and format (`"Unknown"`, `"Rgba8"`, `"R32f"`, `"R32i"`, ...). The format must match the texel scalar.
- `sampled_image` names the image handle it wraps, and `sampler` takes no operands.
- Binding: `Sampled 1` images, sampled images, samplers and uniform texel buffers use `gpu.sampler`. A storage image (`Sampled 2`) or storage texel buffer uses `gpu.storage` and takes the same qualifiers, checked against `OpImageRead`/`OpImageWrite`. The wrong binding is `handle.role`.
- A handle with no binding is `handle.unbound`. Unless it is a bodyless `def`, it is `handle.has_body` or `handle.not_def`. A bad operand count or combination is `handle.arguments`, a wrong type operand is `handle.operand_type`, and an unknown constructor is `handle.unknown_constructor`.
- A handle may be passed by value or as a pointer to its binding (`*Sampler2D`, one level only), and returned. It may not be a local, field, array element or `**H` (`handle.storage`). A cooperative matrix is the exception, a local and never a binding (below).
- The result of `OpSampledImage` must feed an image instruction in the same block. Returning it, passing it to a function, or using a later operand with `&&`/`||` is `op.result_flow`. Compute such operands into a binding first.
- Implicit-lod sampling, `Bias`, and the `InterpolateAt` rows run only in fragment stages. From compute, they are `op.operand_value`. Use the explicit-lod form there.
- Depth comparison (`OpImageSampleDref*`, `OpImageDrefGather`) needs an image with `Depth` not 0, and takes an `f32` reference after the coordinate.

### Cooperative matrices

A `cooperative_matrix` handle is a value, not a binding: a local, zero in a `var` with no initializer, assigned, passed and returned. The target's `ext` names `"CooperativeMatrixKHR"` and `"SPV_KHR_cooperative_matrix"`, and on `vulkan1.2` also `"VulkanMemoryModel"`.

```mach
# component type, scope (3 = subgroup), rows, columns, use (0 = left, 1 = right, 2 = accumulator and result)
#[handle("spirv", "cooperative_matrix", f32, 3, 8, 16, 0)]
def Left;
#[handle("spirv", "cooperative_matrix", f32, 3, 16, 8, 1)]
def Right;
#[handle("spirv", "cooperative_matrix", f32, 3, 8, 8, 2)]
def Sum;

# layout 0 = rows one after another, 1 = columns. the stride counts elements between them
#[intrinsic("spirv", "core", "OpCooperativeMatrixLoadKHR")]
fun load_left(from: *f32, layout: u32, stride: u32) Left;
#[intrinsic("spirv", "core", "OpCooperativeMatrixLoadKHR")]
fun load_right(from: *f32, layout: u32, stride: u32) Right;
#[intrinsic("spirv", "core", "OpCooperativeMatrixMulAddKHR")]
fun multiply_add(a: Left, b: Right, sum: Sum) Sum;
#[intrinsic("spirv", "core", "OpCooperativeMatrixStoreKHR")]
fun store_sum(to: *f32, sum: Sum, layout: u32, stride: u32);

rec Matrix { data: [4096]f32; }
#[gpu.storage(0, 0)] var left:  Matrix;
#[gpu.storage(0, 1)] var right: Matrix;
#[gpu.storage(0, 2)] var out:   Matrix;

#[gpu.stage("compute")]
#[gpu.workgroup(32, 1, 1)]
fun main() {
    var sum: Sum;
    var k:   u32 = 0;
    for (k < 64) {
        sum = multiply_add(load_left(?left.data[k], 0, 64), load_right(?right.data[k * 64], 0, 64), sum);
        k   = k + 16;
    }
    store_sum(?out.data[0], sum, 0, 64);
}
```

- Sizes are constants, one module per size. Matrices whose sizes, uses or scopes do not fit are `op.signature`.
- Every invocation of the scope must run each load, multiply and store together. A matrix picked under a condition that differs between them has no defined value.
- No operators, literals, fields or `$size_of`. A module binding, field or array of one is `handle.storage`.

### Image operands

`OpImageRead`, `OpImageWrite`, `OpImageFetch`, `OpImageSampleImplicitLod` and `OpImageGather` take an optional mask. Either a declaration stops at the required operands, or it adds a `mask: u32` followed by the operands its bits bring, in ascending bit order. `OpImageSampleExplicitLod` always takes the mask, with `Lod` or `Grad`.

| Bit | Name | Brings |
|---|---|---|
| `0x1` | Bias | `f32` (implicit lod only) |
| `0x2` | Lod | level (`f32` sample, `i32` fetch) |
| `0x4` | Grad | two derivatives |
| `0x8` | ConstOffset | constant integer vector |
| `0x10` | Offset | run-time offset, gather only, `ImageGatherExtended` |
| `0x20` | ConstOffsets | constant `[4]i32x2`, gather only |
| `0x40` | Sample | sample index, required on multisampled read/fetch |
| `0x80` | MinLod | `f32`, needs `MinLod` ext |

```mach fragment
#[intrinsic("spirv", "core", "OpImageSampleExplicitLod")]
fun sample_lod(s: Sampler2D, uv: f32x2, mask: u32, lod: f32) f32x4;
#[intrinsic("spirv", "core", "OpImageFetch")]
fun fetch(t: Texture2D, at: i32x2, mask: u32, lod: i32) f32x4;
c = sample_lod(albedo, uv, 0x2, 1.0) + fetch(base, i32x2{1, 2}, 0x2, 0);
```

A mask, a gather component, and a constant offset must be constants by emission: a literal, a module `val`, or a vector literal of those. A run-time value is `op.operand_not_constant`. A value outside the enumeration, or the wrong operand count for the bits, is `op.operand_value`.

### Subpass inputs

```mach
#[handle("spirv", "image", f32, "SubpassData", 0, 0, 0, 2, "Unknown")]
def SubpassInput;

#[intrinsic("spirv", "core", "OpImageRead")]
fun subpass_load(img: SubpassInput, at: i32x2) f32x4;

#[gpu.storage(0, 0)]
#[gpu.attachment(0)]
var albedo: SubpassInput;
#[gpu.output(0)] var colour: f32x4;

#[gpu.stage("fragment")]
fun main() {
    colour = subpass_load(albedo, i32x2{0, 0});
}
```

`gpu.attachment(index)` is required on a subpass input (`handle.unbound` without it) and is `attribute.misplaced` elsewhere. The coordinate must be the constant `(0, 0)`. Only fragment stages may reach it (`spirv.interface`).

## Intrinsics

`#[intrinsic(target, set, name)]` on a bodyless `fun` makes every call that instruction, inline. The sets are `"core"` (`Op*` names) and `"GLSL.std.450"` (`Sqrt`, `Normalize`, `FMix`, `Length`, `SMin`, `UClamp`, ...). `dot` is core `OpDot`, not GLSL.

- The return type is the result type, and the parameters are the operands in order. No result means no return type.
- The parameter count is checked against the instruction at the declaration (`op.operand_count`), even if nothing calls it.
- Typed rows are checked at the declaration (`op.signature`). The result and operands must match the first operand's type, and signedness must match the name (`UMin` over `i32` is refused). Rows also fix vector-versus-scalar shape, such as `Length` returning a scalar. Structure results are declared as a `rec` (`FrexpStruct` returns `rec { m: f32; e: i32; }`).
- Truth-value results (`OpIsNan`, `OpAny`, `OpGroupNonUniformElect`) are declared as integer, or integer vector, returning 1 or 0. A `bool` (`u1`) parameter or result works too.
- Pointer operands (`Frexp`'s out pointer, atomics) take their storage class from the argument at the call. A store through one counts as a write to that binding.
- On another target, the declaration is inert. A bodyless one is then an undefined symbol at link if called. Give it a body to make it portable: the body runs on CPU targets, and SPIR-V uses the instruction.
- `"mirl"` as the target names a compiler IR operation that every target lowers (`popcnt`, `clz`, `fsqrt`, ...). That form is not GPU-specific.

Refused as intrinsics at each call (`op.unknown`, and the message names what to write instead). A declaration nothing calls builds:
- Operator, cast, access, load/store and call instructions: `OpIAdd`, `OpFMul`, `OpIEqual`, `OpBitcast`, `OpConvert*`, `OpAccessChain`, `OpLoad`, `OpFunctionCall`, ...
- Types, constants, decorations, control flow (`OpBranch`, `OpPhi`, `OpReturn`, ...) and entry points.
- Matrix instructions (`OpTranspose`, `OpMatrixTimesVector`, `Determinant`, `MatrixInverse`), `OpUndef`, untyped pointers, and `OpCopyLogical`.

Allowed because no construct writes them: `OpSelect`, `OpAll`, `OpAny`, `OpBitCount`, `OpVectorShuffle`, `OpIsNan`, `OpLogical*`, `OpFOrdGreaterThan`, `OpIAddCarry`, `OpCopyObject`, derivatives (`OpDPdx`, `OpFwidth`).

### Discarding a fragment

There is no `discard` keyword. Declare the instruction.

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

`OpTerminateInvocation` ends the block, so code after it is not compiled. Below `vulkan1.3` it needs `SPV_KHR_terminate_invocation` in `ext` (`spirv.capability` without it). `OpKill` has the same shape and builds on every `env`. `OpDemoteToHelperInvocation` keeps the invocation running for its neighbours' derivatives (`vulkan1.3`).

### Barriers and atomics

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
    val slot: u32 = atomic_add(?counter.n, 1, 0x48, 1);   # device scope, acq-rel | uniform memory
    barrier(2, 2, 0x108);
    counter.hits[lane] = slot;
}
```

- Scopes are 1 = Device, 2 = Workgroup, 3 = Subgroup, 4 = Invocation, and 5 = QueueFamily (Vulkan memory model only).
- The semantics bits are 0x2 Acquire, 0x4 Release, 0x8 AcquireRelease, 0x40 UniformMemory, 0x100 WorkgroupMemory and 0x800 ImageMemory. The bits 0x2000 MakeAvailable, 0x4000 MakeVisible and 0x8000 Volatile need the Vulkan memory model.
- Scope and semantics must be constants (`op.operand_not_constant`). SequentiallyConsistent (`0x10`) is refused with `op.operand_value`.
- `Device` scope needs `VulkanMemoryModelDeviceScope` under the Vulkan model, which `vulkan1.3` selects.
- Atomics work only on storage buffers, `gpu.shared`, physical-pointer memory or image texels (`OpImageTexelPointer`). On a local or a module `var`, they are `spirv.capability`. 32-bit integer atomics are core. 64-bit ones need `Int64Atomics`, and float add/min/max need `AtomicFloat32AddEXT` and similar.
- A `"readonly"` binding admits an atomic load only, and a `"writeonly"` binding an atomic store only.
- A control barrier must be reached in uniform control flow. The compiler does not check this.

### Subgroups

`OpGroupNonUniform*` rows take scope 3 first and need SPIR-V 1.3 (`vulkan1.1`+, else `spirv.capability`). `Elect` needs nothing more. Every other family needs its `ext` entry (table above). Arithmetic rows take a `GroupOperation` (0 Reduce, 1 InclusiveScan, 2 ExclusiveScan, 3 ClusteredReduce plus a constant power-of-two cluster size).

```mach fragment
#[intrinsic("spirv", "core", "OpGroupNonUniformIAdd")]
fun subgroup_add(scope: u32, operation: u32, v: u32) u32;
val total: u32 = subgroup_add(3, 0, lane);   # needs --env vulkan1.1+ and ext GroupNonUniformArithmetic
```

## Pointers and calls on SPIR-V

`*T` is one spelling for two kinds:

- **Logical** pointers are made by `?place` on a local, an interface variable or part of one. They can be passed to a function, but never stored, returned, compared or cast. Only `p[0]`, which is `@p`, indexes one that points to no array.
- **Physical** pointers are read from memory, made from a `u64` (`addr::*Node`), returned, or `nil`. They are full pointers: stored, compared, stepped and cast. They need `PhysicalStorageBufferAddresses` (selected by `vulkan1.3` and no `env`). Comparing, ordering or casting one needs `Int64`.

```mach
# comparing with nil reads the address as a u64, so this needs ext = ["Int64"]
rec Node { next: *Node; value: u32; }
rec Head { first: *Node; total: u32; }
#[gpu.storage(0, 0)] var head: Head;

#[gpu.stage("compute")]
#[gpu.workgroup(1, 1, 1)]
fun walk() {
    var p:   *Node = head.first;
    var sum: u32   = 0;
    for (p != nil) {
        sum = sum + p.value;
        p   = p.next;
    }
    head.total = sum;
}
```

- A physical pointee is held to std430 layout, and its stride must be a multiple of its alignment. Otherwise the first index or step is `spirv.interface`. Pad the record, or use `#[align(16)]`.
- A pointer `var` declared without an initializer starts as `nil`, which is physical. Assigning a logical pointer to it later is refused unless the first statement that names it assigns it whole. Initialize it at the declaration.
- A record that reaches itself only through a pointer to an array of itself, or a generic that grows through pointers, is `spirv.recursive_type`.

What a call may take as a pointer argument:

| Argument | Needs |
|---|---|
| a whole local, a whole module `var`, a whole `gpu.shared` var, a pointer parameter passed on | nothing |
| any part of a `gpu.storage` binding | `ext` `VariablePointersStorageBuffer` |
| part of a `gpu.shared` var | `ext` `VariablePointers` |
| part of a local or module `var`, or anything in `gpu.uniform`/`gpu.push`/`gpu.input`/`gpu.output` | refused, `spirv.unsupported` |

One function cannot take a whole binding from one call and a member of the same record type from another (`spirv.unsupported`). Split it into two functions. Pass values, or reach the binding inside the callee.

## What a shader may not do

- Recurse (`spirv.recursion`), or hold an unboundedly recursive type (`spirv.recursive_type`).
- Have run-time checks (`target.unsupported_op`) or be run by `mach test` (`target.not_runnable`).
- Use a type or operation whose capability the `env` and `ext` do not hold (`spirv.capability`), such as `u64`, `f64`, a module `[4]u8` without `Int8`, or a subgroup op on `vulkan1.0`.
- Write outputs from compute, or reach a built-in, `gpu.shared` variable or subpass input outside its stages (`spirv.interface`).
- Put an image or sampler handle anywhere but a module binding or a parameter, or a cooperative matrix anywhere but a local, a parameter or a result (`handle.storage`).
- Use `$size_of` on a pointer or handle under logical addressing only (`spirv.unsupported`).
- Use `OpTypeMatrix` instructions as intrinsics. Write the maths over vectors, or over cooperative matrices.

## Refusal keys

| Key | Usual cause |
|---|---|
| `attribute.unknown` | v6 spelling (`#[stage]`, `#[input]`, `#[op]`) |
| `attribute.argument` | unknown stage, built-in, depth mode or qualifier. `readonly` with `writeonly`. Bad attachment index |
| `attribute.arity` | `#[gpu.push(...)]` with arguments |
| `attribute.conflict` | two roles. An initializer on an input, block or `gpu.shared`. `#[packed]` on a block |
| `attribute.misplaced` | block not a `rec`. `gpu.spec` on a `val` or a non-scalar. `gpu.shared` on a `val`. `gpu.coherent` off a `rec` |
| `attribute.requires` | `gpu.workgroup` or `gpu.depth` without the matching stage. `gpu.spec` without an initializer |
| `attribute.not_constant` | workgroup dimension that is a plain var |
| `assign.readonly_storage` | store to a `"readonly"` binding, push block or spec var. `?spec` |
| `read.writeonly_storage` | read of a `"writeonly"` binding, or a lane write into one |
| `spirv.stage_signature` | stage with parameters or a result |
| `spirv.interface` | built-in type or stage. Compute output. Layout breaks block rules. Duplicate spec id. Two push blocks in one stage |
| `spirv.capability` | missing `ext` feature or SPIR-V version. Atomic on a local |
| `spirv.unsupported` | pointer argument logical addressing cannot pass. Mixed pointer-parameter kinds |
| `spirv.recursion`, `spirv.recursive_type` | call cycle, unbounded type |
| `spirv.readonly_store`, `spirv.writeonly_load` | access followed through a qualified binding's address or an atomic |
| `handle.*` | `storage`, `role`, `unbound`, `arguments`, `operand_type`, `unknown_constructor`, `has_body`, `not_def` |
| `op.unknown` | instruction a construct writes, or one unavailable |
| `op.operand_count`, `op.signature` | declaration does not match the instruction row |
| `op.operand_not_constant`, `op.operand_value` | run-time or out-of-set constant operand. Stage-restricted instruction |
| `op.result_flow` | sampled image returned, passed, or crossing a branch |
| `array.runtime.*` | `[]T` misuse (table above) |
| `link.input_invalid` | `module` artifact with no stage |
| `embed.path_template` | `#[embed("{artifact.X.out}")]` without `need` |

## The mach-shader library

Rather than declaring intrinsics by hand, use the library:

```sh
mach dep add . shader --git https://github.com/briar-systems/mach-shader
```

```mach fragment
use sh: shader.math;
val dist: f32 = sh.length_2(p) / res[1];
val ring: f32 = 0.5 + 0.5 * sh.sin(dist * 40.0);
```

| Module | Holds |
|---|---|
| `shader.math` | float and integer maths, derivatives, `dot_3`, `normalize_3`, `mix` |
| `shader.texture` | image and sampler handle types, sampling, fetches, storage images |
| `shader.compare`, `shader.logic`, `shader.vector` | comparisons, selects, lane shuffles |
| `shader.sync`, `shader.atomic`, `shader.subgroup` | barriers, atomics, subgroup operations |

Scalar functions have the plain name, and vector ones carry the lane count: `sqrt`, `sqrt_3`, `length_2`. The functions are bodyless intrinsics, so calling them from a CPU build fails at link.
