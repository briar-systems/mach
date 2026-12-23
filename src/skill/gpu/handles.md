# Images, samplers and cooperative matrices

A handle is a bodyless `def` with `#[handle("spirv", constructor, operands...)]`. The `mach-shader` library's `shader.texture` declares the common ones.

| Constructor | Operands |
|---|---|
| `"image"` | in `OpTypeImage` order: texel scalar (`f32`, `i32`, `u32`, `i64`, `u64`), `Dim` (`"1D"`, `"2D"`, `"3D"`, `"Cube"`, `"Buffer"`, `"SubpassData"`), `Depth` (0, 1, or 2 unknown), `Arrayed`, `MS`, `Sampled` (1 sampled, 2 storage), format (`"Unknown"`, `"Rgba8"`, `"R32f"`, `"R32i"`, ..., matching the scalar) |
| `"sampled_image"` | the image handle it wraps |
| `"sampler"` | none |
| `"cooperative_matrix"` | component type, scope, rows, columns, use |

## Binding and use

- `Sampled 1` images, sampled images, samplers and uniform texel buffers bind with `gpu.sampler`. A storage image (`Sampled 2`) or storage texel buffer binds with `gpu.storage` and takes its qualifiers, checked against `OpImageRead` and `OpImageWrite`. The wrong one is `handle.role`, and none is `handle.unbound`.
- A handle may be passed by value or as a pointer to its binding (one level), and returned. A local, field, array element or `**H` is `handle.storage`.
- A declaration that is not a `def` is `handle.not_def`, and one with a body `handle.has_body`. A bad operand count or combination is `handle.arguments`, a wrong type operand `handle.operand_type`, an unknown constructor `handle.unknown_constructor`.
- An `OpSampledImage` result must feed an image instruction in the same block. Returning or passing it, or a later operand using `&&`/`||`, is `op.result_flow`: compute such operands into a binding first.
- Implicit-lod sampling, `Bias` and the `InterpolateAt` instructions run only in fragment stages (`op.operand_value`). Compute uses the explicit-lod form.
- Depth comparison (`OpImageSampleDref*`, `OpImageDrefGather`) needs `Depth` not 0, and takes an `f32` reference after the coordinate.
- A subpass input binds with `gpu.storage` plus `gpu.attachment(index)`: without it `handle.unbound`, on anything else `attribute.misplaced`, with a bad index `attribute.argument`. It is read at the constant `(0, 0)`, and only fragment stages reach it (`spirv.interface`).

```mach
# wrong: var loose: Texture2D; -> handle.unbound
# wrong: #[gpu.storage(1, 0)] var other: Texture2D; -> handle.role

#[handle("spirv", "image", f32, "2D", 0, 0, 0, 1, "Unknown")]
def Texture2D;
#[handle("spirv", "sampled_image", Texture2D)]
def Sampler2D;
#[handle("spirv", "sampler")]
def Sampler;
#[handle("spirv", "image", f32, "2D", 0, 0, 0, 2, "Rgba8")]
def Storage2D;
#[handle("spirv", "image", f32, "SubpassData", 0, 0, 0, 2, "Unknown")]
def Subpass;

#[intrinsic("spirv", "core", "OpSampledImage")]
fun combine(t: Texture2D, s: Sampler) Sampler2D;
# these declarations take the image operand mask and what its bits bring
#[intrinsic("spirv", "core", "OpImageSampleExplicitLod")]
fun sample_lod(s: Sampler2D, uv: f32x2, mask: u32, lod: f32) f32x4;
#[intrinsic("spirv", "core", "OpImageFetch")]
fun fetch(t: Texture2D, at: i32x2, mask: u32, lod: i32) f32x4;
# this one stops at the required operands
#[intrinsic("spirv", "core", "OpImageRead")]
fun subpass_load(img: Subpass, at: i32x2) f32x4;
#[intrinsic("spirv", "core", "OpImageWrite")]
fun store(img: Storage2D, at: i32x2, texel: f32x4);

#[gpu.sampler(0, 0)] var base:   Texture2D;
#[gpu.sampler(0, 1)] var linear: Sampler;
#[gpu.storage(0, 2, "writeonly")] var target: Storage2D;
#[gpu.storage(0, 3)]
#[gpu.attachment(0)]
var previous: Subpass;
#[gpu.input(0)]  var uv:     f32x2;
#[gpu.output(0)] var colour: f32x4;

#[gpu.stage("fragment")]
fun main() {
    val at: i32x2 = i32x2{0, 0};
    colour = sample_lod(combine(base, linear), uv, 0x2, 1.0)
        + fetch(base, i32x2{1, 2}, 0x2, 0)
        + subpass_load(previous, at);
    store(target, i32x2{4, 4}, colour);
}
```

## Image operands

`OpImageRead`, `OpImageWrite`, `OpImageFetch`, `OpImageSampleImplicitLod` and `OpImageGather` take an optional mask. A declaration either stops at the required operands, or adds `mask: u32` and then the operands of its bits in ascending bit order. `OpImageSampleExplicitLod` always takes the mask, with `Lod` or `Grad`.

| Bit | Name | Brings |
|---|---|---|
| `0x1` | Bias | `f32` (implicit lod only) |
| `0x2` | Lod | level (`f32` sample, `i32` fetch) |
| `0x4` | Grad | two derivatives |
| `0x8` | ConstOffset | constant integer vector |
| `0x10` | Offset | run-time offset, gather only, `ImageGatherExtended` |
| `0x20` | ConstOffsets | constant `[4]i32x2`, gather only |
| `0x40` | Sample | sample index, required on multisampled read and fetch |
| `0x80` | MinLod | `f32`, needs `MinLod` in `ext` |

A mask, gather component or constant offset is a literal, a module `val`, or a vector literal of those, else `op.operand_not_constant`. A value outside the set, or an operand count that does not fit the bits, is `op.operand_value`.

## Cooperative matrices

A `cooperative_matrix` handle is a value, not a binding: a local (zero in a `var` with no initializer), assigned, passed and returned. The target's `ext` names `CooperativeMatrixKHR` and `SPV_KHR_cooperative_matrix`, and on `vulkan1.2` also `VulkanMemoryModel`.

```mach
# component type, scope (3 = subgroup), rows, columns, use (0 = left, 1 = right, 2 = accumulator)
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

- Sizes are constants, so each size is its own module. Matrices whose sizes, uses or scopes do not fit are `op.signature`.
- Every invocation of the scope must run each load, multiply and store together. A matrix picked under a condition that differs between them has no defined value.
- No operators, literals, fields or `$size_of`. A module binding, field or array of one is `handle.storage`.
