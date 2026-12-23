# Mach GPU and shaders

A shader is ordinary Mach built for a `spirv` target into a SPIR-V module. Stages are functions marked `#[gpu.stage]`, and what they read and write is module-level variables, each with one `gpu.` role attribute. There are no shader keywords, no `layout(...)` and no built-in maths.

## Rules first

```mach
# wrong: #[uniform(0, 0)] var other: Gain; -> attribute.unknown
# wrong: #[op("spirv", "GLSL.std.450", "Sqrt")] fun root(x: f32) f32; -> attribute.unknown
# wrong: #[gpu.push(0, 0)] var other: Params; -> attribute.arity

# sqrt, sin, dot, normalize and mix are not built in: declare the instruction, or use mach-shader
#[intrinsic("spirv", "GLSL.std.450", "Sqrt")]
fun sqrt(x: f32) f32;

# an instruction an operator writes is no intrinsic. declaring it builds, calling it does not
#[intrinsic("spirv", "core", "OpFAdd")]
fun add(a: f32, b: f32) f32;

rec Gain   { v: f32; }        # a uniform, storage or push block is a `rec`, even for one value
rec Params { bias: f32; }
rec Field  { values: [64]f32; }

#[gpu.uniform(0, 0)]
var gain: Gain;
# wrong: var gain: f32; -> attribute.misplaced
#[gpu.push]                                     # no set or binding
var params: Params;
#[gpu.storage(0, 1)]
var field: Field;
#[gpu.builtin("global_invocation")]             # a built-in has one type, and fixed stages
var gid: u32x3;
# wrong: var gid: u32; -> spirv.interface
#[gpu.spec(0)]                                  # specialization constant: a `var` with a value
var tile: u32 = 64;
# wrong: val tile: u32 = 64; -> attribute.misplaced
# wrong: var tile: u32; -> attribute.requires

# calls work as usual, recursion does not: SPIR-V has no call stack, so write a loop
fun shape(x: f32) f32 {
    ret sqrt(x) * gain.v + params.bias;
}
# wrong: fun shape(x: f32) f32 { ret shape(x - 1.0) + 1.0; } -> spirv.recursion

# a stage takes no parameters and returns nothing. its entry-point name is the function's name
#[gpu.stage("compute")]
#[gpu.workgroup(tile, 1, 1)]
fun main() {
    val i: u32 = gid[0] % tile;
    field.values[i] = shape(field.values[i]);
    # wrong: field.values[i] = add(field.values[i], 1.0); -> op.unknown
    # wrong: tile = 32; -> assign.readonly_storage
    # wrong: var a: [tile]u32; -> array.length_not_const
}
# wrong: #[gpu.stage("compute")] fun main(x: u32) {} -> spirv.stage_signature
# wrong: #[gpu.stage("geometry")] fun main() {} -> attribute.argument
```

- The stages are `"vertex"`, `"fragment"` and `"compute"`, and there are no others.
- A compute stage has no outputs (`spirv.interface`). It writes `gpu.storage` buffers.
- A spec constant is never comptime, and `?` of one is also `assign.readonly_storage`.
- **A block keeps mach's own layout.** It is never repacked or padded. Where that breaks std140 or std430, the build fails with `spirv.interface`: pad the record yourself.
- **`mach check` runs none of the `spirv.*` or `op.*` rules**, only `mach build` does. Build a shader before trusting it, then run `spirv-val`.
- **A shader profile has no run-time checks.** SPIR-V has no trap, so `checks = true`, `--checks` or `--set checks=true` is `target.unsupported_op`.
- **64-bit, `f16`, and 8 or 16-bit values in shared memory need a device feature** named in the target's `ext`, else `spirv.capability` names it (see the `project` reference).

## Minimal project

