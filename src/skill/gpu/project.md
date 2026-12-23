# Shader projects: artifacts, targets and embedding

A shader artifact has `kind = "module"`: its entry and every module it reaches, dependencies and generic instances included, become one SPIR-V module. `{artifact.suffix}` is `.spv`.

## A host program and its shaders

With the usual `[project]` and `[profile.*]` tables:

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
ext  = ["Float64", "Int64"]

[family.shader]                      # one module per source file
kind    = "module"
entry   = "shader/**/*.mach"
out     = "{project.work}/shader/{member}.spv"
targets = ["gpu"]

[artifact.app]
kind    = "bin"
entry   = "bin/main.mach"
out     = "{project.work}/bin/app{artifact.suffix}"
targets = ["linux-x86_64"]           # by name: `*` would take in the gpu target
need    = ["artifact.shader.*"]
```

- A `bin` with `targets = ["*"]` is refused under `-t gpu` with `artifact.kind_unsupported`.
- `kind = "object"` makes a library module: it keeps `Linkage` and exports every non-entry function, and no Vulkan consumer takes it as it is. `static`, `shared` and `bin` are refused on a spirv target.
- `mach test` on a shader target builds the module, runs no test and exits 1 with `target.not_runnable`.

```sh
mach build . -t gpu                       # every shader artifact
mach build . -t gpu -a 'shader.post/*'    # some family members
mach build . -t linux-x86_64              # the app, building the shaders it needs first
```

## Families

- `entry` is a glob under `src` ending in `.mach`. A wildcard is allowed only in the last segment, right after an optional `**` segment. Anything else is `glob.shape`.
- A member is the source path below the glob root without `.mach`: `src/shader/post/tint.mach` is `shader.post/tint`, built to `shader/post/tint.spv`.
- `out` must name `{member}`. A family takes every artifact key except `export`, and its `need` applies to each member.
- New files join with no manifest edit. An entry that matches nothing, a family named like an artifact, and a member path segment outside ASCII letters, digits, `_` and `-` are errors.
- Require members with `need = ["artifact.shader.*"]` or `["artifact.shader.post/*"]`.

## Embedding a module in the host program

```mach fragment
#[embed("{artifact.shader.roots.out}")]
val ROOTS: [_]u8;

#[embed("{artifact.shader.post/tint.out}")]
val TINT: [_]u8;
```

- The embedding artifact must `need` the shader, else `embed.path_template`.
- `{artifact.<id>.out}` is the only template `#[embed]` allows, and it resolves against the project root. An artifact with several targets has no single `out`, so naming it is an error.
- A SPIR-V module is aligned to 4, so `(?ROOTS)::*u32` reads its words with no `#[align]`. `$length_of(ROOTS)` is the byte count. Pass both to the graphics API (see the `ffi` topic).
- `mach check` builds nothing, so on a never-built tree it reports the missing output. Run `mach build` first.
- A dependency's shaders reach consumers only through the `need` of its `export = true` library artifact, and their `out` must begin with `{project.work}`.

## `env`

| `env` | SPIR-V | Adds to the bound |
|---|---|---|
| `vulkan1.0` | 1.0 | Vulkan 1.0 set, GLSL450 memory model only |
| `vulkan1.1` | 1.3 | subgroup ops, 16-bit storage, variable pointers |
| `vulkan1.2` | 1.5 | 8-bit storage, descriptor indexing, Vulkan memory model, physical pointers |
| `vulkan1.3` | 1.6 | demote to helper, integer dot product. Selects `VulkanMemoryModel`, `PhysicalStorageBufferAddresses` and zero-initialised workgroup memory |
| absent | 1.6 | no bound: everything `vulkan1.3` selects plus every optional device feature |

## `ext`

Each optional device feature is named by its SPIR-V capability.

| Feature | `ext` name |
|---|---|
| `u64`/`i64`, `f64`, `f16`, 8 and 16-bit arithmetic | `Int64`, `Float64`, `Float16`, `Int8`, `Int16` |
| cooperative matrix of `bf16` | `BFloat16CooperativeMatrixKHR` and `SPV_KHR_bfloat16` |
| 8 and 16-bit scalars in a storage buffer | `StorageBuffer8BitAccess`, `StorageBuffer16BitAccess` |
| 8 and 16-bit scalars in a uniform block | `UniformAndStorageBuffer8BitAccess`, `UniformAndStorageBuffer16BitAccess` |
| 8 and 16-bit scalars in a push block | `StoragePushConstant8`, `StoragePushConstant16` |
| 16-bit scalars in a stage input or output (8-bit ones are refused) | `StorageInputOutput16` |
| 64-bit atomics | `Int64Atomics` |
| subgroup families beyond `Elect` | `GroupNonUniformVote`, `GroupNonUniformArithmetic`, `GroupNonUniformClustered`, `GroupNonUniformBallot`, `GroupNonUniformShuffle`, `GroupNonUniformShuffleRelative`, `GroupNonUniformQuad` |
| passing a storage-buffer pointer to a function | `VariablePointersStorageBuffer` |
| passing part of a `gpu.shared` var to a function | `VariablePointers` |
| Vulkan memory model and physical pointers below 1.3 | `VulkanMemoryModel`, `PhysicalStorageBufferAddresses` |

- Scalar block layout (no 16-byte rules) is `scalarBlockLayout` in the target's `facts`, not in `ext`.
- Without the `ext` entry, an 8 or 16-bit local or module scalar is carried in 32 bits and needs nothing. Such a member of an aggregate, or a narrow array in module memory, keeps its width and needs `Int8` or `Int16`.
- A project sets `env` and `ext` only in `[target.<name>]`. `--ext`, `--env` and `-k` are refused on a project build (`cli.flag_inapplicable`), and `--set` cannot set `env` (`cli.flag_value`). Declare a second target for another environment.

## One file, no project

`vulkan-spirv` is the built-in target name (see `mach info targets`), and `--ext <name>` adds a device feature. There is no std: a `use` of it is `use.unresolved` without `--source std=<dir>`, so build such a shader in a project.
