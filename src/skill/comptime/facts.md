# Comptime reads: `$mach`, `$project`, `$bin`

Every read is a constant, folded wherever it stands: a `$if` gate (module scope or body), a `val` initializer or any run-time expression. All are functions of the source, manifests and selected build. There is no timestamp, host name or VCS state: a build step generates source for those. No manifest key adds a member.

## Build

| Read | Value |
|---|---|
| `$mach.build.sys` | tag, compare with `$mach.sys.*` |
| `$mach.build.arch` | tag, compare with `$mach.arch.*`. It is the target's `arch` key, whatever its `isa` |
| `$mach.build.abi` | tag, compare with `$mach.abi.*` |
| `$mach.build.mode` | `$mach.mode.release` when optimizing (profile `optimize`, `-O`, `--no-optimize`), else `$mach.mode.debug`. Says nothing about run-time checks |
| `$mach.build.simd` | `$mach.simd.require` when scalar expansion is refused (profile `simd`, `--set simd=`), else `$mach.simd.scalarize` |
| `$mach.build.pointer_width` | bytes of a pointer: 8 on 64-bit, 4 on `wasm32` and `riscv32`, 0 where pointers have no address (logical SPIR-V) |
| `$mach.build.pie` | 1 when position independent |
| `$mach.build.platform` | the target's platform tag, a string, `""` when unset |
| `$mach.build.ext.<name>` | 1 when the target selects the extension, implied ones included. See below |
| `$mach.build.floor.<name>` | 1 when every machine the target's system runs on has the extension, whatever the target selects. 0 for every name where the system states no floor (`freestanding`, `uefi`) |
| `$mach.build.ct_mul(op, width)` | 1 when that multiply is constant time on the target. See below |

Tags compare as integers, with no `.id` suffix:

| Root | Names |
|---|---|
| `$mach.sys.` | `linux` `darwin` `windows` `freestanding` `uefi` `wasi` `vulkan` `opencl` |
| `$mach.arch.` | `x86_64` `x86` `aarch64` `arm64e` `arm64ec` `riscv64` `riscv32` `riscv64e` `riscv32e` `wasm32` `wasm64` `spirv` |
| `$mach.abi.` | `sysv64` `win64` `sysv32` `aapcs64` `darwinpcs` `aapcs64win` `arm64ec` `ilp32` `ilp32f` `ilp32d` `ilp32e` `lp64` `lp64f` `lp64d` `basic` `shader` `kernel` |
| `$mach.mode.` | `debug` `release` |
| `$mach.simd.` | `scalarize` `require` |

### `ext`

The names belong to the build's architecture. Another architecture's name is `comptime.extension_unknown`, never 0, so test the architecture first: `&&` short-circuits, or nest the `$if`s. A bare `$mach.build.ext` is refused. It answers for the whole build: a function behind a run-time feature test uses `#[extension(...)]`, and the read stays 0.

### `ct_mul`

`op` is a bare word: `low`, `high_u`, `high_s`, `high_su`, `wide_u`, `wide_s`. `width` is 8, 16, 32, 64 or 128. Anything else is `comptime.ct_mul`. It picks a hardware or bit-serial path (see the `secrecy` topic).

```mach
$if ($mach.build.ct_mul(wide_u, 64) == 1) {
    val HW_MUL: u1 = 1;
}
$or {
    val HW_MUL: u1 = 0;
}
```

## Compiler, projects, source

| Read | Value |
|---|---|
| `$mach.version` | compiler version string. `.major`, `.minor`, `.patch` are integers |
| `$mach.compiler.name`, `$mach.compiler.version` | strings |
| `$mach.project.id`, `$mach.project.version` | the project that **owns this module**. `version` has `.major`, `.minor`, `.patch` |
| `$mach.source.file` | path from the owning project's root, `/`-separated on every host |
| `$mach.source.line` | line of the read |
| `$mach.source.module` | full module name, as `use` spells it |
| `$project.id`, `$project.version` | the **root** project being built, the same in every module. `version` has `.major`, `.minor`, `.patch` |
| `$project.target.sys`, `.arch`, `.abi` | the selected target as the manifest spells it, **strings** (`"linux"`), not tags |
| `$bin.name` | the `[artifact.*]` key being built or tested. A single file built outside a project is its file name |
| `$bin.kind` | string: `"bin"`, `"shared"`, `"static"`, `"object"` or `"module"` |

A dependency built as another artifact's requirement is the root of that build.

```mach
use std.types.string.str;

val COMPILER: str = $mach.compiler.name;
val OWN:      str = $mach.project.version;
val ROOT:     str = $project.id;
val ARTIFACT: str = $bin.name;
val LINE:     u64 = $mach.source.line;
val LINUX:    u1  = $mach.build.sys == $mach.sys.linux;
```

## Refusals

| Key | Cause |
|---|---|
| `comptime.path_unknown` | no such path or tag. `$project` has only `id`, `version`, `target` (no `$project.name`) |
| `comptime.path_root` | a bare `$ident`, such as a `$` parameter written with its `$` |
| `comptime.path_reserved` | `$project.deps.*.version`, not yet available |
| `comptime.path_unavailable` | the build has no value, such as `$bin` with no artifact selected |
| `comptime.extension_unknown` | see `ext` |
| `comptime.ct_mul` | see `ct_mul` |