```toml
[project]
id = "app"
version = "0.1.0"
mach = "^8"
src = "src"
work = "out/{target.name}/{profile.name}"

[target.gpu]
arch = "spirv"
sys  = "vulkan"
abi  = "shader"
env  = "vulkan1.3"
# ext = ["Float64"]      # optional device features the consumer enables

[artifact.roots]
kind    = "module"       # the entry and all it reaches become one SPIR-V module
entry   = "shader/roots.mach"
out     = "{project.work}/shader/roots{artifact.suffix}"      # .spv
targets = ["gpu"]

[profile.debug]
default  = true
optimize = false
debug    = true          # names and source lines in the module
simd     = "scalarize"
```

```sh
mach build . -t gpu      # -t is required when no declared target is the host (selection.no_host_target)
spirv-val --target-env vulkan1.3 out/gpu/debug/shader/roots.spv
mach build shader.mach --target vulkan-spirv --env vulkan1.3 -k module -o shader.spv   # one file, no std
```

A module holds only what its stages reach: anything else emits nothing and needs no capability. It may hold several stages, and one with none is `link.input_invalid`. See the `project` reference for a host program beside the shaders, embedding the `.spv`, one module per source file, and the `env` and `ext` tables.

## Graphics stages and textures

```mach
# a handle is a bodyless def
#[handle("spirv", "image", f32, "2D", 0, 0, 0, 1, "Unknown")]
def Texture2D;
#[handle("spirv", "sampled_image", Texture2D)]
def Sampler2D;

#[intrinsic("spirv", "core", "OpImageSampleImplicitLod")]
fun sample(s: Sampler2D, uv: f32x2) f32x4;

#[gpu.input(0)]  var in_position: f32x4;
#[gpu.input(1)]  var in_uv:       f32x2;
#[gpu.output(0)] var out_uv:      f32x2;
#[gpu.builtin("position")]     var position: f32x4;
#[gpu.builtin("vertex_index")] var vertex:   u32;

#[gpu.stage("vertex")]
fun vert() {
    position = in_position * f32x4{0.5, 0.5, 1.0, 1.0};
    out_uv   = in_uv + f32x2{(vertex % 3)::f32 * 0.5, 0.0};
}

#[gpu.sampler(0, 0)]
var albedo: Sampler2D;
# wrong: var albedo: [4]Sampler2D; -> handle.storage
#[gpu.input(0)]  var uv:     f32x2;
#[gpu.output(0)] var colour: f32x4 = f32x4{0.0, 0.0, 0.0, 1.0};

# a handle is passed by value, or as a pointer to its binding
fun lookup(s: *Sampler2D, at: f32x2) f32x4 {
    ret sample(@s, at);
}

#[gpu.stage("fragment")]
fun frag() {
    colour = lookup(?albedo, uv);
    # wrong: val s: Sampler2D = albedo; -> handle.storage
}
```

- **A texture or sampler handle lives only in a module binding or a parameter.** It is never a local, field or array element, so there are no descriptor arrays. See the `handles` reference for image types, storage images and cooperative matrices.
- A producer's `gpu.output(n)` feeds the next stage's `gpu.input(n)`. An integer or 64-bit fragment input is emitted `Flat`.
- A stage has only the outputs it reaches. An output it never names is absent, and nothing is written to that location.
- `if`/`or`, `for`, `brk`, `cnt`, early `ret`, generics, comptime parameters, records and tags by value, and functions from other modules and dependencies all work.
- `#[gpu.workgroup(x, y, z)]` takes comptime integers or names of `u32`/`i32` `gpu.spec` vars (a plain var is `attribute.not_constant`). It needs a compute stage on the same function (`attribute.requires`) and defaults to `(1, 1, 1)`.
- Under `vulkan1.0` to `1.2`, spec-sized workgroups are module-wide: stages in one module that size differently, one of them by a spec var, are `spirv.interface`.

## Interface variables

A role goes on a module-level `val` or `var`, one per variable. Two roles, or a refused initializer below, are `attribute.conflict`. An input is a `var` (a `val` with no value is `binding.val_uninitialized`).

| Attribute | The variable is | Initializer |
|---|---|---|
| `gpu.input(n)` | varying from the previous stage at location `n` | refused |
| `gpu.output(n)` | varying to the next stage | allowed: its start value, else zero |
| `gpu.builtin("name")` | pipeline value | only on one a stage writes |
| `gpu.uniform(set, binding)` | read-only `rec` block | refused |
| `gpu.storage(set, binding, quals...)` | read-write `rec` buffer or storage image. quals `"readonly"`, `"writeonly"`, `"coherent"` | refused |
| `gpu.sampler(set, binding)` | sampled image, sampler or uniform texel buffer | refused |
| `gpu.push` | read-only push-constant `rec` block | refused |
| `gpu.spec(id)` | specialization constant, scalar int or float `var` | required |
| `gpu.shared` | compute workgroup memory, `var`, zero at stage start | refused |

Two bindings may share a set and binding without complaint. See the `interface` reference for built-in names and types, layout rules, qualifiers, `gpu.coherent`, `gpu.depth`, shared memory and run-time arrays `[]T`.

## Instructions and the mach-shader library

`#[intrinsic("spirv", set, name)]` on a bodyless `fun` makes each call that instruction. The sets are `"core"` (`Op*` names, `OpDot` among them) and `"GLSL.std.450"` (`Sqrt`, `FMix`, ...). There is no `discard`, barrier or atomic syntax: each is an intrinsic (see the `intrinsics` reference).

For maths and sampling, use the library rather than declaring instructions by hand:

```sh
mach dep add . shader --git https://github.com/briar-systems/mach-shader
```

```mach fragment
use sh: shader.math;
val ring: f32 = 0.5 + 0.5 * sh.sin(sh.length_2(p) * 40.0);
```

| Module | Holds |
|---|---|
| `shader.math` | float and integer maths, derivatives, `dot_3`, `normalize_3`, `mix` |
| `shader.texture` | handle types, sampling, fetches, storage images |
| `shader.compare`, `shader.logic`, `shader.vector` | comparisons, selects, lane shuffles |
| `shader.sync`, `shader.atomic`, `shader.subgroup` | barriers, atomics, subgroup operations |

A scalar function has the plain name and a vector one carries the lane count (`sqrt`, `sqrt_3`). They are bodyless, so a CPU build that calls one fails at link.

## Pointers on SPIR-V

`*T` is two kinds of pointer:

- **Logical**: `?place` of a local, an interface variable or part of one. It may be passed to a function, never stored, returned, compared or cast. One that points to no array is indexed only as `p[0]`, which is `@p`.
- **Physical**: read from memory, made from a `u64` (`addr::*Node`), returned, or `nil`. It is stored, compared, stepped and cast freely. It needs `PhysicalStorageBufferAddresses` (selected by `vulkan1.3` and by no `env`), and comparing, ordering or casting one, `p != nil` included, needs `Int64`.

A physical pointee follows std430, and its stride must be a multiple of its alignment, else the first index or step is `spirv.interface` (pad, or `#[align(16)]`). A pointer `var` with no initializer is `nil`, so physical: give it a logical pointer at the declaration, or whole in the first statement that names it. A type that recurses through a pointer to an array of itself, or a generic that grows through pointers, is `spirv.recursive_type`. `$size_of` of a logical-only pointer or a handle is `spirv.unsupported`.

| Pointer argument | Needs |
|---|---|
| a whole local, module `var` or `gpu.shared` var, or a pointer parameter passed on | nothing |
| any part of a `gpu.storage` binding | `ext` `VariablePointersStorageBuffer` |
| part of a `gpu.shared` var | `ext` `VariablePointers` |
| part of a local or module `var`, or anything in a uniform, push, input or output | refused: `spirv.unsupported` |

One function cannot take a whole binding in one call and a member of that record type in another (`spirv.unsupported`): split it, pass values, or reach the binding inside the callee.
