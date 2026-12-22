# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Each release groups its entries under `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` and `Security`, and marks a breaking change inside the entry. Released history keeps the headings it was written with.

## [Unreleased]

## [8.23.0] - 2026-12-22

mach takes mirl 0.34.11 and has a new float type, `bf16`. mach-std 10.24.0 formats, parses and hashes one.

`bf16` is now the name of a built-in type, so a declaration that uses it as a type name is refused.

### Added

- `bf16` is bfloat16, the format of machine learning weights: a sign, the 8 exponent bits of `f32` and 7 stored significand bits, so it has the range of `f32` in 16 bits and about two decimal digits. It behaves as `f16` does: operators, comparisons, `::` and `:~`, literals (`0.25bf16`), vectors, comptime and debug information. Every result on a CPU is rounded once, to nearest with ties to even, with subnormals kept. An `f16` and a `bf16` meet in `f32` in a comparison (#5503).
- `bf16` is C's `__bf16` in an `ext fun` (#5503).
- A cooperative matrix may have `bf16` components, under `BFloat16CooperativeMatrixKHR` and `SPV_KHR_bfloat16`. Elsewhere in a shader a `bf16` is held as its 16 bits, so a load of one needs only 16-bit storage (#5503).
- mirl 0.34.11: `f32` narrows to `bf16` by `bfcvt` and `bfcvtn` on arm64 under `bf16`, and the two convert by `fcvt.bf16.s` and `fcvt.s.bf16` on RISC-V under `zfbfmin`. x86-64 converts in integer code, as its instruction flushes subnormals (briar-systems/mirl#1481).

### Fixed

- An `ext fun` on wasm that takes or returns an `f16`, or a record, union or vector holding one, is refused with `ext.type`. C has no 16-bit float there, so no C code could match it. Pass the bits as a `u16` or the value as an `f32` (#5505).
- mirl 0.34.11: in a shader built without `Float16`, an instruction such as `Sqrt` on an `f16` wrote an invalid module. It is refused (briar-systems/mirl#1481).

## [8.22.0] - 2026-12-22

mach takes mirl 0.34.10, which fixes four ways a shader could give wrong results or ones the driver chose.

A shader that gains from a driver fusing a product and a sum must now state `relax = ["float-contract"]` in its profile, or `#[relax("float-contract")]` on the function, or it may run slower.

### Added

- mirl 0.34.10: x86-64 converts between `f16` and `f32` by `vcvtph2ps` and `vcvtps2ph` under `f16c`, for a scalar and for 2, 4 and 8 lanes, and 16 with AVX-512F, where it took hundreds of instructions. Name it in `ext` or `#[extension("f16c")]`. `x86-64-v3` and up include it. `f64` to `f16` stays in software, as two roundings are not one (#5502).

### Changed

- mirl 0.34.10: on x86-64 a vector cast to narrower integer lanes, as `u32x8::u16x8`, is done in packed instructions, where it was split into scalar code and warned with `vector.scalarize`. It still truncates. 64-bit to 8-bit lanes below AVX2 stay scalar (briar-systems/mirl#1470).
- mirl 0.34.10: on arm64 a vector multiply, or a fused multiply and add, by a scalar in every lane is one instruction that reads the scalar's lane, where it took a copy into every lane first. A loaded value is spread over every lane by one instruction where its address is in a register (briar-systems/mirl#1464).
- mirl 0.34.10: in a shader, a cast to `f16` is computed in integers, about 25 to 45 instructions where it was one (briar-systems/mirl#1475).

### Fixed

- mirl 0.34.10: on x86-64 under `avx512_fp16`, a conversion between a scalar `f16` and a 32-bit integer was refused (briar-systems/mirl#1478).
- mirl 0.34.10: in a shader, code after a loop could be placed inside it, a barrier included. Invocations that left the loop after different numbers of rounds then did not meet at the barrier, and a sum over a workgroup came out wrong. It showed in unoptimized shaders, and optimized ones could have it too (briar-systems/mirl#1483).
- mirl 0.34.10: a Vulkan driver could fuse or regroup the products and sums of a shader that does not permit `float-contract`. Their results are now decorated `NoContraction` (briar-systems/mirl#1471).
- mirl 0.34.10: in a shader, a cast to `f16` rounded in the direction the driver chose. It rounds to nearest with ties to even on every device (briar-systems/mirl#1475).
- mirl 0.34.10: a cooperative matrix load or store of `#[gpu.shared]` memory or of a `"coherent"` buffer was not ordered by a barrier with the accesses of other invocations (briar-systems/mirl#1476).

## [8.21.0] - 2026-12-22

mach takes mirl 0.34.9 and masc 0.9.8.

### Added

- Shaders can use cooperative matrices (`SPV_KHR_cooperative_matrix`). `#[handle("spirv", "cooperative_matrix", f32, scope, rows, columns, use)]` names a matrix type whose handles are values: a local holds one, `=` assigns it, a function takes and returns it, and a `var` with no initializer is zero. The load, multiply and store instructions are declared with `#[intrinsic]`. A target names `"CooperativeMatrixKHR"` and `"SPV_KHR_cooperative_matrix"` in `ext`. Whole-matrix arithmetic and conversions, matrices at module scope and sizes from specialization constants are not supported yet. See `doc/language/gpu.md` (#5497).
- An intrinsic's declaration is held to the kind of handle its instruction takes, and a matrix multiply to the sizes, uses and scope of its matrices, with `op.signature` naming the operand at fault. Any handle passed before (#5497).

### Changed

- A refusal for a SPIR-V capability that an extension brings names the extension (#5497).

### Fixed

- mirl 0.34.9: an optimized shader could copy a loop holding a barrier for each way of a branch the loop does not change, so invocations of one workgroup that went different ways waited at different barriers. Such a loop is now left whole (briar-systems/mirl#1465).

## [8.20.4] - 2026-12-22

mach takes mirl 0.34.8.

### Changed

- mirl 0.34.8: a loop that dispatches on a value, as an interpreter's `if (op == A) { } or (op == B) { }` in a `for` does, ends each arm in a jump of its own through the one jump table, so the processor predicts what follows each arm apart. With the next entry, mevl runs a recursive `fib` in 0.27 billion cycles where it took 0.36, and a loop over `int` in 1.17 where it took 2.18, with no change to its source (#5495).
- mirl 0.34.8: a branch that chooses where such a loop loads its next instruction from stays a branch with no `#[ifconvert("never")]` on the function (#5495).
- mirl 0.34.8: an arm of a few adjacent values, as `or (op == A || op == B)`, stays in the one jump table instead of splitting it in two (#5495).
- mirl 0.34.8: on x86-64 with AVX, spreading a loaded value over every lane of a vector reads it straight from memory. A matrix multiply in SMLL went from 60 to 89 GFLOP/s at `f32` and from 29 to 43 at `f64`, on one thread.

## [8.20.3] - 2026-12-22

mach takes mirl 0.34.7.

### Fixed

- mirl 0.34.7: an optimized x86-64 build could read a value narrowed to 32 bits with garbage in its upper half, where a register ran short and the narrowed value was reloaded, and so index or address wrongly. Nothing was reported. Building with mach 8.18.0 to 8.20.2 is affected, and mink 0.10.9 and 0.10.10 crash on every PE file because of it (briar-systems/mirl#1456).

### Changed

- CI cross-compiles every host's compiler once on linux, and each host tests those files. A release publishes the files the merge queue tested (#5494, #5498).

## [8.20.2] - 2026-12-21

mach takes mirl 0.34.6, mink 0.10.10 and std 10.22.0.

### Fixed

- mirl 0.34.6: an optimized build could miscompile a store of an address to that same address, as in `n.self = ?n.self`, writing whatever a register happened to hold instead of the address. Nothing was reported. x86-64, aarch64 and riscv64 were all affected (#5492).
- mirl 0.34.6: reading one lane of a float vector comparison wider than the target's vectors, as of an `f64x4` one on x86-64 without AVX or on aarch64, failed at the `select` step with "no rule matches" (#5488).
- mink 0.10.10: on windows-aarch64, a program using a DLL import as a function value failed to link with "an absolute reference narrower than an address cannot be made position independent" (#5487).

### Changed

- Building mach from source needs mach 8.19.1 or later, which std 10.22.0 requires. CI and CD seed from 8.20.1.

## [8.20.1] - 2026-12-21

### Fixed

- A statement `$if` gated on a bare comptime `u1` parameter, as `$if (four)`, passed `mach check` and then failed to build with an internal error, "sema gave a statement gate no verdict in this frame". `!four` on such a parameter was refused as not a u1. A comptime integer argument now takes its parameter's type, as a module constant takes its declared one (#5489).

## [8.20.0] - 2026-12-20

mach takes mirl 0.34.5.

### Added

- `mach check <entry.mach>` checks one entry file with no mach.toml. It takes the same `--source`, `-t`, `--kind`, `--linkage` and narrowing flags as `mach build <entry.mach>`, so anything that builds can be checked (#5477).
- `mach check --syntax <file>` only lexes and parses one source file, with no project, source roots or target. `-` reads standard input, which diagnostics name `<stdin>`. Build and selection flags are refused with it (#5477).

### Fixed

- mirl 0.34.5: an optimized build could refuse a function at the `select` step with "a value's definition was removed". This happened when a loop kept a variable in a register and one path stored back the value it had just loaded, as in a loop adding `str_len` of a literal to a global (#5483).
- `mach dep pull` failed reading `dep/<id>/mach.toml` when that directory held only the `.mach-realized` record, as git leaves it after a branch switch removes the tracked files. A dependency directory with no manifest now counts as unrealized, so pull fills it and `mach build` asks for `mach dep pull` (#5477).

## [8.19.2] - 2026-12-18

mach takes mirl 0.34.4.

### Fixed

- mirl 0.34.4: the wasm build of mach, the compiler machlang.org's playground runs, refused every x86-64 target from 8.16.0 on. Validating x86-64's selection table read past the end of one rule's tests.

### Changed

- CI builds mach for wasi-wasm32 on every run and has it build an object for every corpus target under wasmtime, so a wasm compiler that refuses a target fails CI (#5480).

## [8.19.1] - 2026-12-18

mach takes mirl 0.34.3.

### Fixed

- mirl 0.34.3: on aarch64, a function returning a tag of two cases, such as std's `res`, `opt` and `err`, could return a failure as success when the bits above the tag's discriminant in its register weren't zero. Under mach's own convention, the copy of the case into the carry flag read the whole register instead of the case's bit. mach 8.18.0 and 8.19.0 have this bug, so rebuild anything built with them for aarch64. x86-64 and other targets were never affected.

## [8.19.0] - 2026-12-18

mach takes mirl 0.34.2 and mink 0.10.9.

### Added

- `mach project info` takes `-t` and `-p`, selecting a target and profile as `mach build` does, and reports the work directory and outputs for that selection. An ambiguous selection is refused, and so is `--all` (#5470).

### Changed

- mirl 0.34.2: on x86, an `and` or `xor` of two vector masks is itself a mask, so an any-lane test of it is two instructions shorter.

### Fixed

- `mach doc` writes an aggregate constant's value as its type and `{...}`, where it wrote an empty Value cell. The committed reference is regenerated (#5475).
- mirl 0.34.2: a function under `#[extension]` that opens wider registers, such as avx2's `ymm`, avx512's `zmm` or riscv V's vector registers, kept values in them across calls that overwrote them. Calls now clobber every register the function's own selection holds.
- mink 0.10.9: riscv calls relaxed to a shorter form are checked again on every pass, so a layout change can no longer leave a `c.jal` out of reach and fail the link.

## [8.18.0] - 2026-12-17

mach takes mirl 0.34.1.

### Added

- Each entry of the build report's `built` names its `artifact` and `kind` (`bin`, `static`, `shared`, `object` or `module`), so a tool can tell which output to run (#5465).

### Changed

- A function returning a tag of two cases, such as std's `res`, `opt` and `err`, returns its case in the carry flag under mach's own convention on x86-64 (System V) and aarch64. A caller branches on the flag directly with no compare. mach's own build runs 1.38% fewer instructions, and its code is 28.5 KB smaller. The convention is internal, and platform-convention functions are unchanged (#5467, mirl#1217).
- mirl 0.34.0:
  - A value already stored to a frame slot, including a field of a record, is reloaded from that slot instead of getting a second spill slot, and stored values forward across joins. mach's release binary is 101 KB smaller.
  - Integers of 32 bits or fewer spill in 4 bytes on x86-64, aarch64 and riscv64.

### Fixed

- mirl 0.34.1: on wasm32 and riscv32 at `-O`, a store or fill to an array could be dropped, or a load folded to a stale value, when a later access used a 64-bit index. An element address at such an index is now kept within the array it indexes.

## [8.17.1] - 2026-12-17

mach takes mirl 0.33.0 and mink 0.10.8.

### Fixed

- mirl 0.33.0:
  - Jump threading could hoist instructions into a block that the threaded edges no longer passed through, leaving invalid IR that compiled without an error. `std.io.runtime.wait` and `git.repository.open` were affected, and their code is now built from valid IR.
  - aarch64 pairs secret loads and stores into `ldp` and `stp` outside constant-time functions.
- mink 0.10.8: a darwin shared library with no sections, such as a library that exports nothing, now links.

## [8.17.0] - 2026-12-17

mach takes mirl 0.32.1 and mach-std 10.20.1.

### Changed

- mirl 0.32.0 and 0.32.1:
  - A large copy or fill calls one shared routine per program instead of expanding at every site, and wasm builds with bulk memory use `memory.copy` and `memory.fill`. Compiling mirl takes 6.4% fewer cycles.
  - A loop keeps a local record's fields in registers when its address goes only to calls that don't keep it, such as a vector's cold `grow`. LangArena Graph::DFS runs 14% fewer instructions.
  - x86 copies a value of 32 bits or fewer with a 32-bit `mov`, so mach's compiler is 15.4 KB smaller.
  - Register allocation reads what each value is rebuilt from once, not twice.
- mach-std 10.20.1: `state_dir`, `runtime_dir`, file URIs, and Windows' own rules for `path.resolve` and `is_abs`.

## [8.16.0] - 2026-12-17

mach takes mirl 0.31.1, masc 0.9.7 and mink 0.10.7.

### Changed

- mirl 0.29.0 to 0.31.0, x86-64:
  - AVX2 and AVX-512 shuffle and slide across their whole width: lane-crossing AVX2 shuffles run in 1.30G cycles, from 5.66G.
  - AVX-512 masks live in the k registers.
  - Builds use xmm16 to xmm31 through the evex forms.
  - f16 lanes are held natively under AVX-512FP16.
  - Selection counts the register a constant takes, and a tied operation picks the form whose operand dies where the result goes, so fewer copies are made. LangArena Compress::ArithEncode runs 4.2% fewer instructions.
  - BMI2 builds rotate by a constant with `rorx`, which keeps its source, so SHA-256's `sigma0` drops from nine instructions to six.
  - A test after and, or, xor, add or sub, in any form or at the start of a block with one predecessor, reuses their flags.
- mirl 0.29.0 to 0.31.0, riscv V: the unit slides and shuffles at every `zvl`.
- mirl 0.29.0 to 0.31.0, compile time:
  - Analyses are brought up to date from a journal of each edit, not recomputed, so compiling mach runs 3.9% fewer instructions.
  - A callee promising a fresh result is inlined with the promise kept.
  - Register allocation asks fewer candidate locations, so allocating mink's `macho/dump` costs 13% less, with every decision unchanged.
- masc 0.9.7: x86 rows name the evex form that reaches registers 16 to 31.
- `mach init` declares the six hosts mach ships to: windows-aarch64 is in, linux-riscv64 out (#5458).

### Fixed

- SysV x86-64 passes 256-bit and 512-bit vectors, and records wrapping one, in ymm and zmm registers where the build has them, as the psABI says. They went on the stack in 8-byte pieces, which disagreed with C. Code that passes such a vector across a `#[symbol]`, `ext` or `#[export]` boundary must be rebuilt on both sides (mirl#1207).
- Windows x64 returns a 256-bit or 512-bit vector in ymm0 or zmm0 where the build has the register, as MSVC and clang do (mirl#1207).
- A darwin shared library with no code, such as one holding only debug info, links and signs. It came out with no `__TEXT` segment, which code signing needs (mink 0.10.7).
- On Windows, a build reused nothing from the previous build, because the object cache recorded paths with `\` and looked them up with `/`. Every Windows build recompiled every module. Only changed modules are rebuilt now (#5456).
- On Windows, an entry, `-o`, `-w` and `--source` may be named with `\` (#5456).
- The template rename's fix-it escapes the strings it writes into `mach.toml` as TOML, as every other writer already did (#5456).
- Converting an integer narrower than a pointer to a pointer zero-extends it. x86-64 carried the register's upper bits into the address, and aarch64 and riscv refused it (mirl#1381).

## [8.15.1] - 2026-12-17

8.15.0 was tagged with the compiler still reporting 8.14.0 and never published. 8.15.1 is that release.

mach takes mirl 0.28.0 and masc 0.9.6, the next round of the performance work under #5435, with two SPIR-V fixes.

### Added

- A vector shifts by a scalar count, as `v << 3` or `v >> n`, shifting every lane by the same amount (#5447).
- Three optimization passes a profile can turn off by name under `[profile.<name>.passes]`:
  - `sink` forms an address step again next to the loads and stores that use it, so it isn't held in a register across calls (mirl#1365).
  - `logic` folds and, or, xor and not over three values into one instruction where the target has one: SHA-256's majority and sigma0 are each one `vpternlogd` under AVX-512 (mirl#1362).
  - `loopfit` aligns a hot loop so it touches as few 64-byte lines as its length allows, which makes loop speed stop depending on where the code lands. It costs about 0.9% of code size (mirl#1364, mirl#747).

### Changed

- mirl 0.28.0:
  - Hot loops are laid out as one run. LangArena Sieve takes 4.6G cycles, from 5.4G, and Brainfuck::Recursion 6.0G to 6.3G, from 7.4G in 8.12.0 (mirl#1364).
  - A three-point stencil reuses the load of the next element across trips (mirl#1345).
  - Vector shifts by a constant use the immediate form, and AVX-512 forms vector rotates (mirl#1361).
  - Chains of constant shifts fold, and a repeated compare reuses its flags (mirl#1359).
- A private module `val` that no code outside its unit names gets local linkage, so an unreferenced one, and a constant every use of which was folded, leaves nothing in the object (mirl#1363).
- `mach doc` leaves an array, record, tag or vector constant's value out of its table (#5440).

### Fixed

- A run-time shift count of a wider type than the shifted value saturates as documented (#5447).
- SPIR-V: a physical pointer carried between blocks has its address defined, where release builds failed to link with "an id is used and never defined" (mirl#1375).
- SPIR-V: reading or writing a `u1` local compiles in debug builds, including on targets without 8-bit integers (mirl#1376).
- aarch64: a bulk copy with a 32-bit length compiles (mirl#1352).
- x86-64 no longer emits a self-move when widening a truncation to a truth value (mirl#1298).
- An x86 symbol whose first part spells a register, as `cs.mach`, is read as a symbol in listings (masc#808).

## [8.14.0] - 2026-12-16

mach takes mirl 0.27.0, the rest of the performance work under #5435.

### Added

- Three optimization passes a profile can turn off by name under `[profile.<name>.passes]`. `pack` packs isomorphic operations on adjacent fields of one block into vector operations: a record update that moved `x`, `y` and `z` one at a time runs in 14.2 us, from 18.6 us (mirl#1342). `overflow` forms one add-with-carry from an add and the compare that tests it for a wrap (mirl#1344). `shrinkwrap` sets a function's frame up only on the paths that need it, so an early return touches no saved register (mirl#748).

### Changed

- mirl 0.27.0. Compares and branches fold by the facts the range analysis already knows: a binary search runs in 6.7 ms, from 8.6 ms (mirl#1339). If-conversion joins two branches on compares of one value only where they make one range compare, so `a == 1 || a == 2 || a == 3` becomes one test (mirl#1340, mirl#1354, mirl#1356). A copy or fill of unknown length moves by size class with no byte loop for lengths of two or more (mirl#1338). x86-64 multiplies by 3, 5 or 9 times a power of two with a pair of `lea` (mirl#1341), and a loop's two-address operations need no copy of an operand that dies round the back edge (mirl#1343).

## [8.13.0] - 2026-12-16

8.12.0 can miscompile a loop nest that loop fusion fuses where an index is scaled by a large run-time multiplier, as `src[k * m + j]`. 8.13.0 takes mirl 0.26.0, which refuses the fused copy there (mirl#1323).

### Added

- `#[pure]` on a `def` of a function type or on an `ext fun`. A pure function type is its own type: a pure value converts to the impure type, never the reverse. A function given where a pure type is expected is checked for effects where its body is in the unit (`pure.effect`), and an `ext` is trusted. Calls of a pure function merge and leave loops (#5429).
- `#[param("n", "mut")]` and `#[param("n", "ref")]` on a typed pointer parameter promise `apart` and that the pointee's bytes may be accessed, so a field reached through one stays in a register across a loop. With checks, a nil one traps on entry and a write into a `ref`'s bytes traps (#5429).
- `#[relax("name")]` joins a function's own float relaxations to the build's, one name per attribute (#5429).
- A `$` parameter of function type takes a function the compiler knows: one named bare or as `alias.f`, a generic instance with its type arguments written, a module `val` holding one, or an enclosing `$` parameter. Each function makes its own instance, and a call through the parameter is a direct call that may be inlined. A pixel map given its transform this way runs in 603 ns, from 15046 ns with the function passed at run time (#5430).
- `#[vectorize("require")]` fails the build with `vector.required` when an innermost loop of the function stays scalar, giving the loop's remark as the reason (#5428).

### Changed

- Remarks name what was missed and one cause: a missing fact with the promise or setting that would give it (`#[param("<name>", "apart")]`, a divisor known to be a power of two, `relax = ["float-reassoc"]`), a loop shape no pass handles, or a cost the model declined with both estimates. The remark report record gains `kind`, `cause` and `fact`, `store` becomes `against`, and `at` holds the subject's location (#5428).
- mirl 0.26.0: loops whose pointers, bound and fields come from a record are versioned on one range test and keep updated fields in registers, AVX2 reductions use the full width with four accumulators and integer min and max, an unsigned division by a proved power of two is a shift or a mask, a small constant-bound loop with early exits is unrolled in full, a branch between two loads from one object becomes one load of a selected address, and loop values keep their registers across cold calls.
- Expression lowering passes aggregate storage choices explicitly and reuses its buffers across functions, inline bodies are bound once in stable module order, and vectorizer decisions reach build output and the language server's hints (#5426).
- std 10.18.2, mink 0.10.6 and masc 0.9.5.

### Fixed

- Loop fusion no longer miscompiles a nest whose index is scaled by a large run-time multiplier (mirl#1323). mirl 0.26.0 also no longer crashes versioning a loop entered from a conditional branch (mirl#1324), and forms a record-field range test at address width for a loop counted by a 32-bit value (mirl#1327).

## [8.12.0] - 2026-12-15

### Added

- `#[param("n", "apart")]` promises that the bytes a call reaches through pointer parameter `n` are written through no other pointer, and that no bytes another pointer reaches are written through `n`. The optimizer then keeps loads through it out of loops. Debug builds check the promise and trap where it is broken, and release builds trust it. A parameter is named at most once, and an `ext` function is refused, since it has no body to rely on the promise (#5390).
- Remarks. `--passes` reports each load a store keeps inside its loop, naming the store and the `#[param]` promise that would free it, and the language server shows them (#1280).
- The `fields` and `retype` optimization passes, from mirl 0.25.0, can be set per profile.

### Changed

- mirl 0.25.0: a loop rereading record fields is versioned on one check, the allocator keeps values in registers across inner loops and around cold calls, x86-64 uses fused multiply-add forms with memory operands and reads float masks from read-only data, Levenshtein-shaped loops lose a fifth of their instructions, and `inline("always")` holds through generic instances across modules.
- An `inline("always")` callee named by an inlined offered body is bound even when the unit does not refer to its module (#5421).
- `mach dep update` and `dep pull` report the version range, the release and the pin a dependency moved between, and `dep list` heads its column `selector` (#5417).

## [8.11.1] - 2026-12-14

8.11.0 was tagged with the compiler still stating 8.10.0 as its version, so it was never published. 8.11.1 is that release, with everything listed under 8.11.0.

### Fixed

- `mach --version` and the compiler's reports state 8.11.1.

## [8.11.0] - 2026-12-14

mirl 0.24.2 or newer is required.

### Added

- `#[cold]` on `fun` and `ext fun` marks a function unlikely to run. A block that calls one is laid out after the hot code, the call is not inlined unless the function is `inline("always")`, and the function is placed after the hot ones in its object. The mark crosses modules through the interface and stays on a `#[weak]` default (#5391).

### Changed

- mirl 0.24.2.
- A generic instance compiled in a unit that does not import a module its code calls still inlines that module's functions. LangArena's `Map` now inlines `natural.mix` (#5413).
- Code generation from mirl 0.24.2:
  - A loop over a stack array indexed by its counter modulo a power of two, as `h[i % 8]`, is unrolled until each index is a constant, so the array lives in registers. SHA-256 compression takes half the time (mirl#1260).
  - A result a loop-free callee returns is tested in the caller's loop where it is computed (mirl#1262).
  - A branch whose arms both end by storing to one address becomes one store of a selected value. LangArena GameOfLife's branch misses fall from 6.9M to 0.68M (mirl#1261).
  - Compiling a function with many loops takes time linear in its loops, and register allocation shares one shape of each function (mirl#1269, mirl#1054).

## [8.10.0] - 2026-12-14

mirl 0.24.1 and masc 0.9.4 or newer are required.

### Added

- x86-64 AVX-512, first slice, from mirl 0.24.0 and masc 0.9.4. Under AVX-512BW, vectors of 4 to 64 bytes are held in `zmm` registers with EVEX encodings over all 32 vector registers, and mach's own convention passes a `zmm` run first. AVX-512F alone computes on AVX2's unit. Code for x86-64, v2 and v3 is unchanged. Nothing has run on AVX-512 hardware yet, since encodings are checked against masc's tables and by disassembly (mirl#1207).

### Changed

- mirl 0.24.1 and masc 0.9.4.
- A tag case is written over bytes left unspecified, so nothing the place held before is carried past the case's payload. A tag holding a secret is still zeroed whole. The compiler's self-build takes 3.4% fewer instructions (mirl#1257).
- Code generation from mirl 0.24.1:
  - A loop whose test loads its bound is rotated, and a result union is taken apart past its padding, so `SizedVector` push is expanded inline. LangArena Graph's sized-vector BFS takes 1.5% fewer instructions and DFS 3.7% fewer (mirl#1248).
  - On v4, 16- and 32-byte vectors pass in and out of calls as `xmm` and `ymm` moves, not whole `zmm` registers (mirl#1251).

## [8.9.0] - 2026-12-14

### Added

- `#[ifconvert("never")]` on a function keeps its branches as branches. If-conversion turns none of them into selects, and calls expanded into it keep their branches too. Use it where the branch predicts well and a select would chain each step on the last, such as a search over skewed data. LangArena Compress::ArithDecode with it on its decode function runs in 29% fewer cycles (mirl#1216).

### Changed

- mirl 0.23.1.
- `dep update` takes, for each dependency, the newest release every range in the closure admits. A requirer is decided before what it requires, so the result no longer depends on the order of the `[dep.*]` tables, and an update no longer settles on an older release than the newest admissible. A pin is a floor: no update, `add` or `remove` moves a dependency below its pinned release unless a range the root states excludes the pin, or under `--lowest` (#5404).
- A compile-time read of a union constant through a member its literal does not write gives the bytes the written member lays down, as the global holds them, so `val Z: u32 = U.i` with `U = Bits{f: 1.0}` is `0x3f800000`. Bytes that hold an address, or that are no value of the type read, are still refused (#5401).

### Fixed

- `dep pull`, `build`, `run`, `test`, `check`, `dep update`, `add` and `remove` refuse a closure with an unmet range (`dep.version_unmet`), naming the requiring chain, as `dep verify` did alone. A closure pinned below a range one of its members states used to build silently (#5404).
- A release build that inlined a `nil` test of a function pointer at a site where it is known `nil` was refused at selection on every native target. The test folds, and a call through null ends its block in `unreachable` (mirl#1247).

## [8.8.2] - 2026-12-13

### Fixed

- A read of a union constant through a member its literal does not write gives the bytes the written member holds. Since 8.8.1, a read of a module `val` of union type folded such a member to zero, so `U.i` of `U = Bits{f: 1.0}` read 0 instead of `0x3f800000`. A `val` initialized from such a read, which had also read zero, is now refused as not constant (#5401).

## [8.8.1] - 2026-12-13

### Changed

- mirl 0.23.0 and masc 0.9.3, moved together, since mirl 0.23.0 relies on masc 0.9.3's x86 string instruction rows. Code generation from mirl 0.23.0:
  - A signed division or remainder by a power of two on an up-counting loop value is a shift or an `and`. LangArena Hash::SHA256 takes 29.5% fewer instructions.
  - A counter that starts again from a reset keeps its range, so HuffEncode's shift guard is gone (7.7% fewer instructions). Loop ranges are kept until the body is edited, which makes the self-build 0.91% cheaper.
  - A narrow loop index is widened once, and a loaded truth counts as a sum, not a select chain.
  - Reads of a global the program never writes fold to its value. A compare of a value with itself folds. An or of every lane of a vector becomes a lane reduction, so `pmovmskb`, `vptest`, `umaxp` and `vredor` come from source code.
  - A parameter kept across a call is no longer copied into a preserved register and back, and the dead `lea` before slot stores is gone.
- A read of a `u1` place loads the byte as a truth, which mirl can test and sum directly. Together with mirl 0.23.0, LangArena Etc::GameOfLife takes 28% fewer instructions (#5396).
- A read of a module `val` of aggregate type, local or imported, lowers from its published value: a field, constant-indexed element or payload becomes a constant, and an imported aggregate read whole becomes a read-only constant of the reading module. std's float parser no longer loads `ieee.F64`, and its format test folds away. The self-built compiler is 50 KB smaller (#5398).

### Fixed

- `build --profile release --verify` builds mach again. The storage rule refused a slot address kept in a frame slot, which only wrote the address down and changed no output (mirl#1234).
- The `project/dep-info` corpus test passes when the work directory's path contains `pin`.

## [8.8.0] - 2026-12-13

### Changed

- mirl 0.22.0. Under AVX, mach's calling convention keeps the stack 32-byte aligned at a call, and 64-byte vectors pass and return in two ymm registers, or four xmm without AVX. A mach function handed to the platform as a callback realigns once in its `<symbol>$platform` entry, and mach functions no longer realign their own frames. An aggregate is taken apart exactly when the convention carries it in registers.
- Code generation from mirl 0.22.0:
  - A callee is expanded at every call while the growth stays within a budget, and calls made by a small recursive function count as standing in a loop.
  - Adjacent equality tests fold to one range compare, and a switch lowers its case runs as ranges.
  - A loop counter that steps down keeps its bounds, and x86 tests a single bit with `bt`.
  - On riscv a vector held in general registers moves lane by lane, not through the stack.
  - LangArena Binarytrees::Arena takes 21% fewer instructions, Maze::Generator 33% fewer and HuffDecode 33% fewer. mach-bench `bytecode_vm` runs about 28% faster.
- A `pub` function that no other module names is lowered as part of its own unit, so it can be inlined and dropped like a private one. The compiler's self-build takes 0.46% fewer instructions (#5275).
- The language reference states what an `asm` block owes a mach function it calls: its convention, and on x86-64 under AVX a 32-byte aligned stack. `attributes.md` notes that under AVX a mach function handed to the platform always goes through its `$platform` entry (#5384).

### Fixed

- A secret record with public members is no longer refused when it passes through a large slot (mirl#1197).
- mach-crypto builds for wasi-wasm32 in release again. The wasm constant-time walk had taken a slot whose address escaped along an edge as private (mirl#1227).
- `--verify` also checks that the steps after stack slot sharing keep the allocated order, and follows slot addresses through registers (mirl#845).

## [8.7.1] - 2026-12-13

### Changed

- mirl 0.21.8, from 0.21.5. A system call written as inline assembly now tells the optimiser the registers the kernel's handler writes, not only the ones its instruction names. Code built with optimisation keeps live values in caller-saved registers across those calls, where the handler can overwrite them (mirl#1198). The split takes a tag with a union payload apart before inlining, so a callee such as `vector.push` is sized as it is emitted and is inlined into a loop pushing to a vector, leaving only the call to `reserve` on its slow path (mirl#1174, #5351). The aggregates legalisation keeps each aggregate it pulls out of a parameter, which the union-payload split needs for a release self-build (mirl#1208).
- `test/run.py` runs every target under its emulator or validator whenever that tool is on the path. It counts each run or project step it skipped, names the missing tool, and exits 77 when nothing failed but something was skipped. `--host-only` runs only what the host runs natively, and its skips are counted too. `--local` is gone (#5382).

### Fixed

- Optimised linux-riscv64 and linux-riscv32 builds compiled a condition negated or combined with a constant into a full bit-not, so a branch on it always went one way. mach-std failed 69 tests on riscv64 and 75 on riscv32 under 8.7.0, and passes all of them with 8.7.1 (mirl#1188).
- Optimised linux-aarch64 and linux-riscv64 builds kept values in registers across `std.sync.thread` system calls that the kernel overwrote, which failed four thread tests in mach-std's release (mirl#1198).
- `inline("always")` holds across modules when the callee's body calls a private `inline("never")` helper. Naming follows the offer, so the helper is named for the program and the expansion links (#5380).
- `mach check` finishes on a record that holds two slices of its own type. The loader reads a declared type once per name, not once per path that reaches it, so the walk is no longer exponential (#5367).

## [8.7.0] - 2026-12-12

### Added

- `#[result("fresh")]` on a `fun` or `ext fun` promises that the pointer its result holds is `nil` or addresses an object no pointer existing at return can reach. The pointer is the result itself where it is a pointer, or the payload of the one case of a returned tag whose payload is a pointer, so `res[*T, E]` and `opt[*T]` promise their success payload. The compiler never checks the promise, and a wrong one is undefined behaviour. The optimiser holds the object apart from every other pointer the caller has until the pointer escapes, so stores through it no longer keep loads of other memory in a loop. A result with no pointer, a tag with more than one pointer case, a generic returning a bare `T`, an unknown fact and a second `result` are refused. `result` takes one fact, and later facts join it as new strings (#5370).
- The pass key `merge`: adjacent constant stores become the fewest widest stores.

### Changed

- mach takes mirl 0.21.3 and requires ^0.21.3:
  - Adjacent constant stores merge, a fill that later stores cover is dropped, and aarch64 and riscv store zero from the zero register. Zeroing an 8-byte slot is one store on every target (mirl#1078).
  - Selection and the constant-time check read one answer to whether a rule depends on a value. A constant-time integer reduction packed by riscv V is split into scalar lanes instead of refused (mirl#858).

## [8.6.1] - 2026-12-12

### Changed

- mach takes mirl 0.21.2 and requires ^0.21.2:
  - The inliner sizes a callee as the target will emit it, counting address steps a load or store folds as nothing, and measures a callee called in a loop after a scratch cleanup. LangArena's Graph::DFS runs 15% fewer instructions (mirl#1143).
  - `jam` fuses a loop nest behind a runtime test that its accesses don't overlap. mach-bench's `matrix_lu` runs 18% fewer instructions at baseline x86-64 (mirl#1131).
  - A returned tag or small record no longer goes through the stack where narrow stores meet wide reloads. Calls returning a result tag run 20% fewer instructions, and `parse_f64` 7% fewer (mirl#1144, mirl#1167, mirl#1148).
  - x86-64-v3 contracts 8-lane f32 and 4-lane f64 loop bodies to `vfmadd` under `relax = ["float-contract"]` (mirl#1165).
  - vectorise and unroll emit no remainder loop a constant trip count shows never runs (mirl#1170).
  - riscv32 with V packs 64-bit lanes (mirl#1154).

### Fixed

- An untyped literal shifted takes its context's type, never the shift count's. `0xFFFFFFFFFFFFFFFF >> (64 - bits)` with `bits: usize` was refused as out of range for `u32` on 32-bit targets. A constant count at or past the width of the shifted value is refused with the shift count error (#5372).

## [8.6.0] - 2026-12-12

### Added

- `relax = ["float-contract"]` permits fused multiply-add contraction. `a*b + c`, `c + a*b`, `a*b - c` and `c - a*b` become one fused operation, rounded once instead of twice, where the target computes fma as an instruction (x86-64 with FMA, aarch64, risc-v F and D, SPIR-V), the product has no other reader, and no secret or volatile value takes part. A contracted subtraction may flip the sign of a NaN result. The default stays exact. `[profile].passes.contract` turns the pass on or off. On aarch64 vectorised loops contract to `fmla` (#5339).
- The pass key `carry`: a place a loop writes only with its own whole stores stays in a register across the loop, and its reloads go. mach-bench's `json_parse` scan loops stop reloading their parser state on every trip.

### Changed

- mach takes mirl 0.21.1 and requires ^0.21.1:
  - Every vector unit packs float floor, ceil, trunc, round to nearest, IEEE minimum and maximum, copysign and fma, bit for bit with the scalar result (mirl#1149, mirl#1151).
  - A range test `x >= lo && x <= hi` is one unsigned compare, and an ASCII letter test of either case is one subtract and one compare. mach-bench's `word_freq` runs 14% fewer instructions (mirl#1130).
  - x86 writes a small constant fill or copy as a line of stores instead of `rep stosb` or `rep movsb` (mirl#1138).

### Fixed

- `mach doc` writes fenced and indented code blocks in doc comments as they are. It escaped `<`, `&` and backslashes inside them, so `a < b` in a code block rendered with a stray backslash (#5360).

## [8.5.0] - 2026-12-12

### Added

- `$mach.build.simd` reads the build's `simd` lever, the profile's `simd` or `--set simd=...` over it, as `$mach.simd.scalarize` or `$mach.simd.require`. A library can gate code that would scalarize on some targets out of a `require` build and keep it in a `scalarize` build (#5358).

### Changed

- mach takes mach-json 0.2.0 for the language server and its generators.

### Fixed

- A comptime `$` parameter may sit among the fixed parameters before a variadic pack. `f(10, 1, 2)` against `fun f($n: i64, va: ...)` was refused as `call.arity`. Each instance is named by its comptime values and its pack's types, and forwarding `va...` counts only run-time arguments (#5342).
- The hello-world guide's TL;DR quote opens with a bold label, which the site's docs build requires. Since 8.4.0 the site could not build its guide.

## [8.4.0] - 2026-12-12

### Changed

- A variadic pack's `.len` is a compile-time value. It sizes an array type in a function body (`[va.len]u64`, `[va.len + 1]u8`), decides a `$if` gate, and passes as a comptime argument. Each instance is checked with its own count. `.len` in a parameter or result type is still refused as `array.length_not_const`, whose message now names a pack's `.len`. A gate on a pack member other than `.len` reports `pack.member` alone, where it also reported `gate.not_constant` (#5353).
- mach takes mirl 0.20.1 and requires ^0.20.1:
  - The inliner measures a callee as splitting and promotion will leave it, and expands a callee no larger than its call outside loops too. mach-bench's `ray_trace` falls from 37.1M to 27.0M instructions, and the compiler builds itself about 9% faster (mirl#1133).
  - A float divided by a constant power of two whose reciprocal is a normal number becomes a multiply by that exact reciprocal, so `x / 2.0` is `x * 0.5`, with the same result for every input (mirl#1139).
  - A piece is offered to importers only where every unit function it names is offered too, so a large private helper behind a small `pub` function stays in its unit (mirl#1135).
- The README and the hello-world, install and project-layout guide pages are reworked. Building from source is a single `mach build .` (#5354).

## [8.3.0] - 2026-12-12

### Added

- The profile pass key `unswitch` turns on or off mirl's new loop unswitching pass, which runs in optimised builds. A loop that tests a value it never changes, which is not constant, secret or volatile, is copied once for each outcome of the test, and one test before the loop picks the copy. A loop and the loops it holds may grow by 128 instructions in all. `[profile].passes.unswitch = false` turns it off. On a loop that tests a fixed mode on every trip, 500M trips go from 1.34 s to 0.76 s (#5336).

### Changed

- `#[...]` is called an attribute everywhere, never a decorator. No source spelling changes. The diagnostic keys `decorator.align`, `decorator.argument`, `decorator.arity`, `decorator.conflict`, `decorator.duplicate`, `decorator.misplaced`, `decorator.requires`, `decorator.unknown`, `decorator.not_constant` and `decorator.renamed` are renamed to `attribute.*`, with no alias. `attribute.renamed` is the only warning among them, so a profile `allow` or an `#[expect]` naming `decorator.renamed` is now refused as an unknown key. Diagnostic messages that said decorator now say attribute. The reference page `doc/language/decorators.md` is now `attributes.md` and the guide's `decorators` page is now `attributes`, and the site redirects the old guide page. The core skill is titled Mach 8, and its attribute table lists `convention("platform")`. A unit test fails when the compiler's attribute table names an attribute that the reference's grammar listing or the core skill's table leaves out (#5345).
- mach takes mirl 0.20.0 and requires ^0.20.0:
  - The vectoriser's search draws a candidate out of the loop only when it fails both the first test and the last test of the loop's chain, not just the needle's first byte. mach-bench's `str_search` goes from 1.39x to 0.34x of clang -O3 at x86-64-v3 (mirl#1115).
  - A block parameter that every edge sets to one value is replaced by that value, which keeps optimised builds of long repeated code linear in time (mirl#1109).
  - On risc-v and aarch64 a constant formed from the zero register is shared, and an operand that is zero in every bit is read from the zero register (mirl#1110).

### Fixed

- mach-bench's `nbody` gets back the code mirl 0.19.1 made for it. In 8.2.0 the vectoriser drew a search out of nbody's triangular pair loop, which tests only its index, and mirl 0.20.0 draws a search only when the test reads memory the loop steps through (mirl#1127).
- An atomic the build's extensions cannot make is refused as `target.unsupported_op` at its source location, naming the operation and what to select in the target's `isa` or `ext`. mach used to report `compiler.internal`. Examples are riscv with Zaamo alone, x86-64's 16-byte compare and exchange without cx16, and rv32's 64-bit atomics without Zacas (#5332).
- A module that its own module-scope `$error` refuses reports only its `$error`s. It used to report `use.unresolved` as well, for each `use` or `fwd` whose path named no module, which broke comptime-control.md's contract (#5346).

## [8.2.1] - 2026-12-12

### Fixed

- A target that must name its instruction set lists one it can build with. `mach info targets` and the `target` record's `isas` now lead with the target's floor, marked as the default: the first instruction set its first convention accepts, or that set with what the convention requires added. For freestanding-aarch64 that is `armv8-a+fp+simd`, where 8.2.0 led with `armv8-a`, which every aarch64 convention refuses. The floor is read from the same requirement the build checks and is assembled again to confirm it. Such a target must still name its isa (#5343).
- A private function called inside a local `val` or `var` initializer stays private to its unit. mach counted the call as one in a module-level initializer, which may be lowered elsewhere, and so named the function `program`, which kept it from being inlined or dropped. mach-bench's `ray_trace` runs 2.9% fewer instructions and `json_parse` 2.0% fewer (#5338).

## [8.2.0] - 2026-12-12

### Added

- `mach info targets` lists what each target accepts beyond its parts. The table gains an `emit` column with the `--emit` views the target takes (`ir`, `ir-opt`, and `asm` where its code generator writes masc listings). Below the table, a `target isa` section lists each target's instruction set levels with its default marked `*`, and an `arch ext` section lists each architecture's extension names once. Under `--report json` and `lines`, the `target` record gains `isas` (choice records, the default first and marked), `exts` and `views`. Every list is read from the tables the compiler checks `--isa`, `--ext` and `--emit` against, so a name listed there is one the compiler accepts. The records stay schema 4. mach requires mink ^0.10.5 and mirl ^0.19.4 (#5330).

### Changed

- mach takes mirl 0.19.4, whose code generation is smaller and faster:
  - std's release `.text` on linux-x86_64 is back to 7.17's size, 577,695 bytes against 8.1.0's 627,689. mach-bench's `fib` matches 7.17.1 instruction for instruction (mirl#1083).
  - A ladder of selects is if-converted at any depth. A three-way compare is branch-free on x86, aarch64 and riscv64, and the cb rows of mach-bench run about 2.5 times faster (mirl#1094).
  - The vectoriser draws a search out of a loop whose trips mostly only test and step. mach-bench's `str_search` goes from 9.2x to 0.93x of its baseline (mirl#1093).
  - The same search draw also fires on a loop whose first test is pure index arithmetic, such as nbody's triangular pair loop. That makes mach-bench's `nbody` about 20% slower than 8.1.0, 16.80M instructions against 13.94M. The next mirl release fixes it (mirl#1127).
  - The register allocator keeps each loop's blocks together in its linear order, so its scan no longer grows as loops times function size, and the value map settles each loop before the code past it (mirl#1054).
  - mirl 0.19.3 put a public store's flag on the shifts and address arithmetic of a value stored whole in pieces, which its verifier refuses, so every optimized build of such a value failed. No mach release took 0.19.3, and 0.19.4 carries the fix (mirl#1118).

### Fixed

- The asm skill no longer describes an `asm.syntax` quirk. An extension instruction the target does not admit is refused as `asm.extension` whether its operands are literal registers or `{name}` operands, as masc 0.8.1 reports it. A refusal test covers the named-operand case on x86_64 and riscv64 (#5239).

## [8.1.0] - 2026-12-11

### Added

- `mach dep info` shows one dependency in depth, in the readout `mach project info` uses. `mach dep info <source>` reads a remote the project need not declare at its latest release: its manifest, the targets and dependencies it declares, and its releases newest first, each with its date, the compiler range it states and whether that range admits the running compiler. `mach dep info <path> <name>` reads a dependency of the project's closure and adds how the root declares it, its pin and the state of its copy, who in the closure requires it and by what range, and for each release whether the root's range and every other requirer's range hold it, checked against the release directly. A release a range refuses, or that the source takes as no candidate, is explained by a sentence naming the constraint and who states it. `--targets`, `--deps`, `--requirers` and `--releases` choose sections, `--version <v>` reads another release, `--all` lists every release, and `--offline` answers a declared dependency from its copy. mach requires mach-git ^0.5.2, which reports each commit's time (#5319).

### Changed

- Report records are schema 4. `mach project info`'s targets, profiles, artifacts and deps are row records of their own (`project_target`, `profile`, `artifact`, `dependency`), no longer members of the `project` record, and an `override` record follows a declaration for each requirement it replaces. Every command taking `--report` writes records under `json` and `lines` and nothing on stdout but what it exists to print: `mach dep list` writes `dependency` records, `mach dep outdated` `outdated` records, `mach build --plan` a `plan` and its `plan_unit` records, `mach check --declassified` `declassified` records, `mach --version` a `version` record and `mach test --list` its `case` records alone, and `mach dep verify` and `mach skill --export` leave out their results. `mach migrate` writes what it leaves for the person as `migrate.note` notes on stderr, where it printed them on stdout (#5320).

## [8.0.2] - 2026-12-11

### Changed

- mach's own tree pins its dependencies in `mach.toml` and no longer commits `dep/`, its gitlinks or `.gitmodules`. It states `mach = "^8"`, and building it needs mach 8.0.1, the first release that reads the pins and fetches every source the tree names. CI and CD seed from 8.0.1 and pull `dep/` before each stage (#5274).
- mach's dependencies move to the releases that admit only mach 8: std 10.9.1, mirl 0.19.1, masc 0.9.2, mink 0.10.4, mach-git 0.5.1, whose remotes share one fetch loop, tls 0.19.2, http 0.26.2, fetch 0.1.4, pki 0.5.2, and the rest of the closure (briar-systems/mach#5311).

### Fixed

- A path dependency's copy leaves out the `dep/` and the manifest's work directory of every project nested in its source, as it already did for the source's own. A library whose demos depend on it with `path = "../.."` copied every other demo's realized `dep/` into each demo's copy, which doubled in size per demo. A copy made before this keeps none of those directories after its next pull (#5322).
- `mach dep list` and the dependency table of `mach project info` no longer read their rows after freeing them. Each row borrowed its name, version and source from the root manifest, and an override's text from the closure, and `list` freed both before the rows were printed. A row now holds its own strings (#5325).
- `mach dep update` and `mach dep pull` no longer crash with SIGSEGV when they open an https source. mach-std's I/O runtime released a table it had never made when it started, so whether a run crashed depended on what the stack held, which is why the order of a manifest's `[dep]` tables changed the outcome. Needs std 10.9.1 (#5318).
- An asm block naming a value in part of the register class that holds it builds. Examples are a `vec[4, f32]` in an xmm operand under avx, where it is held in ymm, and an f32 in a legacy `movss` under avx512f, which is placed in xmm0 to xmm15. Where masc settles the part as a whole low view, the value is named through that view with no copy. Otherwise it is copied into a register of that part around the block. Needs mirl 0.19 (mirl#878).
- mach 8.0's own binary is back to 7.17's size and build time. mirl forwarded a member out of a stored aggregate wider than mach's own convention carries in registers, which took apart word by word a tag returned by reference and stored whole. That made 8.0's binary 41% larger and its builds 20% slower. mirl 0.19.1 builds such a value in place (mirl#1085). mirl 0.19's selection of inline operands in part of a register class (mirl#878) also made compiles 18% slower through masc's count of a class's held registers, which masc 0.9.2 keeps as a lookup (mirl#1086). Building std at release takes 37.1G instructions, against 7.17.1's 37.7G and 8.0.1's 45.0G (#5316).
- A local whose address escapes no longer shares its frame storage at release with values spilled while it is in use. A store into it ended its lifetime for frame sharing, so a value spilled earlier could take its storage and overwrite it. mach-quic read a stale `u64` it had passed by address. The fault has been in mirl since 0.16 and 7.17. 8.0's convention exposed it, since a call's multi-word result now comes back in registers and is spilled. Needs mirl 0.19.1 (#5317).

## [8.0.1] - 2026-12-11

### Fixed

- `mach dep pull` and `mach dep update` realize a closure of more than 16 git sources over https. Every source held a TLS session of its own while its table was open, and a process has 16, so the 17th failed with `network: request failed, cause 13`. mach's own tree has 17. Every https source now runs on one shared connection loop, so sources on one host share one connection. Needs mach-git 0.5 (#5309).
- On Windows, `mach dep pull`, `dep update` and every other command that reaches an https source verify against the whole ROOT store. mach-tls held at most 256 trust anchors, and a Windows ROOT store holds more, so every https source was refused with `this host's trust anchors are past mach-tls's bounds`. mach-tls now holds every anchor the store holds (#5312).

## [8.0.0] - 2026-12-11

### Added

- A private `https://` git source is reached with a credential for its host. As git does, a source is opened without one, and only a source that answers 401 is opened again with the credential found for its host, as basic authorization. mach looks, once per host, in order, in `MACH_GIT_TOKEN_<HOST>`, in its own `credentials.toml` (`[host."github.com"] token = "..."`, with an optional `user`) in its config directory, `$XDG_CONFIG_HOME/mach` or `~/.config/mach` on Linux and macOS and `%APPDATA%\mach` on Windows, and in git's stored credentials, read without running git: `~/.git-credentials`, `$XDG_CONFIG_HOME/git/credentials`, the Windows Credential Manager and the macOS keychain. A credentials file other users can reach is refused, naming `chmod 600`. A 401 or 403 is refused as `dep.fetch`, naming the place whose credential was refused or every place mach looked in, and the refusal of an `ssh://` or `host:path` source points at the `https://` URL and a token (#5261).

### Changed

- **Breaking:** `mach migrate` moves a project from mach 7, where it moved one from mach 6, whose rules are retired: a mach 6 project migrates with mach 7 first. It writes a `[project].mach` range only 7 admits as `^8`, leaving one 8 admits as written, and the x86 `asm` spellings masc 0.8 renamed (`lgdtw` and its family, `ljmp`, `lcall` and `fword`), each encoding the same bytes. It reports and leaves as written a git dependency with no `pin`, a `git` source that is no `https://` or `file://` URL, an `atomic.sub` intrinsic and the `ext fun` declarations `mach check` holds to the C convention (#5307).
- **Breaking:** this is mach 8, and a manifest whose `[project].mach` admits only 7, such as `^7`, is refused with `mach.version_unaccepted`, a dependency's included. `mach init` writes `^8`. A library meant for both majors states `>=7.17.0, <9`, which 7.17 and 8 both read, and mach's own dependencies do.
- **Breaking:** a function or function type that states no `#[convention]` is called by mach's own convention, where it was called by the platform's. A symbol boundary keeps the platform's: `ext fun`, and a function with `#[symbol]`, `#[export]`, `#[weak]` or `#[naked]`, and the entry. A function type that C, the OS or firmware calls through must be marked `#[convention("platform")]`. A platform signature that takes or returns a function type of mach's convention is refused as `convention.boundary`, and a definition replacing an imported `#[weak]` default must state the default's convention (`convention.weak`). A function named where a function type of the other convention is expected gets an entry, `<link>$platform` or `<link>$mach`, merged where the format merges and weak otherwise, unless the target places the signature alike under both conventions, in which case the function itself is named. `MACH_CONVENTION_REPORT=1` notes each cast between a mach-convention function type and an address or integer as `convention.address`, an audit aid and never a rule. 7.17 accepts the attribute with no effect on code, so a source can be marked before it moves (#5284).
- Every function mach lowers states which code may name it. `ext` and a function with `#[symbol]`, `#[export]`, `#[weak]`, `#[section]`, `#[at]` or `#[gpu.stage]` are foreign, every other `pub` function and every generic instance are the program's, and a private function no other object names is the unit's own, which mirl may expand into its callers and erase. A private function named by a generic, comptime or pack body, by a module `val` or `var` initializer, or other than as a call's callee stays the program's (#5271).
- **Breaking:** `#[intrinsic("mirl", "ir", "atomic.sub", ...)]` is refused, since mirl 0.17 has no `atomic.sub` operation. Declare `atomic.add` and pass the negated value, which mirl lowers to the target's subtract where it has one. A splat is written as mirl's `vbuild` that repeats the scalar in every lane (#5294).
- **Breaking:** each artifact's `--emit` views are a subtree of their own, `<work>/ir/<artifact>/<module path>.mirl` and likewise under `ir-opt/` and `asm/`, a dependency's artifact named `<dependency>.<artifact>`. A cell that fails removes only its artifact's subtree, where it removed every artifact's views, and two artifacts that compile one module no longer write one file (#5188).
- **Breaking:** an `ext fun` parameter or result must be a type with a C meaning, and the declaration is refused with `ext.type` otherwise: a tag, or a record or union holding one, an integer wider than the target's C convention states (`u256` and wider everywhere, `u128` and `i128` on Win64, arm64ec and wasm, whose conventions state no `__int128`) and an array by value. A pointer to any of them is still taken, and so is an array field of a record (#5240).
- **Breaking:** a dependency's pin lives in the manifest. `mach dep add` and `mach dep update` write it as the `pin` key of its `[dep.<id>]` table, the identity its source realizes it at (a full commit id for git), and `mach dep pull` realizes exactly that pin. An identity the root reaches only through another dependency is pinned by a `[dep.<id>]` table holding `pin` alone. A project pins the same way in a repository, in a subdirectory of one, or in none, and there is still no lock file. A manifest with no pins is pinned whole by one `mach dep update <path> --all`, and `pull` refuses a git dependency the root manifest does not pin, naming that command (#5260).
- **Breaking:** `dep/<id>` holds plain files: the dependency's files at its pin, without its own `dep/` or anything of git, and a `.mach-realized` file naming the identity it holds. `pull` leaves a directory already at its pin as it is and replaces anything else whole. `mach dep pull` rebuilds `dep/` from the manifest alone, so a project may leave `dep/` out of its repository, and the `.gitignore` `mach init` writes now ignores `/dep/`. A symlink in a realized dependency must resolve inside it, checked at `pull` and `verify`, as a checkout's was. `verify` checks each dependency holds its pin as plain files, reading nothing from a source, so a `tag/` or `branch/` selector is checked by `update`, never by `verify` (#5260).
- `mach dep list` reads each pin from the manifest and shows `stale` for a dependency `dep/` holds at another identity. Results name a pin under `pin`, where they named a commit under `commit`. `--offline` reads nothing from a source: a command that needs a release listing, the identity a `tag/` or `branch/` names, or files `dep/` does not hold is refused (#5260).
- **Breaking:** a path dependency's copy is its whole source directory except the `.git`, `dep/` and work directory at its top. mach no longer asks git which files a source in a work tree keeps, so an ignored or untracked file in the source is copied, and a nested project's own `dep/` and build output inside the source are copied too (#5261).
- **Breaking:** mach reads a git source itself through mach-git and never runs a `git` program, so a host needs no git to add, update, pull or verify a dependency. A source is an `https://` or `file://` URL. `ssh://`, `git://`, `host:path` and plain `http://` are refused, naming the transport. An `https://` source is verified against the host's trust anchors, which mach-tls loads from the Windows `ROOT` store, macOS's `/etc/ssl/cert.pem` or a Linux distribution's bundle, and `SSL_CERT_FILE` replaces them. A pin is realized by fetching its one commit at depth 1, and a release listing reads every candidate's `mach.toml` in two fetches. `dep update . --all` on mach's own dependencies takes half the time it did, and a `dep pull` with nothing to realize takes about 10ms (#5261).
- `mach init` makes its repository through mach-git, on the branch `main` (#5261).
- On a host that cannot run mach-git, such as `wasi-wasm32`, no git source is reached: every dependency command behaves as under `--offline`, and `mach init --git` is refused (#5261).
- **Breaking:** `mach init` makes no `.git`, no `.gitignore` and no other git file unless `--git` asks for a repository, which comes with a `.gitignore` of `/out/` and `/dep/`. `--kind bin|lib` chooses the artifact, with `bin` the default. `--no-std` declares no std, reads nothing from the network and writes an empty library entry. An executable without std needs a runtime init cannot write, so `--no-std` with `--kind bin` is refused as `cli.flag_conflict`. The flags compose (#5262).
- **Breaking:** asm blocks are masc, mach's own assembly, and no longer read nasm's or GNU as's spellings where masc has its own. On x86, `lgdt`, `lidt`, `sgdt` and `sidt` are spelled the same at every code width, and `lgdtw`, `lgdtd` and the other width-suffixed forms are gone (#5276). Far transfers are `jmp sel:off` and `call sel:off`, with `word` or `dword` before the selector naming the other offset width, `jmp far` and `call far` with a required `word`, `dword` or `qword` naming the pointer's offset width, `retf` and `retfq`. `ljmp` and `lcall` are gone (#5278). The language reference and the asm skill topic describe blocks as masc and list these spellings.
- An asm instruction that has no form at the code width it is read at, such as a direct far jump under `.code64`, is refused naming the widths it has one at, instead of asking for an extension to be selected (#5278).

### Removed

- **Breaking:** mach no longer writes gitlinks or `.gitmodules`, and reads none: a git dependency is no longer a submodule, and a pin recorded only as a gitlink is not a pin. Run `mach dep update <path> --all` once to write the pins into `mach.toml`, then delete the gitlinks and `.gitmodules` (`git rm --cached dep/<id>` for each, and `git rm .gitmodules`). The diagnostics that checked them are retired: `dep.dirty`, `dep.fetch`, `dep.gitmodules_mismatch`, `dep.ignored`, `dep.index_conflict`, `dep.no_repository`, `dep.not_gitlink`, `dep.not_repository_root`, `dep.slot_occupied`, `dep.tree_mismatch` and `dep.unstaged`, and the `fetched` result with them (#5260).
- **Breaking:** a `[dep.X] git` source must be a URL. A local filesystem path, relative or absolute, is now refused as `manifest.invalid_value` at the key, in the root manifest and in every dependency's manifest, and `mach dep add --git` refuses one too. A manifest that declared `git = "../lib"` and built before is refused now. Declare the source as `path = "../lib"` for local development, or as `git = "file:///abs/path/lib"` to keep git selection. The rule that resolved a relative `git` against its manifest's directory is gone (#5258).
- The scratch repository under the system temporary directory and its lock file, and the diagnostic kinds `git.command`, `git.missing` and `git.output_malformed`, which are retired. `dep.fetch` names a source that could not be read (#5261).
- **Breaking:** `mach init --lib`, `--no-deps` and `--no-git`, replaced by `--kind lib`, `--no-std` and the default of no repository (#5262).

### Fixed

- `--emit ir` of a build that adds extensions over its instruction set, such as a target with `ext = ["x86-64-v3"]` or `--ext avx2`, states them in each module's target statement, so `mirl compile` on the text opens the build that compiled it. It stated the baseline alone. Needs mirl 0.18 (#5241).

## [7.17.1] - 2026-12-11

### Changed

- A module-scope `$name(...)` statement that declares nothing is refused (`syntax.expected_decl`), and so is an uncalled `$error` (`$error;`, `$error.x()`, `syntax.expected_token`). These were accepted and silently did nothing, so a module-scope `$error("...")` never failed the build. A program holding one stops building: move a `$error` into a `$if` arm that declares, or delete the statement (#5237).
- A release is published only once every host's archive and `SHA256SUMS` are attached. CD creates it as a draft holding every file, then publishes it, so the installers never see a release whose archive is missing (#5250).

### Removed

- `doc/skills`. `mach skill` prints the skill the compiler ships with (#5234).

### Fixed

- The language reference no longer claims checks the compiler does not make, documents x86 code width and the `ext var` type rule, and gives a boot sector example that builds in the corpus (#5240, #5263, #5279).

## [7.17.0] - 2026-12-10

### Added

- `#[convention("mach")]` and `#[convention("platform")]` on a function or a `def` of a function type. The convention is part of the function type, published in the module's interface and spelled in type names. A function named where a function type of the other convention is expected converts, and a function value of one convention never passes as the other (`type.mismatch`). A C-variadic function is only ever platform. 7.17 accepts the attribute with no effect on code, so the 8.0 seed can read sources that mark their foreign-facing function types (#5286).

### Changed

- An extern global declaration states the alignment its definition holds: the `#[align]` it was given, the type's own, and the target's array floor, with no floor for `#[at]`. Code reading another module's aligned array may now use aligned vector loads (#5273).
- mirl 0.16.0: every atomic selects at every ordering on every target, aarch64 pairs loads and stores (`ldp`/`stp`), comparisons fold into fewer opcodes, loads fold into compares, and vector accesses state the alignment they prove.

### Fixed

- `--emit asm` at the release profile no longer fails on optimised code holding an instruction encoding with no assembly spelling. masc 0.7.1 lists such an instruction as bytes, and mirl 0.16 selects the short form of a rotate by one.

## [7.16.0] - 2026-12-10

### Added

- `#[intrinsic("mirl", "ir", ...)]` names mirl's atomic operations and its fence, their memory orderings stated after the name, as `#[intrinsic("mirl", "ir", "atomic.add", "seq_cst")]` and `#[intrinsic("mirl", "ir", "atomic.cmpxchg", "seq_cst", "acquire")]`. The orderings are checked against the operation's row, and a missing, extra, unknown or disallowed one is refused as `decorator.argument`, naming the operation and the orderings each of its slots takes. A compare and exchange returns the value it found, which is the one expected exactly where it succeeded. An architecture's intrinsic stating options is refused as `decorator.arity` (#5256).
- `load = "delayed"` is accepted on a `source = "local"` link entry, so a vendor DLL's own import library can be delay-loaded. The file carries the delay in its own link request, and the link reads the DLL names from the library's members. A delayed static library is refused at its `load` key (#5254).

### Changed

- Builds against mirl 0.15.0, mink 0.9.0 and masc 0.7.0. mirl adds unroll and jam, product-sum reductions with half products and truncated counters, mergeable literal sections, tail duplication, factored address forms, and a riscv vector configuration carried across blocks. The optimization pass lists in manifest.md name `jam`.
- A record, union or tag literal assigned through a pointer (`@p = T{...}`, `l.host = Host{...}`) is built in place in the pointee where the literal makes no call, follows no pointer and reads nothing whose address exists, instead of through a stack temporary (#5228).
- Literal addresses may be shared across modules, as in C: two equal literals, or one and the tail of a longer one, may have one address. The language reference says so (#996).
- `--emit ir` and `--emit ir-opt` write each module's text as `<module path>.mirl`, where they wrote `<module path>.ir`, so the files under `ir/` and `ir-opt/` move. The text is mirl source the mirl parser reads back, named as mirl's own corpus names it (#5252).
- `--emit asm` writes each module's listing as `<module path>.masc`, where it wrote `<module path>.s`, so the files under `asm/` move. The listing is masc's own assembly language, which masc reads back to the same object, and it is not a `.s` source for GNU as or llvm-mc (#5253).

### Fixed

- manifest.md's optimization pass list names `coalesce`, `strength` and `recurse`, and a unit test now holds both of the page's lists to mirl's passes in order (#5227).
- A refused import, such as a member declared only in an unselected `$if` arm, no longer reports `name.unresolved` again at every use of its name (#5248).
- A PE target's refusal of `sections = false` points at the value in mach.toml (#5225).
- The language server's comments pass the doc-markers check (#5229).

## [7.15.0] - 2026-12-10

### Added

- `[link.X] load = "delayed"` has a PE image load a system DLL on the first call into it. The program supplies the binder `__delayLoadHelper2`, MSVC's `delayimp.lib` or its own function, and manifest.md's Delay-loaded DLLs section covers both and the `LoadLibraryA` probe. It is refused on every format but PE, on ARM64EC, for a DLL another entry loads at start, and when nothing defines the binder (#5230, briar-systems/mink#231).
- `mach skill` serves the agent skills the compiler carries, embedded from `src/skill/`: with no topic the core skill and the index of topics, with a topic that topic, and with `--export <dir>` every skill written as `<dir>/<name>/SKILL.md` with `name` and `description` frontmatter. An agent reads the skills of the compiler it runs, and an integration needs no release of its own when a skill changes. The skill text is the one `doc/skills/mach` held, with its commands as the `cli` topic (#5232).
- The skills are reworked into a lean core and seven topics an agent loads when its work calls for them: `cli`, `std`, `comptime`, `asm`, `ffi`, `secrecy` and `gpu`. Each is checked against the compiler: its complete samples build and every `# wrong:` line is refused with the key it names. An exported core ends with the index of topics as the skills an export writes (#5233).

### Changed

- Builds against mirl 0.14.0, mink 0.8.0 and masc 0.6.0. From mirl:
  - recursion rewritten into loops and accumulators, and self calls expanded into themselves (against gcc `-O3`, recurse_fib went from 4.35x to 1.24x and tree_sum from 2.00x to 1.41x)
  - AVX2 integer reductions and widening products, and the rest of a wide vector loop run at each narrower unit
  - large arrays placed at the widest vector unit the build selects, with string and constant literals keeping their own alignment
  - a zeroed local vector kept in a register, and known-length fills lowered to the target's fill instruction
  - x86 folds an unrolled index's offset into its addresses

  On mach-bench at baseline x86-64, the like-for-like geomean is 0.80x of gcc 16.2 `-O3` and 0.87x of clang 23.1 `-O3`, against 0.88x of gcc for 7.14.0 (Ryzen 7 5800X3D, best of 3 rounds of 7, every checksum bit-identical). At x86-64-v3 it is 0.77x of gcc and 0.99x of clang.
- An aggregate literal assigned to a local, or nested in another literal, is built in place where nothing it evaluates can see the place, where it was built in a temporary and copied. In mach's own release build the literals copied through a temporary drop from 1,011 to 168 (#5084).
- Literal globals are marked so they keep their own alignment when mirl widens large data (briar-systems/mirl#980).
- `mach test --list` writes the test objects it names (#4983).
- The language reference states that pointer arithmetic leaving the address space is not defined (#5243).

### Fixed

- A link refusing a name nothing defines points at the `ext` declaration of that name (#5224).
- `kind` on a versioned shared library name such as `libm.so.6` is refused as it is for `ws2_32.dll`. A bad `--isa` or `--ext` on an entry build no longer names a `mach.toml` that doesn't exist. `{artifact.<id>.out}` in a local link path builds with `need`, as manifest.md says. A message no longer reads "a artifact" (#4983).
- `doc/guide/cli.md` lists `mach project` among the commands (#5233).

## [7.14.0] - 2026-12-10

### Added
- `[profile.X] fold = "none"|"safe"|"all"` chooses mink's identical code folding, also through `--set`. Release defaults to `safe` and debug to `none`. Under `safe` only functions whose address no one takes fold, read from the address significance every object mach writes states. It folds on linux, windows, darwin and wasm, and constant-time code never folds with ordinary code (briar-systems/mink#231).

### Changed
- Builds against mirl 0.13.0, mink 0.7.1 and masc 0.5.0, through mirl 0.12.0 and mink 0.6.1 first (#5210, briar-systems/mink#231). From mirl:
  - pair-unrolled counted loops and stride strength reduction
  - rotates
  - shared and rematerialised constants
  - frame slots as x86 address bases
  - vectorised widening byte sums and compare counts (u8_sum and u8_count now beat C at -O3 on x86-64)
  - BTI and IBT landings with the GNU property
  - at x86 AVX levels, 128-bit copies stay 128-bit, SSE is VEX encoded, and `vzeroupper` is placed, where code was up to 147x slower at x86-64-v3
  - BMI1 and BMI2 forms
- On vulkan-spirv without `Int8` or `Int16`, a narrow module value read through memory is carried at 32 bits like a local. A narrow member of an aggregate, or a narrow array in module memory, is refused as `spirv.capability`, naming the capability it needs (briar-systems/mirl#753).
- The language server allocates from the command's heap instead of a page per allocation. On mach's own tree its worker settles at 3.3 GiB in 26 s, where it peaked at 13.3 GiB and took 142 s (#5216).
- Numbered and collision-suffixed locals are named for what they hold (#4484).

### Fixed
- The language server checks a file under the target and artifact that reach it, so a module gated out for the host, or reached only by another artifact, gets diagnostics. A project declaring no target for the host no longer refuses every buffer. `maxWorlds` bounds how many target and artifact worlds it holds (#5151). Two smaller fixes are in the same release (#5165, #5166).
- The language server leaked a page on every manifest load (#5157).
- `mach dep update` fetches a `commit/<sha>` selector its checkout doesn't hold, where it refused with an offline error naming `--offline`, which was never passed (#5219).
- On SPIR-V, a function taking a pointer and declared in another module read the wrong typing frame when its class copy was lowered (#5211).
- `--set` through a table offers only a spelling `--set` writes, where it suggested `isa` and `ext`, which it then refused (#5208).
- The release notes read a squashed pull request's number (#5206).
- A SPIR-V resource variable with no descriptor set and binding has mach wording under `spirv.interface` (briar-systems/mirl#972).

## [7.13.0] - 2026-12-09

### Added
- `mach project info|get|set|unset|add|remove|rename|keys|edit <path>` views and edits a project's `mach.toml`. Every edit is applied to the text, reloaded and checked as a build reads it, then written atomically or refused, keeping comments and formatting. `keys` and `info <key>` describe each key with its domain, read from the manifest and from mink's and mirl's catalogs. `edit` is a terminal editor on loom, with a reference under `?`, find under `/`, pickers for every key that takes one of a set, and a review of the diff before anything is written, and falls back to `$VISUAL` or `$EDITOR`. Under `--report json` and `lines` the page is a `project` record and each key a `key` record, and a change is a `manifest.edited` note (#5200).
- A target declares the optional facts its host offers, as `facts = ["scalarBlockLayout"]`. On SPIR-V that fact holds every block and the memory a physical pointer reaches to Vulkan's scalar block layout, and a layout refusal the scalar layout would keep notes the `facts` key. mink refuses an unknown or repeated name at the key, and a target's facts are part of its fingerprint (#5201).
- The installers take a range in `mach.toml`'s grammar, as `MACH_VERSION='^7'` or `sh install.sh '~7.12'`, and install the newest published release that satisfies it. An exact version and an empty value install as before (#5184).
- A failed or blocked build names each output its removal took from an earlier build, in the result and as a `removed` record under `--report json` and `lines`. `mach clean` writes the same records. A first build that fails names nothing (#5193).

### Changed
- `mach fmt` separates a trailing comment from its code with two spaces, and aligns the comments of consecutive lines that each end in one, at one indentation with no blank line between, to one column. Source formatted by an earlier release fails `mach fmt --check` until it is formatted again (#5186).
- Builds against mach-std 10.6.0, mink 0.6.0, masc 0.4.0 and mirl 0.11.0, and depends on loom 0.1.1, new, for `mach project edit`. CI and CD seed from 7.12.0 (#5200).
- Through mirl 0.11.0 SPIR-V lays a vector out as the hosts that share its memory do: a vector of 16 bytes or more aligns at 16 and is rounded up to it, and a narrower one aligns at its component, so `{ f32, f32x4 }` places its vector at byte 16 as x86-64, AArch64 and wasm32 do, where SPIR-V placed it at 4 and the std430 check refused the block. A record holding a vector of 16 bytes or more changes layout on SPIR-V (briar-systems/mirl#943).
- A target's extensions and facts have no fixed limit, and `extension.too_many` is retired (#5201).
- `main` is the only long-lived branch. Releases are tagged on it, and CD refuses a tag that is not on `main` (#5183).

### Fixed
- `mach init --lib` writes `#[testing] use std.runtime;`, so a library's tests have a process entry and its archive carries no runtime entry, where every library archive held one. The diagnostic for a missing entry names the test-only use (#5190).
- Duplicate artifact output paths are judged once per command across every declared target and profile, with `output.collision`, after `--work-dir` and `--set` apply. A collision under a cell the command did not select was missed, and a command over several cells repeated the refusal for each (#5191).
- On SPIR-V a load, store, slot or global holding a PhysicalStorageBuffer pointer carries its layout alignment of 8, and a pointer is laid out in the space lowering holds it in, so a module-level `$size_of` or `$align_of` over a pointer agrees with the same intrinsic in a body. A refused layout intrinsic reports its reason once, at the intrinsic. A `val` holding a logical pointer binds to its value where it took a slot, and a pointer `var` with no initializer is declared at its first assignment when nothing can read its zero. `$mach.build.pointer_width` is the physical width under PhysicalStorageBuffer64, where it was 0 on every SPIR-V build (#5192).
- A glob with no directory before its first wildcard, as `*.mach` or `**/day*.mach`, returned `./`-prefixed paths, so a `[family]` over the whole source directory refused every member. Its paths are bare, as `aoc.2026/day01` (#5197).
- On windows a manifest glob reaching into a subdirectory returned `\`-separated paths, so a `[family]` over a subdirectory refused every member there. A match joins its path with `/` on every host (#5203).

## [7.12.0] - 2026-12-08

### Added
- A `val`, `var`, `def` or `fwd` written on one line takes the comment trailing that line as its docstring when no comment sits directly above it, so `pub val LIMIT: u32 = 64; # the most a batch holds` is documented. `mach doc`, hover and every other reader of docstrings see it.

### Changed
- `mach doc` lays a module page out in sections, in source order within each: Constants, Variables, Types, Functions and Forwards. A function is no longer listed "On" a type its parameters or return type name, and a constant no longer under the type it is declared with.
- `mach doc` lists every `fwd` of a module as one row of its Forwards table: the name, the kind of what it forwards, the declaration or module it comes from, linked, and its summary, borrowed from the forwarded declaration or module when the forward has none. Each was an entry under its own heading with a paragraph of providers. Arms of a declaration that declare alike are shown once, where each was shown with its condition.

### Fixed
- `mach doc` documented a forward of a whole module, such as `fwd std.types.bool;`, as forwarding the first of several providers that differ, followed by a lone "Otherwise". It is a row of the Forwards table linking the module.

## [7.11.1] - 2026-12-07

### Fixed
- On SPIR-V a conversion of a float to an integer is clamped in the shape 7.10.2 used, one condition choosing both the converted value and the saturated one. 7.11.0 gave the same values in a shape an NVIDIA driver runs slower: 7% in a loop of conversions, 2% in a hash that converts twice a round. Builds against mirl 0.10.1 (briar-systems/mirl#933).

## [7.11.0] - 2026-12-07

### Added
- `#[gpu.coherent]` on a `rec` makes every load and store of that type's storage coherent, so memory a physical pointer reaches, which no `"coherent"` qualifier of a `#[gpu.storage]` binding reaches, can be shared between invocations with plain writes. It follows `#[volatile]` in every respect: it is a property of the declared type, the access decides by its path, an indirection ends the walk, and lowering marks each access in the IR. On SPIR-V a coherent access carries `NonPrivatePointer` with `MakePointerAvailable` or `MakePointerVisible` under the Vulkan memory model, and under GLSL450 goes through a `Coherent` member when it is made through a physical pointer, or decorates the storage buffer it reaches. It orders nothing. A `uni` or `tag` is made coherent as a member of a decorated record, and the decorator anywhere but on a `rec` is refused with `decorator.misplaced`. (#5172).

### Changed
- Builds against mirl 0.10.0 and masc 0.3.0.
- Through mirl 0.10.0 the optimizer follows a pointer that has no byte representation, as every pointer into a SPIR-V buffer, variable or interface block is, and knows two SPIR-V storage classes of different memories never hold one byte. Loads of such memory are forwarded, merged and moved out of loops there as on every other target, where each was kept (briar-systems/mirl#913, briar-systems/mirl#914). A plain load of memory another invocation writes may therefore be made once where the source made it in a loop. An atomic, a barrier, a call the optimizer cannot see through and a `#[volatile]` type still end what is held, so a value that must be read again each time is read through one of those.
- Through mirl 0.10.0 a local record that is loaded, stored, filled or copied whole is taken apart into its members and held in registers, where one whole access kept it in memory (briar-systems/mirl#920), and a call that passes a pointer the target passes for nothing, as a whole local or a parameter on SPIR-V, is expanded inline by the same limits as any other, where a pointer argument refused it (briar-systems/mirl#917).
- Through mirl 0.10.0 a shift by a run-time amount is bounded and a multiply by a constant is put in its cheaper form before the optimizer folds, so the bound and the form are simplified with the rest, and on SPIR-V a conversion of a float to an integer is the clamped selects the optimizer can see and fold, where the emitter wrapped every one (briar-systems/mirl#912).
- An `#[intrinsic]` call's effects are read from its instruction's row through mirl 0.10.0's `row_declaration`, where every call was lowered as reading and writing all memory. A row its instruction set states is a value, as GLSL.std.450's `Sqrt`, `FMix` or `Floor` and `OpDot`, is a pure operation the optimizer merges, moves out of loops and deletes when its result is unread. A row that is no value, accesses memory, orders nothing and transfers no control declares the reads and writes its row states. Every other row, a barrier, an atomic, a group operation, a derivative, a clock read and every row its set states nothing of, reads and writes all memory as before. Across the 11 release shaders of a compute ray marcher, 7 modules shrink by up to 180 bytes, with fewer `OpExtInst`, `OpDot` and `OpLoad`, and every module passes `spirv-val`. No register target's output changes (#5171).

### Fixed
- A vector lane written alone into a `#[volatile]` record (`blk.v[1] = x`), and a tag's discriminator read by a `sel` or by the check of a guarded payload in a `#[volatile]` place, are volatile accesses. Each was a plain load and store, though every access of a volatile type's storage is volatile (#5172).

## [7.10.2] - 2026-12-04

### Changed
- `mach.editor` is internal. The supported surface of the compiler is the command line, the manifest schema and the protocol `mach lsp` serves, and the language server in this repository is the editor API's one caller (#5158).
- `mach lsp` marks a primitive or vector type with the `defaultLibrary` semantic token modifier and a `val` with `readonly`, at its declaration and its uses, so a client can tell the language's own types from declared ones. An imported record or function is the token type of what it declares, where it was a `variable` (#5162).

### Removed
- The `editor` artifact of the compiler's own `mach.toml`, which kept `mach.editor` built while only mach-lsp reached it. `mach lsp` reaches it now, so `-a editor` names nothing. `mach.editor.project_module_status` and `mach.front.resolve.SYM_TEST` are removed, which nothing used (#5158).

### Fixed
- `mach lsp` reads a document named `mach.toml` as the project's manifest and never as Mach source. A client that opened one was sent `syntax.expected_decl` on it, published over what the project's load said there, and closing it cleared that. Opening, changing and closing a manifest publishes nothing, and a request on one is answered `null`, where formatting rewrote it. The editor guide told a client to register `mach.toml`: a client registers `.mach` files, and the server publishes on `mach.toml` itself when the project loads and when the manifest changes on disk (#5162).
- Hover on a function ends at the declaration's last byte, where it kept the space or line break before the body's `{`, and hover text sent to a plain-text client no longer ends in a line break (#5162).

## [7.10.1] - 2026-12-04

### Changed
- Builds against mirl 0.9.1 (#5156).

### Fixed
- On SPIR-V, a physical pointer indexed or stepped across records whose stride std430 does not keep is refused with `spirv.interface` at the index, as the same record in a run-time array of a storage block is. `p[i]` on a `*Rec` of `rec Rec { a: f32x4; b: f32; }` built with `ArrayStride 20` where std430 strides the record by 32, so every element after the first was addressed at the wrong byte. Pad the record to its strictest member's alignment or raise it with `#[align(16)]`. A pointer that is only dereferenced still builds, and a physical pointer nothing indexes no longer carries an `ArrayStride` (#5156, briar-systems/mirl#908).
- Stepping a physical pointer across records of no size builds a module Vulkan's validation accepts, where it emitted an `OpPtrAccessChain` through a pointer type with no `ArrayStride` (#5156, briar-systems/mirl#908).

## [7.10.0] - 2026-12-04

### Added
- `mach lsp` serves the Language Server Protocol on stdin and stdout: the language server, as a command of the compiler. It is mach-lsp's server moved into this repository unchanged in behavior, so an editor's server is the installed compiler and reads source and `mach.toml` as `mach build` does, where a separately released `mls` linked one pinned compiler and refused a project stating a newer range with `mach.version_unaccepted`. An editor starts `mach lsp` where it started `mls`. `initialize` reports `serverInfo` as `mach lsp` at the compiler's version, the environment variables are `MACH_LSP_TRACE`, `MACH_LSP_TRACE_FILE` and `MACH_LSP_REQUEST_DEADLINE_MS` where they were `MLS_*`, and the analysis worker is `mach lsp --worker`, which is private (#5148).

### Changed
- `mach.editor.ProjectSelection` names a target and a profile and no artifact, since the analysis it selects for is over every artifact. Its `artifact` field is removed, which nothing set (#5144).

### Fixed
- An editor loads a project of several artifacts with none marked `default = true`, as every `[family.<name>]` declares, where the project was refused with `selection.ambiguous` on every open buffer. The editor's analysis selects no artifact: it reads a target and a profile, and every artifact's entry loads. A module reads `$bin` as the artifact whose entry reaches it. One several artifacts reach reads the artifact marked `default = true` when that reaches it, else the first by name, so the order of the tables in `mach.toml` never decides it, and a module no entry reaches has no `$bin`, where it read the default artifact's (#5144).

## [7.9.0] - 2026-12-04

### Added
- A `[family.<name>]` table declares one artifact for each source its `entry` glob matches under `[project].src`, as `entry = "shader/**/*.mach"`. Each member is an artifact of the family's table, named `<family>.<path below the glob's root>`, as `shader.clouds/compose`, and written where the family's `out` names it through the new `{member}` variable. A member is selected, required and embedded by that name (`-a 'shader.clouds/*'`, `need = ["artifact.shader.*"]`, `{artifact.shader.clouds/compose.out}`), and a new source joins its family with no edit to the manifest. A `need` pattern's `*` matches across `.` and `/`. A family whose `out` names no `{member}` is refused with `manifest.invalid_value`, one that shares an artifact's name with `manifest.duplicate_entry`, an `entry` that is no source glob with `glob.shape` or matches nothing with `glob.no_match`, and a member path that is no name with `manifest.invalid_name` (#5138).

### Changed
- Builds against mink 0.5.0, which lays every table of the C runtime in one read-only `.CRT` in group order (briar-systems/mink#799).

### Fixed
- An `#[embed]` of a required artifact's output is aligned to that output's format word, 4 for a SPIR-V module and the target's address size for an ELF, COFF or Mach-O image, so a host reads its words in place, where it took the alignment of a byte array and needed an `#[align(4)]` on a target whose ABI states no floor for one, as aarch64 and riscv64 (#5139).
- A windows link against a C runtime built with `-fdata-sections`, such as MinGW's `tlssup.obj`, links, where it failed with `link.input_invalid` on `_tls_used`. Its TLS callbacks and the C runtime's other tables of functions survive collection when a COMDAT holds them, and each thread starts with the program's thread-local initial values, where the program's `.tls$` data could land ahead of the runtime's `_tls_start` (briar-systems/mink#795, briar-systems/mink#796, briar-systems/mink#799, #5134).
- A C++ initializer that states a priority, as clang writes `.CRT$XCA00150` or `.CRT$XCT00500` for an MSVC target, runs between the C runtime's bounds in priority order in a PE image, where it lay ahead of the first bound and never ran (briar-systems/mink#805).

## [7.8.0] - 2026-12-03

### Added
- `[]T` is a run-time array: a GPU storage buffer's trailing array, whose length only the bound buffer knows. It is legal only as the last field of a record bound as `gpu.storage`, lowers to `OpTypeRuntimeArray` and is what `OpArrayLength` takes. Its elements are indexed in place, through the binding or a pointer to the record. Neither it nor a record ending in one has a size, so sema refuses either as a value: `array.runtime.place` for `[]T` anywhere but a record's last field, `array.runtime.value` for such a record as a local, parameter, result, literal, whole assignment, nested field, array element, tag payload, type argument, `$size_of` operand or indexed pointee, `array.runtime.binding` for a binding of one that is not `gpu.storage`, and `array.runtime.target` on a target with no storage buffers. A refusal in a CPU-shaped position notes that mach has no slice: a pointer and a length (#5130).

### Changed
- **Breaking:** `[0]T` is an array of no elements everywhere, and no longer a run-time array as the last field of a storage record. `OpArrayLength` refuses a record ending in one (`op.signature`). To migrate, replace a trailing `[0]T` in a GPU storage record with `[]T` (#5130).
- Builds against mirl 0.9.0, which adds the run-time array type and refuses an array of count 0 on SPIR-V (briar-systems/mirl#904).

## [7.7.0] - 2026-12-01

### Added
- `#[intrinsic("mirl", "ir", name)]` names mirl's float operations beside `popcnt`, `clz`, `ctz` and `bswap`: `fsqrt`, `ffloor`, `fceil`, `fint`, `fnearest`, `fabs`, `fcopysign`, `fma`, `fmin`, `fmax`, `fminnum` and `fmaxnum`, on a float or a float vector. A call is the operation on every target, the target's instruction where its selection has one, and folds on constants. `fmin` and `fmax` are IEEE 754's minimum and maximum, a NaN when either operand is one, and `fminnum` and `fmaxnum` its minimumNumber and maximumNumber. A secret float parameter of such a declaration is refused with `secret.variable_latency`, as a secret operand of any float operation is. mach builds against mirl 0.8.0, which selects `fmin`, `fmax`, `fminnum` and `fmaxnum` on x86-64 and `fminnum` and `fmaxnum` on wasm32 (#5126, briar-systems/mirl#900).

## [7.6.1] - 2026-11-30

### Added
- `#[gpu.builtin("frag_depth")]` names SPIR-V's `FragDepth`, an `f32` a fragment stage writes to replace the rasterized depth. The stage's entry point states `DepthReplacing`, as Vulkan requires of one that writes it (VUID-FragDepth-FragDepth-04216), and a vertex or compute stage that reaches it is refused with `spirv.interface`. mach builds against mirl 0.7.2, which states the mode and holds the built-in to the fragment stage (#5119, briar-systems/mirl#896).
- `#[gpu.depth("greater")]`, `#[gpu.depth("less")]` and `#[gpu.depth("unchanged")]` on a `#[gpu.stage("fragment")]` function promise how the depth it writes relates to the rasterized one, stating `DepthGreater`, `DepthLess` or `DepthUnchanged` beside `DepthReplacing`, so the device keeps its early depth test. A reversed-Z ray march inside a rasterized box states `"less"`. It is refused with `decorator.requires` on a function with no stage or another stage (#5121).

## [7.6.0] - 2026-11-29

### Changed
- A debug build drops the debugging information of the code its link collects. mach builds against mink 0.4.0, which cuts every DWARF unit, line table and list of a dropped function from the image, where each was kept with its addresses given a tombstone. A std hello world's debug image is 54 KiB where it was 386 KiB, mach's own with `--debug` 58.7 MB where it was 66.9 MB, and gdb no longer meets the dead subprograms it asserted on in an image that loads address 0 (#5116, briar-systems/mink#756).

## [7.5.1] - 2026-11-29

### Fixed
- gdb can set a breakpoint by source line in a debug build. mink gave every dead address in the debug information of dropped code all bits set, and gdb asserted on a DWARF 5 subprogram whose low address was all ones and whose length wrapped its end below it, which editors surfaced as "No source file named ...". mach builds against mink 0.3.1, which writes 0 there, 1 in the pre-5 range and location lists, and all ones only in an image that loads address 0 (#5112).

## [7.5.0] - 2026-11-29

### Changed
- **Breaking:** a `$` on a variadic pack parameter, as in `fun sum($va: ...) i64`, is refused at the `$` as `pack.comptime`. A pack is already unrolled at compile time. The declaration used to check, and a call was then refused with an unrelated `call.arity` message or, with one constant argument, compiled to an empty pack (#5106).
- **Breaking:** a modifier a declaration does not take is refused at the modifier where it used to be dropped without a word: `ext` before `fwd`, `use`, `test`, `def`, `rec`, `uni` or `tag` (`fwd.ext`, `use.ext`, `test.ext`, `def.ext`, `rec.ext`, `uni.ext`, `tag.ext`), and `pub` before `use` or `test` (`use.pub`, `test.pub`). `pub fwd` is refused as `fwd.pub` as before (#5106).
- `doc/language/grammar.md` states what the parser accepts: `#[noreturn]` before an `asm` block, dotted decorator names of any length, the statement-level `$error` reading an expression, a trailing comma in a function type's parameters, the generic instance `f[T]` as a value, a tag literal's member-init list, and the `$each` sequence reading no typed literal (#5104).

### Fixed
- A project analyzed for a tool through the editor library, as mach-lsp does, was given up on whole when one artifact's `entry` file could not be read, and with more than one target the read failure could be replaced by unrelated `use.unresolved` diagnostics on std's runtime modules, naming the missing file nowhere. Such an entry is now reported once at its `entry` key in `mach.toml` and every other artifact is loaded, resolved and checked. A build of one artifact still stops on its own entry, and a load failure is never replaced by a rejection that does not account for it (#5108).

## [7.4.0] - 2026-11-29

### Added
- A run-time index into a `[N]T`, directly or through a `*[N]T` as `(@p)[i]`, traps where the run-time checks are on when it is not below `N`, and a range `x[start, count]` with a run-time `start` traps when `start + count` is past `N`. A signed index is checked as negative and too large alike. `p[i]` on a bare `*T` carries no length and is not checked. `?a[i]` with `i == N` traps as a constant `?a[N]` is refused, and an end pointer is formed from the first element's address, `?first[N]` where `first` is `?a[0]`, which indexes a pointer and is not checked. A tripped check is the target's trap instruction and prints nothing: natively the process dies of an illegal-instruction signal, `SIGILL` or on Windows `STATUS_ILLEGAL_INSTRUCTION`, and under WebAssembly it is a trap of the runtime. With debug info on, the trap carries the indexing line (#5093).
- A profile takes an optional boolean `checks`. Stated, it decides both run-time checks, the index check and the tag payload check, whatever `optimize` and `debug` say. Not stated, the checks are on where the profile does not optimise and the target can trap, which is when the tag payload check ran before. `build`, `test` and `check` take `--checks` and `--no-checks`, and `--set checks=true` or `--set checks=false` states it. In a project the lever changes the profile, so it needs `-o` or `-w`, as `-O` does. `mach init` does not write the key. A manifest that states it needs mach 7.4.0 or later, since earlier releases refuse it as `manifest.unknown_key` (#5093).

### Changed
- **Breaking:** a debug build, or any profile that does not optimise and states no `checks`, now checks run-time array indices. A program that indexed past an array in such a build and happened to work now traps there. Release builds are unchanged unless they state `checks = true` (#5093).
- A target whose `unreachable` is undefined behaviour takes no run-time checks. On vulkan SPIR-V an unoptimised build no longer emits the tag payload check, whose failure arm was an `OpUnreachable` the SPIR-V specification leaves undefined if executed, so a wrong-case payload read is unchecked there, and so is a run-time index. A profile, `--set` or `--checks` stating `checks = true` for that target is refused where it is stated as `target.unsupported_op`. `checks = false` is accepted on every target (#5093).
- Builds against mirl 0.7.0, masc 0.2.4, mink 0.3.0 and std 10.3.0.

### Fixed
- On vulkan SPIR-V a narrow run-time array index, as a `u8` made from a wider value, addressed the wrong element. An index is now widened there as on every other target, with zeros for an unsigned type and its sign for a signed one (#5100). Through mirl 0.7.0 a narrow value carried in a wider one is also made exact before it is used as an index, an offset, a length or a switch selector.
- In an entry build, a single file with no manifest, `--set` beat the command line's levers, so `--set optimize=false -O` built unoptimised. The lever now wins, as the manifest reference's order says and as a project build always did. The same holds for `--debug` and `--checks` over `--set debug=` and `--set checks=` (#5093).

## [7.3.2] - 2026-11-28

### Changed
- An assigned call result, `x = f(...)` where `f` returns an aggregate, is built in the variable where finding the place reads nothing, a local variable or record fields reached from one by `.`, in place of a temporary copied into it (#5083).
- macOS images state the section types and attributes the platform linker writes for string, literal and selector-reference sections, where every such section was written as plain data. No image failed to load because of it. Through mink 0.3.0.
- Through mirl 0.6.0 the optimizer vectorises and folds inside constant-time functions where the proof still holds, judged per target, and removes a store nothing reads across blocks for a slot whose address never escapes.
- **Breaking:** the linker refuses a reference past the end of a merged section, a Mach-O difference whose two sides are both named by a section or whose subtracting side lies in a merged section, and on x86_64 a call through an `objc_msgSend$` stub, saying to rebuild the archive without `-fobjc-msgsend-selector-stubs`. lld refuses each. Through mink 0.3.0.
- Builds against mink 0.3.0, masc 0.2.4, mirl 0.6.0 and std 10.3.0.

### Fixed
- Linking a C or Objective-C archive on macOS could silently give wrong string pointers. When a string section of such an object held a named local symbol, as clang makes for a `static const char x[]`, every reference after it was resolved without being mapped through the merged strings, so it pointed at the wrong string. It shows mainly on Intel macOS. Every 7.x release through 7.3.1 has it. Objects made by mach were not affected, so a program built only from Mach source was never wrong. Fixed through mink 0.3.0.
- Linking such archives on macOS was also refused in three ways, all fixed through mink 0.3.0: a reference to an empty string literal, refused with "a place lies in no entry of a merged section", the relocation form clang emits for relative lookup tables, and on Apple Silicon a call through an `objc_msgSend$<selector>` stub, which the linker now makes (#4984).
- On aarch64 a tripped run-time check raises an illegal-instruction signal where it raised a trap signal, and a constant-time function that holds such a check is no longer refused. Through mirl 0.6.0.
- On wasm a constant-time function with an early `ret` inside a loop is no longer refused as reading a slot no store reaches. Through mirl 0.6.0.
- A function taking a 16-wide float vector by value under avx2 builds, where it was refused at selection, and every same-size vector bitcast selects on x86 and aarch64. Through mirl 0.6.0.
- Inline assembly can name a scalar float or a narrow vector as the register operand of an SSE instruction, as in `movss {o}, {x}`, where it was refused. Through masc 0.2.4.

## [7.3.1] - 2026-11-28

### Changed
- Builds against masc 0.2.3, mirl 0.5.1 and std 10.3.0. Through std 10.3.0 the compiler's own `std.math.bits` calls compile to the target's instruction where it has one, and its `^` copies move 16-byte chunks on x86_64 and aarch64.

### Fixed
- On x86_64, where SSE4.1 is not selected, a scalar float held in a stack slot and then written to lane 0 of a float vector came out with the vector's other lanes zeroed. Every 7.x release through 7.3.0 has it, with and without `-O`, and 7.3.0 reached it in more code. Fixed through masc 0.2.3, whose x86 table stated a register-to-register `movss` or `movsd` as overwriting its whole destination.
- `-O --verify` on vulkan SPIR-V refused a valid program with an internal error in 7.3.0, where a pass that retyped a value left a debug record behind. Fixed through mirl 0.5.1. Generated code was not affected.
- A `#[constant_time]` pack function that forwards its arguments to another, `count(va...)`, is no longer refused as passing a secret when every element of the instance is public. Each instance decides from its own elements, and one with a `^` element is still refused at the call that formed it (#5075).

## [7.3.0] - 2026-11-28

### Added
- `#[intrinsic("mirl", "ir", name)]` declares a function as one of mirl's own operations on every target: `popcnt`, `clz`, `ctz` and `bswap`. A call lowers to the operation, the declaration is held to the operation's signature where it is written, and a function value of it links. A body, a type, `$` or pack parameter, another set or a name outside the list is refused (#5032).
- The compiler ships as a wasi program. A release publishes `mach-<version>-wasm32-wasi.tar.gz`, holding `mach.wasm` and `LICENSE` and listed in `SHA256SUMS`. It runs on one thread, starts no process, takes no ending event, draws no terminal and keeps no object cache, and the manual's "The compiler as a wasi program" says how each is refused (#5038).
- A `source = "framework"` link entry takes `dir`, the directory its bundle lies in, a project-relative path carried to consumers as a local `path` is. `build` and `test` take `-F, --framework-dir <dir>`, repeatable, and `run` refuses it as it refuses `-L`. An entry with `dir` is found there or refused with every directory searched (#5028).
- `mach info` and `mach info targets` write one `host` record, or one `target` record per catalog row, under `--report json` and `--report lines`, in place of their text. Records gain booleans, and the schema stays 3 (#5026).
- A failure carries notes. A refused dependency manifest says `reached through <chain>`, and a cleanup that also failed or a step's later failed check is a note where its text was joined into the message. A failure record's `notes` hold them (#5065).
- The guide machlang.org/docs renders lives in `doc/guide`, so a release's tag carries the guide for that release, its links opening that release's `doc/language` (#5044).

### Changed
- A pack function takes `^` arguments, its body checked for each `^` element as any function's is. `$cases` of a `^` tag walks the tag's cases, and `$each` walks a `^` constant array, `[N]^T` or `^[N]T`, each element a run-time `^T` in the body. `sel` on a `^` tag's case and a `^` argument in a C variadic tail stay refused (#5072, #5077).
- **Breaking:** a pack spread into a C variadic, `c_printf(fmt, va...)`, is checked element by element in each instance, for secrecy and the narrow integer and `f32` promotions, as a plain argument is, and refused at the call that formed the instance. A chain of more than 64 pack functions passed such an element through unchecked (#5072).
- **Breaking:** a placement decorator the target cannot honour is refused at the decorator as `target.unsupported_op`, with and without `--verify`, where the build dropped it, or stopped with an internal error under `--verify`. That is a function's `#[align]`, `#[section]` or `#[naked]` on freestanding wasm32, wasi-wasm32 or vulkan SPIR-V, and a global's `#[at]`, `#[align]` or `#[section]` on vulkan SPIR-V. Leave it out, or declare it under a `$if` that leaves the target out (#5059).
- **Breaking:** `--threads` above 1 is refused as `cli.flag_value` on a host with no threads, as under the wasi compiler (#5038).
- **Breaking:** `[project].version` is held to the version grammar, `major.minor.patch` with an optional `-pre` and `+build`, and anything else is refused as `version.invalid` at the value. `$project.version.*` and the windows version resource read it by the same grammar. No released project of the family is affected (#5043).
- A manifest's version range is parsed once, where it enters, and carried parsed, so a range in a dependency's manifest is refused at its key in that file, in the words the manifest check uses (#5052).
- `mach dep pull`, `dep update`, `dep add`, `dep remove`, `dep verify` and `dep outdated` hold the root manifest to the full manifest check before they act, so an invalid root is refused before anything moves. `dep list` still lists it, with the refusal as a note (#5055).
- `dep update <name>`, `dep add` and `dep remove` read every pin they must keep before they move anything. A pin that cannot be read refuses the command, naming the dependency and `mach dep pull`, and a pin no release tag names is refused as `dep.unpinned`, where either was left free to move (#5051).
- `mach dep list` shows a range that does not parse as `invalid` with a note, and `mach dep outdated` shows a pin whose release cannot be read as `unknown`, where they read as satisfied and as no pin (#5047).
- A build with `--verify` turns the object cache off and compiles and verifies every module, as `--passes` does, where it could answer `unchanged` from cached objects no verifier had read. It writes no cached object either (#5058).
- A verifier refusal is worded in mirl's terms, its rule, why and symbol, at the source place mirl states for it (#5054).
- A freestanding `wasm32` `bin` that defines no `_start` warns at its `kind` as `artifact.entryless_bin`, on a fresh link and on an up-to-date one. A profile's `allow` acknowledges it (#5017).
- `mach test` says why a test could not be launched, `test <name> could not be launched (<cause>)`, and the `test` record gains `cause`. A host that starts no process refuses each group the run would launch before building it, as `process.spawn` (#5068).
- Every temporary's storage begins and ends around the statement or condition that makes it, where only an expression statement's or a declaration's were marked, so temporaries share frame storage. mach's own frames take about 6% fewer bytes (#5076).
- `doc/language/decorators.md` says that `#[section]` names the object's section, or a wasm object's data segment, and that a linked image with no named sections holds none (#5062).
- Builds against mirl 0.5.0, mink 0.2.0, masc 0.2.2 and std 10.2.0, by way of masc 0.2.0 and mirl 0.3.2 (#5016) and mirl 0.3.4 (#5025). Through mirl 0.5.0 a `^` value is optimized as any other outside constant-time functions, frame slots of different sizes share storage there, the slots made for one call last only for that call and a by-value stack argument is copied once, store-to-load forwarding crosses blocks, `--verify` refuses a use of a slot's address outside the slot's lifetime, and on wasm the globals naming one section share one data segment, so the link keeps or drops them together (#5062). mink 0.2.0 links a system framework from its claim with no SDK and reports the entry an image starts at, and std 10.2.0 adds `handle_identity`, append in `std.filesystem` and `capability.HAS_TERMINAL`.

### Fixed
- A darwin build on two or more threads with a link entry that lists `symbols` stopped with `lower: the owner named strings outside a unit's merge`. A listed symbol's link name is now made once, before code generation (#5027).
- A `source = "framework"` entry links on macOS 11 and later and from any host. A framework entry with no `dir` is the system's, made from its claim as `/System/Library/Frameworks/<N>.framework/<N>` unless a given framework directory holds it, where mach searched `/System/Library/Frameworks` for a library file that is not there (#5028).
- Releases 7.0.0 through 7.2.0 could stop with an internal compiler error on rare code, where one instruction read a value three or more times and was then taken out. They did not emit wrong code. Fixed through mirl 0.5.0.
- `#[extension]` hands mirl only the extensions the target's own instruction set declares, so a name only another set declares admits nothing there, as the decorator's page says (#5029).
- On windows a failed build withdraws its earlier outputs and `mach clean` cleans, where both refused a path joined with `\` at the project root (#5030).
- `--emit asm` for `freestanding-x86_64 --abi win64` and `freestanding-aarch64 --abi aapcs64win` builds, where it was an internal error, and the x86-64 `.eh_frame` is right inside each epilogue, through mirl 0.3.4 (#5025).
- On windows the compiler identifies its own file through std, so a project on a FAT or exFAT volume builds, where it failed with `cannot digest the linked artifact` (#5031).
- A WebAssembly object names each function it imports from another object, as a call into std or an `ext fun` linked from an archive, by the function's own name. It could name one by bytes the compiler had already freed, so the link refused the build over a garbled undefined symbol, or a `wasi` module imported the garbled name in place of what the call needed (#5016).

## [7.2.0] - 2026-11-26

### Added
- `kind = "module"` builds a WebAssembly module of its exports on `wasi` and freestanding `wasm32`, a reactor its host calls only through what it marks `#[export]`. It links as a `bin` does, from its link entries and every input the link takes, the pins and `-l` inputs a `bin` checks included, but it is rooted at its exports: it needs no `main`, has no `_start` and no `_initialize`, and imports only what its exports reach. The corpus gains `reactor/` and a module target file for each system (#5007).

### Changed
- Every command reports in one output language, set out in `doc/language/readout.md`. A result says what the command did: its verb and what it acted on on one line, then one keyed field per line beneath it, as a build's `target`, `time` and `output`, with a count shown only when it is not zero. Results go to stdout and read the same at every level, a selection of several units writing one self-contained result per unit, and listings such as `mach dep list` and `mach info targets` keep their tables under one header row. `-v` adds a stamped log line on stderr as each stage closes, and `-vv` a line per module, file or test as it finishes and the unit's recap. A terminal shows a live line naming the running stage, its count and its current item. A failed test is a `test.failed` diagnostic at the test's declaration with the command that reruns it, `mach fmt`, `mach clean` and `mach doc` say `unchanged` when they change nothing, and the closing `N errors / M warnings` tally, the per-unit banners and the closing units table are gone. Records keep schema 3, phase records gaining `parent` and `bytes` beside a new `fact` record (#5001, #5013).
- Builds against mink 0.1.2, whose refusal of a DLL a PE image loads and imports nothing from names the DLL by its loader name (#5005).
- Builds against mirl 0.3.1, whose legalisation on SPIR-V takes out a pointer the optimizer merges where paths join (#5020).
- A `bin` refused on a WebAssembly target for defining no `_start` says that a module of exports states `kind = "module"` (#5007).

### Deprecated
- A freestanding `wasm32` `bin` that defines no `_start`, which builds a module of its exports. State `kind = "module"` for one, since mach 8 refuses such a `bin` (#5007).

### Fixed
- An `ext` import attributed to the loader name of a link entry, as `#[library("kernel32.dll")]` is to std's `[link.kernel32]`, is refused at its declaration with the key to write, `#[library("kernel32")]`. It was refused as attributed to two libraries wherever std attributes the same import to the entry's key, and a refusal of two attributions now points at the second declaration (#5006).
- A back-end warning about a function as a whole, as `secret.target_unenforceable`, stands at the function's definition, an instance's at its generic's, whether or not the build records debug locations. A dependency's is hidden without `--dep-warnings` and a declaration's `#[expect]` acknowledges its own, where a build without debug locations showed each unplaced as the root's (#5003).
- A dependency written for another compiler is refused by its `[project].mach`, read with its `[project].id` before the rest of its manifest, where a key this compiler removed refused it as unreadable. Build, check, `mach dep pull` and `mach dep verify` name every unmet range once, `mach dep pull` and `mach dep verify` name `mach dep update` when a newer selection has moved past the realized commit, and resolution reports such a release as requiring that compiler, where it reported its `mach.toml` as not loading. `dep.no_project_id` is retired, since a missing `[project].id` is refused as any missing key (#5004).
- A windows link refused for a DLL it loads and imports nothing from names the link entry that has it loaded, at the entry, and says that an entry the program may not reference states `include = "referenced"`, where it named mink's "library 0". `MIGRATION.md` gains the change from version 6, which linked such a DLL (#5005).
- An optimized `vulkan-spirv` build without variable pointers builds a shader that stores past a loop to the element the loop stopped at, where it refused the pointer the optimizer merged at the loop's exit as one chosen at run time. A merge mirl cannot take out is a `target.unsupported_op` at the source location mirl states, as a slot promotion cannot take out is (#5020).

## [7.1.1] - 2026-11-25

### Changed
- Builds against mirl 0.3.0, whose debug table states the unit's directory, and mink 0.1.1, whose DWARF objects and linked debug images read without errors in `objdump` and `llvm-dwarfdump --verify` (#4987).

### Fixed
- A debug build names the directory it ran in as every unit's compilation directory (`DW_AT_comp_dir`) and the line table's directory 0, where it named `.`, so a debugger started outside the build directory finds the sources. A debug build's cache is keyed on that directory, and release builds are unchanged (#4987).

## [7.1.0] - 2026-11-25

### Added
- `--emit ir-opt` writes each module's text after mirl's pass schedule and before its back end, as `<work>/ir-opt/<module path>.ir` beside `ir/` and `obj/`, on every target. Under a profile that does not optimise it shows the module after the legalising passes alone (#4986).

### Changed
- Builds against mirl 0.2.0, whose scheduled-text writer supplies the `ir-opt` text (#4986).
- CI and CD build the compiler from the mach 7.0.0 release, named by `SEED` at the top of each workflow, with the self-build steps written out in the workflows. The chain of pinned mach commits that walked up from the 6.10.1 seed, the manifest rewriting that seed needed, and `.github/scripts/bootstrap.sh` are gone, and `CONTRIBUTING.md` lists the local fixpoint steps (#4992, #4995).

### Fixed
- A view whose file cannot be created reports that failure, where it reported that the listing's compile did not run (#4986).

## [7.0.0] - 2026-11-23

### Added
- Self-hosted code generation, assembly, and linking through `mirl`, `masc`, and `mink`, with no dependency on LLVM or a host linker. Cross-builds link Windows PE/COFF executables and DLLs and macOS Mach-O binaries and dylibs from any host without a target SDK (#4642, #4825).
- `mach migrate [<path>] [--check]` rewrites a project written for v6 into v7's spelling: its `mach.toml` and every source file under `[project].src`. Each rule is the row that retires the name, a removed or retired manifest key with a rewrite, a renamed template variable, comptime path or decorator, so a name a later major retires is migrated by the row that retires it. `--check` writes nothing and names each file that would change. `mach fmt` and `mach migrate` share one pass over a project's source.
- A `wasi` system with the `preview1` environment builds a wasm32 module, with `arch = "wasm32"` and `abi = "basic"`. A `bin` artifact is a `.wasm` module that starts at `_start`, a `static` one a `.a` archive, and no `shared` artifact is built. Its programs run under the `runner` its target declares. A function pointer is a slot of the module's indirect call table, std's atomic operations are the plain access on its one thread, a run-time cast from a float to an integer saturates under `wasm1` alone, and inline assembly reads masc's wasm text (#4928).
- Native `windows-aarch64` (`aapcs64win` ABI) and `linux-riscv32` (`ilp32d` ABI) targets, and compiler release binaries for `aarch64-windows` alongside `x86_64-linux`, `aarch64-linux`, `x86_64-darwin`, `aarch64-darwin`, and `x86_64-windows`.
- Multithreaded compilation across translation units (`--threads <n>`), lowered IR as a per-unit product, and generic instances compiled once per build in dedicated instance units.
- Release optimizer pipeline in `mirl` enabled by `optimize = true`, plus single-emission debug type units (`debug = true`).
- `u1` boolean bit type for comptime gates, `$zeroize` intrinsic for wiping secret memory, and graduated constant-time checking (`#[constant_time("hard")]` and `"soft"`) verified across front-end lowering and machine assembly (#3872, #4885, #4954).
- Redesigned diagnostic and progress reporting with `--report <human|json|lines>`, `--set <key=value>` manifest overrides, `--linkage`, and a 60-second default per-test timeout (`--timeout <duration>`) in `mach test` (#4962, #4965).
- Rebuilt `mach doc` generator and plain-markdown language reference mirroring the source tree.

### Changed
- **Breaking:** a target names its parts as the whole toolchain does. `[target.*]` writes `arch` for the architecture (v6 `isa`), `isa` for the instruction set every machine of the target has (v6 `baseline`), `sys` for the system (v6 `os`) and `ext` for its extensions (v6 `extensions`), and `[link.*]` filters by `sys` and `arch`. Templates read `{target.arch}` and `{target.sys}`, comptime reads `$mach.sys.*`, `$mach.build.sys`, `$mach.build.ext.*` and `$project.target.sys`, the extension decorator is `#[extension("...")]` with string arguments (v6 `#[extensions(...)]`), a build step's environment carries `MACH_TARGET_ARCH` and `MACH_TARGET_SYS`, and `mach info` prints `sys`. Each v6 name is refused naming its v7 one and carries the rewrite `mach migrate` applies, and an `isa` that names an architecture is refused as v6's `arch`.
- **Breaking:** an `object` artifact takes no `out`. Its objects stay under `obj/` for a later link, so an `out` nothing read is refused, and `mach migrate` removes it. Every other kind still requires `out`, and `{artifact.<id>.out}` naming an object artifact is refused.
- **Breaking:** `[project].work` replaces `[project].out`, `[profile.*].optimize` (`true` or `false`) replaces integer `opt`, `[link.*].source` states a system library's kind with no fallback, and build step environment inputs are declared explicitly (#4642, #4956). See `MIGRATION.md` for the full migration guide.
- **Breaking:** every function body with a result type must end in an explicit `ret`, bare project-id imports (`use std;`) are refused in favor of module paths, shared libraries export only declarations marked `#[export]`, and `#[weak]` defaults stay hidden unless `#[export]` is also given (#4754, #4954).
- **Breaking:** a secret value has no compile-time constant evaluation, module-level bindings cannot hold secrets, and tag cases share storage bytes only where they agree on secrecy (#4642).
- **Breaking:** `mach init <dir>` requires its directory operand, scaffolds `src/bin/main.mach` (or `src/lib/<id>.mach` with `--lib`), and declares `std` at `^10`.
- Out-of-memory exits with code 3 and unsupported requests exit with code 1, and path/IO failures report the operation and target role as raised (#4964).

### Removed
- **Breaking:** bare project-id imports, v6 manifest and decorator spellings, profile `vectorize` and `float_reassoc` keys, `pass`/`skip` optimization levers, and `--pie`/`--simd` CLI flags (#4642, #4754, #4876, #4954).

### Fixed
- An entry build's `-k object -o <path>` writes the build's one object to the path, and refuses a build that writes more than one, where it exited 0 having written nothing.
- A second `mach build` of a wasi project over its work directory no longer links freed memory. The object read back from the cache owns the file bytes a wasm conversion borrows from, where the build freed them first and could fault in the link.
- `mach test` on a wasi target links. A wasm function now counts as defined, so a module's test object no longer defines its module's functions a second time beside the module's object.
- An expression that nests deeper than name resolution can descend reports its located `syntax.nesting_depth` refusal through the editor's project load, where sema then met the identifiers resolution never reached and replaced the refusal with an internal error.
- `mach migrate` removes `vectorize = false` from a profile as it does `vectorize = true`, where it left the key for `mach check` to refuse as removed. The opt-out has no profile key in 7, and `#[vectorize("never")]` still opts one function out (#3380).
- The `-vv` readout names its allocation counters `ir blocks` and `ir bytes`, since they count the step's own heap, which holds the lowered module, and not what the compile allocates for the object (#3380).
- Content-verified build caching restores every object and generic instance record without trusting file timestamps.

## [6.10.1] - 2026-10-02

### Fixed
- A spirv module that holds, loads or stores through a physical pointer (`buffer_device_address`) no longer declares a 64-bit integer type and the `Int64` capability that nothing in it uses. Such a module was refused under an explicit `env` unless the target named `int64`, which made the device need `shaderInt64`. `Int64` is now declared only where the shader computes on a 64-bit value, such as comparing or casting a physical pointer (#4401).
- An `#[op]` row that admits vectors checks a vector operand's element type against the row's width and data class. A vector argument was read as an unknown data class, so no typed row could accept one. Atomic rows take scalars only and refuse a vector pointee with a message that says so, and the `FindILsb`, `FindSMsb` and `FindUMsb` rows state GLSL.std.450's 32-bit component limit (#4392).
- Passing a case selector or an unspread pack to a `...` parameter, such as `cnt(opt[i64].some)` or `inner(va)` inside a pack function, is refused with `tag.selector_value` or `pack.spread` at the argument. It was misreported as `secret.variadic`, which now fires only for a secret value (#4381).

## [6.10.0] - 2026-10-02

### Changed
- A pointer to a pointer to a handle, such as `**UImage2D`, or any deeper chain (`***Image`, `[2]**Image`, `*Box[**Image]`), is refused with `handle.storage` at the annotation that spells it: a parameter, a result, a local, a field, a function type or a type argument, including a generic `*T` instantiated with `*Handle`. Such a declaration used to build, but the inner pointer is one the program stores and may reassign, so the handle traced to no binding and the module could be invalid or mark the wrong binding. A `*Handle` is the address of the handle's binding and is the only indirection a handle takes. Each written chain draws one error at its innermost double pointer (#4364).
- A spirv image whose texel scalar is `i32` or `i64`, which every signed format (`R32i`, `R64i`, `Rg16i` and the other `*i` formats) has, is declared with a signed sampled type (`OpTypeInt N 1`), and so is a texel pointer into one. Its reads, writes, fetches, samples and atomics bitcast between the signed instruction and the unsigned integers the module computes on, so mach code is unchanged. Such an image was declared over an unsigned integer, which plain `spirv-val` accepts but `--target-env vulkan1.3` rejects (VUID-StandaloneSpirv-Image-04965), so the module failed to load on a Vulkan device. The emitted bytes change for these images only, and unsigned and float images are byte-identical (#4377).
- The GLSL.std.450 float math rows and `OpDot` operate on floats only, so an `#[op]` declaration of one over an integer type, such as an integer `FAbs`, is refused with `op.signature` at the declaration, where it was accepted and emitted an instruction `spirv-val` rejects. Subgroup rows still take integers or floats (#4378).
- A spirv vector of 64-bit lanes packs up to 4 components, as SPIR-V allows at any lane width, where the 128-bit vector width capped it at 2. A `u64x4` or `f64x4` add, subtract or multiply under `int64` or `float64` emits one vector instruction with no `vector.scalarize` warning, where it was scalarized and warned, and the release-mode loop vectorizer picks 4 lanes for 64-bit elements on spirv. Native targets are unchanged (#4362).
- On spirv, a vector wider than 16 lanes built from a range of another vector (`v[2, 20]` of an `i32x24`) or by a lane-wise `f16` conversion (`f16x20 :: i32x20`) is one `OpCompositeConstruct`, as a wide vector literal already was, where it went through a stack temporary with one store per lane (#4349).

### Added
- The `Modf` and `Frexp` GLSL.std.450 rows. Each takes a value and an out-pointer and returns the value's type. `Modf` stores the whole part through a pointer to the value's type, and `Frexp` stores the exponent through a pointer to an `i32` scalar or vector with as many components as the value. The out-pointer may address a local, a `#[shared]` variable or a storage buffer, or any part of one, directly or through a helper, and the store counts as a write to that binding, so a `"readonly"` one is refused and a `"writeonly"` one stays `NonReadable`. A mistyped out-pointer, a wrong component count or exponent scalar, a non-pointer exponent and a wrong result are refused with `op.signature`. An `#[op]` row relation may now sit on a pointer operand, where it holds the type pointed to (#4378).
- The integer GLSL.std.450 rows, each checked against the signedness its name states: `SAbs`, `SSign`, `SMin`, `SMax`, `SClamp` and `FindSMsb` on signed integers, `UMin`, `UMax`, `UClamp` and `FindUMsb` on unsigned ones, and `FindILsb` on either, in scalar and vector form, with the result and every operand the first operand's type. A declaration of the wrong signedness or a float type, such as `UMin` on `i32` or `SAbs` on `f32`, is refused with `op.signature`. `IMix` gets no row, since GLSL.std.450 removed it (#4389).
- A spirv loop whose exits leave it for more than one block, such as a `brk` beside an early `ret` inside a loop, builds. The compiler routes the exits through one dispatch, an `OpSelectionMerge` and `OpSwitch` over a Function-storage selector, emitted only where a function needs it, so existing output does not move. The refusals `a loop whose exits do not reconverge on one block` and `two control-flow constructs reconverging on one block` are gone, and these were most of the `spirv.control_flow` refusals of release builds, where inlining makes such loops. A multi-level exit out of nested selections, such as an inlined early return that jumps past the merge of its enclosing selection, is still refused. The remaining refusals name the target rather than "SPIR-V", and the diagnostic kind is still `spirv.control_flow`. Nested loops are now found with their full nesting, which can change how a function with an inner loop is structured (#3371).

### Fixed
- A generic record whose type argument grows through a pointer in its own fields, such as `rec L[T] { v: u32; next: *L[*T]; }` used as `*L[u32]`, crashed `mach build` with a stack overflow or hung on every target. It builds, mutual growth across two generics (`A[T] { b: *B[[2]T]; }` with `B[T] { a: *A[*T]; }`) included. On spirv such a type is refused with `spirv.recursive_type`, since Logical addressing cannot declare unboundedly many reference types. A secrecy comparison through pointers into two distinct such instances is refused with `secret.variant_unprovable` or `secret.cast_qualifier`, naming the growth, and debug info describes a pointer to an instance the program never made as an untyped `ptr` (#4363).
- A generic instantiated with a vector type, such as `put[f32x4](...)`, or with an `abi_type` such as `VaList` (`pass[VaList](ap)`), including as a pack element, failed with an unlocated `compiler.internal: mangle: type ... has no mangling encoding`. Both build, with the instance spelled `f32x4` or `abi_va_list` in its symbol. A generic body that stores an `abi_type` is still refused with `abi_type.opaque` (#4365).

## [6.9.0] - 2026-10-01

### Changed
- The spirv `image` handle takes a required seventh operand, its Image Format, which is written into `OpTypeImage` where the format was always `Unknown`. The six-operand `#[handle("spirv", "image", ...)]` form no longer compiles. Adding `0` (`Unknown`) as the seventh operand keeps the meaning of a six-operand declaration. A format whose texel class disagrees with the texel scalar is refused (#4272).
- Under an explicit spirv `env`, `Int8`, `Int16`, `Int64`, `Float16` and `Float64` are device features the target declares in `extensions = [...]` as `int8`, `int16`, `int64`, `float16` and `float64`, where the environment used to grant them. Vulkan guarantees none of them at any version, so such a module built clean and then failed to load on a device without the feature. A module with no `env` holds all five, as before, and an environment still bounds what may be declared, so `int8` or `float16` under `vulkan1.0` is refused with a request to raise `env`. Under an explicit `env` these stop building until the feature is declared: a `u64` or `i64` anywhere, a local, a member, a buffer, a spec constant, a 64-bit image texel or a physical pointer's address compare included (`extensions = ["int64"]`), an `f64` anywhere (`extensions = ["float64"]`), a 16-bit integer member of an aggregate or vector, or a `u16` tag discriminator (`extensions = ["int16"]`), an 8-bit integer member, vector lane or spec constant under `vulkan1.2` or `vulkan1.3` (`extensions = ["int8"]`), and a 64-bit integer or float atomic, which needs `int64` or `float64` beside its atomic feature (`extensions = ["int64", "buffer_int64_atomics"]`, or `["float64", "buffer_float64_atomics"]`, or the matching shared or image feature). An `f16` under `vulkan1.2` or `vulkan1.3` without `float16` builds on the software expansion where it was a native `OpTypeFloat 16`, and `extensions = ["float16"]` restores the native form. A refusal names the feature to declare (#4318).
- An 8- or 16-bit scalar in a `#[storage]`, `#[uniform]` or `#[push]` block, in memory a physical pointer reaches, or in a stage interface declares its storage capability (`StorageBuffer16BitAccess`, `UniformAndStorageBuffer16BitAccess`, `StoragePushConstant16`, `StorageInputOutput16`, and the 8-bit forms) behind the matching device feature, `storage_buffer_16bit_access`, `uniform_and_storage_buffer_16bit_access`, `storage_push_constant16`, `storage_input_output16`, `storage_buffer_8bit_access`, `uniform_and_storage_buffer_8bit_access` or `storage_push_constant8`, and emits `SPV_KHR_16bit_storage` or `SPV_KHR_8bit_storage` below the SPIR-V version they became core in. Such a module validated with `spirv-val` but was invalid on a device, so under an explicit `env` it now stops building until the feature is declared (for example `extensions = ["storage_buffer_16bit_access"]`). The storage feature alone is enough: host-shared memory raises no `Int8`, `Int16` or `Float16` by itself. A module with no `env` holds every feature. An 8-bit stage interface variable is refused, since Vulkan has none, and so is an 8-bit `#[storage]` member under `vulkan1.0`. Under `float16`, an `f16` in host-shared or `#[shared]` memory is a real `OpTypeFloat 16`, where it was a 16-bit integer (#4299).
- Capability and environment refusals point at a source location, where they named only the module. The type-feature and environment-ceiling refusals point at the first use of the type that needs the capability: the `var` declaration of a local of a type nothing carries, the first expression of a 64-bit type, a function's declaration for a parameter or return type, and the global's declaration for a member of a `#[storage]`, `#[uniform]` or `#[push]` block. The `#[builtin]`, `#[spec]`, stage-interface, block-layout and `#[workgroup]` refusals point at the declaration involved, and a built-in used from the wrong stage points at the stage function that reaches it (#4334).
- Under an explicit spirv `env`, narrow values keep building without their type feature. A `u8`, `i8`, `bool`, `u16` or `i16` local, parameter or result is carried exactly in 32 bits, masked or sign-extended wherever its upper bits would be observed, and declares no `Int8` or `Int16`. Declaring `int8` or `int16` restores the native width. This also builds an 8-bit local under `vulkan1.0` and `vulkan1.1`, where it was refused, so a `bool` local or a `bool`-returning `#[op]` such as a subgroup `elect` works there. A narrow value or `f16` crossing a call, and a `*u16`, `*i8` or `*f16` reference to a local, build the same way. The spirv `f16` software expansion computes in binary32 and 32-bit integers, bit for bit the binary64 result, so an `f16` without `float16` needs neither `int64` nor `float64`. With `float16` declared, an `f16` is `OpTypeFloat 16` in function storage too, so an `f16` shader needs `float16` alone and no `int16`. Float `%` on spirv needs no `int64` at any width (#4302, #4332, #4339, #4340, #4350).
- Float `%` with a zero divisor or an infinite dividend gives NaN, and a finite dividend over an infinite divisor gives the dividend, its sign and a zero dividend's sign included, on every target and in comptime, as IEEE 754 and C `fmod` do. A zero divisor or an infinite dividend gave whatever the target's out-of-range float-to-integer conversion produced, so x86-64, aarch64, riscv and spirv disagreed, comptime folded `inf % 3.0` to `+inf` on an x86 host, and an infinite divisor gave NaN. A constant zero divisor is still refused as division by zero (#4348, #4357).
- A spirv module under `vulkan1.3`, or with no `env`, emits the Vulkan memory model (`OpMemoryModel Logical Vulkan`) where it emitted GLSL450. Under it `"coherent"` is no longer a `Coherent` decoration: loads and stores through a coherent buffer carry `MakePointerVisible` and `MakePointerAvailable` at `QueueFamily` scope, as glslang maps `coherent`, a coherent storage image's reads and writes carry the texel forms, and every `#[shared]` access carries them at `Workgroup` scope, so workgroup memory stays coherent across a barrier. A module under `vulkan1.0`, `vulkan1.1` or `vulkan1.2` that declares neither memory model feature emits byte-identical GLSL450 code (#4308).
- Every Output-class `OpVariable` carries an initializer: the constant a `#[output]` or written `#[builtin]` initializer spells, or `OpConstantNull` where there is none. An output written on only some paths started undefined, and now starts at zero as every mach `var` does (#4287).
- The target fingerprint is version 14, so cached objects from 6.8 are rebuilt (#4302).

### Added
- `#[shared]` declares compute workgroup memory: a module-scope `var` in the `Workgroup` storage class, zero when a compute stage starts on every environment. Where the environment or a declared `zero_init_workgroup` (Vulkan's `shaderZeroInitializeWorkgroupMemory`, which `vulkan1.3` selects) allows, the variable carries a null initializer. Otherwise each compute entry point that reaches it first zeroes it with a loop strided by the workgroup size, specialized dimensions included, and one workgroup barrier. A `#[shared]` `val`, an initializer, a second interface role and a use from a vertex or fragment stage are refused (#4270).
- Control and memory barriers as `#[op]` rows, `OpControlBarrier` and `OpMemoryBarrier`, whose scope and semantics must be constants. An instruction call is never inlined, deleted, or crossed by a load or store at any optimization level. Keeping a barrier in uniform control flow is the program's obligation, as in GLSL and WGSL (#4268).
- Atomics as `#[op]` rows: the 15 integer atomics, and float add, min and max, on a storage buffer, a `#[shared]` variable, a storage image texel through `OpImageTexelPointer`, or memory reached through a physical pointer. A 32-bit integer atomic needs no feature. A 64-bit integer or float atomic needs the device feature Vulkan names for its memory and operation: `buffer_int64_atomics` and `shared_int64_atomics`, the `buffer_`, `shared_` and `image_` families of `float32_atomics`, `float32_atomic_add` and `float32_atomic_min_max`, the `buffer_` and `shared_` `float64` and `float16` families, and `image_int64_atomics`, which also admits the `R64ui` and `R64i` image formats. Memory reached through a physical pointer takes the `buffer_` features. A missing feature is refused at the call by name, and an atomic that writes a `"readonly"` binding is refused while an atomic load from one is accepted, through helpers too (#4269, #4273, #4299, #4331).
- `#[push]` declares a push-constant block: `PushConstant` storage with std430 layout and no descriptor set or binding. It is read-only, so a store to it is refused, directly or through an escaping address, and one stage using two push blocks is refused naming both (#4276).
- `#[spec(id)]` on a module-scope `var` declares a specialization constant, an `OpSpecConstant` decorated `SpecId` whose required initializer is its default. A read uses the constant with no load, a store is refused, and a duplicate `SpecId` or a non-scalar type is refused. A `#[workgroup]` dimension may name a 32-bit integer `#[spec]` var, emitted as `LocalSizeId` under `vulkan1.3` or no `env` and as a `WorkgroupSize` built-in otherwise. Without `LocalSizeId`, a module whose compute stages have different workgroups, one of them spec-sized, is refused (#4277).
- The `"writeonly"` and `"coherent"` qualifiers on `#[storage]`, beside `"readonly"`. `"writeonly"` emits `NonReadable` and refuses a read of the binding where it is named, and an escaping address that reaches a load, under the keys `read.writeonly_storage` and `spirv.writeonly_load`. `"coherent"` emits `Coherent` under GLSL450. `"readonly"` with `"writeonly"` is refused. The qualifiers act on storage images through the same rules (#4271).
- Storage images and texel buffers. An `image` with `Sampled` 2 binds under `#[storage]`, any other image under `#[sampler]`, and `Dim` `Buffer` gives a uniform or storage texel buffer. `OpImageRead`, `OpImageWrite` and `OpImageFetch` are `#[op]` rows, as are `OpImageQuerySize`, `OpImageQuerySizeLod`, `OpImageQueryLevels` and `OpImageQuerySamples`. Reading or writing a storage image of `Unknown` format needs `storage_read_without_format` or `storage_write_without_format`, which `vulkan1.3` selects. `"readonly"`, `"writeonly"` and `"coherent"` follow an image into a helper and back out through a handle a helper returns, so a storage image written only through a returned handle is no longer decorated `NonWritable`. An arrayed `Buffer` image is refused (#4272, #4316).
- Multisampled images. A `2D` image, arrayed or not, sampled or storage, may be multisampled. A read, write or fetch of one takes the `Sample` image operand, a storage multisampled image needs `storage_image_multisample`, and a sampled image does not compose over a multisampled one. `Sample` on a single-sampled image, `Lod` on a multisampled one, and the size and sample-count query that does not fit the image are refused (#4298).
- Image operands and gather. Sampling, fetch, read and write take an optional Image Operands mask whose bits bring their own operands: `Bias`, `Lod`, `Grad`, `ConstOffset`, `Offset`, `MinLod` and `Sample` on the instructions that admit each. `OpImageGather` is a new row, with `ConstOffset`, `Offset` and `ConstOffsets`, a constant `[4]` of offset vectors. `MinLod` needs `resource_min_lod`, `Offset` and `ConstOffsets` need `image_gather_extended`, and `Offset` on fetch and sampling also needs `maintenance8`. An invalid combination, an offset on a cube image, a gather on an image that is not `2D` or `Cube`, and an operand whose type does not fit are refused. A constant operand may be a vector literal, a module-scope `val`, or an array literal or `val` copy, where a whole-value load of a module-scope `val` was refused in a shader (#4303, #4321).
- Depth-comparison sampling: `OpImageSampleDrefImplicitLod`, `OpImageSampleDrefExplicitLod` and `OpImageDrefGather` rows, on an image declared with `Depth` `1`, which is now admitted. The reference is an `f32` scalar. A comparison on an image that is not a depth image, a comparison sample of a `3D` image, and an explicit-lod comparison without `Lod` or `Grad` are refused. The projective forms are not admitted (#4315).
- Subgroup operations: 34 `#[op]` rows covering every `OpGroupNonUniform` family (elect, vote, ballot, broadcast, shuffle, relative shuffle, quad, and arithmetic and logical reductions and scans), and the built-ins `subgroup_size`, `subgroup_invocation`, `subgroup_id` and `num_subgroups`. Each family needs its device feature (`subgroup_vote`, `subgroup_ballot`, `subgroup_shuffle`, `subgroup_shuffle_relative`, `subgroup_quad`, and `subgroup_arithmetic` or `subgroup_clustered` for a reduction or scan), and every subgroup operation needs `vulkan1.1` or later. One reached from a vertex or fragment stage also needs `subgroup_graphics_stages`. `subgroup_id` and `num_subgroups` are compute-only. A truth operand or result of an instruction is declared at any integer type (#4274).
- The `num_workgroups` (`u32x3`) and `local_invocation_index` (`u32`) compute built-ins (#4275).
- The Vulkan memory model behind two features, `vulkan_memory_model` and `vulkan_memory_model_device_scope`, which `vulkan1.3` selects and `vulkan1.1` and `vulkan1.2` take when the target declares them. Holding `vulkan_memory_model` selects the model, and `vulkan1.0` with it is refused. A barrier or atomic's memory scope and semantics are typed operands: `Device` scope needs `vulkan_memory_model_device_scope`, `SequentiallyConsistent` semantics are refused in a Vulkan environment, and under GLSL450 `QueueFamily` scope and the `MakeAvailable`, `MakeVisible` and `Volatile` semantics need `vulkan_memory_model` (#4308).
- Real pointers on spirv through buffer device address, inferred with no new spelling. A `*T` read from memory, made from an integer, returned, held in a parameter or `nil` is a `PhysicalStorageBuffer` pointer to the std430 layout of its pointee, while a `?place` pointer stays logical, so a buffer can hold a linked structure of records that point at each other. It needs `buffer_device_address`, which `vulkan1.3` selects, and a module with no physical pointer keeps Logical addressing and is unchanged. Every access through one is `Aligned` to the pointee, `?p[i]` indexes it, and comparisons and integer casts go through `OpConvertPtrToU` and `OpConvertUToPtr`. A logical pointer stored, returned, compared, cast to an integer or merged with a physical one, an untyped `ptr` in memory, and a physical pointer without the feature are refused, each naming its cause (#4307).
- A non-inlined spirv function may take a pointer into any storage class: a storage buffer, `#[shared]` memory, a local, or a member or element of any of them. The compiler emits one copy of the helper per root, naming a buffer root inside the copy and passing array indices, so `f(?a[0])` and `f(?a[1])` share a copy. `"readonly"` and `"writeonly"` are held through any depth of helpers, from what each helper really reads and writes. A pointer with no single root, such as an `#[op]` pointer result or an address chosen at run time, is refused at the call (#4278).
- `#[op]` declarations can describe the instructions above. A row has a result shape (none, a value, a pointer into a storage class, or a truth value) and a kind for each operand: a value, a constant id, a literal, a memory scope or semantics, a pointer the instruction reads, writes or updates, an image it reads or writes, and a truth value. A pointer operand is the argument's place in the storage class it lives in. A literal may be an enumeration or a mask, such as a GroupOperation or Image Operands, whose value brings its own operands, capability and feature, and an optional tail is passed only when its literal is present. A row states its capability and feature, and requirements that depend on the data type and storage class of one operand, so a missing feature is refused at the call by name and the capability and `OpExtension` are emitted. The new diagnostics are `op.signature`, `op.operand_not_constant`, `op.operand_value` and `op.result_flow` (#4267, #4289, #4303).
- `#[op]` declarations are checked against the instruction's types. Each parameter is checked against its operand kind and the return type against the result shape. An atomic's value and result must match its pointee, a texel pointer must point at the image's sampled type in a format an atomic can use, an image read, fetch, sample or gather returns a 4-vector of the image's sampled type, an image write's texel has at least as many components as the format, a math or subgroup value must be a numeric scalar or vector, and the Dref reference must be `f32`. A row returning a pointer or handle names the operand it derives from, and `OpSampledImage` must return the sampled image composed over its image operand, with a sampler as its second. Its result may be used only by another `#[op]` instruction in the block that makes it, so returning it or passing it to a function is refused with `op.result_flow`. A refusal names the parameter and the operand it relates to (#4291, #4310, #4324, #4328).

### Fixed
- An `#[op]` function with a body lost its instruction on spirv. At O2 the inliner put the body in its place, so `fun barrier(...) {}` emitted no barrier and memory accesses moved across the spot. A spirv build now never lowers such a body, across modules too (#4268).
- A built-in used from a stage that does not have it is refused, naming the built-in and the stages it belongs to, where it emitted a module `spirv-val` or Vulkan rejects: `vertex_index`, `instance_index`, `position` and `point_size` outside a vertex stage, `frag_coord` outside a fragment stage, and the compute built-ins outside a compute stage. The built-in table in `doc/language/decorators.md` names each row's stage (#4275, #4283).
- An initializer on a host-supplied interface binding (`#[input]`, a read `#[builtin]`, `#[uniform]`, `#[storage]`, `#[sampler]` and `#[push]`) is refused, where it was accepted and silently dropped. A `#[spec]` var requires one (#4287).
- A decorator on a local statement is refused at its name with `decorator.misplaced`, saying it applies only to module-level declarations, where the parser reported `expected an expression`. Errors after it still report (#4288).
- Taking the address of a handle outside its binding, such as a by-value handle parameter, is refused with `handle.storage`, pointing at a `*Image` parameter and `f(?binding)`, where it spilled the handle to Function storage and emitted an invalid module. Assigning a handle is refused too: reassigning a handle parameter in a loop was silently dropped after the first iteration. Loading a handle through a `*Image` into a by-value `#[op]` or helper was an internal error, and a storage image written only through `@img` was decorated `NonWritable` (#4309).
- An implicit-lod sample reached from a compute or vertex stage is refused, where it emitted a module `spirv-val` rejects. A sampling or fetch result must be a 4-vector of the image's sampled type, where a scalar or a 2-vector was accepted (#4303, #4310).
- An `OpSampledImage` declaration with the wrong result type, and a sampled image returned from a helper, passed to a function or consumed in another block, are refused, where each emitted an invalid module (#4324).
- An `f16` or `f16x4` fragment input is interpolated, with or without `float16`, where it was decorated `Flat`. A stage interface `f16` is `OpTypeFloat 16` under every selection, so without `float16` an `f16` output, whose zero initializer needs `Float16`, is refused naming `float16`. Integer and 64-bit inputs keep `Flat` (#4344).
- A bit reinterpret (`:~`) of a spirv vector wider than four lanes, which is carried as an array, is done lane by lane through vectors SPIR-V can bitcast, where it emitted an `OpBitcast` to an array type. A vector reinterpreted as a scalar, such as `u16x4 :~ u64`, is typed as the scalar (#4319).
- A vector literal wider than 128 bits builds on spirv, where it was an internal error, `vector literal has more lanes than any 128-bit vector` (#4320).
- The block-layout refusal spells an `f16` member as `f16` or `f16x4`, where it named `i16x4` or `u16x4` (#4339).
- An array member of a `#[storage]` or `#[push]` block, or of memory a physical pointer reaches, converts to and from a vector of its length (`buf.q::u64x4` for a `[4]u64`, and `buf.q = w::[4]u64`). The narrow form was refused as a scalar access through a composite, and the wide form, which spirv carries as an array, loaded the block's laid-out array with the plain array type (#4351).
- Under an explicit spirv `env`, an 8- or 16-bit integer vector or an `f16` vector in function storage is carried in 32-bit lanes where its feature is undeclared, exactly as a scalar is, so a `u16x4`, `u8x4` or (without `float16`) `f16x4` local, parameter or result declares no `Int8` or `Int16`. A 16-bit output that starts at zero is zeroed at the start of each stage that reaches it, so it needs only `storage_input_output16`, not `int16` or `float16` (#4353).
- A generic function may be instantiated with a handle type, where mangling it was an internal error. Each instance follows the handle rules. A generic record, union or tag whose instance would hold a handle in a field or payload is refused at the annotation with `handle.storage`, as the same type written out is, where it reached lowering and failed there. An array of handles as a parameter, return type or array literal is refused, where some of those were internal errors (#4325).

## [6.8.0] - 2026-09-30

### Added
- `build`, `check`, `test`, `run` and `doc` select what they work on with three uniform selectors: `-a`/`--artifact`, `-t`/`--target` and `-p`/`--profile`. Each takes an exact name, which must be declared, or a glob with `*` and `?`, which must match, and each repeats. `--all` fills every axis no selector names, so `mach build . --all` builds every artifact for every target in every profile, and `mach test . --all -p debug` narrows that to debug. An axis left out keeps the manifest default. An artifact pairs only with the targets its `targets` list supports, an empty selection is refused, and a value that names no entry but an existing path is refused as an unquoted shell wildcard. `-o`, `--runner` and `mach run` need the selection to resolve to exactly one artifact, target and profile.
- `mach test` builds every selected combination and runs the tests of each target whose os and isa are the host's, or of the one target `--runner` names. Every other target is built and reported on a `skip` line, and a run that executes nothing exits 1. The tests of several selected artifacts run once per target and profile, deduplicated by qualified name. JSON test events carry `target` and `profile`, and a new `skip` event reports each skipped target.
- `install.sh` and `install.ps1` verify the downloaded archive against the release's `SHA256SUMS` before extracting it, and fail the install on a mismatch, a missing entry or a missing `SHA256SUMS`.

### Changed
- With no `--target`, `mach` builds for the declared target that matches the host and nothing else. It used to fall back to the sole declared target, or the one marked `default = true`, with a `target.native_fallback` warning, so a hosted target the host cannot run failed far from the cause. When no declared target matches the host, the new error `selection.no_host_target` names the host tuple, the declared targets and the `--target` remedy before any step runs. An artifact whose only supported target is a foreign hosted one is refused the same way, while a sole freestanding or spirv target is still selected. `default = true` on a `[target.*]` table is accepted and ignored with the warning `target.default_deprecated` (#4260).

### Removed
- `--bin` and `--lib` on `build`, `check`, `test`, `run` and `doc`. Use `-a <name>`. `mach init --lib`, which picks the library layout, is unchanged.
- `--all-targets`. Use `-t '*'` or `--all`. `mach test --all-targets` tested only the default target while reporting every one.
- The diagnostic keys `target.native_fallback` and `target.none_declared` are retired.

## [6.7.3] - 2026-09-30

### Fixed
- On aarch64 and riscv64 linux, a `source = "system"` link input is also searched for in `/lib64` and `/usr/lib64`, where Fedora, RHEL, openSUSE and Fedora Asahi Remix install their libraries. Only the multiarch directories and `/usr/lib` and `/lib` were searched, so `pthread` and other system libraries were not found there (#4261).

## [6.7.2] - 2026-09-30

### Fixed
- A Mach-O link on arm64 or x86_64 synthesizes the `_objc_msgSend$<selector>` stubs that Apple clang emits for Objective-C message sends, as ld64 does: one stub per selector, loading its `__objc_selrefs` cell and jumping through the `objc_msgSend` import, with the selector string in `__objc_methname`. The link refused them as unattributed imports, so an aarch64-darwin link of mach-glfw's Cocoa backend failed (#4256).

## [6.7.1] - 2026-09-29

### Fixed
- A windows link resolves a COFF weak external whose only definition is its fallback, as zig's mingw `compiler_rt.lib` defines `strlen` and `memcmp`. A reference from another object to such a name keeps the fallback's section alive, where the dead-atom pass dropped it and the link refused `.weak.<name>.default` as an unattributed import, and an unreferenced weak external in the same member is no longer imported. A windows x86_64 link of mach-glfw and mach-audio together links again (#4251).

## [6.7.0] - 2026-09-28

### Added
- `$holds_secret(T)`, a comptime type predicate that folds true when any byte of `T` is secret. `^u8`, `[32]^u8`, a record with a secret field, `Box[^u64]` and `*^u8` answer true, and a type with no secret byte answers false. It is the walk the raw `ptr` cast check already refuses on, so a gate on it and the cast check agree, and inside a generic it is answered per instantiation. It is the question a memory primitive asks, where `$is_secret` stays the per-field question a reflection walk asks, and `doc/language/secrecy.md` and `comptime-intrinsics.md` describe when to use each (#4242).
- 256-bit vectors on x86-64. Under `avx` the float lanes compute at 256 bits, and under `avx2` (`x86-64-v3`) every integer lane does too, so an `i32x8`, an `i16x16` or an `f64x4` is one `ymm` register and one VEX.256 instruction per operation, and the loop vectorizer picks its lanes at that width. The in-lane instructions are crossed with `vextractf128`, `vinsertf128` and `vpermq`, spill slots are 32 bytes in a realigned frame, a Win64 callee-saved `xmm` never holds a 32-byte value across a call, and a function holding a `ymm` value runs `vzeroupper` before each call and return that passes none. `avx` without `avx2` keeps integer lanes at 128 bits. mach-bench at `x86-64-v3` on Zen 3 takes 0.60x the time on `i32_madd`, 0.67x on `i32_filter_sum`, 0.75x on `i64_prefix_sum` and `u8_count`, 0.82x on `f32_saxpy` and 0.91x on `f32_matmul` (#4128).
- Tail calls in release (`opt = 2`). A self call in tail position becomes a loop, and so does `ret f(...) op x` for integer `+`, `*`, `|` and `^`, through an accumulator, so the recursion runs in the stack of one frame at any depth. Any other direct call in tail position becomes a jump on x86-64, aarch64 and riscv64 when the callee returns in the caller's own return class and its stack arguments fit the caller's incoming area. A pending `fin`, an escaped local, inline asm, `#[naked]`, `#[oblivious]` and a by-value copy the caller would make keep the call, and so does an indirect or variadic call. `-g` changes no code, so a backtrace in the callee does not show the frame the tail call left, as `doc/language/fun.md` describes. Self and mutual recursion a million levels deep peak at about 8.5 MB where they peaked at 15.5 MB, and the `fib(32)` shape runs 84.6M instructions, down from 126.9M (#3417).
- `#[align(n)]` on a `fun` raises the alignment of its entry. Without it every function entry now starts at the target's own alignment: 16 bytes on x86-64 and aarch64, as gcc and llvm align them, padded with a trapping instruction (`int3`, `udf #0`), and no padding on riscv (#4079).
- Attribute arguments are constant expressions, evaluated once in the declaring module: a literal, a `val`, one an `$if` arm selects, or one imported from another module, where a string argument had to be a literal. That covers `deprecated`, `symbol`, `library`, `section`, `stage`, `builtin`, `embed`, `expect`, `op`, the `storage` qualifiers, `handle` and `abi_type`, and the integer arguments of `align`, `workgroup`, `input`/`output`, `uniform`/`storage` and `sampler`. An argument that is not a constant, such as a `var` or a call, is refused with the new key `decorator.not_constant`, located at the argument and naming the attribute (#4022).
- A C function linked into a mach image unwinds: a foreign object's unwind input is carried into the image's tables on ELF and Mach-O. An ELF image has one `.eh_frame`, and `.eh_frame_hdr` indexes every foreign and mach FDE, where the foreign bytes landed in a second, unindexed `.eh_frame`. A Mach-O foreign function takes its compact encoding from its object's `__compact_unwind`, or its `__eh_frame` description. COFF already carried foreign `.pdata` and `.xdata` (#4048). `__unwind_info` now carries a personality table and an lsda index, so a C++ handler in a frame that only compact unwind describes is found (#4211).
- ELF shared libraries carry `.eh_frame`, `.eh_frame_hdr` and `PT_GNU_EH_FRAME`, so an unwinder walking from C through a mach shared library finds every frame, mach's own and those of C objects linked into the library (#4047).
- A zlib-compressed ELF section (`SHF_COMPRESSED`, as `-gz=zlib` writes debug info) in a foreign object is inflated when it is read. A zstd-compressed one is refused with a diagnostic naming the compression and suggesting `-gz=zlib` or `-gz=none` (#4224).
- The compiler runs each command on a worker thread with a 64 MiB stack, and the parser and the recursive-type walk refuse with their existing located errors once less than 256 KiB of stack is left, so deep input is refused with a diagnostic on every host instead of overflowing the stack. On a host that refuses the thread, or has none, the margin alone holds the bound. The compiler's own windows `stack_reserve` is 8 MiB again, with no per-ABI frame arithmetic (#3331).

### Changed
- Foreign link inputs are no longer GC roots: a final link keeps a foreign section only when something reaches it. A section splits per symbol where its object bounds atoms at symbols (Mach-O `MH_SUBSECTIONS_VIA_SYMBOLS`, which every clang object sets). An associative COMDAT member or `SHF_LINK_ORDER` section lives with its owner, the members of an `SHT_GROUP` live together, an unwind record (an `.eh_frame` or `__eh_frame` FDE, a `.pdata` row, a `__compact_unwind` entry) lives with the function it describes, and a `__start_<sec>` or `__stop_<sec>` reference keeps every section named `<sec>`. What each format retains by rule stays: COFF sections outside every COMDAT, ELF `.init`, `.fini`, `.ctors`, `.dtors`, `.jcr` and init arrays, Mach-O termination and interposing sections and `N_NO_DEAD_STRIP` symbols. Foreign debug info that addresses a dropped definition takes the tombstone, and mingw's per-function `.pdata$<name>` rows are read as the function table (#3410, #4225).
- Under `avx`, a vector aligns to the widest vector register it fills: 32 for `f32x8`, `i32x8` and every wider vector, as C aligns `__m256`, where it was 16. `$align_of` and the layout of a record holding one change with it. Every SSE instruction is VEX-encoded under `avx`, so no legacy instruction pays a state merge for a dirty upper half, and inline asm keeps the encoding it spells. The target fingerprint is version 13, so cached objects from 6.6 are rebuilt (#4128).
- An attribute's string argument is its decoded value. `symbol`, `section` and `embed` took a literal's raw text with its escapes undecoded, so a literal holding an escape now names the string it decodes to, as a `val` does. An integer argument that is not a constant, which lowering quietly replaced with a default, is refused with `decorator.not_constant` (#4022).
- The x86-64 `--emit-asm` listing reassembles with GNU as to the object's exact bytes, std's inline asm included. Every sized memory operand prints with `ptr`, block labels are `.L<function>_<block>`, a direct branch carries `{disp32}`, and an inline-asm branch lists its target and the local labels it defines (#4175, #4200). The encoder picks the forms an assembler picks, an immediate judged at its operand width and the accumulator's short ALU form among them, which only shortens encodings. Inline asm accepts `qword ptr [...]`, so a listed instruction pastes back in. The aarch64 and riscv listings print inline-asm label definitions (#4219).
- The x86-64 inline-asm effect model has `ptest`, `popcnt`, `lzcnt` and `tzcnt` define ZF and CF, as the hardware probe measures on hosts with each extension, so a branch after a `ptest` of public data no longer counts a secret an earlier instruction left in the flags. `bsf` and `bsr` still only write them, since their CF is undefined (#4059).
- Strict-ordered float reductions vectorize without `float_reassoc`. The element-wise part of the body packs (`mulps`/`mulpd` for a dot product), and the accumulator folds each lane in program order, so the result is bit-identical to the scalar loop. An update that is only a load stays scalar (#3351).
- A second plain load of an address with no store, call or volatile access in between reuses the first, in the middle end of every target, and common-subexpression elimination runs again after the vectorizer. Under VEX, packed binary operations and compares take the three-operand form and need no copy. `i32_filter_sum` at `x86-64-v3` runs 0.92x the time (#4230).
- An aggregate assignment whose value is unused, and a local aggregate declaration, copy from the source where it lies, with no stack snapshot. The copy is overlap-safe, so overlapping source and destination keep their meaning. A 2 MB record assignment through pointers sets up no frame where it set up 2 MB, a 2 MB record declaration's frame is 2 MB where it was 4 MB, and a debugger reads a declared record from its own slot. The self-built compiler's `.text` shrinks by 159 KB in release (#4235, #4241).
- 64-bit lane compares on x86-64 take one instruction: `pcmpgtq` orders signed and unsigned lanes under `sse42`, `pcmpeqq` compares them for equality under `sse41`, and `vpcmpgtq`/`vpcmpeqq` do both at 256 bits. An `i64x4` ordered select-and-sum kernel runs in 5.88 us, down from 10.1 us, at `x86-64-v3` (#4229, #4240).
- A split lane-halving extension on x86-64 below `sse41` computes its sign mask or its zero once for both halves. An `i8x16 -> i16x16` multiply is 16 instructions, down from 25 (#4198).
- A widening vector range cast (`v[a, n]::T`) that no packed row covers extends each lane straight from the source, with no stack slot for the range. The `vec/range` `mid_i16` probe goes from 244 to 176 bytes on riscv64 and riscv32 (#3931).

### Fixed
- A frame larger than 4 KiB on linux and darwin is probed one 4 KiB interval at a time, as on windows, on x86-64, aarch64 and riscv64, so a deep call faults at the stack guard instead of stepping past it into other writable memory. The self-built compiler's `.text` grows 0.06%, and its build time is unchanged within noise (#4221).
- The compiler builds against mach-std 9.4.1, which maps a guard page below every linux thread stack, so an overflow on the compiler's worker thread faults at the guard (#4246).
- An out-of-range literal operand of a binary expression is reported at the literal, in the human output and in the JSON record's `primary`, where it was the whole expression (#4190).
- An inline-asm label number past `u32` is refused with `asm.label`, where a long run of digits wrapped back into range (#4220).

## [6.6.0] - 2026-09-28

### Added
- Native `f16` scalar rows per ISA, each gated by an extension, with #3799's inline expansion below the gate. x86-64 under `f16c` (`x86-64-v3`) converts to and from binary32 with `vcvtph2ps`/`vcvtps2ph` and computes `+ - * /` and comparisons there, exact by the 2p+2 bound. aarch64 converts between half, single and double in the base FP, and the new `fp16` extension (FEAT_FP16) adds `fadd/fsub/fmul/fdiv/fcmp` on `h` registers and the 32- and 64-bit integer conversions. riscv gains `zfhmin` (binary32 and binary64 conversions) and `zfh` (arithmetic, compares and integer conversions), with `flh`/`fsh` and `fmv.h.x`/`fmv.x.h`. SPIR-V gains `float16`, which the environment grants from `vulkan1.2` and a module without `env` has: under it an `f16` is `OpTypeFloat 16` with the `Float16` capability, and a stage input or output of `f16` is declared as that type. The new names are visible to `$mach.build.extensions`, and `fp16`, `zfhmin` and `zfh` may be named in `#[extensions(...)]`, while `float16` is the environment's to select (#3801, #4141).
- `f16xN` vector lanes. They take lane access, vector literals, `::` lane by lane and `:~`, as every lane type does, where 6.5 refused them under `vector.invalid_type`. Each lane operation is bit for bit the scalar `f16` result under the target's NaN rule: the target's packed row where it has one (`.8h` arithmetic and compares under aarch64 `fp16`, SPIR-V vectors under `float16`), binary32 lanes through the packed conversions where the scalar rule computes in binary32 too (x86-64 `f16c`, aarch64 `fcvtl`/`fcvtn`), and each lane's scalar operation otherwise. `f16x8` and `f16x4` cross an aarch64 `ext fun` as `float16x8_t` and `float16x4_t` (#3802).
- The `f16` language docs: the half-precision section of `doc/language/types.md` with `f16xN` and its per-target realization, the arithmetic and conversion sections of `operators.md`, the `ext-fun.md` examples and the `f16` suffix and bounds in `literals.md` (#3803).
- An exhaustive proof of every `f16` lowering against a correctly rounded integer reference, run as the manual `heavy=f16proof` CI job and by `test/run.sh --f16proof`. It covers every operand pair of `+ - * /` (2^32 per operator), every binary32 and binary64-high-word narrowing, every 16- and 32-bit integer conversion, and every widening and truncation, on six columns: the expansion on x86-64, aarch64 and riscv64, and `f16c`, aarch64 `fp16` and riscv `zfh` natively. Every column showed no mismatch, and both mutation controls failed on every column as they must. The result also shows binary32 is enough for every operator, and `doc/language/operators.md` records it (#3804).
- An EVEX encoding path for x86-64, beside VEX, with the opmask, zeroing, broadcast and embedded-rounding fields, 5-bit register indices and disp8*N memory operands. Its first row is `vpmullq`: an `i64x2` multiply is one `vpmullq` under `avx512dq` and `avx512vl` (`x86-64-v4` selects both), where it was a three-`pmuludq` sequence, which stays without them. Inline asm spells `vpmullq xmm, xmm, xmm/m128` and refuses it without both extensions (#3749).
- Range-extension thunks on aarch64. A `b` or `bl` whose destination lies more than 128 MiB away, whether a local symbol, a global or an imported function's stub, is sent through an `adrp x16` / `add` / `br x16` veneer in an island the linker opens within reach, on ELF and Mach-O. Such a branch was refused as a relocation overflow. A branch no island can reach, inside one foreign section over 128 MiB, still is (#3898).
- Inline asm on x86-64 spells the string instructions `movs`, `stos`, `lods`, `cmps` and `scas` at `b`/`w`/`d`/`q`, with the `rep`, `repe`/`repz` and `repne`/`repnz` prefixes. A prefix that names no stop condition or a condition nothing sets (`rep cmpsb`, `repe movsb`) is refused. `rcx`, `rsi` and `rdi` join the block's reads and clobbers as each row states, and a repeated string instruction is refused under constant time when it reads a secret or addresses through one (#3897).
- Inline asm spells x86-64 `movq xmm, r64` and `movq r64, xmm`, `pslldq`/`psrldq` by an immediate, and `psllq`/`psrlq` by an immediate, a register or a 128-bit memory count, all baseline SSE2. On aarch64 it spells `rev` on a `w` or `x` register, `rev64` at `.16b`/`.8h`/`.4s`, `ext` over `.16b` with a byte index, `dup` and `ins` from a lane or a general register, with `ins` also accepted as `mov vD.T[i], ...` as the listing prints it. Lane operands (`vN.d[1]`) are their own operand kind (#3915).
- Inline asm spells the sse41 widening moves `pmovsxbw`, `pmovsxwd`, `pmovsxdq`, `pmovsxbd`, `pmovsxwq`, `pmovsxbq` and their `pmovzx` forms, refused without `sse41` (#4161).
- A variable held in a constant the register allocator rebuilds at its reads is located at that constant in DWARF (`DW_OP_consts <v>, DW_OP_stack_value`), per piece for a value held in pieces, where its location used to end there. `-g` still changes no code (#4185).
- `mach doc` opens each page with the module's docstring and renders each `fwd` as an entry naming what it forwards, linked to the page that documents it when that is the project's own (#4070).

### Changed
- An unsuffixed integer literal that takes the `i64` default, with no type context, must fit `i64`. One that does not, such as `val x = 10000000000000000000;` or `9223372036854775808:~i64`, is refused with `const.out_of_range` naming the literal and a note suggesting a suffix or a typed context. Under 6.5 it silently wrapped. A typed literal was already range-checked at its type, and literal expressions stay context-typed as the owner ruled on #4183, so this brings the default in line with that rule. Source that relied on the wrap needs a suffix (`9223372036854775808u64:~i64`), as three sites in the compiler's own tree did. mach-std needs no change (#4182).
- A NUL byte in a file given to `mach fmt` is refused with `source.nul_byte`, located on the byte, and exits 1. The same bytes on stdin exited 3 and now exit 1 too. A file operand crashed the formatter (#4157).
- A module path in a `use` names a file only when each segment is spelled with the exact case of the file or directory, so a build resolves the same way on every host. On a case-insensitive filesystem (macOS and Windows by default) `use p.m.Item` bound a module file `m/item.mach` instead of the `Item` that `m.mach` forwards, so source that built only there may now fail as it does on linux (#4072).
- `f16` arithmetic on a signaling NaN operand now takes the target's own NaN selection. The 6.5 expansion quieted each operand as it widened, so on aarch64 it returned the first NaN where FEAT_FP16 gives a signaling operand priority. aarch64 below `fp16` therefore computes `f16` arithmetic in binary64. Conversions keep 6.5's NaN rule (#3801).
- Byte counts vectorize to narrow lanes. A predicated count (`acc += c` under a lane compare into a wider accumulator) accumulates in element-width lanes and folds into the full accumulator before a lane can wrap, as `psadbw` on x86-64, and an extension over several doublings is a tree of doubling extensions over the split pieces (`sxtl`/`sxtl2` on aarch64), or one `pmovsx`/`pmovzx` under `sse41`. A `u8 == k` count into `u64` runs in 17M cycles, down from 130M, against 57M for `cc -O2` (#4161).
- Integer reductions and predicated increments vectorize without `float_reassoc`: integer products, a reduction into a wider accumulator, and a filtered sum that if-conversion leaves as a select or a diamond. An `i32` filtered sum runs in 42M cycles, down from 373M, about 9x (#3345).
- A value a function returns through the hidden result pointer is written straight into the caller's storage when its image is only built in place, split vectors and aggregates alike, so the return copies nothing. The #3589 `i16x8 -> i32x8` widening multiply is 16 instructions, down from 27, on x86-64 and 7, down from 18, on aarch64 (#4120).
- A split widening multiply on x86-64 computes its product pair (`pmullw`, `pmulhw`) once and interleaves it, where each half computed it again. The `i16x8 -> i32x8` core is 6 instructions, down from 12 (#4119).
- A dead frame slot address and the slot it names leave the frame, and scalarization reserves no stack home for an instruction an earlier pass unlisted. The #3589 frames go from 104 and 136 bytes to 40 (#4121, #4160).
- Loop-invariant constants that one instruction cannot build, and float constants other than +0.0, are hoisted into the innermost loop's preheader, and the register allocator rebuilds a spilled constant at its reads rather than storing and reloading it. A loop with 12 wide constants goes from 327 to 193 us (#3807). On x86-64 a rebuilt float constant is read as a memory operand of the scalar float arithmetic and compare that take one (#4184). The aarch64 assembler now encodes `and`/`orr`/`eor` with a logical immediate.
- Codegen lays blocks out by loop depth, threads blocks that are only a jump, and inverts a conditional branch whose taken arm is the next block, on x86-64, aarch64 and riscv. The self-build runs 6.5% fewer cycles and 1.7% fewer instructions, and mach-bench 2.3% fewer cycles. Only the targets and senses of existing branches change, so constant time is unaffected (#3349).
- Induction-variable arithmetic is strength-reduced in release: an affine element address becomes a hoisted base with the iv as a scaled index where the target folds one (x86-64), or a stepped pointer otherwise, and a multiply of the iv by a constant that is not a power of two becomes an iv of its own. `str_search` goes from 1.65x to 1.33x of `cc -O2` and `f32_matmul` from 2.32x to 2.20x (#3347).
- The loop vectorizer admits shifts. A loop-invariant count stays one scalar and shifts every lane, and a per-iteration count shifts lane by lane where the target packs that form (`vpsllv*` under `x86-64-v3`, and aarch64). Each lane saturates as the scalar shift does. `u32 >> k` goes from 479 to 123 ms and `i16 >> k` from 670 to 63 ms, and a per-element `u32 << s[i]` under `x86-64-v3` from 504 to 184 ms (#3853).
- aarch64 and SPIR-V pack every vector shift, uniform and per-lane, at 8, 16, 32 and 64 bits, with the same saturating lane semantics as the scalar shift. aarch64 takes `shl`/`ushr`/`sshr` by an immediate and `ushl`/`sshl` by a count clamped with `uqshl`+`ushr`, and SPIR-V selects between the shift and its fill with `OpSelect`. Both scalarized every lane (#3852).
- The target fingerprint is version 12, so cached objects from 6.5 are rebuilt (#3801).

### Fixed
- An expression of unsuffixed literals is width-checked at the type its context gives it, so `val x: u128 = 1 << 100;` and `(1 << 100)::u128` are `2^100`. They were refused as a shift count at least the width of `i64` (#4183).
- A `::` cast of an untyped integer literal takes the literal at its exact value, in the first of `i64`, `u64`, `i128` and `u128` that holds it, then resizes. `2^64::u128` lost its high bits or sign-extended (#4179).
- A `u128` reinterpreted from a vector, such as a comparison mask, and a vector reinterpreted from a `u128` compile. Both were refused in legalization (#4068).
- A reinterpret between a scalar and a vector compiles on a target without SIMD (riscv), in either direction. It was refused in scalarization (#4176).
- A call passing or returning a `u128` beside a vector compiles, the Windows memory return included. It failed lane legalization (#4177).
- A wide read-only global vector read in a loop under register pressure encodes, with its relocation, on x86-64 and aarch64 (#4151).
- On SPIR-V a widening `i32 * i32 -> i64` multiply at O2 stays `OpIMul`. It was refused as unsupported (#4163).
- The editor analyzes a buffer with no active build request against the resolved target with every fact the build has, so it no longer refuses a NaN narrowing the build folds (#4142).
- The unknown float suffix refusal names `f16` among the float suffixes (#3803).
- The Mach-O reader reads a foreign `ARM64_RELOC_BRANCH26` on a `b` as a jump, not a call, so a tail branch in a foreign object links (#3898).
- CI checks the format of the mach source under `test/`, which it never reached (#4140).

## [6.5.0] - 2026-09-27

### Added
- `f16`, IEEE 754 binary16, is a primitive type on every target. Size and alignment are 2, the suffix is `f16`, and it takes the scalar float operators (`%` included), comparisons, the secrecy rule, `::` to and from every integer and float type, and `:~` with `u16` and `i16`. Comptime folds it at binary16, and an unsuffixed float literal coerces to it. With no native half instruction declared, every operation compiles to inlined integer code that computes in binary64 and rounds once, which is correctly rounded, and calls no runtime helper. `f16xN` vector lanes are refused under `vector.invalid_type` (#3798, #3799).
- An `f16` crosses an `ext fun` as C `_Float16` does: in an xmm register on System V and Win64, in an `h` register on AAPCS64 (records of `f16` are HFAs), and NaN-boxed in an `f` register on RISC-V with an FP ABI, or by the integer rule under a soft-float ABI. Win64 follows clang, since mach targets the Microsoft x64 ABI. mingw-w64 GCC places a scalar `_Float16` as a 2-byte integer instead, so a scalar `f16` exchanged with GCC-compiled code on Windows is read from the wrong place (records agree). `doc/language/ext-fun.md` documents the divergence (#3800).
- `--diagnostics=<human|json>` on `mach build`, `mach check` and `mach test`. Under `json`, stderr carries one NDJSON record per line, `schema: 1`: a `diagnostic` record for each diagnostic (severity, `code` as the registry key, message, `origin`, `primary` and `related` spans with byte offsets, notes, help and structured `fixes`), a `failure` record for each build, link, manifest, dependency, command-line and test-runner refusal, a `test` record for each finished test, and a closing `summary` record with the counts, outcome and exit code. `doc/language/diagnostics-json.md` is the schema (#3793, #3794).
- A manifest refusal points at what it refuses, as ` --> mach.toml:<line>:<column>` after the headline and as the failure record's `primary` span: the rejected value, the key token of a rejected name or unknown key, the table a required key is missing from, a `need` or `link` entry, a TOML syntax error's byte, and the `mach` range that is missing, unmet or unparsable, in the manifest that states it, a dependency's own included (#3607).
- Plan-time manifest refusals are located the same way, with related places on further `-->` lines and in the record's `related` spans: template expansion in `[project].out`, an artifact's `out`, a local link's `path` and a step's `argv`, `env`, `in` and `out`, step and artifact output collisions, a missing local link, duplicate defaults, an ambiguous or unsupported target, profile or artifact selection, and `need` cycles (#4116).
- `$mach.project.{id,version,version.major,version.minor,version.patch}` reads the project that owns the module being compiled, from its own `mach.toml`, so a dependency's module can read its own version. `$project.*` still reads the root. `$mach.source.{file,line,module}` reads the module's file relative to its project root, `/`-separated on every host, the line of the read and the module's path (#3590, #4102).
- The riscv `zicond` extension (`rv64gc_zicond`, `extensions = ["zicond"]`, `#[extensions(zicond)]`). A select compiles to `czero.eqz`/`czero.nez` under it (#3346).
- Inline asm spells the avx2 per-lane shifts `vpsllvd`, `vpsrlvd`, `vpsravd`, `vpsllvq` and `vpsrlvq`, VEX-encoded and refused without `avx2`, and a vector shift by a vector count selects them under `avx2` (#3751).
- A diagnostic key, `name.builtin_type` (see Changed). The registry also holds `target.float_width` as a retired row: it was issued and retired within this release, so no release printed it (#3798, #3800, #4137).

### Changed
- `f16` is now a built-in type, and a type declared with the name of any built-in type is refused with `error[name.builtin_type]`, pointing at the declaration and naming the built-in. This covers `rec`, `uni`, `tag`, `def` and generic parameters. Under 6.4 such a declaration was accepted and every use of the name meant the built-in, so a project's own `def f16: u16;` would have silently become a float. This is the release's one source break, which the owner ruled ships as a minor: rename any type called `f16` (or `f32`, `u8`, and so on). Values, functions and fields with those names stay legal. A generic parameter spelled as a vector (`fun g[f32x4]`) is now refused under `decl.vector_spelled_name` too (#3798, #4137).
- System V places a C vector type wider than the vector registers as the psABI says, as gcc does: by value on the stack at its C alignment (32 for `i32x8`, 64 for `i32x16`) and returned through the hidden result pointer. It was a pointer to a copy. A size no C vector type has (`i32x5`) keeps the pointer. Win64, AAPCS64 and LP64D already matched. clang returns such a vector in `xmm0:xmm1` against the psABI, and Apple clang places such an argument at 16 bytes rather than its C alignment, as `doc/language/ext-fun.md` notes (#3589).
- A call that places an argument above the 16-byte stack alignment realigns the caller's frame to that alignment, as the psABI requires of the argument area, so an AVX-compiled C callee can read a 32-byte stack vector with `vmovdqa` (#3751).
- Under `avx` a 32-byte C vector type is passed and returned in one `ymm` register on System V, and on the stack at its C alignment once the registers run out. A 64-byte vector stays in memory. The function stores an incoming or returned `ymm` and follows it with `vzeroupper` (#3751).
- A vector wider than one register of the target's width is split into register-width pieces at type legalization, rather than handled lane by lane. An `i16x8 -> i32x8` multiply is 6.6x faster on x86-64. An operation with no packed form for its lanes still scalarizes, per piece, and still warns (#3589).
- A float-to-float conversion of a NaN folds at comptime by the target's rule, so the folded bits equal the runtime bits: x86-64 and aarch64 keep the sign and the top of the payload with the quiet bit set, and RISC-V and SPIR-V give the canonical NaN. Without a target a NaN conversion does not fold. A float carried at its own width keeps every NaN bit, a signaling NaN included. `doc/language/operators.md` has the table (#4125).
- The riscv linker merges the `.riscv.attributes` of its inputs and writes the union, so an input object that names an extension mach has no codegen for, such as `zfh`, links. An input is refused only for another XLEN, the RV32E/RV64E convention, a stack-align conflict or a malformed section. Those refusals print `link.abi_mismatch` or `link.input_invalid` naming the object and exit 1 (they were unkeyed `compiler.internal` failures and exited 2) (#4130).
- `mach dep add --offline` and `mach dep update --offline` fetch and clone nothing. A missing checkout is initialized only from the submodule store Git kept for it, a dependency added over a retained checkout or store is checked out at its selector as held there, and a pin, selector or dependency nothing local holds is refused with `dep.offline` and exits 1, naming the dependency and the commit or ref (#4098, #4105, #4109).
- `mach dep pull`, `add` and `update` fetch a moved gitlink's commit into an existing checkout. A pin the remote does not serve is refused with `dep.fetch`, naming the dependency and the commit, and exits 1 (git's `unable to read tree` surfaced as `git.command` and exited 3) (#4098).
- `-v`/`-vv` with `--diagnostics=json` is refused with `cli.flag_conflict`, and a bare `--diagnostics` or another value with `cli.flag_value`. Both exit 1 (#3793, #3794).
- `mach build --plan` prints the artifact's output kind on a unit's goal line (`executable`, `static` or `shared`). It printed `executable` for every artifact (#4088).
- `debug.dropped` is recorded into the project's diagnostics, so `allow` and `#[expect]` apply to it and a cached build replays it (#4106).
- Division and remainder by any constant other than 0, 1 and -1 compile to a multiply by the reciprocal and a shift on every target that declares a high multiply, below 128 bits. x86-64 selects its high multiply as one-operand `mul`/`imul` on `rdx:rax`. A loop of constant divisions runs in 2.8x fewer cycles on x86-64 (#3350, #3809).
- In release builds small branch diamonds become selects: `cmov` on x86-64, `csel` on aarch64, `czero` or a branch-free mask on riscv and `OpSelect` on SPIR-V. A select never compiles to a branch, so a secret operand stays constant-time. An unpredictable branchy loop runs in half the cycles (#3346).
- An `#[oblivious]` function passing or returning a secret record, array or wide vector through memory compiles. The address was refused as a secret address under `secret.address`, and a lane or field of such a value used as an address is still refused (#4133).

### Fixed
- A signed division by the most negative value of its width, such as `MIN / MIN`, returned -1 at every width. It returns 1 (#3350).
- On SPIR-V a constant narrower than 32 bits was written sign-extended, which spirv-val rejects for an unsigned type. It is zero-extended (#3350).
- A float `%` whose divisor is infinite or NaN looped forever or returned the dividend. It takes `a - trunc(a / b) * b`, as comptime does (#3799).
- `add`'s publication rollback hook is armed in its test and `update`'s two hooks that guarded no rollback are gone (#4092).
- The tag-guard trap count reads only the instructions a block holds, not dead ones left for a later pass (#4131).

## [6.4.0] - 2026-09-27

### Added
- Every diagnostic mach emits has a stable dotted key from one registry, `src/lang/diagnostic/kind.mach`, which grows from 11 keys to 493. The registry is append-only: a key is never reused or renamed, and a retired key stays reserved. `doc/language/diagnostics.md` documents the registry and lists its families. The 10 warning keys and `secret.not_oblivious` from 6.3.0 keep their names and levels, so every `[profile].allow` list and `#[expect]` written for 6.3 still reads the same way (#3792, #4087).
- `mach dep pull` fetches the tags of a checkout that lacks the one its selection reads (a `tag/` selector's tag, or a release tag at a version pin) and prints `fetched the tags of <id>` unless `--quiet`. `mach dep update` and `mach dep outdated` fetch the same way unless `--offline`, and `mach dep list` shows `release unknown` for a checkout with no tags (#4073).

### Changed
- Every compiler diagnostic prints its key: `error[<key>]: ...` for load, lex and parse, resolve, sema, comptime, lowering, codegen, inline asm and SPIR-V errors, where most printed a bare `error:` before. Message texts are unchanged. A compiler defect that still reaches the user as a diagnostic prints `error[compiler.internal]` (#3792).
- Every build, manifest, dependency, test-runner and CLI failure prints its key the same way, from the `manifest`, `toml`, `allow`, `selection`, `need`, `template`, `version`, `project`, `artifact`, `output`, `path`, `glob`, `step`, `link`, `dep`, `mach`, `git`, `test`, `cli`, `editor`, `fs`, `process`, `env` and `catalog` families. The hand-printed errors of `mach run`, `dep`, `clean`, `init`, `doc`, `test` and of an unknown command or flag carry their key with the rest of their text unchanged (#3792).
- Failures that reported a compiler defect as the user's or the machine's fault now exit 2 (they exited 1 or 3), with their text unchanged: the `internal: ... not interned` failures and `target os/isa/abi name not interned`, the string, format and allocator refusals in configuration, planning, request, `fmt`, `clean`, `dep`, artifact, step and output handling, `unknown frontend analysis phase`, `cli schema: unreachable command spec`, `build step reached an invalid terminal state`, and the three `selected target ... unavailable` failures (#3792).
- Linker and object-reader failures print a key by class and exit by it. A user problem exits 1 (it exited 2): `link.undefined_symbol`, `link.duplicate_symbol`, `link.relocation_overflow`, `link.relocation_unsupported`, `link.size_limit`, `link.section_unsupported`, `link.entry_missing`, `link.no_loader`, `link.import_conflict` and the rest of the `link` family, a malformed, unsupported or mismatched input object (`object.malformed`, `object.unsupported`, `object.format_mismatch`) and a bad PE icon or metadata input (`resource.*`). An unreadable archive member file (`fs.read`) and an output write refused while writing an image (`fs.*`) exit 3 (they exited 2). A relocation kind the linker cannot handle is the user's when inline asm or an input object asked for it and `compiler.internal` when codegen made it. Defects stay `compiler.internal` and exit 2 (#4087).
- A version pin whose checkout holds no tags, as `git submodule update --depth 1` leaves, is refused with `the release of the pinned commit '<c>' cannot be read: its checkout at <dir> holds no tags` and names `mach dep pull`. It no longer claims the pin is outside the range. A checkout with tags but none naming the pin names `mach dep pull` beside `mach dep update` (#4073).
- `mach fmt` carries column alignment across `#[...]` decorator lines, so a `#[testing]` member no longer splits an aligned run. Source that was canonical under 6.3 can now fail `fmt --check` (#4057).
- A leaf function that still needs a frame addresses it from the stack pointer and sets no frame pointer on x86_64, aarch64 and riscv64, with or without `-g`. Unwind info and DWARF stay exact, and the compiler's own self-build runs 0.73% fewer instructions (#3348, #4094).
- CI selects every consumer of a changed producer, so a codegen, ISA, ABI, IR or object-format change also runs the link and dwarf legs, and a change under `.github/scripts` runs no heavy legs (#4084, #4095).

### Fixed
- An x86-64 instruction staged through r10 or r11 no longer clobbers an operand held in that register. Every staging goes through a chooser that avoids the instruction's live operands (#4050).
- On x86-64, a function containing an `addss` no longer loses its fixed stack pointer or is treated as containing inline asm, and a function that does contain inline asm keeps its asm-bound slots nearest the stack pointer and releases its asm payload (#4049).
- A realigned x86-64 frame saves its callee-saved registers before realigning, so its Windows unwind info records every save from the right base and `RtlVirtualUnwind` restores them (#4024).
- The algebraic, dce, scalarize, constfold and cse passes report a change only when they changed the IR (#3995).
- The artifact-keying test runs through the object cache it claims to test (#4063).
- A release page's `## Issues resolved` list counts an issue closed by a pull request or commit only when that closer is in the range, so an older comment naming an in-range pull request no longer adds it (#4029).

## [6.3.0] - 2026-09-26

### Added
- `#[expect("<key>", ...)]` acknowledges the named warnings a declaration raises on purpose. A warning of a named kind whose site lies inside the declaration, its doc comment and body included, is neither printed nor counted, and warnings elsewhere or of other kinds still report. A warning raised late in the build, such as `vector.scalarize` from lowering, a generic instance's warning and a warning replayed from the build cache are matched through their source site. It applies to `fun`, `rec`, `uni`, `tag`, `val`, `var` and `test`, once per declaration naming every key it acknowledges, and is refused on `use`, `fwd`, `def` and `$if`, since there is no module-wide form. An unknown key, a key that covers only errors, a key named twice and a second `#[expect]` are errors. When a key decided by the source alone (`import.unused`, `decl.deprecated`, `doc.lint`, `float.inexact`) names no warning raised inside the declaration, that is itself a warning, `expect.unfulfilled`. A key whose warning depends on the target or on what the build compiles, such as `vector.scalarize`, is never reported unfulfilled, and a build with errors judges no expectation. A warning `#[expect]` covers counts as acknowledged even when `allow` also silences it (#4065).
- A key's leading components name a family that `allow` and `#[expect]` both accept: `"target"` selects `target.skipped` and `target.native_fallback`, and `"vector"` selects `vector.scalarize`. A family covers whole components only, so `"vec"` is not a key (#4065).

### Changed
- The `[profile].allow` names changed. Every diagnostic kind now has a dotted key named by its subject, and the flat names 6.2.0 introduced are replaced outright, with no aliases, so an `allow` list written for 6.2 must be renamed. An old name is refused as unknown, naming the keys there are (#4065).

  | 6.2 name | 6.3 key |
  |---|---|
  | `unused-import` | `import.unused` |
  | `deprecated` | `decl.deprecated` |
  | `doclint` | `doc.lint` |
  | `inexact-float-literal` | `float.inexact` |
  | `fwd-instances` | `fwd.instances` |
  | `debug-dropped` | `debug.dropped` |
  | `target-skipped` | `target.skipped` |
  | `native-fallback` | `target.native_fallback` |
  | `scalarize` | `vector.scalarize` |
  | `not-oblivious` (error) | `secret.not_oblivious` (error) |
  | (new) | `expect.unfulfilled` |

- Every keyed diagnostic prints its key: `warning[vector.scalarize]: ...`, `error[secret.not_oblivious]: ...` (#4065).
- Every command's exit code comes from its failure's class: 1 for a user problem, 2 for an internal fault and 3 for an environment failure. No command path returns a literal code any more, apart from `mach run` passing through the program's own exit code and `128 + signal`, and a test function's numeric step codes. The codes that change (#4046):
  - `mach dep`: a git, network or filesystem failure exits 3 wherever it happens (it exited 1 at most call sites, and 2 after a failed gitlink check or stage). A user problem found while realizing a slot, such as a cloned manifest whose id does not match, exits 1 (it exited 3). An allocator or session failure stays 2.
  - `mach build`, `mach check` and `mach dep verify`: a git or filesystem failure while verifying the dependency closure exits 3 (was 1), and so does a dependency's uninitialised gitlink (was 1).
  - `mach doc`: failing to create the output directory or write a page or the index exits 3 (was 2). Registry and configuration failures follow their class.
  - `mach test`: a `--runner` that does not resolve exits by its class, usually 1 (was 2). Link-input and log-directory failures follow their class, so a directory failure exits 3 (was 2).
  - `mach init`: a filesystem failure while scaffolding, or failing to read the working directory, exits 3 (was 2). A std dependency that cannot be added exits with that failure's own code (was always 3).
  - `mach help`: a failed write to stdout or stderr exits 3 (was 2).
  - `mach run --runner` and `mach test --runner`: an unset `PATH` exits 3 (was 1).
  - `mach run`: a child that ended with neither an exit status nor a signal exits 3 (was 1).
  - `mach info` and command dispatch: registry and invocation setup failures follow their class (were always 2).
- The compiler builds against std 9 (`[dep.std] version = "^9.0"`, gitlink at v9.0.0, from `~7.4.1`) and states `mach = "^6"`, and CI and CD seed from mach 6.2.1. The source builds against std 8 and 9 unchanged: the one production call std 9's empty-needle match reaches, the test filter, already returns early on an empty filter. The seed stage builds the host's default artifact, without the `--bin` selection seeds older than 5.12 needed (#4053).

## [6.2.1] - 2026-09-26

### Fixed
- A module whose object the build cache restores has its constants bound before any lowering reads them. `mach test` after `mach build` rejected a dependency's `#[testing]` global initialiser as non-constant when it folded a constant that needs a layout, such as `$size_of(T)`, and a build after editing one module rejected its constant built from an unchanged module's layout constant the same way. A clean build was not affected (#4056).
- `mach dep update` reads a dependency selected by `ref` at the commit it names, fetching that commit when the checkout lacks it (refused under `--offline`), instead of from its checkout under `dep/`. A subproject that reaches a dependency only through a path dependency resolved against the stale checkout's requirements and refused the update. `update --all` now moves every fixed selector in the closure to its selected commit, not only the root's own (#4060).

## [6.2.0] - 2026-09-26

### Added
- `[profile.<name>] allow = ["<kind>", ...]` silences named warning kinds. A silenced warning is neither printed nor counted, and an error is never silenced. The kinds are `unused-import`, `deprecated`, `doclint`, `fwd-instances`, `debug-dropped`, `target-skipped`, `native-fallback`, `inexact-float-literal` and `scalarize`, each declared once in the compiler's kind table. An unknown name, an error kind such as `not-oblivious`, a repeated name or a non-string entry is a manifest error naming the table and the entry. Only the consumer's profile is read, so a library cannot silence its consumer's warnings, and changing `allow` needs no rebuild (#3812).
- A vector operation that falls back to scalar code warns at its site, as the kind `scalarize`. The warning names the operation, its lanes (`4 lanes of 32-bit integers`), the function, the target and the reason: the extension in the target's `extensions` that would pack it, no packed form at any extension, no 128-bit SIMD on the instruction set, or more lanes than one packed vector holds. `simd = "require"` reports every such site as an error with the same text, where it used to stop at the first. `allow = ["scalarize"]` silences the warnings (#3788).
- ELF executables carry `.eh_frame`, `.eh_frame_hdr` and a `PT_GNU_EH_FRAME` header, and Mach-O executables carry `__TEXT,__unwind_info`, with `__TEXT,__eh_frame` for frames compact unwind cannot express. Every function the link keeps has an entry, so debuggers, profilers, crash reporters and `_Unwind_Backtrace` unwind through mach code on linux and darwin as they already did on windows. Shared libraries do not carry the tables yet, and a foreign C object's own unwind input is not carried into the image. PE output is unchanged (#4013).

### Changed
- A float literal that rounds to infinity in its type is now an error, ``float literal overflows `f32`: it rounds to infinity``, and one whose nonzero value rounds to zero is now an error, ``float literal underflows `f32`: its nonzero value rounds to zero``. Both were accepted before. This holds for `f16`, `f32` and `f64`, at the type the literal ends up with, from its suffix or its context. A literal whose written digits are not the value stored warns, as the kind `inexact-float-literal`, naming the value stored: ``float literal is not exact in `f32`: the value stored is `3.1415927` ``. `0.1` in `f32` and any exactly representable literal stay quiet (#3797).
- Secret pointer casts are judged by a byte-extent rule in place of the prefix rule. For `*S -> *T` every byte both types cover keeps its secrecy class, with padding counted as public. Narrowing is accepted, and widening only when `S` and `T` are one and the same class throughout. Beneath a pointer (pointer fields, `**S -> **T`, pointer-typed union variants) both sides must have the same extent and byte-identical classes. The prefix rule let a widening cast reach the next element's bytes, so some casts it accepted are now refused: `*A -> *B` with `A { x: ^u32 }` and `B { x: ^u32; y: u32 }`, a widening to a record with an extra secret field, the same widening through a pointer to pointer or a union of the two pointers, and a narrowed view that leaves a secret field in its padding. Some casts it refused are now accepted: `*^u8 -> *^R` where `R` is secret throughout, and union variants that differ only past one variant's extent, such as `{^[4]u8; u8}` over `{^u32; u8}`. A union's variants are checked pairwise, where each used to be checked against the first only. A type that holds no value, such as an empty record, a `[0]T` or a record of only those, has no extent, so it narrows from anything and widens to nothing: `*^Empty -> *^R` and `*Empty -> *R` are refused. mach-std, mach-crypto, mach-tls, mach-quic, mach-acme and laurel check and build unchanged (#4033, #3875).
- `mach run --timeout` exits 124 when the program runs out of time, as GNU `timeout` does, instead of 3, which an environment failure also returned. A program's own exit code still passes through. `mach run` exits 3 when waiting on the program fails, instead of 1, and a failure resolving the project, artifact or runner exits with its failure's class instead of always 1. `mach clean` exits 3 instead of 2 when it cannot read the manifest or remove a file, and 1 instead of 2 for a target that escapes the root. Every command's help lists its exit codes from one shared table, which now includes 3 for an environment failure (#4038).
- Taking the address of a function a shared library provides reads it from a GOT slot the loader binds, on ELF and Mach-O, so it equals the library's own pointer to the function. It used to be the import's PLT entry or stub, so a C library comparing a callback against its own function saw a different value. Calls still go through the PLT or stub. COFF keeps its `__imp_` path, and a raw image takes a data import's address directly (#3942).
- On x86-64 a vector range read, such as `v[2, 4]` or the read side of a half swap, is one shuffle when its source fits a register: a move at offset 0, `pshufd` at a doubleword offset, and `psrldq`, or `palignr` under `ssse3`, otherwise. It used to store each lane to a stack slot and load the vector back. A 256-bit source keeps the lane path, and aarch64, riscv and SPIR-V output is unchanged (#3864).
- A shift by a count the compiler cannot prove in range is saturated in the IR ahead of loop-invariant code motion, so a release build hoists the saturation of a count the loop does not change. Bitsliced AES-128 from mach-crypto v0.21.0 runs about 5% fewer instructions per block than under 6.1.0. A `u8` or `u16` shift whose count varies inside a loop costs one more instruction (#3887).

### Removed
- The build's note counting scalarized vector operations. The per-site `scalarize` warnings replace it (#3788).

### Fixed
- A float literal is rounded once, straight to its type, to nearest with ties to even. Some `f32` literals were rounded twice, through `f64` first, and landed one step off: `1.000000059604644775390625000001` is now `0x3F800001`, not `0x3F800000`. Compile-time folding and the emitted code read the same value (#3797).
- On x86-64 System V (linux and darwin) an empty record argument takes no register and no stack slot, as C passes it. win64 is unchanged (#3949).
- On x86-64 System V the caller sign- or zero-extends an integer argument narrower than 32 bits to 32 bits, as clang's callees assume, so a C callee that reads the 32-bit register gets the right value. An `i8` of -126 used to read as 130. win64 is unchanged, as its callees extend (#3951).
- On aarch64-darwin a record passed on the stack, other than an HFA or HVA, takes a slot aligned and rounded to 8 bytes, as clang places it, so the argument after a `{u8, u8, u8}`, a `{u8; u32}` or a `#[packed]` `{u128}` sits where C reads it. Scalars, HFAs and HVAs keep darwin's natural placement, and aarch64-linux is unchanged (#3950).
- On x86-64 a load, store or other memory access to an `ext var` a shared library provides goes through its GOT slot. The access was bound to the import's call stub, so the program read the stub's bytes as the value and crashed on a store. On riscv64 a data import is read and written through its GOT slot as well (#4035, #3941).
- riscv64 inline asm accepts `auipc rd, %got_pcrel_hi(sym)`, and a following `%pcrel_lo(sym)` pairs with whichever of `%pcrel_hi(sym)` and `%got_pcrel_hi(sym)` last named `sym` (#3941).
- Each DWARF compile unit reaches its `.debug_abbrev` table through a relocation, instead of a hard-coded offset 0 that was right only while every object's table was identical (#4016).

## [6.1.0] - 2026-09-26

### Added
- An unused direct symbol import, `use a.b.foo;` or `use x: a.b.foo;`, is a warning, ``unused import `foo` ``, at the binding. Module imports never warn. The warning covers only the root project's modules, so a dependency's unused imports stay silent, and the editor shows it for the project's own files (#4007).

### Changed
- A mach-built object records that codegen made it and carries one link section, `.mach.link` on ELF and COFF and `__MACH,__mach_link` on Mach-O, holding what its format cannot spell: symbol sizes and types, section flags, instruction ends and unwind frames. The linker reads it back and splits and collects each such image as codegen made it. Objects from other compilers carry none and link as before (#4002).

### Fixed
- A mach-built static library links like its modules linked directly on ELF, COFF and Mach-O. It keeps the same symbols with their sizes and kinds, keeps `#[section]` globals, collects unreferenced functions and carries unwind frames (#4002).
- On aarch64 an aggregate that goes to the stack gives the rest of its register bank to nothing, as AAPCS64 requires. A 9 to 16 byte record, or an HFA or HVA, that does not fit the registers left no longer lets a later argument take them (#3928).
- On aarch64-linux a record with natural 16-byte alignment, such as one holding a `u128`, starts on an even register pair and is placed on the stack by its natural alignment, not the one its own `#[align]` raises. aarch64-darwin is unchanged, as Apple places it by declared alignment (#3929).
- On aarch64 an empty record argument takes no register and no stack slot, as C passes it (#3930).

## [6.0.0] - 2026-09-26

### Breaking
- A test is declared with an identifier, `test parses_empty { ... }`. The string form `test "label"` is now an error, so rename each test to an identifier (`subject__case` by convention). A test's name and symbol is `<module>#<identifier>`, and `--filter` matches a substring of that name (#3954).
- `mach test` and `mach run` take `--timeout <duration>`, such as `30s`, `500ms`, `5m` or `1h`, in place of `--timeout_seconds`. In `mach.toml`, `[step.<name>] timeout = "<duration>"` replaces `timeout_seconds`. The old flag and key are refused (#3845).
- `--cache` is removed from `mach build` and `mach test`. The build cache is on by default, so drop the flag, and pass `--no-cache` to force an uncached build (#3786, #3806).
- A root manifest must state its compiler range, `[project].mach` (for example `mach = "^6.0"`). A missing range was a warning and is now an error. A dependency without one is still accepted (#3671).
- The output directory is laid out as `.cache/` for compiler state, `.cache/steps/` for step stamps, `.stage/` for step scratch and `test/<artifact>/` for each test dispatcher and its logs. The old `.steps`, `.mach-stage` and `.mach-cache` directories are no longer read. `mach clean` clears all of it (#3785).
- `mach test --format json` is schema 2. A test event carries `name` in place of `label`, `timeout_ns` in place of `timeout_seconds`, and a new `object` field with the test's object path (#3961, #3954, #3842).

### Added
- `mach test` builds a test object per module, `obj/<project>/<module>.test.o`, beside the module's normal object, and links a small dispatcher of only the selected tests. After `mach build`, `mach test` recompiles no normal object, and editing a test rebuilds only its module's test object. `--list` prints each test's name and object path (#3842).
- `mach test -v` reports build phase timing, as `mach build -v` does (#3841).

### Changed
- `obj/` is the object cache. Each object carries its own cache key, and the separate `.mach-cache` store is gone (#3782).
- Each module has its own cache key, so an edit rebuilds only that module and the modules whose view of it changed. A reused module skips the front end when nothing still compiled imports it, and its recorded warnings are reported again (#3784).
- The register allocator merges a copy whose source dies at it when the two values never overlap, on every target. x25519 runs about 7% fewer instructions (#3939).
- The compiler's own test suite is pruned to the test policy, and the golden disassembly layer is replaced by the differential corpus against C (#3840, #3952).

### Fixed
- A warm build on windows and darwin links the same binary as a cold one. The cache now stores a lossless snapshot of the image codegen produced instead of reading it back from the COFF or Mach-O object, which lost symbol sizes, section flags and unwind frames (#3999).
- On x86-64 the dead-code collection reaches exactly the end of the instruction a relocation sits in, so a function placed after a short callee is no longer kept alive by accident (#4003).
- The build replaces a stale entry in its output layout, such as the 5.x test dispatcher file at `test/<artifact>`, instead of failing. A test log directory that cannot be created now fails `mach test` with the path (#4006).
- On aarch64-darwin the caller sign- or zero-extends an integer argument narrower than 32 bits, as Apple's ABI requires, so C callees that read the full register get the right value (#3927).

## [5.13.0] - 2026-09-26

### Added
- A test can be labelled with an identifier, `test parses_empty { }`, as well as a string, `test "parses empty" { }`. The identifier form gets the same label, linkage name and duplicate check as the quoted form of its text (#3956).

### Changed
- x86-64 code keeps more values in registers. The allocator now holds back only `r10` for reloads, so 12 registers carry values instead of 10, and a reload that needs a second register borrows a free one. Release builds of hot loops such as x25519 and AES-GCM run fewer instructions with fewer stack loads, and no x86-64 golden grew. aarch64, riscv and SPIR-V output is unchanged (#3495).
- `asm spirv { }` is refused where it is written, with `inline assembly is not available on instruction set 'spirv'`, instead of failing later in the SPIR-V emitter. SPIR-V output is byte-identical (#3370).
- `mach help build` and `doc/language/manifest.md` state the `-o` rule: a canonical path inside the project root, relative, with no `.` or `..` component (#3863).
- The installers print the current mach mark, the chevron and dot beside the `mach` wordmark, identically in `install.sh` and `install.ps1` (#3869).

### Removed
- The vector literal folds of #3753 and #3738. A literal of consecutive loads or of one vector's widened half is now built lane by lane. Spell those as ranges instead, `p[i, 4]::f32x4` and `v[4, 4]::i32x4`. On riscv and SPIR-V a widened half range now extends each lane straight from the source vector, which is shorter (#3780).

### Fixed
- On aarch64-darwin a `u128` or `i128` argument after an odd number of integer arguments starts in the next register, as Apple's ABI says, instead of being rounded to an even register pair. C reads the right values in both call directions (#3922).
- On riscv64 the constant-time check no longer mistakes the divide-by-zero guard of `/` or `%` for a branch to the function's first block, which refused valid code in debug builds and left the instruction after the guard unchecked (#3847).
- An `#[oblivious]` function that inlines an inline-asm loop is no longer refused for secrets held in registers the loop never reads. The check now follows each local asm branch to where it lands (#3901).
- In a union analysis (the editor and multi-target `mach check`), a constant that several `$if` arms declare differently reads the arm the build target selects, not whichever arm was walked last (#3873).
- A constant index past 2^31 - 1 into a static array reaches its byte on every target. The offset was truncated to 32 bits, which failed to link on aarch64 and wrote 2 GB below the array on x86-64 and riscv64. COFF and Mach-O x86-64 now refuse an addend that does not fit instead of truncating it (#3907).
- A linux program with more than 128 MB of static data that calls a shared library links on aarch64. The PLT is now placed at the end of the code instead of after the zero-fill (#3902).
- A darwin program with more than 2 GB of zero-fill that calls a shared library links on x86-64. The import GOT is now placed ahead of the zero-fill, and on arm64 the zero-fill no longer counts against the stubs' reach (#3903).
- Taking the address of a function from a shared library, such as passing an `ext fun` to C as a callback, links on aarch64 and riscv64 linux and on aarch64 darwin, as it already did on x86-64 (#3891).
- `mach dep update` re-pins a version-selected dependency to the release its range selects in one run, even when the checkout had drifted from its recorded pin. `mach dep list` shows a pin its range excludes as `out of range` instead of `realized` (#3878).
- `mach dep add` with no `--version` names the version conflict when no release fits, instead of stopping at an old release whose `mach.toml` no longer loads. Such a release is set aside and listed in the error (#3881).

## [5.12.2] - 2026-09-25

### Added
- Hardware AES and carry-less multiply in inline asm. The x86_64 vocabulary gains `aes` and `pclmul` and the aarch64 vocabulary `aes` and `pmull`, spelled in `[target.X].extensions`, `#[extensions(...)]` and `$mach.build.extensions.<name>` like the sha rows of #3521. x86_64 encodes `aesenc`, `aesenclast`, `aesdec`, `aesdeclast`, `aesimc` and `aeskeygenassist` under `aes` and `pclmulqdq` under `pclmul`, each with a register or memory source; aarch64 encodes `aese`, `aesd`, `aesmc` and `aesimc` under `aes` and `pmull vD.1q, vN.1d, vM.1d` and `pmull2 vD.1q, vN.2d, vM.2d` under `pmull`, which brings `aes` as the architecture's one ID_AA64ISAR0_EL1.AES field does. Using one where neither the target nor the function admits its extension is a located error that names both ways to admit it. The constant-time check treats every row as data-independent, from Intel's data-operand-independent-timing list and Arm's DIT list, so an `#[oblivious]` function may run a secret through them, and what they compute from a secret stays secret. Every form's bytes match GNU as 2.47 and llvm-mc 22, and the tests library runs the FIPS-197 appendix C.1 AES-128 cipher and its inverse and the GCM test case 2 GHASH through the rows where the processor has them. The aarch64 sha2 rows now share one arrangement table with the new rows (`doc/language/asm.md`, `manifest.md`, `comptime-mach.md`) (#3835).

### Changed
- A shift count masked by the shift's width less one, `x << (n & 63)` on a 64-bit value or `x >> (n & 31)` on a 32-bit one, compiles to the bare machine shift on a target whose shift masks the count itself. The target model records the widths at which that holds (`shift_count_mod_widths`): 32 and 64 bits on x86-64, aarch64 and riscv64, 32 bits on riscv32, and none on SPIR-V, where a shift by the width or more is undefined. The mask is dropped only when every use of it is such a count and its constant is exactly the width less one, so a mask by another constant, a mask whose value is also used elsewhere, and a shift of a narrow value that the ALU widens keep it. On x86-64, #3885's hand-masked bit-plane load runs 1,788 instructions per call instead of 2,060, and `bits/shift_u32` and `bits/shift_i64` pin masked counts at and past the width against the C reference on every column (#3893).

### Fixed
- A shift of a narrow value by a count the ALU holds in one register no longer truncates the count through its own copy. A `u64` count of a 32-bit or narrower shift was truncated to the shift's width first, and the register allocator did not merge that copy with the move into the count register, so mach-crypto's bit-plane unload paid `mov %r13d,%r15d; mov %r15d,%ecx` on every iteration where 5.10.0 emitted one `mov %r13d,%ecx`. The shift and the count register now read the untruncated count's low bits, the #3756 saturation still reads the whole count, and an arithmetic shift's saturating `or` runs at the count's own width, so SPIR-V, whose values are typed, drops its `OpUConvert` of the count too. A count wider than the ALU (a `u128` count, or a `u64` count on riscv32) keeps its truncation (#3615). On x86-64, mach-crypto v0.21.0's AES-128 block runs 13,656 instructions instead of 13,784 and a 1,200-byte AES-128-GCM seal 862.9 k instead of 872.6 k (#3892).
- A darwin program with more than 128 MB of static data links on aarch64. The Mach-O writer placed its call stubs in a `__STUBS` segment after everything the linker had laid out, zero-fill included, so a `bl` from the code to a stub crossed the whole `__bss` and a `var BIG: [140000000]u8` failed with `macho: dynamic call-site displacement overflows a 26-bit branch`. The linker now reserves the stub table as a `__TEXT,__stubs` section at the end of the code before it gives anything an address, the way Apple's `ld` lays it out, so a call reaches its stub whatever data the image carries, on x86-64 as on aarch64. A format declares the table through the new `OfVTable.stub_shape` and reads its address from `DynamicInfo.stubs`; ELF and COFF still place their own stubs. The GOT keeps its own segment after the data, and a stub whose slot lies beyond its reach (+-4 GB for the aarch64 `adrp`, +-2 GB for the x86-64 `jmp *disp32(%rip)`) is now refused at link time instead of written with a truncated displacement (#3888).

## [5.12.1] - 2026-09-25

### Fixed
- A shift whose count the program already bounds below the operand's width no longer pays the #3756 saturation, which 5.11.0 added to every shift by a count that was not a constant or masked by one. `for (plane < 8) { x >> plane }` compiled to a compare, a `setb`, two zero-extends, a `neg` and an `and` around the shift, and the extra live values pushed an enclosing loop counter to the stack. The middle end now answers the unsigned range of an integer value where a block reads it (`mach.lang.me.analysis.range`), from constants, the defining operation (masks, extensions, sums, differences, products, shifts and divisions by constants), the counted loops the loop analysis recognizes, and the compares whose branch edge dominates the reading block, including the failing arm of an `if`. A last pass marks each shift whose count it proves below the width, and lowering emits the bare machine shift for it. A count that is not proven keeps the saturation, now as one compare-to-mask: `cmp; sbb; and` on x86-64, `cmp; csetm; and` on aarch64, `sltiu; neg; and` on riscv, an `OpSelect` on SPIR-V. A shift by a count at or above the width still answers 0, or the sign fill, and `test/cases/bits/shift_bounded` pins proven and unproven counts against a C reference on every column. On x86-64 the bit-plane load of a bitsliced cipher runs 1,801 instructions per call, against 1,817 under 5.10.0 and 3,357 under 5.12.0, and mach-crypto v0.21.0's AES-128 block and 1,200-byte AES-128-GCM seal recover most of their 26% and 38%: the remaining cost is the clamp on a bit-plane position that adds a runtime block index, which no guard bounds (#3885).
- `doc/language/secrecy.md` no longer lists closed issues as open holes. Its top warning keeps the experimental-preview label but no longer says a secret-disclosure path is open, since the one it meant (#2168) is fixed, and the Assurance section drops its list of known open holes, all four of which (#2168, #2195, #2297, #2239) are closed. The check over the final allocated machine program (#3591) stays the open item, named under "Where the check runs", which now states in the present tense that the contract is checked at the IR level instead of "Through 5.0.0" (#3882).

## [5.12.0] - 2026-09-23

### Changed
- A parenthesized name or literal spans its parentheses like every other expression, completing #3720: `(x)`, `(42)` and `("s")` no longer keep their bare token span, so a diagnostic about the whole grouped value (a type mismatch, a cast fix) starts at the `(`. The seven token-backed kinds carry their token in their own payload (`tok` on `ExprIdent`, `ExprLitInt`, `ExprLitFloat`, `ExprLitChar`, `ExprLitStr` and `ExprLitNil`), and every reader of a name or a literal's text takes it from `tok`: interning a name, rescanning a literal, reading a string's content (`expr.lit_str_content`), a comptime gate, a decorator argument, a debug variable's name. A diagnostic about the name itself (an unresolved name and its spelling fix, a deprecated or `#[testing]` use) still points at the name. `abitype.literal_is` refuses any node that is not a string literal before reading it, `expr.span_is_token` is gone since nothing asks it any more, and `Expr.data.lit_char` is a record whose code point is `.value`. Code built by the compiler is unchanged (#3747).
- The compiler builds against std 7 (`[dep.std] version = "^7.4"`, gitlink at v7.4.0, from v6.1.0), a new std major, so a project that depends on the compiler moves to std 7 with it. The range starts at 7.4 because the compiler's test probe reads `Allocator.retains`, which std 7.3.0 added: the probe now reports its backing's `retains`, as std asks of a wrapper over another allocator, and a refusing probe reclaims. The source otherwise builds against std 7 unchanged, since the compiler neither calls `io.runtime.make` nor builds a `data.toml.Value` or a `memory.table.Pool` (#3796).
- A module-scope `$if` that reads a constant declared through a `def` is decided when the module loads. The loader follows the `def` chain across `use` and `fwd` to the integer primitive at its end, so the constant keeps that width and signedness. It used to leave such a gate untyped and decide it only after type checking, which std v7.4.0 did for 91 gates in its test build. A chain that ends outside the integers, such as a record or a pointer, is refused at the gate with an error naming the chain. A `def` declared inside a `$if` arm is read in the arm that arm's gate selects, decided first (#3790) (`doc/language/comptime-control.md`) (#3791).
- A module-scope `$if` with an arm that declares something is decided while the modules load, in one pass that reads its constants in the order they depend on each other rather than the order they are written in. Such a gate reads build facts (`$mach.*`, `$bin.*`, `$project.*`) and `val` constants from any module: one declared later in its own module, one declared under a later `$if`, whose gate is then decided first, or one a later `use` imports. A comptime cast in it converts to the integer its destination names, directly or through a `def`. Gates and constants that lead back to each other are refused at the gate with an error naming the cycle, as `` `$if (A == 4)` -> `$if (B == 4)` -> `$if (A == 4)` ``. Such a gate may not ask a type question, and one it asks through a constant it reads is refused like one it asks itself, naming the question and the constants it goes through: `` `$size_of` asks a type question through `T` -> `S` ``. A chain whose every arm declares nothing is decided during type checking as before and may still measure a type. A gate the load cannot decide is refused where it stands, saying what it cannot evaluate, and rejects the load the way an unresolvable `use` does instead of failing it. A union analysis decides each chain in every target tuple's own frame, so a constant or module name that an arm binds differently per tuple is read per tuple. The multi-round machinery that used to reach these answers is gone: deferred gates and the resolve rounds between them, the per-module gate typing pass and its product, the per-round load views and the union tuple gate pass. Code built by the compiler is unchanged (`doc/language/comptime-control.md`) (#3790).

### Added
- Range indexing `x[start, count]` with a comptime `count`. On a vector it reads `count` lanes as a vector, and on an array or a pointer it reads a `[count]T` value, a copy and never a view. A range is an assignment target whose stored value has exactly the range's type. A constant start on an array or a vector is bounds-checked (`start + count == N` is in bounds), and a pointer range is unchecked. `p[i, 4]` is a range and `f[T, U]` stays type arguments: the resolver decides `v[a, b]` by what the name is. `::` converts between `[N]T` and `TxN` of the same element type and count, while `:~` stays the bit reinterpret. An array in memory converted to a vector is one vector load, and the reverse is one vector store, with no slot and no lane insert. `v[0, 4]::i32x4` and `v[4, 4]::i32x4` over an `i16x8` lower to the lane-halving widen on x86-64 (baseline and sse41) and aarch64, signed and unsigned. aarch64 gains the six `sxtl`/`uxtl` and `sxtl2`/`uxtl2` rows for it, so the literal fusion of #3738 fires there too. A module `val` folds a range over a constant array or vector and the array/vector `::`. `doc/language/types.md`, `operators.md` and `grammar.md` describe the form, and `test/cases/vec/range` pins it against a C reference on every column (#3779).
- `$type_id(T)` gives each type a `u64` identity (#3861). It is distinct for distinct types: two records of one name in two modules differ, `^T` differs from `T`, and composites and generic instances differ by their parts. It is equal for one type in every module, at every instantiation site and in every compilation unit of one program, since it is derived from the type alone: the first 64 bits of SHA-256 over the type's canonical recipe, never an address or a session's numbering. It folds as a compile-time constant wherever the layout intrinsics do. A collision is a hash collision, at most `n(n-1)/2^65` for `n` types, and a unit with no view of the whole program cannot rule it out, so `doc/language/comptime-intrinsics.md` states that bound beside the contract. The value is promised within one compiler version, not across versions.
- `test/run.sh --qemu` runs the aarch64-linux corpus column's differential under `qemu-aarch64` on a host that is not aarch64 linux, the way the riscv64 columns run under `qemu-riscv64`, so a local run on x86_64 executes every aarch64-linux case against the C reference instead of diffing its golden alone. The reference is the host's own C build, as it is for riscv, so no cross C compiler is needed, and a missing emulator is announced and the column stays golden only. On an x86_64 host all 137 cases agree, where the native arm64 CI runner agrees on 135 and refuses the two secret-multiply cases for want of FEAT_DIT, which qemu provides. A compiler with the #3691 lane-write miscompile and its golden blessed passes the golden-only run and fails this one at `frame/frame_align`. The link cases keep emulating riscv64-linux alone, since aarch64-linux has a native leg to prove its ABI (#3818).
- Vector shifts return as `vec << vec` and `vec >> vec` over one integer vector type (#3740, reversing #2030). Each lane shifts by the count in the same lane exactly as the scalar operator does: `>>` is arithmetic on signed lanes and logical on unsigned ones, a lane count at or above the lane width saturates (`0`, or the sign fill), and a constant lane count at or above the width, or negative, is a compile error, as #3756 made it for scalars. There is no vector-by-scalar shift: `v << 3` is a located type error that names the form to write, `u32x4{c, c, c, c}`. A count that is the same value in every lane of a literal (one constant, or one value such as `u32x4{n, n, n, n}`) shifts every lane by that one scalar, the form every baseline set has an instruction for: on x86-64 it is one `psllw`/`pslld`/`psllq`, `psrlw`/`psrld`/`psrlq` or `psraw`/`psrad` by an immediate, or by the count moved into an xmm register with `movd`/`movq`, and those instructions saturate on their own, so the scalar shift's range test is not needed. 8-bit lanes have no packed shift on SSE2 and shift as 16-bit lanes with the neighbouring byte cleared; the 64-bit arithmetic shift (`psraq` is AVX-512VL) and every per-lane count (`vpsllv*` is AVX2, #3751) take the scalar expansion, one saturating scalar shift per lane. aarch64 and SPIR-V shift lane by lane for now: NEON's `sshl`/`ushl` read a count's low byte as signed and do not saturate past it, and `OpShift*` is undefined at or above the width. `simd = "require"` judges a shift by its count's form, so a per-lane shift is refused on x86-64 and a uniform one is accepted. `doc/language/operators.md` has the rule, the realization table and a runnable example; `vec/rows_i{8,16,32,64}` gain shift rows and `vec/shift_splat` pins the #3736 hashing idiom against a C reference.

### Fixed
- `::` between an array and a vector follows the vector rule. It used to fall through to the nonnumeric rule, so an equal-size pair such as `[8]i16::i32x4` silently reinterpreted its bytes. It now converts element by element. It needs the same count, as two vectors already did, and the same element type. A mismatched pair such as `[8]i16::i32x4` is now an error that names the differing count, as a mismatched vector pair already was, and a byte reinterpret is spelled `:~` (#3779).
- Checking a pinned dependency against a requirer's version range, as `mach dep verify` does, no longer frees a string literal when the pinned commit carries no release tag. The release lookup returned the literal `""` in that case and an allocated string otherwise, and the range check freed either one, so on a build where the literal started a page the free unmapped it and the next read of `""` crashed. The lookup now returns an allocated string on every path, and so does the lookup of the release a dependency's committed gitlink names, which had the same mixed contract. Every reader of either, including `mach dep update`, `mach dep outdated` and the resolver's locks, frees what it receives (#3865).
- `mach init` scaffolds a binary whose source passes `mach fmt --check`, and names its entry `src/main.mach` (`entry = "main.mach"`) instead of `src/root.mach`. The template listed `use std.runtime;` before `use std.print;` and aliased `print:`, which repeats the path's last segment, so a fresh project failed `mach fmt --check .` until it was formatted. An init test now formats every scaffold template and requires it unchanged. `--lib` still writes `src/lib.mach`, and existing projects are unaffected, since the compiler attaches no meaning to the entry's basename (#3817).
- A release page carries its notes. The release job published archives with an empty body, so v5.11.0 had to be filled by hand. `.github/scripts/release-notes.sh <tag>` now writes the body from the tag: the version's `CHANGELOG.md` section, then `## Issues resolved (N)` listing each issue a pull request merged since the previous tag resolved, whether it links the issue, names it on a `Closes` line, or is named by the comment that closed the issue by hand. An issue closed before the pull request naming it was opened is left out. CD publishes the release with that body and fails when the script fails, and running it on v5.11.0 reproduces the hand-written body byte for byte (#3828).
- The dependency surface no longer differs from the manifest in silence. `mach dep pull`, `mach dep update` and `mach dep add` print one note on stderr, whatever `--quiet` says, for each requirement a root `ref` or `path` declaration overrides, naming the identity, the root's selection, the requirer chain and what it asked for (`note: dependency 'std': the root declares ref = "tag/v2.0.0", overriding hedgeacme -> hedge -> std which requires ref = "tag/v2.1.0"; ...`), the note `mach dep verify` has printed since #3548. Only a root selection over a chosen release's range was noted before, so a root pin older than a `ref` or `path` dependency's was invisible. `mach dep list` shows each root declaration's winning selection, now `version=` too, and under it every requirement it overrides. `mach dep verify` and every build refuse a gitlink outside the root's own `tag/` selection, naming `mach dep update <path> <id>`: the root's `tag/` was never checked against its pin, so a gitlink left at another release built green against it. A checkout that left its recorded gitlink is refused naming `mach dep pull` (restore) and `mach dep update` (re-pin), and an unrealized dependency, including the empty directory a fresh clone leaves for an uninitialized gitlink, is refused as `is not realized` naming `mach dep pull` instead of `must be the repository root`. A build still fetches and realizes nothing. `mach dep pull` and `mach dep update` say whether each path dependency's copy was refreshed from its source or reused, and `update` syncs a path copy once instead of twice (#3455).
- `mach test` tests one artifact's closure, the way `mach build` builds it. A test build loaded every artifact's entry and then every module under `src`, so a module no artifact reaches was type-checked and its tests run under `mach test` while `mach build` and `mach check` never saw it, and every module read the default artifact's `$bin.name`, so a `$if ($bin.name != "shaded") { $error(...) }` that `mach build --bin shaded` accepts failed `mach test .` (#3778). `mach test` now selects the artifact as before (`--bin`/`--lib`, the sole candidate, or the one marked `default = true`) and loads, checks and runs that artifact's closure only, with that artifact's `need`, steps and `link` entries, so `$bin.name` in a test block is the artifact under test. Tests in modules no artifact reaches no longer run: give such modules a library artifact whose entry `use`s them and test it with `--lib` (`doc/language/test.md`). The compiler does this itself: `[artifact.tests]` (entry `src/lib/tests.mach`) reaches the driver, sema and codegen suites the compiler never imports, CI runs `mach test . --lib tests` beside `mach test .`, and the two runs together list exactly the tests one whole-source run listed. With no `--bin`/`--lib`, `mach build` and `mach check` now read the same default selection as `mach test`: the artifacts marked `default = true` among those the target builds, and every one of them only when none is marked. A project that marks a default no longer builds or checks its other artifacts without a selector, so `mach build .` in mach builds only the compiler again and `-o` works (`doc/language/manifest.md`, Selection and the build matrix). The `note: skipped N target-gated modules` line, which only the whole-source load could produce, is gone (#3813).
- `doc/language/operators.md` states how a cast binds under a prefix operator. A cast is a postfix and a prefix operator takes the whole postfix chain, so `@p::T` is `@(p::T)` and dereference-then-convert is `(@p)::T`. The rule was stated only in `grammar.md`, and the cast section, where people look it up, invited the other reading (#3814).
- Resolving dependency releases, as `mach dep update` does, no longer fails at random with `fatal: shallow file has changed since we read it` while reading release manifests. Each release's tag is fetched shallow into one scratch repository, and every fetch ended by starting git's automatic maintenance detached, which rewrote the scratch's `shallow` file under the next fetch. The scratch is thrown away after the command, so its fetches now run with `gc.auto=0` and `maintenance.auto=false`, and nothing but mach's own fetches touches it (#3816).
- A COFF object parsed and re-emitted without frame records parses again. The parser consumes `.mach.frames` to a zero-length husk of the same name, a re-emit with no frames writes that husk back out, and the parser refused any `.mach.frames` shorter than its 8-byte header, so the second parse failed with `coff: malformed .mach.frames section`. A zero-length section now reads as no frame records, the same as an absent one, and a section of 1 to 7 bytes is still refused (#3810).
- A variable rebound to the value an instruction just defined is located from that instruction's end. The binding was published at the start of the next instruction the lowering emitted, so anything later placed between the two left the variable homeless for that stretch: in `test/link/cases/debugger-gdb`'s release image the loop counter `i` of `accumulate` had no location for the `movq %rdx, -0x1040(%rbp)` that stores `total` between `addq $0x1, %rcx` and the loop test. A binding of the def just lowered now opens at that instruction's end, an expansion's end is its last piece's end, and a spilled def's end is the end of the store that puts the value in its slot, so the rebinding opens at the same offset as the record that ends the earlier location (#3688).
- On x86-64 a divide or widening multiply holds `rax` and `rdx` only at its own instruction. Any function with one reserved both registers from its first instruction to its last, so every other value there took a third register and the pair's results were copied out and back: `(a::u128 * b::u128 >> 64)::u64` returned as `mulq %rsi; movq %rdx, %rcx; movq %rcx, %rax` and the full `u128` product of two `u64` with four moves after the `mulq`. The pair now closes both registers to a value live across the instruction or read by it (the divide writes `rdx` before it reads the divisor), and after it only until its results are read back, so the high half returns as `movq %rdi, %rax; mulq %rsi; movq %rdx, %rax` and the full product as `movq %rdi, %rax; mulq %rsi` with nothing after it. A packed float divide, which shares the divide's opcode, no longer reserves them at all. 89 x86-64 goldens move across Linux, macOS and Windows, each with fewer instructions and no function longer, and the x86-64 differential agrees throughout. This completes the x86-64 half of #3691 (#3760).

## [5.11.0] - 2026-09-22

### Changed
- The compiler builds against std 6.1.0 (`[dep.std] version = "^6.1"`, gitlink at v6.1.0). The two places that read a map's slot layout are gone: the source snapshot copies its path index with `map.clone`, and IR module equality walks a map with the `map.iter`/`map.next` cursor, so the compiler no longer follows std's control-byte encoding (#3766, briar-systems/mach-std#847).

### Added
- A widen of a value the machine already holds extended is a move. A sub-word load leaves its general register zero-filled (`lbu`/`lhu`, `movzx`, `ldrb`/`ldrh`), a `zext` or `sext` fills to its width and an immediate move fills to its width, yet the `zext` or `sext` that widened such a value to the register or lane width converted it again: `movzbq %dl, %rsi` after `movzbl (%r8,%rdx), %esi`, `slli`/`srli` after `lhu`, `uxth` after `ldrh`. A pass over the shared machine IR, before width legalization and selection, records per virtual register the fill every definition leaves (its origin and reach, met over every definition and carried through copies, so a phi whose edges are a loaded byte and a small immediate is known too) and rewrites a `zext` or `sext` that reads at or above the fill's origin and writes within its reach into a move the allocator coalesces; one that writes past a whole-register fill on a 32-bit register reads the whole register instead, so the low lane of a 64-bit widen on riscv32 is a move again and the o2 goldens that grew under #3616 shrink back. The rule is one fact about the value, not per-isa pattern matching, and a sign extension of a load stays until a target loads sign-extended (#3660).
- A shared library build warns at a `fwd` of a generic, comptime-parameter or pack declaration. Such a `fwd` in a root-project module exported nothing and said nothing: the declaration has instances rather than one definition, each mangled with its arguments and materialized where it is used, so there is no symbol for the export surface. The lowering now knows the artifact it feeds is a shared library and warns once per `fwd`, naming the declaration and its kind and pointing at a `pub` non-generic wrapper around the wanted instantiation as the way to export one. A `fwd` of a module that holds generics warns for none of them, since it asked for the module's exportable surface, and the same lines in an executable or static library build raise nothing. `doc/language/visibility.md` states the rule (#3439).
- A vector literal whose lanes are consecutive scalar loads from one pointer at stride one lowers to one vector load. `f32x4{p[i], p[i + 1], p[i + 2], p[i + 3]}` went through the stack slot every literal takes on a machine target, four scalar loads, four lane stores and a vector load of the slot; it is now the load the pointer reinterpret `@((?p[i]):~*f32x4)` spells, `movups (%rdi,%rsi,4)` on x86-64, and the two release texts are byte-identical at every lane type. The optimizer recognizes the slot the front end lowers the literal to, every use one lane store and one whole load, each stored value a non-volatile load of the lane type through one base at the index `c + k` for lane `k` (a constant, a value, or `add value, constant`, over a scalar or an array pointee), and nothing between the first lane load and the whole load that writes memory or calls; each lane load is read by its store alone, so the rewrite drops it with the slot. The rule is target-independent, since a vector's bytes are its lanes packed at every width, so an `f32x8` literal folds too and the target lowers the one load as it does any vector load. A permuted order, a stride, a second pointer, a constant lane, a volatile load or an aliasing store between the lanes keeps the lane path. `test/cases/vec/load_literal` pins the probes against a C reference on every column that expresses pointer arithmetic (#3753).
- `doc/language/secrecy.md` states the constant-time multiply per instruction set. A new section carries the declared rows as a table, one line per instruction set and multiply naming the widths and the condition (x86-64 every scalar cell always, aarch64 the low half at every width, the 64-bit high halves and the 32-bit widening products under PSTATE.DIT, riscv64 the low half at every width and the three 64-bit high halves with `m` and `zkt` selected, riscv32 and SPIR-V none), the three condition kinds, the realized cells (the 64-bit widening product on aarch64 and riscv64, the 128-bit product everywhere), the evidence behind each row with the kind of claim marked, why DOITM is not a multiply condition and has no manifest key, and the fail-closed rule: an undeclared cell is a compile error, never a slower substitute, and a `PSTATE.DIT` binary on a processor without the mode is refused at start. A unit test reads the table back against the registered rows so the two cannot drift. `operators.md` states `*` on `^T`, `manifest.md` that `extensions` is the manifest's only lever over the secret multiply and that no key declares or overrides a timing mode, and `policy.md` the compiler and stdlib halves of the fail-closed rule (#3510).
- A manifest's `extensions` list spells the x86-64 microarchitecture levels: `x86-64-v2`, `x86-64-v3` and `x86-64-v4` are accepted beside the extension names and each stands for its published member set, so `extensions = ["x86-64-v3"]` selects everything v3 requires (v2 plus `avx`, `avx2`, `bmi1`, `bmi2`, `fma`, `lzcnt`, `movbe`, `f16c`) and a name listed beside a level adds to it. A level is a bundle of an isa's extension bits, not a bit of its own: `$mach.build.extensions.<name>`, `#[extensions(...)]`, asm `requires:` and packed-form gates keep answering per extension, an asm block gated on `sse42` assembles under `x86-64-v2`, and a level is refused where an identifier is required. x86-64's vocabulary grows by the thirteen names the levels need (`sse42`, `cx16`, `avx`, `avx2`, `bmi2`, `fma`, `movbe`, `f16c`, `avx512f`, `avx512bw`, `avx512cd`, `avx512dq`, `avx512vl`), each carrying its `implies` chain, so the vocabulary is 20 names. A manifest that spells a name outside the vocabulary is refused with both lists, `its extensions are: ...; its levels are: ...`. Registration checks a level table: hyphenated spellings that no row answers, members inside the vocabulary and each level a strict superset of the one before, and a test reads the level table in `doc/language/manifest.md` back against the compiler's so the two cannot drift. `native` is not a level and nothing infers the build machine's features (#3741).
- A vector literal that takes the same-sign extension of one narrower vector's consecutive lanes lowers to the lane-halving widen. `i32x4{v[0]::i32, v[1]::i32, v[2]::i32, v[3]::i32}` over an `i16x8` went through the stack slot every literal takes on a machine target, eight extracts and four stores for one half; it is now one `vec_widen_s` (or `vec_widen_u` for a zero extension) of the source's low half, and lanes 4..7 its high half. The optimizer recognizes the slot the front end lowers the literal to, every use one lane store and one whole load, each stored value the extension of the source's lane at the literal's position, and rewrites only where the target's catalog packs the cell, so a target without a packed row keeps the lane path unchanged. x86-64 declares the six rows (8 to 16, 16 to 32 and 32 to 64 bits, signed and unsigned): the SSE2 baseline is `pxor`, `pcmpgt` for the sign and `punpckl`/`punpckh`, and under `extensions = ["sse41"]` it is `pmovsx`/`pmovzx`, with a `psrldq` for the high half. The ten instructions are spelled in inline asm too, byte-exact against gas, and `doc/language/asm.md` lists them. `test/cases/vec/widen_half` pins the twelve probes against a C reference on every column (#3738).
- The declared `extensions` set reaches packed-op lowering. A packed-form row carries the extension bits its instruction needs, the lookup behind lowering and the `simd = "require"` judgement takes a gated row only when the selected target holds every bit, and registration checks the bits against the isa's vocabulary. x86-64's first gated choice is `i32x4 * i32x4`: `pmulld` under `extensions = ["sse41"]`, the `pmuludq` sequence on the SSE2 baseline (#3739). `pmulld` is spelled in inline asm under the same gate. Legality and shape are unchanged: only the lowering moves with the declaration, and a build never infers the build machine's features (#3737).
- x86-64 inline asm spells the bit-scan family, byte swap, the two- and three-operand multiply and the double shifts: `bsf`, `bsr` and `bswap` on the baseline, `popcnt`, `lzcnt` and `tzcnt` under the new `popcnt`, `lzcnt` and `bmi1` extensions (CPUID leaf 1 ECX bit 23, leaf 0x80000001 ECX bit 5, leaf 7 EBX bit 3), `imul r, r/m` and `imul r, r/m, imm`, and `shld` and `shrd` with an immediate or `cl` count. The scans and counts take a 16-, 32- or 64-bit register from a source of the same width, `bswap` a 32- or 64-bit register, and each row carries its effects: the counts and the double shifts define the flags, a secret `cl` count of a double shift is variable latency as it is for `shl`, and `imul` is the scalar multiply the mul mask gates. Every spelling is byte-exact against gas. The 16-bit registers `r8w` to `r15w` are now spelled too; a two-operand row whose registers name two widths (`add rax, ecx`) is refused instead of assembling the wider form. `doc/language/asm.md` has the section and the extension table (#3724).
- A link case can exercise a test build. `goal: test` in `case.conf` makes the case's compile step `mach test` in place of `mach build`, with the same target, profile and flags and the leg's qemu engine passed as `--runner`, so every module of the project is loaded and the collected tests run as part of the step; under `run: exec` the recorded observable is each collected test's stdout through the dispatcher, in collection order. `test/link/cases/3523-orphan-ext-after-layout-gate` is the first such case: an orphan module whose `ext` follows a gate only layout can decide, which `mach build` never loads and so could not cover the #3523 defect, now links and runs on every leg, the darwin ones included (#3535).
- `i32x4 * i32x4` and `i64x2 * i64x2` lower to packed sequences on the SSE2 baseline instead of the scalar expansion. The 32-bit multiply is the two-`pmuludq` interleave (`pshufd` the odd lanes of both sides, multiply the even and the odd pairs, `pshufd` each product's low dwords back together, `punpckldq`), which `pmulld` replaces as one instruction under `extensions = ["sse41"]`; the 64-bit multiply is the three-`pmuludq` schoolbook (`psrlq 32` each side, the two cross products added and shifted up by `psllq 32`, plus the low product). Both cells move from the scalar row to the packed row in x86-64's catalog, so a kernel `simd = "require"` refused on the baseline for either multiply is accepted, and the `pmulld` gate now chooses between two packed lowerings rather than between packed and scalar. `psrlq` and `psllq` immediate forms join the encoder; they are encoder-internal like the other immediate shifts and have no inline-asm spelling. `vpmullq` under avx512dq is #3749 (#3739).
- A driver-level `-g` test reads `.debug_loclists` back from the object image on x86_64, aarch64 and riscv64 for a function whose first parameter's register a temporary takes before a call and whose second parameter's caller-saved register the call takes: each of the three lists the function owns (found through the relocation on its base address) is one register offset pair, the clobbered parameter's ends at the clobber before the call's target field and the other two end at the instruction after the call (found through the call relocation), then end-of-list. Disabling the encoder's clobber recording turns it red. This is the end-to-end test #3641 deferred while `driver/tests.mach` was being rewritten (#3680).

### Fixed
- A returned or passed value reaches its fixed register from the operand that dies in it, without a scratch copy. `(a::u128 * b::u128 >> 64)::u64` returned on aarch64 as `umulh x2, x0, x1; mov x0, x2` and on riscv64 as `mulhu a2, a0, a1; mv a0, a2`: a value whose only reader is a copy into a fixed register (a return, an argument) refused that register when its current holder died at the very instruction defining the value, although the two never overlap. The holder now hands the register over, as a copy source already did, and both are the one instruction. Handing over exposed a second heuristic gap: a value live across a call that found no free callee-saved register took a caller-saved one and was then spilled whole by the post-pass, where evicting a sparser callee-saved holder is cheaper, so with holes the allocator now compares densities there as it does under full pressure. The x86-64 form of the same return (`mulq; movq %rdx, %rcx; movq %rcx, %rax`) has a different cause, the function-wide reservation of `rax` and `rdx` around any widening multiply or divide, and is deferred to its own issue. The corpus goldens move on every target and the x86-64 differential agrees throughout (#3691).
- A by-reference aggregate parameter has a `DW_AT_location` under `-g`. On aapcs64, lp64d and win64 the caller passes a record wider than the register pair as the address of a copy it owns, and the callee's home for the parameter is that incoming pointer, moved into a callee-saved register when the body keeps it live across a call; the DWARF producer rejected a register home for an aggregate outright, so on exactly the conventions that pass the object by address the parameter had no location at all and a debugger showed `w=<optimized out>`. sysv64's memory-class case, a 32-byte record the callee addresses through a register too, was missing the same way. The location now describes the memory the pointer names: `DW_OP_breg<n> <net>` while the pointer is in a register, `DW_OP_fbreg <slot>, DW_OP_deref` once it is spilled, the class gcc and clang emit for the same parameter. The register home is as bounded as a scalar's, since the encoder ends a register location at the instruction that clobbers it, which is what the rejection guarded against when it was written. `test/link/cases/3461-byref-param-location` reads the class back through llvm-dwarfdump on every ELF leg, and its `-win64` sibling on the COFF image (#3461).
- A shift count at or above the operand's width saturates. `x << n`, `x >> n` on an unsigned `x` and every `<<` answer `0` when `n` is at least the width of `x`, and `>>` on a signed `x` answers the sign fill (`0` or `-1`); the count may be any integer type, including one wider than the operand. Until now the count was whatever the machine made of it, its low 5, 6 or 7 bits (`u32 << 40` was `<< 8`), and a `u8` or `u16` shift, computed at 32 bits, kept the bits above the type until the consumer narrowed them, so the answer at counts 8..31 was right and at 40 was `<< 8` again. The saturation is one unsigned compare of the count against the width, and for a logical shift a mask of the result by its negation, for an arithmetic shift the count or'd with the flag less one, so it is branch-free, admits the same secret counts the constant-time gates admitted, and is applied once in MIR lowering, so no isa grows an instruction. It wraps the legalized 128-bit barrel the same way. A count the IR already bounds below the width, an in-range constant or a value masked by a constant under the width (`x << (n & 63)`, seen through the extends and truncations that carry it to the count type), carries no saturation, so its code is unchanged. A count that is a compile-time constant at or above the width, or negative, is a compile error, `shift count 40 is at least the width of \`u32\` (32 bits)`, at sema through a literal, a `val`, an expression of them or a comptime path, and in `$`-evaluation against the operand's declared width; the constant folder folds such a count to the saturated value where inlining or propagation exposes one later instead of leaving the shift unfolded. `doc/language/operators.md` states the rule. The corpus pins it per width and signedness: `test/cases/bits/shift_{u,i}{8,16,32,64}` and `test/cases/int128/shift_{u,i}128`, each with opaque counts at `w-1`, `w`, `w+1`, `2w`, `2w+7` and `255` (and `33` at 8 and 16 bits, where the 32-bit ALU would wrap the count to 1) and a seeded count straddling the width, against C references that saturate, and `test/cases/ct/shift_secret` shifts by a secret count in `#[oblivious]` functions, which the validator refuses to build around a branch; the four existing 32- and 64-bit cases, which pinned the masking and called it defined, are rewritten. Vector shifts follow with the same rule in #3740 (#3756).
- RISC-V inline asm jumps to a symbol. `j sym`, `jal sym` and `jal rd, sym` were refused (`inline-asm branch/jump target must be a numeric local label`) where `b sym` on aarch64 and `jmp sym` on x86-64 assemble, so a body written once for the three ISAs failed to parse on RISC-V alone. The jal rows now take a symbol the way the aarch64 grammar does (a numeric local first, then a symbol region), emitting one J-type word under a new `RK_JAL20` relocation kind that the ELF writer spells `R_RISCV_JAL` and reads back, the linker applies with the 20-bit even-displacement check (`+-1 MiB`, refused past it), and a jump to an imported function patches to its PLT stub as one J-type word rather than the `auipc`+`jalr` pair a `call` site is, which the PLT fixup now records the kind of. A conditional branch to a symbol is refused at the asm site (there is no 12-bit branch relocation kind), a malformed local (`1x`) is named as one, and the constant-time scan classifies a direct symbol transfer exactly as the numeric-label form. `doc/language/asm.md` has the section (#3243).
- A relocatable object round trip keeps hidden visibility and export requests on every format. The COFF emitter dropped `SYM_OBJ_FLAG_HIDDEN`, since COFF has no visibility bit, and no emitter wrote the image's `fwd` export requests, so an object written and parsed back exported every global and forgot every request, and a `dll` built from parsed objects exported its internals. COFF now writes a `.drectve` section of ` /EXPORT:<name>` tokens, one per exported definition and one per request, and the parser reads the directives back: every defined global is hidden unless a directive names it, a directive naming no definition is a request, `-export:` and `/EXPORT:` in any case with a `,DATA` suffix or quotes are read as link.exe reads them, and an object with no `.drectve` is left as it was. ELF and Mach-O keep their native visibility spellings and carry the request list in a non-loaded mach section, `.mach.exports` and `__MACH,__mach_exports`, that the parser consumes to a zero-length husk the linker skips, and refuses when malformed. The object image is not mutated on emit: the section rides in a view. `doc/language/manifest.md` states the per-format encodings (#3423).
- `$bin.name` under union analysis is the artifact whose entry reached the module. The editor session analyzes the project as the union of every artifact (#3774), but the artifact name was one value per cell handed to every module's comptime context, so a module of `shaded` analyzed in a session whose primary artifact is `hello` read `$bin.name == "hello"` and a `$if ($bin.name != "shaded") { $error(...) }` that `mach build --bin shaded` accepts was reported. The union walk now records on each module the artifact whose walk first reached it, the primary artifact's when the primary's walk reaches it and otherwise the first artifact's in manifest order (a module first reached from inside the deferral loop is its importer's artifact's), and the module's comptime context reads `$bin.name` from that attribution, through an in-place refresh of the module's text too. The attribution joins the module's load view, the per-module input its resolve, gate and sema products are keyed by, so a module another artifact comes to reach first is typed again rather than replayed. A build of one artifact and a test build still attribute every module to that artifact, and their output is byte-identical. `doc/language/comptime.md` states the rule (#3776).
- An editor session analyzes a project as the union of every artifact. The retained analysis entry (`analyze_project_tolerant`, which the language server uses) derived its root set from the request goal alone, the selected artifact's closure or the test build's whole project, so every open file was checked inside the primary artifact's cell: a file of a non-default artifact was held to the wrong artifact's `need`, and `#[embed("{artifact.<id>.out}")]` in it was refused with `names an artifact this artifact does not require` although `mach build --bin <that artifact>` accepts it. The analysis entries now take the root set (`project.ROOT_ARTIFACT`, `project.ROOT_UNION` or `project.ROOT_TEST`) beside the request, and a union cell resolves `{artifact.<id>.out}` over every artifact some artifact needs, as a test build already did, so `shaded.mach` embedding the shader output `shaded` needs resolves in a session rooted at `hello` while an output nobody needs is still refused. The editor session asks for the union, which also selects the default artifact of a multi-artifact manifest where the artifact cell refused to load without one named. The root set and the requirement scopes join the build configuration fingerprint, so a module's resolve and sema products are not reused across cells that resolve different requirements. `$bin.name` is still the selected artifact's name for every module of the union (#3774).
- An `ext val` on aarch64-darwin links. The aarch64 lowering reads imported data through the GOT, an `adrp`/`ldr` pair carrying the GOT relocation kinds, and the Mach-O object writer had no spelling for them, so every program that read an `ext val` on aarch64-darwin failed with `RelocKind got_page21 is unsupported by macho` (aarch64-linux was wired in #2079). The pair is now written as `ARM64_RELOC_GOT_LOAD_PAGE21` and `ARM64_RELOC_GOT_LOAD_PAGEOFF12` and read back as the GOT kinds, symbol-based and only over the `adrp` and 64-bit `ldr` a GOT load is made of; a GOT slot has no addend, so the writer refuses one and the reader refuses an `ARM64_RELOC_ADDEND` in front. A cell defined in the image is reached through the linker-owned slot in `__DATA_CONST,__got`, rebased under `--pie`, and a cell a dylib provides through the `__GOT` slot dyld binds, which the image writer now patches for the pair as it did for the x86-64 forms. `test/link/cases/macho-got-aarch64` cross-builds the three reads on the linux leg and inspects the object's records, the slots and the bind, and executes the image on a native arm64 macOS leg (#3675).
- `#[inline]` expands at every direct call site regardless of the caller's expansion budget. The attribute overrode the size and use-count heuristics and then lost to the per-caller 1024-instruction budget downstream, silently: with a body of about 200 statements the call stayed a call and no diagnostic said so, and because the budget was spent in call order an ordinary small callee expanded earlier in the same caller could consume what a later forced expansion needed, so whether the attribute held depended on what else the caller called. A forced expansion is no longer charged against the budget, so it never loses to the heuristic expansions around it and the outcome does not depend on call order; the budget now bounds heuristic expansion alone. The correctness refusals are unchanged: a `noinline`, `naked` or `scalar` callee, a recursive cycle, an indirect call and an `oblivious` body outside an `oblivious` caller stay calls. `doc/language/decorators.md` states the contract (#3425).
- `doc/language/types.md` says how a vector is loaded from memory. The only idiom it showed was the full-arity literal, which for `f32x4{p[i], p[i + 1], p[i + 2], p[i + 3]}` is four scalar loads, four lane stores into a stack slot and a vector load of the slot; the load idiom is the pointer reinterpret, `@((?A[i]):~*f32x4)`, one unaligned vector load (`movups` on x86-64) at any element offset, and the store is the same cast on the destination. The page also states what a shape wider than the vector register costs on the 128-bit seed: `f32x8 + f32x8` on x86-64 is one scalar operation per lane through a stack slot, counted by the `simd = "scalarize"` note and refused under `"require"` (#3755, #3736).
- A parenthesized expression's span covers the parentheses: `parse_paren` now widens the returned node's span to the paren extent instead of returning the inner node's span, so a diagnostic on `(a + b) * c` starts at the `(` and an editor selection range steps from the inner expression to the parenthesized group. Only the token-backed leaves (identifiers, comptime identifiers and the int, float, char, string and nil literals) keep their token span, since their readers take the text through it. The formatter reads a grouped unary's operator and a grouped literal's body through its own tokens again, where the wider span had spelled `(- x)` and unmarked `([2]i32{1, 2})`, and a named entry whose value starts with a paren now takes part in the entry alignment its neighbours already had (#3720).
- An editor session no longer reloads the whole project closure for every edit. Any text change marked the loaded project stale, so each keystroke the language server analyzed rebuilt the module set from the entry, re-walked every module's uses and gates, and re-derived resolve and sema across the closure: 335 modules and 750 ms on the compiler's own tree, against the 3 ms the edited module's own work costs. An edit is now the edited module's alone until the load walk says otherwise: the session records the edited buffers and the next analysis reparses and re-walks each one in place, keeps the project when the module still reaches the same modules with the same public constants, gate outcome and target gating, and reruns the query phases over it so every unchanged module's resolve and sema are hits and only the edited module and its dependents recompute. An edit that changes the load surface (a `use` of a module the closure did not hold, one dropped, a gate that decides differently) falls back to the closure load, as does a newly opened buffer, which is a new analysis root. Under the debug test binary the compiler's tree loads in 37 s and refreshes in 155 ms per edit. The module's old load diagnostics go with its old tree, so a diagnostic fixed by the edit does not survive it (#3719).
- The committed API reference under `doc/mach` is regenerated from the current source: 146 pages were behind it or missing (the linker submodules, the manifest, the wide-arithmetic passes, the output layer, the macho writer, the driver resolver), and three pages documented the removed `publication` module. The docs job in CI now generates the reference from the fixpoint compiler and fails when it differs from the committed tree, so the drift cannot return (#3458).
- `test/run.sh` runs the differential whether or not the golden matched. It returned on a golden mismatch before the C-reference comparison, so a change that moved the disassembly silently skipped the behaviour check and `N FAIL, all golden` read as the behaviour having passed when it never ran. One `FAIL` line now carries the golden verdict and then either `differential agrees with the C reference` or the disagreement, a case whose differential never executed is counted in the summary as `differential not run`, and no such case counts as a pass. The C reference answer was already rebuilt when its source is newer (#3459, #3452).
- The `enqueue_instance` scaling test no longer decides from wall-clock time. It timed 1500 and 6000 enqueues and failed when the large one took more than eight times the small, so a scheduling stall in the half-millisecond small measurement went red under machine load with nothing wrong. It now counts the allocator calls and bytes the same populations cost through a counting allocator: the instance vector and the name index both grow geometrically, so quadrupling the population adds a fixed handful of calls and stays within the doubling envelope of bytes, and a linear growth policy adds thousands of calls and squares the bytes. The counts print on pass as well as on failure. On a quiet machine the old measurement gave 372 us against 1087 us, 2.9x for a 4x population (#3444).
- A `use` whose path names no module no longer ends the module's load. The load walk returned the refusal as a failure at the first such `use`, so an editor session with one unresolved import (a dependency not yet pulled, a path mid-edit) lost every symbol of the module and the language server answered nothing for it, and a build reported only the first bad import. The walk now reports the `use` with the loader's remedy, marks it unbound, and goes on: the rest of the module binds and resolves, the resolver treats the alias as a refused name so a reference to it says nothing more, and the module's load standing carries the rejection, which the build refuses at the frontend as before and the analysis entry points and the editor carry on their products. A rejected walk is a rejected retention round, so the last accepted build's holdings stay as they did for a failed one (#3722).
- riscv32 builds an f64 program that reaches for `0.0` or passes an f64 past the `fa` registers. Two defects. A float literal is an immediate the encoder materializes, and its zero and one-word shapes went through `fmv.d.x`, which is RV64-only: an f64 `0.0` on rv32 now spells `fcvt.d.w fd, zero` and every other f64 pattern loads from the constant pool, while f32 and rv64 output is unchanged. And ilp32d follows the integer convention for an f64 past `fa7`, a register pair (`a1:a2`), one register with the high word on the stack (`a7` and `0(sp)`), or the stack, which the lowering carried as one register move, a cross-bank move rv32 has no spelling for; a float in general registers on a target with no cross-bank move of its width now goes through a frame slot, its bits joined from or picked into the register pieces exactly as a u64 argument's lanes are, on the argument, parameter, return and call-result sides alike. `float/arith_f64`, `float/special_f64`, `generic/operators`, `vec/cast_lanes`, `vec/cast_lanes2` and `call/call_float_regs` build for riscv32 and agree with the C reference under qemu-riscv32, and leave the column's `SKIPS`. The build summary now counts a failure record that reached no diagnostic store (an encoder or rules refusal) in its tally, so `1 error / 1 warning` prints above exit 2 where `0 errors / 1 warning` did (#3617).
- The optimizer's two program refusals, a vector operator whose lane shape the target's catalog does not declare and an operation that would scalarize under `simd = "require"`, are located errors on the module's diagnostic store, not text on a bare failure. They travelled outside the store, so the build summary's tally did not count them and `0 errors` could print beside a nonzero exit. Each now appends one `error` at the operation (or the function's declaration when the operation has no location) and answers `reported`, the way the codegen refusals do, so the rendered outcome ends `1 error / 0 warnings` and the exit code is the user's. The parallel lowering workers report into their prepared query's store, so a refusal from a worker thread reaches the presentation like one made on the main thread (#3664).

## [5.10.0] - 2026-09-19

### Changed
- The compiler builds against std 6.0.0 (`[dep.std] version = "^6.0"`, gitlink at v6.0.0, from v4.0.0). The tree follows `MIGRATION.md` for "std 4.x to 5.0.0" (monotonic readings and deadlines are `time.Instant`, cancel scopes take an `opt[Instant]`) and "std 5.x to 6.0.0" (maps over scalar and scalar-record keys use the natural hash and equality, the `Type` and `IrType` dedup maps and the resolver's import cache are `MapBy` with typed functions, sorts whose comparator spelled the element's natural order drop it and the rest are `sort_by`). The project floor is `mach = "^5.8"`, std's own, and CI seeds from mach 5.9.0. No user-visible behaviour changes; the compiler is not byte-identical, since the sort algorithm and the hash of a value changed (#3714).

### Fixed
- `mach dep update` and `mach dep verify` agree when two closure dependencies name one transitive identity by range. The closure walk kept the first request it met for an identity and dropped every later release-selected request whose url agreed, so the resolver's problem carried the first declarer's range alone: with `b` requiring `x >=1.0` and `c` requiring `x <1.2`, update chose the highest `x` in `>=1.0`, and verify, which checks every manifest, refused the pin `c` never admitted. The retained request now carries every further range with its requirer, one need each, and the root's own range narrows the same way, so resolution intersects every requirer's range and a conflict names each requirer by its chain (`root -> c requires x <1.2`). `doc/language/manifest.md` states the rule (#3702).
- `mach test -o <path>` places the test dispatcher at the path. The flag was accepted and never read: the plan derived the dispatcher's path from the `out` template alone, so two `mach test` runs in one tree rewrote and ran the same binary and one of them failed with `text file busy`. The override now names the one binary a cell links, a built artifact under `mach build` or the dispatcher under `mach test` alike, resolved against the project root and refused outside it as `build -o` already was; a required artifact keeps its declared output, and `--list` still links nothing. Runs with different `-o` in one tree link different files; they still share the object tree under `out/` (#3701).
- The width-legalize pass folds a sign extension of an immediate. `expand_sext` emitted the runtime sign-fill sequence for every source, so a `MIR_SEXT` whose source is an immediate of at most 64 bits widened a value known whole at legalization at run time, on riscv32 and for the 128-bit lanes on 64-bit targets. Such a widen is now a lane-wide immediate move per destination lane, the high lanes the sign, and its expansion count says so. No program reaches the fold today: the IR constant folder folds every sign extension of a constant at every optimization level and the MIR lowering of a promotion folds its own immediate, so no golden changes; the legalizer honours the MIR contract that admits the operand, pinned by unit tests at each source width (#3700).
- A `freestanding` target with `of = "elf"` lays its image out on pages. The page an image is laid out at came from the operating system alone, and `freestanding` declared a page of one byte, right for its default flat image and wrong for a format a loader maps by page: a kernel's code and data segments shared one page with `p_align = 1`, and Limine refused the file (`Attempted to load ELF file with PHDRs with different permissions sharing the same memory page`). The page is now a fact of the target tuple, each axis declaring its part: an object format says whether a loader maps it by page (`elf`, `coff`, `macho`), an operating system declares the page its loader maps at or none (`freestanding` declares none), and an instruction set declares its hardware page (4 KiB on `x86_64`, `aarch64`, `riscv64` and `riscv32`). A page-mapped format takes the system's page where one is declared and the isa's otherwise, so a freestanding ELF places each `PT_LOAD` on a 4 KiB page of its own with `p_align = 0x1000`; a `raw` or `spv` image has no page and its bytes are unchanged, and every hosted target keeps its page. A page-mapped format on a tuple where neither the system nor the isa declares a page is refused at selection, naming all three. `doc/language/manifest.md` states the rule (#3360).
- A `#[volatile]` type reaches every access form. Volatility was read at a member and a projection only, from the nominal type of the immediate object, and an index or a dereference passed a literal `false`, so the framebuffer loop `fb.px[i] = c` over a volatile record stored plainly, reading `fb.px[i]` twice loaded plainly, and `@p` through a pointer to a volatile aggregate was ordinary. One predicate now decides for every access, load and store alike: it walks the member, projection and index chain to the storage the access reaches and marks it when any nominal type along the way is volatile, so a field of a plain record stored inside a volatile one is volatile too; an indirection ends the walk at its pointee, so a pointer field of a volatile record reaches ordinary storage, and a raw scalar pointer is never volatile, pinned by a test. The decorator is now documented: `doc/language/decorators.md` has its section with the memory-mapped register idiom, and `rec.md`, `uni.md`, `tag.md` and `types.md` link to it (#3364).
- A generic's type arguments reach its callee by declaration, not by position. An instance replaced every type parameter it met by the argument at that parameter's index, whichever declaration the parameter belonged to, so a caller whose type-argument list was reordered or longer than its callee's handed the callee the wrong types: `find[K, V, M, P]` calling `hk[K, M, P]` had hk's body checked against `(K, V, M)`, a `$type_of` gate selected the wrong arm, and a field in what should have been the dead arm was refused (`no such field`), while every caller whose parameters happened to sit at the callee's positions worked. A type substituted once was also mapped again on every later read. Substitution now carries the declaration whose parameters it replaces and leaves a parameter of any other declaration alone, so a second pass is the identity; every scope that substitutes (an instance check, a call with explicit type arguments, the union-secrecy walk, lowering) names its owner from the one derivation that also interns the parameters. `find_extra` compiles, a concrete instance through two generic layers lowers the arm its policy names, and a concrete instance whose arm reads a field the type lacks is still refused with the instantiation trail (#3711).
- A generic called from another generic's body with that generic's own type parameters as arguments is no longer judged as an instance. Such an open instance was recorded whenever the callee's body carried a type directive and its body was then checked loudly against bare parameters, so a field of a forwarded type parameter inside a `$type_of` gate (`$type_of(h.order)` with `h: *X`) was refused with `no such field` although the template pass had rightly said nothing, and the two templates alone, with no call site, failed to compile. An open instance is the template under other names: nothing in its body is settled until the caller is itself instantiated, and that caller's instantiation records the closed instance, which is judged as before, with the trail. Every closed instance is recorded; the filters that chose among closed instances were already overridden and are gone (#3710).


## [5.9.0] - 2026-09-19

### Added
- `u128` and `i128`. The two 128-bit integers are primitives like the others: every arithmetic, bitwise, shift, comparison and conversion operator applies, literals take the `u128` and `i128` suffixes and are scanned, range-checked and folded at 128 bits, comptime evaluates them exactly, `$size_of` is 16 and `$align_of` 16, and they cross an `ext fun` boundary as C's `__int128` does on each convention: two registers under System V, LP64 and AAPCS64 (with AAPCS64's even-register rounding and register exhaustion, C.10 and C.11), and by reference to a caller copy with an `XMM0` return on Win64, the GCC and Clang convention that LLVM 18 aligned on, verified against a clang probe. No target has a 128-bit register, so a value is realized as two 64-bit lanes by the width legalizer on x86-64, aarch64 and riscv64, which declare the width in their machine model; riscv32 and SPIR-V declare no such integer and refuse the type at the declaration or expression that names it. A multiply whose operands are both the same extension of one narrower type to twice its width is recognized as the widening product and compiles to the target's one widening instruction, so `((a::u128) * (b::u128)) >> 64` on `u64` limbs is a single `mul` on x86-64, `umulh` on aarch64 and `mulhu` on riscv64, with no 128-bit product materialized; the plain 128-bit product is the schoolbook over the lanes, and each target declares how it forms a 64-bit full product (the three-address high multiply on aarch64 and riscv64, the fixed `rdx:rax` pair on x86-64). Division and remainder at 128 bits call helpers the compiler provides with the program, one per operation, coalesced across modules by weak linkage. A secret 128-bit multiply is admitted exactly when every 64-bit cell of its realization is (`$mach.build.ct_mul(low, 128)` reads the answer), so the secret limb product of a multi-precision library compiles to that one instruction; a secret 128-bit division is refused like every secret division. The vector lane rule is now stated: a lane is an integer or float of 8 to 64 bits, so `u128x2` is refused by name (#3511).

### Fixed
- The loop analysis reads a counted loop's step at the induction variable's width. A negative step narrower than 64 bits (an `i32` step of `-1`) was read as its zero-filled 64-bit pattern, a large positive number, so the loop's direction was misjudged; the step now has the sign it spells, and an induction variable wider than 64 bits is not counted, since the trip-count arithmetic is 64-bit.
- A `#[handle(...)]` operand above one 32-bit word is refused with `must fit one 32-bit word` instead of being truncated to its low word.
- The register allocator holds a call's return registers until the instructions that read them. A value that died on the copy into an argument register could take that register while it still carried the other half of the previous call's two-register result, so on aarch64 and riscv64 a 128-bit value returned by one call and passed one register over to the next arrived with its high word replaced by its low word (`mv a1, a0` followed by `mv a2, a1`). A physical register read after a call is now reserved from the call to the position before the read, the mirror of the window an argument register is busy over before its call, so the copy lands elsewhere and both words arrive (#3690).

## [5.8.1] - 2026-09-19

### Fixed
- `mach dep pull <subproject>` realizes the gitlink the enclosing repository commits under the subproject. A git dependency's record (its staged gitlink, `.gitmodules` entry and module directory) was read only when the project root was the repository root, so a subproject's dependency was always a plain clone: on a fresh clone of a repository with a subproject declaring `version = "^5.7"` and a committed `test/consumer/dep/std`, `pull test/consumer` cloned std at its default branch and then failed with `checkout of '': dependency ref must be branch/<name>, tag/<name> or commit/<id>`. The record now has a place, the repository's top level and the gitlink's path from there, the subproject's prefix ahead of `dep/<id>`, and a subproject whose dependency has a gitlink takes the root's own path: `pull` initializes or restores the gitlink's commit, `update` stages the moved gitlink, and a range with neither a gitlink nor a checkout is refused as unpinned. A subproject with no gitlink still gets a plain clone. `doc/language/manifest.md` and the `mach dep` reference state the contract (#3686).
- `mach dep add` and `mach dep update` resolve the version ranges every dependency of the closure declares, not the root's alone. A range declared by a dependency reached by a `ref` or a `path` never entered the resolution, so it arrived unpinned and `pull` refused it with `has no pin yet; run mach dep update <root> <id>`, a command that failed the same way; only a range reached through another range worked, which is why std, declared by every root, hid the gap. Resolution now takes its needs from the same closure walk `pull` realizes, over every edge kind: a range a ref or path dependency declares is a need, an identity such a dependency selects by ref or path is fixed and a requirement on it overridden (the note names the declaring project or chain), and a manifest reached through a release is left to the resolver as before. A range with no checkout under the root yet is seeded by the committed gitlink of the dependency declaring it, mapped to its release, so `add` and a single-name `update` land where the dependency pinned, while `update --all` still moves to the highest release every range admits. To read the manifest being selected, `update` advances the fixed selectors before resolving and `add` realizes a ref or path dependency before resolving. The hinted command now succeeds for a transitive range (#3689).

## [5.8.0] - 2026-09-19

### Added
- aarch64-linux and aarch64-darwin admit the secret integer multiply. An operating system now declares, per instruction set and behind one accessor, whether it guarantees the processor's data-independent-timing mode a `DIT_MODE` constant-time row needs; linux declares it for aarch64 (`HWCAP_DIT` in `AT_HWCAP` since v4.17, PSTATE preserved across every exception) and darwin declares it for aarch64 (Apple's "Enable DIT for constant-time cryptographic operations": per-thread state set with `msr dit`, checked through `hw.optional.arm.FEAT_DIT`), each with its citation beside the declaration; windows and freestanding declare nothing, so a secret multiply there is refused with a diagnostic naming the instruction set's DIT rows and the operating system. The rows only hold while the mode is on, so the compiler records the program's need and the runtime honours it: a module whose lowering admits a secret multiply through a DIT row carries a local absolute symbol `__mach_needs_dit` (value 1) in its object, which survives ELF, Mach-O, COFF, archives and the build cache and reaches no linked image, and an executable linked for a declaring target gets one synthetic input defining `__mach_dit_required`, a hidden one-byte read-only object that is 1 when any input carries the mark and 0 otherwise. The std start code reads the byte before `main`, turns the mode on when it is set (and at every thread it creates) or fails closed with a fixed message and exit status 255 when the processor or kernel lacks it, and never touches DIT when it is 0. The mark is per module, so a dead-stripped multiply still sets the byte, and "a binary without the need carries nothing" holds up to that one zero byte; a shared library gets no cell. `$mach.build.ct_mul` answers 1 for the aarch64 rows exactly where the OS declares the guarantee. The corpus case `ct/mul_secret` now builds on the aarch64-linux and aarch64-darwin columns and runs end to end on the native aarch64-linux leg. `doc/language/secrecy.md` documents the declarations, the symbol contract and the fail-closed path (#3508).
- The aarch64 inline assembler spells the three architectural barriers and the speculation barrier: `dsb <option>` with the full option set (`sy`, `st`, `ld`, `ish`, `ishst`, `ishld`, `nsh`, `nshst`, `nshld`, `osh`, `oshst`, `oshld`), `isb` bare or as `isb sy`, and `sb`, which is an extension instruction under the new `sb` extension (FEAT_SB) and refused, naming the extension, on a target that does not select it and in a function without `#[extensions(sb)]`. `msr dit, 1` already assembled; the immediate of a PSTATE write is spelled bare, since `#` opens a comment in an `asm` block, and `doc/language/asm.md` now says so. None of the four reads or writes a register, so an `#[oblivious]` body may spell the runtime's DIT sequence, `msr dit, 1; dsb nsh; isb`, beside a loaded secret (#3508).

### Fixed
- On a 32-bit target, a `-g` link with a function that dead-code elimination collected succeeds. The linker wrote the DWARF dead-code tombstone as the 64-bit `-1` whatever the width of the field, so on riscv32 the `abs32` code address of every collected function overflowed and the link was refused, whether or not `_start` was present. The tombstone is now all ones at the width of the field (`0xFFFFFFFF` for a 32-bit code address); a dead line-table sequence still starts at 0, and 64-bit targets write the same bytes as before (#3677).
- Linking an executable whose entry symbol is undefined reports the missing entry before any relocation is applied. The check ran only when the image was written, after relocations, so a riscv32 `-g` build with no `_start` failed with `relocation 'abs32' overflows` from a debug section's code address instead of the `undefined entry symbol '_start'` the plain build gives (#3642).
- A `*ModuleEntry` taken from `mach.lang.driver.module_by_fqn` stays valid for the life of the project. The driver kept its modules in one flat array that doubled from 16 entries as modules loaded, so a pointer held across a load that pulled in another module dangled once the count crossed a power of two; the loader knew and re-read the entry after every nested load. Modules now live in fixed chunks that never move, the same store the source map and type interner use, the re-reads are gone, and every reader reaches an entry through `module_count` and `module_at` rather than indexing the array (#3635).
- A variable's DWARF location range ends where a later instruction writes its register, whether that instruction defines another variable or a compiler temporary. A range was bounded only when another variable took over the storage, so a parameter whose register was reused by a temporary after its last use kept a location naming that register for the rest of the function, and a debugger read the temporary as the parameter; the same held for a rebinding that left the variable with no home. The encoder now watches the register each emitted instruction defines, and treats a call or an inline asm block as defining every register the ABI's declared callee-saved set does not keep, records the loss of every location published on those registers by an earlier instruction, and the DWARF emitter treats such a record as a bound, so a variable with one home becomes a location list rather than a whole-function register location. Observed on riscv32 under the qemu-system gdbstub as a `u64` parameter reading stale after its lane register was reused (#3641).
- A `*EmbedFile` taken from `mach.lang.embed.get` stays valid for the life of the cache. The cache kept its entries in one flat array that doubled from 8 as `embed` paths were read, so a pointer held across a refresh that read another file dangled once the count crossed a power of two; nothing today holds one that long, but nothing said so either. Entries now live in fixed chunks that never move, the same store the source map, type interner and module table use, and a refresh rewrites an entry in place (#3636).
- A loop variable has a debugger location from the loop's first test onward. Loop rotation copies the header's test in front of the loop as a guard and deletes the entry branch it replaces, and both lost their debug bindings: the guard was made without any and the deleted branch's were discarded. A variable bound at the loop test was therefore first described at the bottom-of-loop copy, after the whole body, which a whole-function register location used to hide and which #3641's location lists exposed: at release the `debugger-gdb` case read the counter as `<optimized out>` inside the body. The guard now carries the header's bindings, renamed where they name a register the guard computes its own copy of, and the entry branch's bindings move to the guard's first instruction, the program point that replaces it (#3684).

## [5.7.0] - 2026-09-19

### Changed
- The x86-64 register allocator models where a value is dead. A value's live range is now the union of the positions where it is read, written or live across, so a register is free across a hole, and a value dead across a call does not hold its register there. The loop-end copies that rotate a loop's carried values are the main beneficiary: each rotated value is dead between its last read and the copy that renews it, so the copies now write registers other values just left. When registers run out the victim is the value with the lowest loop-weighted use density, on either side of the decision, so a value read inside the hottest loop is never the one evicted. A spilled value gets a second chance: a block-local run of two or more of its reads that would each reload is carried by one load into a fresh value that competes for a register like any other, and a load that would itself spill is withdrawn. A target declares whether its allocator models holes (`lifetime_holes`); x86-64 does and the other targets do not, so their output is unchanged byte for byte. Every spill and reload is still placed before the code runs, so constant-time code is unchanged in kind. In a release build of the x25519 bit loop, instructions per bit fell from 79 to 73 (secret form), 87 to 73 (public) and 82 to 68 (flat), with stack stores down from 14 to 9, 16 to 9 and 16 to 9 and register copies down from 18 to 7 and 17 to 8 in the public and flat forms. std's SHA-256 round loop fell from 106 to 72 instructions, with stack loads down from 13 to 4 and stack stores from 28 to 3; across the whole function the state pointer, which the density rule now keeps on the stack in favour of the round variables, is loaded once per run of reads instead of once per read, so the function's stack loads fell from 18 to 11 (#3495).

### Fixed
- On riscv32, a `u8`, `i8`, `u16` or `i16` value widened to `u64` or `i64` is masked or sign-extended to its width. Sub-word arithmetic wraps in a 32-bit register without masking, and the width pass copied that register straight into the low lane of the 64-bit value, so `var a: u8 = 240 + s; a = a + 8; a::u64` kept the carry above bit 8 and an `i8` took its sign fill from bit 31 of the register, even after a zero-extending byte load. The pass now emits the same lane-wide convert the scalar widen uses for the lane that receives the source, and takes the sign fill from that converted lane, one rule for every sub-word width and both signednesses. All 21 riscv32 corpus cases that `test/golden/riscv32/NORUN` listed as computing a wrong checksum under qemu now agree with the C reference, and the file is gone. Every 64-bit target and SPIR-V are unchanged (#3616).
- A back-half refusal of the program is a diagnostic, so the build summary counts it and the exit code is the user's. `mach build` used to print an `#[oblivious]` refusal from codegen and then a summary of `0 errors`, because the refusal travelled as a failure beside the diagnostic list rather than in it. Every backend pass that rejects the program now appends an error to the module's diagnostic store, located like any front-end error, and answers `reported`: the early and late constant-time walks, the inline `asm` parser and encoders on x86-64, aarch64 and riscv (unknown mnemonics, operand shapes, immediates out of range, an instruction needing an extension the target does not select), the legalizer's refusal of an operand width the target has no form for, a stack frame larger than the target's `stack_reserve`, a secret operand on an operation the target has no constant-time form for, and the SPIR-V emitter's refusals of source the target cannot express (block and interface shapes, structured control flow, an environment lacking a capability the module needs). A failure now names the apparatus only: the allocator, I/O, a target with no model, or a compiler defect. The diagnostic text changes shape: the `codegen:`, `encode:`, `legalize:`, `frame:` and `spirv.emit:` prefixes are gone, and the `file:line:col` the message used to embed is now the diagnostic's own location, rendered as a source frame under the headline, so `main.mach:3:5: unknown x86_64 inline-asm instruction 'frobnicate'` reads `error: unknown x86_64 inline-asm instruction 'frobnicate'` followed by `--> main.mach:3:5` and the line. A SPIR-V refusal names its function as `(in f)` in place of the opcode and location it appended (#3656).

## [5.6.1] - 2026-09-18

### Removed
- In-place dependencies, added in 5.6.0, are withdrawn in full. The compiler reads code only from the project tree: every dependency is realized under `dep/` from its declaration, and nothing outside the project root is ever read, which is a hallmark of the design that 5.6.0 broke. The `in_place` and `digest` keys of `[dep.<id>]` are refused as unknown keys like any other, `mach dep add --in-place` and the `dep verify` line are gone, and no manifest is expected to carry them (#3662).

## [5.6.0] - 2026-09-18

### Added
- In-place dependencies. A root manifest may declare `[dep.<id>] in_place = "<absolute path>"` with a `digest = "sha256:…"`, and the dependency is read where it stands, never copied into `dep/`. Its identity is a content digest over the whole tree minus a top-level `.git`: every regular file's relative path, executable bit, size and SHA-256, and every directory's relative path, in byte order of names, under a new `DOMAIN_DEP_TREE` fingerprint domain. `build`, `test`, `check`, `mach dep verify` and the editor take one verification path, a full-hash walk in `realized_content`, and refuse a digest mismatch, a symlink, FIFO, socket or device anywhere in the tree, a missing digest (naming `mach dep pull`, which records it), a `dep/<id>` present beside the declaration (a stale copy is ambiguous, never shadowed), a relative path, a declaration outside the root manifest, and `git`, `path`, `ref` or `version` beside `in_place`, each refusal naming the key. `mach dep pull` and `mach dep update` re-pin a changed tree by rewriting `digest` in `mach.toml`, `mach dep add <path> <id> --in-place <dir>` writes the table with the digest, and `mach dep verify` prints one line per in-place dependency. Commands whose operand is the in-place tree itself are left to filesystem permissions, and hosts install in-place trees read-only; `doc/language/manifest.md` states the key, every refusal and that gap. Phase 1 of #3484 (#3610).

### Fixed
- On riscv32, an array indexed by a `u64` reads the right element. The address took its index from a register nothing had assigned, because the 64-bit index was split into two 32-bit lanes while the address still named the whole value, so `av[k]` with `k: u64` read `av[0]` or crashed. A flat address is formed at the pointer width, so gep lowering now truncates a wider index to it and the address reads the index's low lane; an address that still names a wide value is refused as an internal error rather than compiled. 42 of the riscv32 corpus cases listed as wrong under qemu now agree with the C reference. Unrelated on every 64-bit target and on SPIR-V, whose output does not change (#3615).
- On riscv32, a 64-bit integer passed or returned across a call is placed by the registers the convention names rather than by register id arithmetic. ABI lowering now states each piece of a value wider than the ALU with `MIR_LANE_JOIN` and `MIR_LANE_PICK`, which legalize turns into one move per lane, and a wide value in a physical register reaching legalize is an internal error. The register pair is unchanged. A `u64` that the ilp32 convention splits between the last argument register and the first stack word (the eighth integer argument) used to fail to compile with `operand bank refers to an unknown physical register class`; it now builds and passes. A `f64` constant passed directly to a `f64` parameter used to arrive as two integer halves in `fa0` and `fa1` (the same guess on the float bank), so the callee read a wrong double at o0; it arrives whole (#3602).

## [5.5.2] - 2026-09-18

### Changed
- x86-64 code reads a value the allocator keeps on the stack straight from its stack slot in `+`, `-`, `*`, `&`, `|`, `^` and compares, such as `add rax, [rbp-16]` or `cmp qword [rbp-8], 64`, instead of first loading it into a scratch register. Shift counts and division are still loaded. A target declares the widths at which its instructions do this (`slot_read_widths`). x86-64 declares 1, 2, 4 and 8 bytes, and the other targets declare none. A secret read in place is checked for constant time exactly like the register form. In a release build of the x25519 bit loop, instructions per bit fell from 85 to 79 (secret form), 95 to 87 (public) and 90 to 82 (flat), with stack loads down from 24 to 18, 16 to 8 and 16 to 8 as 6, 8 and 8 operations read their operand in place. Stores and register copies are unchanged. std's SHA-256 round loop fell from 126 to 106 instructions, with stack loads down from 33 to 13 and 20 operations reading in place. aarch64 output is unchanged (#3495).

### Fixed
- Inside an inline `asm` block in an `#[oblivious]` function a binding whose type is a pointer to a secret, `*^u32` or `*^u8`, is a public address, not a secret value. The binding used to be stamped with one secrecy bit read through the pointer, so staging it into a register and loading through that register was refused as addressing memory with a secret, which kept `#[oblivious]` off exactly the hardware-hash bodies that need it (mach-std's `sha_ni_block` and `sha2_block` at their secret instances). A binding now carries two facts: whether its own storage is secret (`^u64`, `^*T`) and whether it points at a secret (`*^T`, `**^T`, a pointer to a record holding a secret). A pointer to a secret is a public address and a secret load: the load through it taints the destination register, and a branch on, address from or variable-latency operation on the loaded value is refused as before, while the address itself may be a base, an index or a segment base. Copying the address to another register, spilling it, pushing it or installing it as a segment base carries the fact along, so a load through the copy, the reload or the segment is a secret too. A secret pointer, `^*u32`, stays a secret address and keeps its refusals. `mach.lang.ct` gains `BindSecrecy` and `AsmSecret`, the shape the asm bind carries from lowering through MIR into every instruction set's constant-time scan (#3640).
- On x86-64, `x = a - x` in a loop computed 0: the register allocator let the result of a non-commutative two-address operation take the register of its right operand when that operand was the value the result was then copied into, and `sub d, r` runs as `mov d, l; sub d, r`, so the copy overwrote the right operand before it was read. The same shape reached shifts by a register count and a right operand read through memory. The allocator now grants that register only when the operation reads the value before it writes, which a two-address operation does for its left operand and, by swapping, for the right operand of `+`, `*`, `&`, `|` and `^`. The x86-64 encoder refuses a right operand living in the destination register as an internal error instead of emitting the clobber. aarch64 and riscv64 were never affected because their operations are three-address (#3647).
- A variable wider than the target's registers keeps its location in `-g` output. When the width pass splits a value into lanes, each debug binding on it becomes one binding per lane, and the DWARF emitter describes the variable as a composite of `DW_OP_piece` entries, one register or frame-slot piece per lane in memory order, with an empty piece for a lane whose home is unknown. Before, the pass discarded the bindings of every instruction it expanded, so on riscv32 no `u64` local or parameter had a location at all. A lane counts as a home of its own when the allocator reuses storage, so another variable taking one lane's register bounds the composite, and a composite taking a variable's register bounds that variable. A copy the allocator deletes now hands its bindings to the instruction that follows it, where it used to drop them, so a variable whose binding rode a coalesced copy (the first piece of a shift by exactly one lane, for instance) is located too. Read back with gdb through qemu, a riscv32 `u64` local prints its value in both of its homes (#3603).

## [5.5.1] - 2026-09-18

### Fixed
- A `*SourceFile` taken from `mach.lang.source.get` stays valid for the life of the `SourceMap`. The map kept its files in one flat vector that doubled from 8 entries as sources were loaded, so a pointer held across an analysis that loaded another file dangled once the count crossed a power of two, which mach-lsp hit as a worker crash on macOS (mach-lsp#297). Files now live in fixed chunks that never move, the same store the type interner uses, and a snapshot copies into the same store. Updating a file's text or releasing its payload changes the file in place and bumps its `revision`, and a slot is never reused for another file, so a consumer may hold the pointer across later loads and read `present` and `revision` to see whether the file behind it changed. `SourceMap` no longer exposes `len` and `cap`; `source.count` gives the slot count (#3633).

## [5.5.0] - 2026-09-18

### Added
- Instruction-set extensions. Each instruction set declares its extension names: `ssse3`, `sse41`, `sha` and `fsgsbase` on x86_64, `sha2` on aarch64, and the RISC-V letters and `zicsr`/`zifencei`/`zkt`. Every name is a mach identifier and never a keyword. A target selects extensions with `[target.X].extensions = ["sha"]`, which is refused for a name its instruction set does not declare and joins a RISC-V `isa` string's letters. A level is a bundle: each name may imply others (`sse41` brings `ssse3`; on riscv `d` brings `f` brings `zicsr`) and the selection is closed over that once, at target resolution, so nothing is ever gated on a level name. `$mach.build.extensions.<name>` answers `1` or `0` for the selected isa's own names and is a compile error for any other, never a silent `0`, so a multi-isa source nests it under `$mach.build.arch`. `#[extensions(name, ...)]` marks an outlier function whose inline `asm` may use those extensions; a name another isa declares is accepted and admits nothing, a row only a target selects (riscv `i`, `c`, `f`, `d`, `zkt`) is refused with the reason, the caller owns the run-time check, as with Rust's `#[target_feature]`, and one predicate serves the encoder and the inliner: an instruction requiring an extension is emitted only into a function whose admitted set (the target's selection plus the decorator's) holds it, so an outlier the target already selects may inline into a baseline caller while one it does not never does. `{target.isa}` is the manifest's `isa` value as written and never carries the list. Inline `asm` gains `pshufb` and `palignr` (ssse3), `pblendw`, `pinsrd`, `pextrd` and `ptest` (sse41), `sha256rnds2`, `sha256msg1` and `sha256msg2` (sha), and the baseline `cpuid` on x86_64, where `rdfsbase`, `rdgsbase`, `wrfsbase` and `wrgsbase` now need `fsgsbase`, and `sha256h`, `sha256h2`, `sha256su0` and `sha256su1` (sha2) on aarch64. An extension instruction the target does not select and the function does not admit is refused with the manifest line and the decorator that would admit it (#3521).
- x86-64 inline `asm` takes `fs:` and `gs:` segment overrides on memory operands, spelled after any width keyword: `mov rax, fs:[0x28]`, `mov rax, qword gs:[rbx + 8]`. The override belongs to the operand, so every instruction that takes a memory operand emits the `0x64` or `0x65` prefix through one path, the vector moves and packed forms included, and `--emit-asm` lists the same spelling back. `es:`, `cs:`, `ss:` and `ds:` are refused because long mode ignores them, and so is an override on a register, an immediate, a `{name}` binding, `lea`'s address or a RIP-relative `[symbol]`. `rdfsbase`, `rdgsbase`, `wrfsbase` and `wrgsbase` take a 32- or 64-bit register. A base write counts as an address for the constant-time check and the emitted-code walk, so writing a secret into a segment base is refused. No language thread-local storage comes with this (#3542).
- A secret multiply in an `#[oblivious]` function compiles to the hardware multiply on riscv64 when the selected instruction set includes Zkt (`isa = "rv64gc_zkt"`). Zkt is a new selectable extension, spelled `_zkt` after the other `z` extensions, and it lists `mul`, `mulh`, `mulhsu`, `mulhu` and `mulw` as data-independent-timing. The riscv64 rows admit the low half at 8, 16, 32 and 64 bits and the three high halves at 64 bits, and `$mach.build.ct_mul` reports the same cells. Without Zkt or without M the multiply is still refused, and riscv32 declares no rows. x86-64 declares Intel's DOIT multiply list (`mul`, `imul` and `mulx` at every operand size), which holds unconditionally (see the Changed entry for #3508), and aarch64 declares Arm's DIT list (`madd`, `smaddl`, `umaddl`, `smulh`, `umulh`), which holds only under DIT, so a secret multiply is still refused on every aarch64 target until an OS guarantees the mode (#3508). The corpus gains a `riscv64zkt-linux` column that checks the secret multiply against a bit-serial reference under qemu (#3509).
- `test/run.sh --docs` compiles every mach code block in `doc/language`, and runs each one that declares a main, with the compiler under test and the checkout's std. The fence line marks a block that is not a whole program (```` ```mach fragment ````) or one that must fail with a named diagnostic (```` ```mach error <text> ````), and CI runs it on every pull request. Six examples in `secrecy.md` and `ext-fun.md` did not match the compiler and are fixed: the secret add example is `#[oblivious]`, four blocks import the `usize` and `bool` they name, and one comment quotes the diagnostic the compiler gives (#3583).
- `test/run.sh --qemu` runs the riscv32 corpus column's differential under `qemu-riscv32`, the way riscv64's runs under `qemu-riscv64`. A riscv32 case's artifact is a freestanding static archive, so the driver builds a run bin per case from `test/lib/start_riscv32.mach`, whose `_start` reads `argc` and reports the checksum through raw linux syscalls, and `test/lib/elf_loadable.py` re-lays the freestanding image into the one `PT_LOAD` shape qemu-user maps without changing a byte the program sees. Which emulator serves a target is a column of the target table, and a missing one is announced rather than silently dropped. The column's blanket `SKIPS` line, which cited a legalizer refusal that no longer happens, is gone: 108 of 114 cases build and carry a blessed golden, six that refuse the o2 build are named one per line with the refusal, and a new `test/golden/<target>/NORUN` file lists the 62 cases that build but compute a wrong checksum under the emulator, so their goldens still carry the column while the disagreement is counted rather than failed. Neither file is trusted: a `SKIPS` case that builds and a `NORUN` case that agrees with the reference fail the run as stale lines. A column that deliberately serves a subset of the corpus states it in `test/golden/<target>/ONLY` instead, which is a decision about the column rather than a claim about a case, so it is not checked; `riscv64zkt-linux` serves `ct/*` that way. Running the column found three riscv32 codegen defects: an array indexed by a `u64` reads its index from a register nothing assigned (#3615), a `u8` or `u16` widened to `u64` is not masked (#3616), and the f64 lowering reaches an RV64-only encoding (#3617). CI runs the riscv32 goldens on every pull request beside the other ISAs and the qemu differential at the main tier (#3604).
- The identifiers the 128-bit integer work will use are claimed ahead of it, so parallel work cannot take the same numbers: the type kinds `TYPE_U128` and `TYPE_I128` (appended, nothing renumbered), the IR opcodes `OP_MUL_HIGH_S` and `OP_MUL_HIGH_U`, the MIR opcodes `MIR_MUL_HI_S`, `MIR_LANE_JOIN` and `MIR_LANE_PICK`, and two machine-model fields: `int_widths`, the scalar integer widths a target realizes (1, 2, 4 and 8 bytes on every target, read only through `realizes_int_width`), and `mul_wide_form`, how it realizes a full-width product (a three-address high multiply on RISC-V with the M extension, none elsewhere). Both fields are part of the target fingerprint. Nothing spells, accepts or emits a 128-bit type or any of the new operations yet: `u128` is not a type name, and no diagnostic changes. The primitive test everywhere is now the type catalog (`type.is_prim`) instead of a position in the kind numbering, and `resolve` seeds its primitive symbols from the one `type.PRIM_COUNT` instead of a private copy of the count (#3609).

### Changed
- A secret multiply in an `#[oblivious]` function compiles to the hardware multiply on every x86-64 target, on Intel and AMD, with no OS declaration and no manifest key. The x86-64 rows (the low half, both high halves and both widening products at 8, 16, 32 and 64 bits, `mul`, `imul` and `mulx`) now hold unconditionally instead of only under DOITM, and `$mach.build.ct_mul` reports the same cells. Intel's DOIT guidance states that processors which do not enumerate DOITM behave as if it were enabled for the listed instructions, and `mul`, `imul` and `mulx` are on that list. AMD publishes no such list, but BearSSL's per-core `ctmul` table records a constant-time multiply at every width for every AMD core from K7 through Zen, no AMD x86-64 core has been documented with a data-dependent multiplier, and AMD's SB-1039 advises constant-time algorithms. DOITM itself hardens memory-side predictors that the kernel owns and does not touch the multiplier (#3623). The corpus builds `ct/mul_secret` on the x86-64 columns and checks it against the bit-serial reference natively. aarch64 keeps its DIT rows and still refuses the secret multiply until an OS guarantees the mode (#3508).
- A by-value aggregate argument is copied once per call, not twice, when nothing evaluated after it in the same call can write it. The value is still captured where the argument is evaluated. A later argument that holds a call, an assignment or an address keeps the copy made at that point, and anything the analysis does not recognise keeps it too. Otherwise the call's own ABI placement is the only copy, as it already was for a temporary such as `f(make())`. An inlined callee copies such an argument before its body runs, since it has no ABI placement. Secret-bearing and `#[volatile]` records, and SPIR-V, keep the copy. On `test/cases/call/call_rec_mutate` the object shrinks from 1502 to 1184 instructions on x86-64, 1373 to 1138 on aarch64, 3475 to 2338 on riscv64 and 1650 to 1265 on win64 (#3460).
- `mach check` and `mach build` spend less time on the gate pass's shared products. Every module's gate pass writes its gate surface, and each importer reads it back, so a one-shot command paid for encoding and decoding every module's field recipes. That work was one bounds-checked call per value, with a vector growing one field at a time. Each recipe is now written and read as a single fixed-size block, sized in advance, and the bytes are the same as before. The same change speeds up typed exports. A cold `mach check` of mach-lsp runs 3.2% fewer instructions (33.00 to 31.95 billion) (#3551).
- x86-64 code has far fewer register-to-register copies around two-address operations. The allocator now picks the register an operation computes in before it rewrites the operation. That is the result's own register, or, for a result kept on the stack, the register of an operand that dies at the operation, swapping the operands of `+`, `*`, `&`, `|` and `^` when that helps. A stack-kept left operand loads straight into that register, and a copy to or from a stack-kept value is now the load or store itself. `neg` and scalar `not` are now single two-address instructions. Before, they were a copy followed by an in-place operation that was correct only because the scratch register still held the copied value. In a release build of the x25519 bit loop, instructions per bit fell from 118 to 85 (secret form), 116 to 95 (public) and 103 to 90 (flat), with register copies down from 33 to 2, 37 to 18 and 32 to 17. std's SHA-256 round loop fell from 151 to 126 instructions, with copies down from 49 to 24 (#3495).
- `doc/language/manifest.md` describes `kind = "shared"` as it ships, where it used to call the kind reserved for a later phase. ELF targets write a `.so`. Mach-O `.dylib` and PE `.dll` output are not written yet (#3588). The page covers the export surface, the refusals for a library that exports nothing and for `freestanding` targets (the `raw` format produces only executables, and `of = "elf"` still refuses at the link because the os maps no loader), and how internals are hidden. The 5.3.0 entry for #3412 says hidden definitions are `STV_HIDDEN`. That holds in the per-module objects, but in the linked `.so` they are `LOCAL` symbols absent from `.dynsym`, and no Mach-O or PE library is written at all (#3581).
- `doc/language/rec.md` states that a record literal may omit fields and that every omitted field is zero-initialized, secret (`^`) fields and secret-welded pointers included, for runtime literals, literals of constants and module-level constant literals. A test pins it over a dirtied stack in both profiles, for a scalar, a pointer, a nested record and secret members (#3578).
- A lane-wise multiply of two same-signedness extensions of one integer vector type, such as `a::i32x4 * b::i32x4` for `a, b: i16x4`, compiles to the target's widening multiply wherever the product fits one 128-bit register. That is `pmullw` with `pmulhw` or `pmulhuw` for 16-bit lanes on x86-64, `pmuludq` for unsigned 32-bit lanes, and `smull`/`umull` for 8-, 16- and 32-bit lanes on aarch64. The vector capability catalog declares each widening cell per target, packed or not, and the fusion reads only the catalog. Undeclared cells, and products wider than one register such as `i16x8` to `i32x8`, keep the extend-then-multiply path. A secret widening multiply is still refused, since no lane multiply has a constant-time row. `doc/language/operators.md` lists the cells (#3462).
- Packed vector lane conversions on x86-64 and aarch64 now compute directly in the destination register. They fall back to a scratch register only when the destination is a frame slot, or when it is the operand's own register and the conversion still reads the operand after writing the result. Both encoders build their conversion as a step sequence, and that one sequence decides whether the destination may alias the operand. On x86-64 this removes the copy out of scratch after every conversion. The aarch64 output does not change (#3537).
- On aarch64, a frame slot more than 256 bytes below the frame pointer is loaded or stored in one instruction instead of two. It is addressed as a scaled offset from `sp` instead of through `x16` from `x29`. The frame now records whether `sp` stays fixed between the prologue and the epilogue, and that is false for a function whose body writes `sp`, through inline asm or a register operand. A frame where `sp` is not fixed, or where the slot's `sp` offset is not a multiple of the access width (a packed field, say), keeps the two-instruction form. In mach's own aarch64 build, two-instruction frame accesses fell from 155,945 to 3,571 and `.text` shrank from 9,828,924 to 9,219,052 bytes (6.2%) (#3540).

### Fixed
- The missing-compiler-range warning and `mach init` suggest `mach = "^5.3"`, the oldest release that reads `[project].mach`, on every 5.x compiler, and `^N.0` on a later major N. They used to suggest the running compiler's own minor, so the line depended on which binary the author ran, and a project told `^5.4` stopped building on a 5.3.0 CI seed. The warning now says the floor is the project's to raise when it uses a later feature (#3572).
- A path dependency inside a git work tree that ignores it realizes its files again. The copy asked git from the source directory, got the enclosing repository, and kept only what that repository lists, which for an ignored directory is nothing, so `dep/<id>` came out empty and the build failed with `cannot read ./dep/<id>/mach.toml`. A source the enclosing repository ignores, with nothing of it tracked, is now copied by the plain walk, as a source outside any work tree is. A source that is its own repository or a tracked directory of one still copies what git keeps. A copy that would be empty, or would leave out the source's `mach.toml`, is refused with a message naming the source and the repository whose rules dropped it (#3565).
- `mach dep pull` syncs a path dependency's copy with its declared `path` every time. Before, it skipped any `dep/<id>` that already existed, so after `path` changed it kept the old copy, printed nothing and exited 0. **`mach dep pull` now overwrites local modifications to a path dependency's copy under `dep/`**, and names each file it replaces, as it already named each file it removes. A path dependency has no pin to move, so `pull` and `update` now do the same thing for it. A `dep/<id>` that is a symlink is still refused (#3566).
- A writable global whose scalar initializer is zero (`var n: usize = 0;`, `var counter: u64;`, or a float whose bits are all zero) is emitted as zero fill (`.bss`, `__bss`, uninitialized data) on ELF, Mach-O and COFF, as a zero aggregate already was, instead of taking file bytes in `.data`. `-0.0`, non-zero scalars, read-only globals and `#[section]` globals keep their placement. An `f32` global whose `f64` initializer underflows to `+0.0` is zero fill too (#3421).
- A retained session releases the products of a module that leaves the build. Before, once a module had been loaded, its query products (parse, resolve, gates, load views, sema, lower and codegen) stayed for the life of the session, so a language server open across a refactor kept growing. The session now tracks which modules it keeps. Each build records the modules it loaded under a retainer, and a module that no retainer holds any more has its products retired. An accepted build keeps exactly what it loaded. A rejected build keeps the last accepted build's modules plus its own, and nothing older, so typing an import one character at a time cannot pile modules up. The editor holds one retainer per project root that has an open buffer, so analyzing one root never evicts another root's modules, and closing a root's last buffer releases that root. Editor builds hold their own retainer, and a whole build plan counts as one round, so one unit never releases another unit's modules, and a plan that fails partway keeps what it held before. A module that comes back is computed again from scratch (#3570).
- `mach dep add` accepts `--offline`, as `doc/language/manifest.md` and the 5.3.0 notes already said. It resolves from the releases already fetched, prints `resolving from releases already fetched (--offline)`, and refuses an identity it has no releases for by name. An offline resolution that reaches a url with no checkout now says `offline: no local checkout of <url>` for `add`, `update` and `outdated`, where it used to print the raw git failure from a missing `dep/<id>` (#3579).
- `mach help <cmd> <action>` and `mach <cmd> <action> -h` print that action's block: its grammar, effect, exit codes, options and constraints, rendered from the same schema as `mach help dep`. Both were refused as `malformed help request`. An action the command does not have is refused, naming the command's actions. `dep` is the only command with actions (#3597).
- `mach init --no-deps` tells you to run `mach dep update <root> std`, which pins and realizes the declared release. It used to name `mach dep pull <root>`, which refuses a version-selected dependency with no pin. The hint and `pull`'s refusal now build the command from one helper, and a test runs the hinted command (#3580).

## [5.4.0] - 2026-09-17

### Added
- Inline `asm` takes vector registers. On x86-64, `xmm0` to `xmm15` work with the SSE2 packed moves (`movdqa`, `movdqu`, `movaps`, `movups`), the packed integer and float arithmetic, compares and conversions, and `pshufd`, `cmpps` and `cmppd`. A memory operand is written bare or as `xmmword [...]`, and `[symbol]` relocates correctly past a trailing immediate. On aarch64, `vN.16b`, `vN.8h`, `vN.4s` and `vN.2d` work with the AdvSIMD three-register members (`add`, `sub`, `mul`, `and`, `orr`, `eor`, the integer and float compares, `fadd` and its kin), with `mov` and `mvn`, and with `ld1`/`st1` of one register, post-indexed by 16 or by an X register. A write to a vector register lands in the block's vector clobber set, so the allocator and the call conventions see it. The constant-time check tracks secrets per register bank, which also stops a secret in `xmm3` from reading as a secret in `rbx`. A vector register in a general-purpose form, or as a memory base, is refused by name. Only an identifier inside braces names an asm local now, so `{v0.16b}` reaches the aarch64 grammar. `doc/language/asm.md` lists the forms (#3521).

### Changed
- CI seeds from mach 5.3.1, and mach's own `mach.toml` states `mach = "^5.3"`. The floor is 5.3 because 5.3.0 is the first release that reads `[project].mach` at all (#3558).

### Fixed
- A warm rebuild of a project whose gates need types reuses its resolve, gate and sema products again. Such a project loads in more than one gate round, and every round threw away each module's resolve and gate products, so a retained session (a language server) recomputed nearly the whole closure after any edit. std 4.0.0's gates make this the common case. Each module's products are now keyed by its load view: a digest of what the load walk hands resolve (its dependencies' views, its gate states, its bound constants), taken once per round. A warm build's rounds find the products their views had last time, and a build that runs fewer rounds drops the views it no longer reaches. On a two-file project that imports std 4.0.0, a warm rebuild now computes no resolve, gate or sema product, against 33 of each before, and a cold build computes 37 resolve products instead of 65. In mach-lsp's own tree (mach 5.3.1 source with std 4.0.0), a language-server rebuild after a one-line comment edit fell from 16.05 s to 1.05 s, the same as with std 3.2.0 (#3536).

## [5.3.1] - 2026-09-17

### Fixed
- Editor analysis at the resolve and sema phases no longer fails with "analysis diagnostic refers to an unavailable source version" when the project records a warning that belongs to no file. That covered every root without `[project].mach`, and every `native` selection with no target for the host, so language-server completion came back empty for them. Four warnings spelled "no file" as a bare `0xFFFFFFFF` file id that no reader recognised. They now all record through one call and are located at `FILE_NIL`, so a language server reads them as unlocated diagnostics (#3559).

## [5.3.0] - 2026-09-17

### Added
- `mach dep verify` prints a note for each dependency edge whose selector a root declaration replaced, naming the identity, the requiring chain, the requirer's selector and the root's: `note: dependency 'b': the root declares ref = "tag/v2.0.0", overriding root -> a -> b which requires version = "~1.0"; nothing checks that 'b' supports the root's selection`. A root `ref` or `path` replaces every requirer's selector for that identity, and nothing checks that the requirer works with the root's choice, so a passing build is evidence, not proof. The note reports this without refusing, since overriding is a supported feature. A root `version` narrows the requirers' ranges rather than replacing them and is not reported. `doc/language/manifest.md` states the hazard (#3548).
- `mach dep add`, `update` and `outdated` print `resolving from releases already fetched (--offline)` when run with `--offline`. `add` and `update` also print one line for each requirement a root `ref` or `path` overrides, such as `root declares vb by ref "branch/main", overriding root -> va 1.0.0 requires vb ~1.0`. Before, both happened silently. `--quiet` hides these lines for `add` and `update` (#3529).
- `mach dep verify` and every build check version-selected dependencies offline. The pinned commit must carry a release tag, and that release must be inside every requirer's range. A pin outside a range names the requirer chain, the range and the pinned release, and prints the `mach dep update` command that re-pins it. A root `version` narrows the requirers' ranges and doesn't override them, so both are checked. A root `ref` or `path` still overrides. A release, meaning a dependency reached through a `version` range or an exact `tag/`, may itself select dependencies only by `version` or `tag/`. One that selects by a branch, a commit or a path is refused, naming the chain and the offending line. A branch-selected dependency may still select anything. `mach dep verify --release` applies the same rule to the project itself, for a release workflow to run before tagging (#3503).
- A git dependency can select releases by range: `[dep.X] git = "..."` with `version = "^1.2"` instead of `ref`. `mach dep add <path> <name> --git <url>` resolves the highest release the running compiler and every range accept and writes `version = "^X.Y.Z"` of it (or the range given with `--version`). `mach dep update` resolves every version-selected identity in the closure, root and transitive, and checks each slot out at its release; naming one identity keeps the others where they are, `--lowest` selects the lowest release every range accepts, and `--offline` resolves from tags already fetched. `mach dep outdated` reports each identity's pinned, highest compatible and latest release. A release whose manifest selects a dependency by branch, commit or path is refused, since it cannot be reproduced from its tag. A version-selected dependency without a pin is refused by `pull` and every build with the update command to run (#3502).
- Dependency resolution has its resolver: PubGrub over each identity's listed releases, with the running compiler checked per release. It picks the highest release every requirement and the compiler accept (or the lowest, for a minimal-versions check), keeps a locked version while it still fits, and explains a failure by the requirements that prove it, naming the identity the root can declare to decide. Nothing uses it yet; `mach dep add` and `mach dep update` will (#3501).
- Dependency resolution has a candidate source: an interface listing an identity's releases and the manifest each ships, and a git implementation. Releases are the `v`-prefixed semver tags at a url, listed once per command with `git ls-remote --tags`, with an annotated tag resolved to its commit. A release's `mach.toml` is read from a scratch bare repository after a shallow fetch of its tag. A tag whose manifest names another version is not a candidate. Offline, both come from a local repository. Nothing uses it yet; the resolver (#3501) will (#3500).
- `[project].mach` states the compiler versions a project builds with, as a version range such as `mach = "^5.2"`. Build, test, check, `mach dep verify` and the language server check it for the root and every realized dependency, and a compiler outside any range is refused once, naming every unmet requirement and the chain that states it. The range grammar is mach's own: clauses separated by `,` that each name their operator (`^`, `~`, `>=`, `>`, `<=`, `<`, `=`), Cargo's pre-1.0 caret rule, and pre-releases only where a clause names one. A root manifest without the key builds with a warning that prints the line to add; a later release requires it. `mach dep verify` now also checks a project with no dependencies. `doc/language/manifest.md` states the rules (#3498, #3499, #3496).
- Each instruction set can now declare which secret-operand multiplies have data-independent timing, one row per cell: the low half, the unsigned, signed or mixed high half, or the unsigned or signed widening product, at an operand width of 8, 16, 32 or 64 bits, each under a condition (always, a data-independent-timing mode the target guarantees, or a selected extension). This replaces the single yes/no switch per instruction set. MIR lowering, the `#[oblivious]` validator and the post-encoding walk each ask for the exact cell they emit, registration refuses a malformed row (a row for a lane multiply is refused as not defined yet), and the target fingerprint covers the rows. No instruction set declares a row yet, so every secret multiply is refused as before. `$mach.build.ct_mul(op, width)` folds to 1 when the selected target admits that cell and to 0 otherwise, from the same decision the gate makes, so a library can pick its hardware or bit-serial path at comptime. `doc/language/comptime-mach.md` documents it (#3507).
### Changed
- The gate pass is a query. Each module's gate decisions, and the surface its importers' gates read, are one product keyed by the module and target, and a union build keeps one per target tuple. A warm rebuild with no gate-relevant change runs no gate pass at all. An edit that leaves a module's gate surface unchanged reruns only that module's gates, and not its importers'. Sema now depends on the gate decisions it reads, which it used to read untracked. A project whose gates need types still loads in more than one round, and every round rebuilds each module's resolve and gate products. mach-lsp's warm rebuild after an unchanged edit fell from about 1.54 s to 0.90 s. A one-shot command has nothing to reuse and pays for recording the gate results: a warm `mach check` of mach-lsp went from 3.47 s to 3.66 s, and a `mach build` of mach from 12.74 s to 12.91 s (#3472).
- aarch64 builds a constant from ones with `movn` when that takes fewer instructions than building it from zeros with `movz`. A small negative number, such as the offset of a frame slot more than 256 bytes below the frame pointer, took four instructions and now takes one. Every such slot access went from five instructions to two. Mach's own aarch64 release build shrank from 12.19 MiB of code to 9.69 MiB, and the `.wt/ctloop` benchmark from 9101 instructions to 8193. `movn` is also accepted in inline `asm` blocks (#3527).
- `doc/language/manifest.md` now documents version compatibility as one contract (#3505):
  - the range grammar, its tables and the pre-1.0 and pre-release rules;
  - `[project].mach` and `[dep.X].version`;
  - what resolution picks, what `add` writes, and `--offline`, `--lowest` and `outdated`;
  - root narrowing against root override, and the rule that a release selects only releases;
  - what verify checks, the no-yank policy, and forks.

  The note that ranges would be a separate decision (#3112) and the `version` key's "reserved for the registry era" wording are gone.
- `mach init` adds std like `mach dep add <path> std --git <url>`: at the caret range of the newest std release whose `[project].mach` admits the running compiler, checked out at that release, instead of tracking a branch. The scaffold's `[project]` states `mach = "^X.Y"` for the compiler that created it. `--no-deps` still resolves and writes the range but skips the checkout, so it needs the network too. Offline it fails, says so and prints the `mach dep add` command to run once connected, and writes no `[dep.std]` table. `mach dep pull <path>` realizes the declared release later (#3504).
- The three checks that walk a build-step path one component at a time share one walker, which takes a policy per call:
  - validate: every component exists, and the last has the expected kind;
  - contained: the walk may stop at a missing component;
  - create: a missing directory is made.

  Each policy refuses a symlinked component or a symlink loop anywhere in the path, and a fix now lands once instead of three times. Diagnostics now name the path prefix where the walk stopped, on every platform. On Windows, only a component that does not exist counts as missing; any other inspection error is reported instead of being treated as absent. A directory that a concurrent build created first is accepted there too, as it already was elsewhere (#3532).
- The `--cache` object store now writes each entry whole to a temporary file and renames it into place, so a reader never sees a partly written entry. Entries were written in place before, and every read hashed its payload with SHA-256 to detect a torn write. Reads now check a fast 64-bit checksum, which is enough against bit rot, and the digest was never a defence against anyone who can write the cache directory anyway. On a warm `--cache` build of mach, restoring the 315 cached objects went from about 1.1 s to 0.55 s, and the `cache` row from 1.5 s to 1.0 s. The entry format changed, so entries written by an earlier compiler read as misses and are replaced. A temporary left by a crashed build is skipped by the store and removed once it is ten minutes old, the next time the store compacts its journal (#3520).
- mach builds against std 4.0.0, pinned at `tag/v4.0.0` (it was `tag/v2.0.0`). CI now seeds from mach 5.2.1, the first release std 4.0.0 builds with (it seeded from 5.0.0). The compiler follows std's new OS contract: descriptors cross it as `usize` handles opened through an out parameter, raw returns are classified with `os.error_kind` instead of compared with `os.E*` constants, and native codes are described with `os.error_message`. A removal beneath the project root now reports its own refusals (a name too long, a path that escapes the root) as failures with a kind. Under std 4.0.0 those refusals carry no native code, and `mach clean` and `mach dep remove` would otherwise have read them as success. Two diagnostics from the build-root ancestor check also no longer read the path component after freeing it, and the "cannot open ancestor" message names that component.
- A dependency's public type is looked up through an index keyed by its origin and canonical name, instead of scanning every dependency's exports on every lookup. mach-lsp's warm-rebuild profile had 18.3% of its time in that scan. Each imported module's typed surface and its index are now built once per gate result, and once per revision of its typed exports, then shared by every module that imports it. Before, they were rebuilt for each importer. A warm `mach check` of mach-lsp went from 6.1 s on 5.2.1 to 3.2 s, of mach itself from 5.9 s to 3.1 s, and mach-lsp's warm rebuild from 1.70 s to 1.49 s (#3472).
- An integer `0 - x` lowers to the target's negate on every ISA, so x86_64 emits `mov x, r; neg r` instead of `mov $0, r; sub x, r`, and aarch64, riscv64 and SPIR-V drop the materialized zero. A floating-point `0.0 - x` is unchanged, since it isn't `-x` when x is +0.0. x86_64 lowers a unary `-x` the same way, where it used to emit `xor r, r; sub x, r`. The reduced x25519 multiply loop from the issue went from 119 to 118 instructions per bit with `^u64` limbs, and from 123 to 116 with public ones. The register allocator also no longer spills its chosen victim when the incoming value can't use the register that frees (#3495).
- With `--cache`, `-v` reports the persistent cache's setup and restore as their own `cache` row before `lower`, and `-vv` lists the `cell snapshot`, `cached object` and `compiler identity` items under it. They used to be counted as lowering, so a warm cached build of mach showed `lower` at 1.5 s when no module was lowered. It now shows `cache` at 1.5 s and `lower` at 50 ms. A module restored while generating code, and the snapshot check that step repeats, are reported under `codegen` (#3519).
- A vector `::` compiles to packed instructions where they give exactly the result the scalar `::` gives for every lane, including NaN, the infinities and out-of-range values. Everywhere else it still converts one lane at a time, and a profile with `simd = "require"` refuses those conversions. x86_64 uses SSE2 only. Integer widening and narrowing are packed. So are f32↔f64, signed integers of up to 32 bits and unsigned integers of up to 16 bits to either float, and f32 or f64 to i8, i16 or i32. A float to any unsigned integer, u32 or u64 to a float, and i64 to or from a float stay per lane: the scalar path converts those through 64 bits, and SSE2 has no packed twin. SSE4.1's `pmovsx`/`pmovzx` wait on x86-64 levels (#3269). aarch64 packs every conversion with NEON (`sxtl`, `uxtl`, `xtn`, `fcvtl`, `fcvtn`, `scvtf`, `ucvtf`, `fcvtzs`, `fcvtzu`) except i64 and u64 to f32. A float lane that goes to an integer narrower than 64 bits saturates where the scalar `fcvtz*` saturates. SPIR-V packs integer widening and narrowing. Its float conversions stay per lane, because SPIR-V leaves their rounding and out-of-range results to the implementation. A 128-bit register holds two lanes of a conversion with a 64-bit side, so the new corpus case `vec/cast_lanes2` runs those pairs at two lanes, and the #3493 driver test compares them bit for bit against scalar `::` too (#3493).
### Fixed
- A build no longer refuses a dependency pinned to a release whose manifest selects one of its own dependencies by branch, commit or path, when the root declares that dependency itself. The root's selection replaces the release's, so the closure is still reproducible from the root. The rule from #3503 read the release's manifest text anyway. Version resolution in `mach dep add`, `update` and `outdated` skips such a selector the same way, while a release's `version` or `tag/` requirement on a root-declared identity still applies. A refusal now names both remedies: declare the dependency in the root manifest, or have the dependency cut a release that selects it by `version` or an exact `tag/`. `mach dep verify --release` checks the root's own manifest, which nothing exempts (#3553).
- A module-scope `$error` in the selected arm of a `$if` that reads another module's constant (`$if (cap.ON == 1) { ... } $or { $error("..."); }`) is reported, and it is the module's only diagnostic, as #3465 made it for gates resolve decides on its own. Such a gate is decided only in the gate fixpoint, and resolve's scan for a refusal ignored the decision the fixpoint recorded, so the `$error` was never reported and the names only the discarded arm binds were reported as unresolved. The scan now reads that decision, so the module is refused, the discarded arm's names and an importer's references to the module are not reported, and the selected arm still builds when the gate is true. The same holds when the constant is typed through a `def` alias (#3522).
- A test build (`mach test`) keeps the C link name and `#[library]` of an `ext` declared after a module-scope `$if` that only type layout decides, such as `$if ($size_of(Kevent) != 32) { $error(...); }`. A test build loads every module under `src`, and when such a module was first reached that way, the load walk stopped at the layout gate. The declarations after it were never registered, so a call to the `ext` was emitted under its module-qualified name, and a darwin link failed with `dynamic import 'std.system.os.darwin.libsystem.kqueue' has no #[library] attribution`. mach-std hit this once `std.allocator.page` gated its `use std.system.os`, which left `libsystem` to be loaded that way. The walk now goes on past a layout-decided gate, which declares nothing to load (#3523).
- vector `::` converts each lane numerically, like scalar `::`. Equal-size lanes were wrongly reinterpreted bit for bit; `:~` is the bit reinterpretation. Any pair of lane types converts, including `i32x4::f32x4` and `i8x4::i64x4`, which were refused because their sizes differ. A lane converts exactly as the scalar `::` of that lane does on the same target, including NaN, the infinities and out-of-range values. Both sides need the same lane count, so `i32x4::i64x2` is now an error; `i32x4:~i64x2` still reinterprets. The target vector catalog keys a conversion by its operand lane width too. `doc/language/operators.md` described the old reinterpretation and now states the lane-wise rule (#3493).
- `mach dep update <path> <name>` looks `<name>` up in the whole dependency closure, not only the root manifest. For a dependency the root doesn't declare, it checks the checkout out at the exact ref its requirer declares, so the remedy `mach dep verify` prints for a stale transitive checkout now runs and fixes it. Before, that command failed with `no dependency '<name>' in the manifest`, and the only way out was deleting the checkout by hand and pulling again. A name outside the closure is refused with `dependency '<name>' is not in the dependency closure`. A root-declared name and `--all` behave as before. The refusal from `verify` also names the chain that asks for the ref, as in `exact ref 'tag/v1.0.0' required by root -> a -> b` (#3494).
- Realizing a path dependency that lives in a git work tree copies what git keeps of it: its tracked files and the untracked files its ignore rules keep, listed by one `git ls-files`. An ignored file, directory or symlink is no longer copied, and an ignored symlink no longer makes realization fail with `path dependency inventory contains a symlink or non-regular entry`. A file that becomes ignored is removed from the copy on the next pull. A source outside a git work tree is copied as before (#3491).
- A statement-level `$if` in a function body whose gate reads a constant from another module (`$if (capability.HOSTED) { ... }`) no longer fails with `internal: this identifier reached type inference unbound`. Such a gate is decided during type checking, and name resolution now binds every arm it can't yet rule out. A name that doesn't exist in an arm the gate discards is not reported, exactly as with C's `#if`. A missing name in the arm it selects is reported as an ordinary `unresolved identifier` or `unresolved type name` error, once, wherever it appears in that arm and however many times the enclosing generic is instantiated. `doc/language/comptime-control.md` states the rule (#3485).

## [5.2.1] - 2026-09-16

### Changed
- Verifying a git dependency checkout costs a constant number of git processes instead of one per walked path. The inspector builds git's child environment once, and answers every committed-mode question about a checkout from one `git ls-tree -r -t --full-tree HEAD` listing, which is dropped whenever a git command that can move a checkout runs. A warm `mach build` of a project depending on the whole mach repository went from 1312 git processes to 88 (#3471).
### Fixed
- At `opt = 2`, a local array or record whose element address is derived by pointer arithmetic and then passed on (to a call, into further arithmetic, or stored) is kept whole. Scalar replacement accepted a zero-offset `gep` on a field address as staying in the field without looking at what used its result, so after inlining an address such as `?s[i]` could reach a call while the array was split into separate scalars: the callee read one byte of real storage and zeros past it. std's `utf8.decode` through a helper returned `0` and U+FFFD for valid input. Release builds could therefore read wrong values whenever an array element's address flowed into an inlined call. As a consequence, a record whose array field's address feeds further pointer arithmetic is no longer split into scalars either: the arithmetic could reach a sibling field that a split would have moved away, so keeping the record whole is the sound choice, at a small cost in such code (#3482).
- `mach build`, `mach test`, `mach check` and every other command that resolves the dependency closure now refuse a project whose dependency root `dep` is a symlink, as `mach dep verify` already did. **A tree 5.2.0 built can now be refused** with `error: dependency root 'dep' must be a physical directory, not a symlink or another kind of entry`. The remedy is to replace the link with the project's own dependencies: `rm dep` (the link only), then `mach dep pull .`. Before, the build followed the link and compiled another tree's checkouts, so a green build said nothing about whether the closure was the project's own. One check in the driver now serves every entry point and the dependency commands (#3478).

## [5.2.0] - 2026-09-16

### Added
- The relational operators `<`, `<=`, `>` and `>=` accept two pointer-like operands, including `*^T` against `*^T` and `*^T` against a public `*U`, whatever their pointee types. The result is a public `bool` and ordering lowers to one unsigned integer compare of pointer width, so a secret buffer's overlap check is `first <= ?second[second_len - 1] && second <= ?first[first_len - 1]` rather than a linear scan of every address. The address of a `*^T` was always public, and ordering yields no integer and no pointer, so it launders nothing the already-permitted `==` did not: `::`, `:~`, `:>T` and erasure to `ptr` remain closed over a secret-welded pointer, each pinned by a test. `doc/language/secrecy.md` states the rule and why it holds (#3411).
- An operator applied to a generic type parameter resolves at the instantiation, against that instance's concrete type, rather than being refused during the pre-substitution check. Arithmetic, ordering, bitwise, shifts, unary `-` and `~`, `::` and `:~` casts, an unsuffixed literal beside a `T`-typed operand and a branch condition are all decided per instance, so `maxof[T]` and `sort[T]` are writable against `<` with no comparator parameter and `a == 0` works inside a generic. `:~` reads a type parameter through the instance and so agrees with `$size_of` instead of reading it as zero bytes. An instantiation at a type that does not support the operator is refused at the call that asked for it, naming that type, with the operator in the template attached as a related span. The template reports nothing of its own, so one bad instantiation is one refusal at one site, and a generic that nothing instantiates is not checked at all (#3432).
- `$is_integer` and `$is_float` complete the shape-predicate family beside `$is_pointer`, `$is_record`, `$is_secret`, `$is_tag` and `$is_union`. Both answer per instantiation and both answer false for a `^`-qualified operand, the way the rest of the family does (#3432).
### Changed
- CI ends in one `gate` job that needs every other job and fails when any of them failed or was cancelled, while a job its tier skipped counts as passed. `gate` is the single check a merge requires. Pull requests into `dev` again run `changelog headings`, which enforces the single leading `## [Unreleased]` and one `###` of each kind per release from #3039, and `incremental <target>` on both linux hosts, which checks that warm rebuilds of the compiler and of a manifest fixture match clean ones. Pull requests into `main` also run `release <target>`, the release-profile fixpoint and unit suite of the binary `cd.yml` ships. `bash test/run.sh --incremental` runs the warm-build check locally (#3447).
### Fixed
- A linked image's dead line-table sequences start at address 0, the way GNU ld and lld resolve them, instead of the `-1` dead-code tombstone the other debug sections keep. A sequence started at `-1` advances past the top of the address space into the addresses of real code, and GNU binutils before 2.43 (Ubuntu 24.04 ships 2.42) grows without bound decoding one: `addr2line` on a `-g` image with a discarded weak or duplicate function used all of a 16 GB machine, which is what killed the linux link legs in CI (#3466).
- A case construction whose positional payload is itself a case construction, such as `err[Cause].err{Cause.missing{}}`, stays bound when resolve runs again over the same module. A build with a top-level `$if` decided only in the gate fixpoint (a gate reading a constant typed through a `def` alias, whose branch declares something) resolves every module twice, and on the second pass the payload was left unbound without a diagnostic. That surfaced as `` `<error>` is not a tag `` in std's `std.types.error`, under `mach test` on 5.0.4 and under `mach build` on 5.1.0. Resolve now binds a literal the same way whichever form an earlier pass left it in (#3469).
- A module-scope `$error` in a selected arm is reported, and it is the only diagnostic its module produces. Resolve now decides the arms it can before anything else and reports the refusal there. Before, the directive was left to sema, which never ran once the refused module's `fwd` and `use` of the alias its missing arm would have bound failed to resolve, so std built for a freestanding target printed about 450 unresolved-name errors and never said the target was unsupported. A refused module binds nothing, sema does not analyze it, and an importer's reference to one of its names (a member, a `use` or a `fwd` of a symbol, and every use of the alias that bound) is not reported again. An arm whose gate cannot be decided until later is still reported by sema when it is decided (#3465).
- `mach check` announces each cell as checked rather than built, and an embed it cannot resolve says why. A cell's readout line takes its verb from the cell's goal, which the build goal catalog now carries beside the goal's display name, so a checked cell reads `checking app (host)` and only a built one reads `building`. When an `#[embed]` cannot read the path a `{artifact.<id>.out}` template resolved to, the diagnostic names the required artifact whose output that path is, and, when the invocation is one that writes no artifact, says so and says to build first. `mach check` still builds and generates nothing: a required artifact is checked, never built, so a consumer that embeds one is checked against a tree a build has already produced. `doc/language/manifest.md` states that contract where it documents artifact requirements (#3426).
- A linked ELF image carries its data symbols, its `.bss` and its `#[section(...)]` names. The image's allocated section headers were synthesized from the LOAD segments, one per mapping, named `.text`/`.data`/`.rodata` by segment protection, typed `SHT_PROGBITS` and sized by `p_filesz`, so a `#[section(...)]` name was gone, a `.bss` contribution appeared as a second `.data` of size 0, and every section claimed page alignment. They are now the named sections the linker placed inside each mapping, with the section's own name, type, address, size and alignment, a zero-initialized section written `SHT_NOBITS` at its memory size, and an init-array section written `SHT_INIT_ARRAY`. The image symbol table, which held functions only, now carries data definitions too, as `STT_OBJECT` with their real `st_size`, and every symbol names the section index it lives in rather than its segment (#3362).
- A by-value aggregate argument is copied once per call instead of twice. The caller owns the copy on every ABI, as C does, and the callee now uses the memory it was handed in place: the entry copy every runtime parameter used to get is no longer emitted for a parameter of aggregate type, and its name binds to the incoming memory. A parameter delivered in registers has its home assembled as before and is now addressed through the same address a by-reference one is, so every aggregate parameter is named the same way whatever the convention did with it. On a 64-byte record this removes about sixteen 8-byte moves per call from the callee; over the codegen corpus it removes roughly twelve thousand lines of disassembly. The caller-side copy, the classification and every symbol's convention are unchanged, so a callback handed to C, a `fun` value, an exported symbol and a separately compiled caller all see exactly what they saw before. This is the contract ruled in #3418, which `doc/language/ext-fun.md` now states (#3416).

## [5.1.0] - 2026-09-16

### Added

- `--emit-ir` takes an optional form: bare it writes the ir-debug dump as before, byte for byte, and `--emit-ir=listing` writes a readable listing beside it. The listing prints the instruction and nothing else, spells types the way the language spells them (`i64`, `*i64`, `[4]i64`, `i32x4`, `rec{i64, f32}`), and resolves each instruction's byte offset to `line:column` at print time, naming the path when the position is in a file the function's body does not live in, so a consumer can map a listing line back to an editor line from the output alone. Flags that change what an instruction means (`.secret`, `.pure`, `.nsw`, `.nuw`, `.exact`, `.volatile`) and a secret operand's `~` still print; the operand records, type-table rows and metadata ids do not. The dump's text is not a contract and the listing's is, which [doc/language/ir-output.md](doc/language/ir-output.md) documents (#3440).
- A dependency's `default = true` library artifact carries its requirements as part of its export surface. The artifacts and steps its `need` names are built for every project whose dependency closure holds that dependency, with the consumer's resolved profile, for the targets they name in the dependency's own manifest, and are homed in the consumer's output tree under `dep/<dependency id>/` so two dependencies' identically named artifacts never collide. `{artifact.<id>.out}` in a module the dependency owns resolves in that dependency's manifest and is checked against its default library artifact, so a library can embed a shader artifact it builds and still be consumed. A requirement reached through several consumers builds once, its own dependencies' requirements travel to it in turn, and a failure names the dependency chain. `mach clean` removes what those cells write, reading the realized dependency manifests for the target names the root never declares (#3420).
- `mach fmt` takes a source file or a stream as well as a project. A directory or `mach.toml` operand walks that project's source as before, now reading only `[project].src`, so a project with no `[profile.*]` table formats. Any other file operand rewrites that one file with no manifest read. `-` reads source from stdin and writes its canonical layout to stdout, touching nothing on disk, with diagnostics on stderr and exit 1 for a malformed input. `--check` covers every operand form: nothing is written and each input whose layout differs is named on stdout, the stream as `<stdin>`. A lone `-` is a positional operand rather than an unknown flag for every command (#3419).
- `editor.invalidate` marks a loaded project stale, so the next analysis that needs it reloads the closure. `open`, `update` and `close` already do this for the buffers the editor session owns; this is the entry for a change it cannot see, a file written outside any buffer or a manifest edited on disk (#3431).
- A `#[testing]` decorator marks a declaration that exists only for tests. It is resolved and type-checked in every build, omitted from ordinary builds and `mach doc`, and emitted under `mach test`. Only a `test` body or another `#[testing]` declaration may reference it, and a `fwd` of one must be marked too. It refuses `ext`, `symbol`, `section`, `stage` and the shader interface decorators (#3402).

### Fixed

- A rejected query is one query's answer rather than the operation's, so a type error in one module no longer blanks the frontend products of the modules typed after it. A query whose compute reports through diagnostics is recorded as rejected under its own key: the queries that read it are rejected in turn, the ones that do not still compute, and every later reader of a rejected key is answered from that record instead of recomputing it, so its diagnostics are emitted once however many modules read it. The sema and resolve passes fold a rejected module and carry on over the rest. An internal failure still ends its operation where it met it, the operation's standing is still rejected, and a build still stops after the frontend (#3340).
- A `$if` chain gated on a `$type_of` type comparison inside a generic is decided at the instantiation, not at the uninstantiated template. A type comparison whose operand's type still names a generic parameter no longer evaluates to a confident false, so a `!=` gate and a bare `$or` fallback are no longer selected before the concrete type is known and a `$error` in a provably unselected arm no longer fires. Each arm is type-checked only at the instantiation that selects it, and an instantiation matching no arm still reports the `$error` at the instantiation site (#3433).
- `editor.analyze` reuses a loaded project instead of reloading the whole import closure on every call. It marked the project dirty unconditionally, so `proj_ensure` re-ran `analyze_project_tolerant` over every module of every dependency per request; the flag now belongs to the operations that actually invalidate the project, and a load is also repeated when the request asks for a deeper phase than the loaded project holds or names different build options. A `PHASE_PARSE` analysis consults no project at all and answers from the buffer's own tree, so a syntax-only editor feature such as `textDocument/documentSymbol` pays no closure cost whether or not the file sits in a project (#3431).
- The line-table rows covering a function's prologue carry the function's own declaration rather than the location of the first instruction in its body, which at `-O2` belongs to an inlined callee in another file. A debugger, a symbolizer and an assembly view now resolve a function's entry address to its `fun` line, and `DW_AT_decl_file` and `DW_AT_decl_line`, which had the same origin, name the declaration too (#3394).
- A handle type a module declares for another target no longer fails the build with `inline body: handle schema is unavailable`. Such a handle is inert on the selected target and carries words rather than types, and the cross-module inliner now reads it that way (#3427).
- A shared library exports the root project's `pub` declarations and the names its modules re-export with `fwd`, where it used to export every function and global it defined. A dependency's `pub` surface is no longer part of the library's ABI, `#[symbol]` chooses a name and not a visibility, and every other definition is hidden while still resolving inside the link. _Corrected 2026-09-17: this entry originally said "ELF `STV_HIDDEN`, Mach-O `N_PEXT`, absent from a PE export table". `STV_HIDDEN` holds only in the per-module objects. In the linked `.so`, those definitions are `LOCAL` symbols absent from `.dynsym`. No Mach-O or PE shared library is written at all yet (#3588). See #3581._ Dead private code can now be dropped from a shared object, and a shared artifact that exports nothing is refused by name (#3412).
- `mach test` no longer compiles the modules that only another target's artifacts reach. A module a selected-target artifact reaches, or that no artifact reaches, is collected as before, and one that belongs to another target's artifact is counted among the skipped modules (#3428).
- A path dependency copy leaves the source's build output behind whatever `[project].out` spells. The exclusion compared a directory name against the template text, so only a project whose `out` was literally `out` was excluded (#3429).
- `mach dep update` removes what a path dependency's source dropped instead of refusing. A realized dependency is its source, and a file deleted upstream no longer forces `rm -rf dep/<id>`; each removal is named (#3429).
- A dependency whose id equals the project's own is refused where it is declared, naming both sides, rather than surfacing later as a `use` path that does not name a module (#3430).
- A `bin` artifact on a `spirv` target delivers its entry module at the resolved `out`, or `-o`, so `{artifact.<id>.out}` names a file that exists and a host binary can `#[embed]` the shader artifact it requires. The per-module objects are still written under `obj/` (#3397).
- A SPIR-V module whose `env` pins a version below 1.4 lists only its Input and Output variables in `OpEntryPoint`, and below 1.3 declares a `#[storage]` binding as a `Uniform` variable over a `BufferBlock` block, so `vulkan1.0` and `vulkan1.1` modules with descriptors pass `spirv-val` for their environment (#3399).
- A profile with `debug = true` builds `windows` targets, where it refused them for having no debug model. COFF objects and PE images carry DWARF in `.debug_*` sections with section-relative offsets, which gdb, lldb and the LLVM tools resolve to functions and source lines. The reference no longer claims CodeView (#3408).
- A profile with `debug = true` builds `spirv` targets, including shader artifacts a host artifact requires, where it refused them for having no debug model. The module carries the core SPIR-V debug instructions: `OpString`/`OpSource` for its files, `OpName`/`OpMemberName` for functions, variables, locals and block records, and `OpLine`/`OpNoLine` for its instructions (#3398).
- A failed Git command in `mach dep` or build-time dependency verification names the command, its exit status and Git's own message, where it reported only `Git dependency inspection command failed` (#3389).
- Only a directory under `dep/` named by a valid project id is a dependency slot, so a file such as the `.DS_Store` Finder writes no longer draws a stray note from `mach dep pull` or fails `mach dep verify` (#3391).
- `mach dep pull`, `add` and `update` realize a Git dependency from everything its slot holds (the checkout, the staged gitlink, its `.gitmodules` entry and a retained module store) rather than from whether `dep/<id>` exists. A deleted checkout whose gitlink is staged is initialized again instead of failing in `git submodule add`, a missing `.gitmodules` entry is restored from the manifest, a clean unregistered checkout is registered where pull used to exit 0 without recording it, and re-adding a removed dependency reuses the checkout or module store Git kept instead of refusing (#3390).
- A System V x86_64 tag of 9 to 16 bytes with more than sixteen members, most often one with many unit cases or a nested tag holding one, keeps its second eightbyte when passed or returned by value. The classifier used to drop every member past the sixteenth, so a payload in the second eightbyte rode no register and read back as zero or garbage (#3400).

## [5.0.4] - 2026-09-13

### Fixed

- A path dependency copy leaves the source's build output behind, and the realized dependencies and build output of every project nested inside it, so re-pulling a path dependency produces the same copy as the first pull and a symlink under the source's `out/` no longer refuses the copy (#3356).

### Removed

- The filesystem transaction layer behind every mutating command. Build outputs, cache entries and generated docs are written in place, and writes into the source tree (`mach fmt`, the `mach.toml` edits made by `dep` and `init`) go through a sibling `<file>.tmp` and rename. Nothing creates `.mach-txn-lock`, `.machtxn.claims/` or `out/.mach-txn/` any more, and `mach init` no longer needs those gitignore entries. Delete any stray `.mach-txn-lock`, `.machtxn.*` and `out/.mach-txn` left in existing checkouts (#3357).

## [5.0.3] - 2026-09-13

### Added

- The register allocator weights a value's uses by loop depth when choosing what to spill, so a loop-invariant such as an array base keeps its register over a guard's short temporaries (#3335).
- The vectorizer proves guard ranges statically from constants and counted induction variables through `add`, `sub`, `mul` and `shl`, folds constant conjunctions, emits no overlap guard between distinct globals, computes the lane bound once in the preheader, and folds a guard proven true so the scalar copy of the loop is pruned (#3335).
- A tag is addressed like a struct: gep field 0 is the discriminator and field `k + 1` is the payload of case `k` (`tag_disc_field`, `tag_case_field`, `tag_field_type`, `member_offset_for_machine`); the discriminator's integer type is interned with the tag and the SPIR-V emitter's private index shift is gone (#3335).
- Scalar replacement splits a tag into its discriminator and one slot per payload case, so a `res`, `opt` or `err` returned by an inlined helper lives in registers (#3335).
- An element address whose every use is a scalar, non-volatile load or store folds into the access as its memory operand on targets whose memory operands take a scaled index (`indexed_memory`, x86-64) (#3335).
- Scalar float arithmetic is two-address for the allocator and packed vector arithmetic runs in the destination register instead of through the scratch register (#3335).
- Division and remainder by a constant power of two lower to shifts and masks (#3335).
- Jump threading over a boolean phi join sends each predecessor straight to the branch target it already knows, or branches on its own compare; skipped on `structured_control_flow` targets (#3335).
- A splat of a constant loads from a 16-byte aligned read-only global instead of being built on the stack (#3335).
- A division or remainder by a constant that cannot trap is discardable, so a folded division no longer survives to `idiv` (#3335).
- `--emit-asm` lists a direct call or jump by its symbol and gives encoder-local labels numbers with their definitions (#3335).

### Changed

- The machine model gains `indexed_memory` and `structured_control_flow`, both in the model fingerprint (#3335).

## [5.0.2] - 2026-09-13

### Fixed

- The editor analyzes a buffer standalone when its project cannot be loaded before the frontend runs (a manifest that does not parse, a refused load), carrying the failure in `AnalysisResult.failure` and answering the buffer's own tree, resolve result and standing; a buffer under a loadable manifest still goes through the project (#3343).

## [5.0.1] - 2026-09-13

### Added

- `driver.analyze_project_tolerant` answers the `Project` whenever the frontend ran, whatever its phases decided, with every module that reached a phase carrying that phase's product beside the diagnostics and the standing readable through `passes.frontend_status`; `err` is an operational failure only. `analyze_project` and `analyze_project_until` keep releasing the project on a rejected phase (#3337).

### Fixed

- A rejected frontend query operation no longer drops the trees, resolve results and sema results of the modules that reached the phase, and the resolve and sema passes publish a module's product on its entry before the export query that can reject it (#3337).
- The sema query types a parse-rejected module on its recovered tree and carries the parse rejection in the product's status, and the editor loads a buffer's project through the tolerant entry point, reading a rejected project's standing through `passes.frontend_status`, so a buffer mid-edit keeps its cross-module types (#3337).

## [5.0.0] - 2026-09-13

### Added

- `mach fmt <path> [--check]` rewrites the project source in one canonical layout, or with `--check` reports the files that differ and writes nothing (#3225).
- The formatter re-emits the parsed token stream, so a formatted file keeps its tokens, tree, comments, doc runs and inline assembly, and is a fixed point (#3225).
- Formatter layout is the one `mach fmt` emits and has no configuration (#3225).
- The formatter visits only the manifest `project.src`, through held directory capabilities that refuse symlinks and the dependency tree (#3225).
- Source rewriting goes through the publication boundary on the object that was read, keeping its permission bits (#3225).
- A malformed file is reported with located diagnostics and left unchanged (#3225).
- Every `#[oblivious]` function is validated a second time on its final instruction stream, after register allocation, frame insertion, encoding expansion and riscv64 branch relaxation, on x86_64, aarch64 and riscv64 (#3126, N5 phase 2 parts 3 to 5).
- The physical validation walk re-derives secrecy over physical registers (keyed by register id, so sub-register aliases are free), the flags register where the machine declares one, frame slots as byte extents, and memory with no address as one monotone bit, seeded from declared ABI inputs and from the secrecy each register operand kept through allocation (#3126, N5 phase 2 parts 3 to 5).
- Block targets make the physical validation walk a fixpoint over the emitted layout, so a loop-carried secret is seen at the loop head (#3126, N5 phase 2 parts 3 to 5).
- The physical validation walk refuses a branch on tainted flags, a branch or indirect transfer through a tainted register, a load or store whose base or index is tainted, a variable-latency instruction on a tainted operand the target does not trust, a data directive, and any emitted instruction without a row in the closed effect table, each with a located diagnostic naming the emitted instruction (#3126, N5 phase 2 parts 3 to 5).
- Closed effect table rows extend the inline-asm grammar `asm_ct_class` table for every opcode the encoders emit (x86_64 `imul`/`idiv`/`div`, SSE scalar and packed sets, `cvt*`, `ucomis*`, `setcc`, `movabs`, aarch64 `b.cond`, `mul`/`madd`/`msub`, `sdiv`/`udiv`, FP and NEON sets, riscv64 F and D sets and `fcvt.*`), pinned by a per-ISA census ensuring every notifiable opcode has a row (#3126, N5 phase 2 parts 3 to 5).
- `ctvalidate.run` stays as the early diagnostic, and the physical validation walk never changes emitted bytes (#3126, N5 phase 2 parts 3 to 5).
- An ISA that declares no notification stream refuses an oblivious function the way the whole-module emitter does (#3126, N5 phase 2 parts 3 to 5).
- Mutation controls on x86_64, aarch64 and riscv64 seed a secret after allocation, where only the physical walk can see it, into a late branch, a late address through the reload scratch of a spilled secret (and, on riscv64, a relaxed jump trampoline), and a late multiply (#3126, N5 phase 2 parts 3 to 5).
- `tag Name: u8 { ... }` declares a discriminated value with an explicit `u8`, `u16`, `u32` or `u64` discriminator, where a case has one typed payload or none (Mach v5, #3218, #3219).
- `Type.case{payload}` and `Type.case{}` are the only construction forms for tagged values (Mach v5, #3218, #3219).
- `sel place.case` performs the case test, reading only the discriminator (Mach v5, #3218, #3219).
- Payload places `place.case` are legal only under a lexical guard: a chain arm whose condition is exactly `sel P.c`, the rest of a block after a chain whose every arm exits, and the right operand of `&&` after a `sel` (Mach v5, #3218, #3219).
- Whole-value assignment to a guarded place is refused (Mach v5, #3218, #3219).
- The debug profile checks the discriminator at every guarded access and traps on a mismatch, while the release profile emits no check, and both profiles accept and reject the same programs (Mach v5, #3218, #3219).
- Tag layout puts the discriminator at offset zero and every payload at one common offset, with `#[packed]` and `#[align(N)]` applying (Mach v5, #3218, #3219).
- Reflection functions `$is_tag`, `$cases` (walked with `$each`, with `sel v.[c]`, `v.[c]` and `T.[c]{}` through a descriptor) and `$discriminant_of` reflect a tag, while `$size_of`, `$align_of` and `$offset_of` answer from the checked layout (Mach v5, #3218, #3219).
- Representation-changing casts that contain a tag are refused (Mach v5, #3218, #3219).
- Tags are carried by value through every native convention, through SPIR-V as a per-case composite, and by the editor type, resolve and recovery products (Mach v5, #3218, #3219).
- The canonical `res`, `opt` and `err` are std tags declared by std 2.0.0, the compiler has no knowledge of their names, and a module may declare its own (#3226, mach-std#617).
- The test corpus gains a `tag` group of nine cases with C references (Mach v5, #3218, #3219).
- `#[deprecated]` and `#[deprecated("msg")]` are accepted on `fun`, `ext fun`, `rec`, `uni`, `tag`, `def`, `val`, `var`, `use`, `fwd` and on a tag case (#3129).
- Every use of a deprecated declaration from another source module warns once with the message, while the declaring module is silent (#3129).
- Deprecation notices follow re-exports and are owned by the forwarding declaration (#3129).
- `mach build --cache` and `mach test --cache` reuse object images across compiler processes from `.mach-cache` under the output directory, keyed on the running compiler content, the build configuration, the whole active source graph, dependency identity, embedded bytes and executed build steps, with bounded storage and atomic publication (#3221).
- Object caching is off by default in this phase (#3221).
- `--no-cache` forces a genuinely uncached build with no build-step reuse (#3221).
- Every linked image carries a build id derived from its own content: an ELF `.note.gnu.build-id` note under `PT_NOTE` holding the SHA-256 of the loaded image (so `-g` leaves it unchanged), an `LC_UUID` in every Mach-O executable and a `.buildid` CodeView record in every PE image, both the first sixteen bytes of the content hash shaped as a version 4 uuid (#3221).
- The object cache identifies the running compiler by that content build id read from its own mapped headers at startup, and hashes the executable only when it carries none (#3221).
- Every Mach-O executable now writes the content-derived `LC_UUID`, which was previously written only under `--pie` and derived from the artifact name (#3221).
- The object cache asks the store before lowering: a module whose object it holds skips lower, optimize and codegen (#3221).
- Object cache entries carry the module scalarization count and test declarations so a cached test build lists the same tests (#3221).
- A warm cache hit builds a 42-module project in about 175 ms against 460 ms uncached (#3221).
- Cache paths are keyed canonically, so `mach build .` and `mach build /abs/project` share entries unless `-g` puts the spelling into the line tables (#3221).
- Cache eviction removes the least recently published entries first and never evicts an entry the current build restored or published (#3221).
- The linked artifact is not cached by the object cache (#3221).
- The object cache stays opt-in: an edit misses the whole cell, so a default-on cache would pay publication overhead on every edit and hit only on unchanged rebuilds (#3221).
- `mach check <path>` runs load, resolve and sema over the source reachable from the artifacts `mach build` would select, through the same driver, queries and phase outcomes (#3224).
- `mach check` exits with the frontend classification: 0 accepted, 1 rejected or user error, 2 internal, 3 environment (#3224).
- In `mach check`, no step runs, and nothing is lowered, generated, linked or written (#3224).
- A generated or embedded input that does not exist yet is reported by `mach check` as missing rather than produced (#3224).
- `mach build <path> --plan` prints the effective build through the normal planner and exits, replacing `--explain` (#3223).
- The printed plan reports per cell the project, target, profile, artifact, entry, output paths, dependency and project prerequisite steps in execution order, artifact requirements, and manifest, dependency-export and command-line link requirements (#3223).
- The plan is configured against the realized dependency closure the way a build is, so an unrealized dependency, an invalid dependency manifest or a dependency cycle is reported with the build diagnostic (#3223).
- Build planning fetches, generates, compiles, links and writes nothing (#3223).
- A cell with prerequisites reports its generated inputs as unresolved during `--plan` execution (#3223).
- `{artifact.suffix}` in an artifact `out` expands to the conventional filename suffix for the artifact kind on the selected target (`.exe`/`.lib`/`.dll` on Windows, `.a`/`.so` on Linux, `.a`/`.dylib` on Darwin, `.spv` for a SPIR-V module), so one artifact names its output on every target while its identity and `$bin.name` stay the table key (#3222).
- Literal paths in artifact `out` stay literal without expansion (#3222).
- Output collisions are checked after suffix expansion among the artifacts selected for a target (#3222).
- Library forms that an object format lacks are refused (#3222).
- `mach init` writes one artifact using `{artifact.suffix}` instead of a per-extension split (#3222).
- Manifest `isa` accepts a canonical RISC-V extension string (`rv32imc`, `rv64imafd`, `rv64gc`) over the retained I, M, A, F, D, C, Zicsr and Zifencei vocabulary (#3127).
- RISC-V `isa` selection declares the machine multiply and float facts, bounds the instructions the compiler and named inline assembly may emit, and is written into the object `Tag_RISCV_arch` attribute (#3127).
- An unknown RISC-V extension, another version, a noncanonical string or the E base is refused rather than rounded up to the default machine (#3127).
- `test/memory.py` measures compiler peak resident memory and wall time over a cold self-build and three synthetic workload families (many modules, one dense module, a large by-value aggregate) at both profiles and two worker counts, checking every generated executable output and the worker-count image identity (#2299).
- With a control compiler, `test/memory.py` alternates executions over identical inputs (#2299).
- The `compiler memory` workflow runs `test/memory.py` on demand, never on the PR lane (#2299).
- Historical measurements from 2026-09-06 replaced by `test/memory.py` are preserved on PR #3262 (#2299).
- `test/memory.py` runs every cell uncached, cache-cold (publishing) and cache-warm, requiring a warm build to restore every module so OS file-cache warmth never counts as reuse (#2299).
- `test/memory.py` holds the compiler under test to a peak-memory ceiling per workload and profile derived from measured curves recorded on PR #3302, and fails above it (#2299).
- Workload child processes run with transparent huge pages disabled and the sampler tracks swap-out to eliminate run-to-run variation that caused a deterministic serial build to read anywhere between 1542 and 1997 MiB (#2299).
- Host transparent huge page mode, load average and available memory are recorded beside every benchmarked process (#2299).
- A control compiler that cannot build the checkout takes `--control-checkout` for its own tree (#2299).
- The self-build memory benchmark runs both serially and at the host CPU count (#2299).
- PR #3302 records final peak-memory and time curves for many-module, dense-function, large-aggregate, blocks and self-build workloads on dev, uncached and cached, serial and parallel, at both profiles, against the 4.30.0 seed and preserved 2026-09-06 curves (#2299, #3221).
- PR #3302 records object cache storage and resident bounds measured past the 512 MiB store limit alongside the four re-run scratch-ownership mutation anchors (#2299, #3221).
- Growth of the debug self-build since 4.30.0 is attributed to #3247 plus two quadratic cliffs (dense liveness sets and the verifier predecessor check in one large function, and DWARF emission in one module of many functions) reported with their causes in PR #3302 (#2299, #3221).
- Every RISC-V selection refusal names what it refused: the offending letter or token and the selection string for an unknown extension, a noncanonical or duplicated order, an unsupported version, the E base and a trailing separator (#3127).
- A RISC-V selection refusal names the missing F or D extension when a calling convention needs float registers (#3127).
- Using a floating-point type on a RISC-V selection without F is refused with a diagnostic naming the missing extension, not only the selection (#3127).
- Each ISA with a vector unit declares every retained (operation, lane kind, lane width) cell as a packed instruction or the documented scalar expansion, and registration refuses a catalog that leaves a cell undeclared (#3120).
- A vector operator whose lane shape the catalog does not name is refused with a diagnostic naming the operation, shape, function and target in every `simd` mode, and is never scalarized silently (#3120).
- `test/vecrows` probes every declared vector row on x86_64, aarch64 and riscv64 against the external decoder and execution (#3120).
- `test/doc-examples.py` compiles every language-reference example that carries an expectation (`accept`, `reject`, `warn`, `run`, `test`) against the compiler under test (#3131).
- `test/doc-agreement.py` holds `doc/language/manifest.md`, the `mach init` scaffolds and the grammar keyword list to the manifest parser, the scaffolds and the token table (#3131).

### Changed

- `test/run.sh` is the one test driver, in plain shell: it loops the codegen cases over the targets, builds, decodes with `llvm-objdump`, diffs against the goldens, and compares O0 and O2 execution with the C reference; `--link` runs the link cases, `--dwarf` the `-g` builds through `llvm-dwarfdump --verify`, `--qemu` the foreign linux targets, `--bless` writes instead of diffing (#3316).
- The vector rows are ordinary cases under `test/cases/vec/rows_*`, one `#[noinline]` probe per operation, signedness and predicate of each lane width, folded through the corpus checksum and witnessed by the golden (#3316).
- A link case is checked by its own `check.sh` or a shared reader under `test/link/check/`, and declares the checkout's `dep/std` as a path dependency (#3316).
- CI is two workflows: `ci.yml` proves the primary hosts on every pull request (fixpoint, unit suite in both profiles, formatter, cross-compiles, every golden, the host differential) and runs qemu, spirv, riscv32, the link legs, dwarf and darwin on a push to main or by `workflow_dispatch`; `cd.yml` builds and publishes a tag (#3316).
- `mach info` prints the version and the host target this binary resolves for the machine it runs on (`host:`, `isa:`, `os:`, `abi:`, `object:`), every value taken from `target.resolve` over the host request, and the four registry capability lines are dropped; `mach info targets` prints every supported target as one full `(os, isa, abi, object)` tuple per line, `name` then `key=value` pairs, whitespace-aligned, one line per cell `tuple_capability` accepts in registry order, with a RISC-V row judged on and spelled as the selection its registered name resolves to (#3320).
- An operating system declares the calling conventions it accepts per instruction set (`OsVTable.accepted_abis`, native first; `freestanding` declares itself unconstrained), replacing the single `native_abi`: `linux`/`darwin` with `win64` and `windows` with `sysv64` are refused at composition with `operating system '<os>' accepts calling convention '<abi>' on instruction set '<isa>', not '<abi>'` (tuple code `os_abi`, naming the whole set when it has several members), `linux` keeps `lp64d`, `lp64` and `lp64f` on `riscv64`, and `freestanding` keeps every convention the instruction set covers (#3320).
- `doc/` holds the language reference under `doc/language/` (the manifest reference moved there as `doc/language/manifest.md`, since `mach.toml` is part of the language) and the `mach doc` output; `doc/cli.md` (`mach --help` and `mach help <command>` are the command-line reference), `doc/distribution.md`, `doc/migration-v5.md`, `doc/tooling/` and `doc/design/` are removed, the design records to git history and the agent-report archive (#3112).
- CONTRIBUTING is rewritten for the 5.0 tree with the `type(#N): description` commit format, and README is refreshed with the 5.0 facts (#3112).
- A declared `subsystem`, from `--subsystem` or an artifact `subsystem` key, is refused as unsupported on a target whose image format has no such field (ELF, Mach-O, flat image), naming the declaration, target and format rather than being accepted and unread (#3124).
- An omitted subsystem key remains the console default everywhere (#3124).
- An artifact that needs the subsystem key on Windows and also targets a Linux or Darwin cell must declare one artifact per format (#3124).
- Every dispatch over a closed catalog is now a total lookup, returning `opt` from a name helper or caller-matched default (#3124).
- Type spelling parsing passes and MIR operand lowering carry `Result` to their callers instead of panicking on unhandled catalog entries (#3124).
- Catalog completeness is recorded by partition tests naming every member, and the `catalog-defaults` census in `test/census.sh` covers every catalog under `src/` with an empty exception list (#3124).
- The target registry is one heap-owned immutable object created by `Session` through `target.registry_new` over its own allocator, held by pointer and released once during `dnit` (#2212).
- Parallel codegen worker session copies borrow the target registry pointer instead of aliasing an inline registry (#2212).
- The target registry is published once by `register_all` and released terminally by `registry_dnit`, after which `register_all` and `resolve` are refused (#2212).
- A resolved target records the registry it was resolved against, and `isel`, the encoder, `codegen_unit` and every link entry refuse a target whose registry has been released as a typed error rather than following a dead vtable (#2212).
- A fail-at-N probe walk over build, publish, resolve and release proves the target registry releases everything at every refusal ordinal (#2212).
- MIR register identities `mir.VRegId` and `mir.PRegId` are nominal single-field records rather than `def` aliases, preventing virtual and physical registers from being interchanged and requiring explicit unwrapping to index tables (#2212).
- `MIR_PREG_NIL` joins `MIR_VREG_NIL` so physical slots never borrow the virtual sentinel (#2212).
- Nominal register wrappers thread through `MirOperand`, `MirVReg.assigned`, `MirInstr.declassified`, `MirAbiInput.reg`, `abi.ParamSlot.reg`, `ParamPiece.reg`, lowering contexts, register allocation and ISA translations, with `mir.preg_regid` as the conversion back to an ISA regid (#2212).
- A memory operand index is a tag (`none`, `vreg`, `preg`) read under a `sel` guard in place of `index` plus `index_is_preg` (#2212).
- Emitted machine code bytes are unchanged on every target (#2212).
- The compiler builds against std 2.0 (std dev `e204cb81f`) and CI bootstraps it through the v5 migration stage (mach `2a2918b23` with std 1.0.1) after the audited 4.30 fixpoint (#3226, lane C1).
- The language layer `fail.Fail` is `tag Fail: u8 { reported, message: str }` (#3226, lane C1).
- The driver `outcome.Fail` is `tag Fail: u8 { reported, user: str, internal: str, environment: str }` (#3226, lane C1).
- Phase statuses carry internal diagnostic text on their `PhaseKind` case (#3226, lane C1).
- Closed-catalog faults and build events (`unit`, `note`, `fail`, `diagnostics`) are represented as tags (#3226, lane C1).
- Every `record_*` method on a build outcome answers `err[allocator.Error]`, and `record_diagnostics` answers `err[outcome.Fail]` (#3226, lane C1).
- `mach.lang.alloc` serves as the compiler allocation layer (#3226, lane C1).
- Every std consumer not yet migrated compiles through `mach.lang.legacy` facades presenting the 1.x shape over 2.0 implementations (#3226, lane C1).
- Migration lanes C2 to C4 remove `mach.lang.legacy` facade imports as consumers migrate, and C5 deletes the directory (#3226, lane C1).
- Subprocess supervisors record cancellation reasons using `subprocess.Request` kinds with 1.x codes, directory scans use std directory cursors, and event sources and writer sinks report typed outcomes (#3226, lane C1).
- A reported failure carries no message instead of a nil one (#3226, lane C1).
- Every build of a module containing an `#[oblivious]` function records an instruction notification for each emitted machine instruction on x86_64, aarch64 and riscv64 without rendering assembly text (#3126, N5 phase 2 parts 1 and 2).
- Each instruction notification names the originating MIR instruction, and register operands preserve their pre-allocation virtual registers so validators can inspect secret registers and frame slots at every instruction (#3126, N5 phase 2 parts 1 and 2).
- AArch64 adds a machine-opcode space shared between its assembly printer and inline-asm grammar (#3126, N5 phase 2 parts 1 and 2).
- Emitted machine code bytes are unchanged, with cost limited to one notification record per instruction in oblivious modules and zero overhead elsewhere (#3126, N5 phase 2 parts 1 and 2).
- ELF, COFF and Mach-O writers size and serialize every file from one checked plan, placing each region once with alignment, offset and extent checked through shared layout primitives (#3113).
- Sections, tables and addresses that would overflow, misalign or exceed format field widths are refused before any buffer is allocated (#3113).
- Serialized regions whose written bytes do not end on their planned extent refuse publication instead of shipping (#3113).
- Section identity in object records, deferred relocations and format writers uses nominal `SectionId`, preventing implicit use as symbols, segments or table indices (#3113).
- Valid output remains byte-identical, including RV32 static and relocatable images (#3113).
- Identifiers named `sel` across the codebase are renamed ahead of introducing `sel` as a v5 keyword (#3219).
- Root project manifests must declare at least one `[profile.<name>]` table (#3222).
- Every declared profile in root and dependency manifests must state `opt`, `debug`, `simd`, `vectorize` and `float_reassoc` (#3222).
- Built-in `debug` and `release` profiles are synthesized only for dependencies that declare no profiles (#3222).
- `mach init` writes both `debug` and `release` profiles in full, with `debug` marked `default = true` (#3222).
- Artifact and step requirements are category-qualified, with `need` naming `step.<name>`, `artifact.<name>`, or category globs such as `artifact.shader-*` (#3222).
- Steps and artifacts may share identical names (#3222).
- Bare requirement entries, entries matching nothing in their category, self-requirements, artifacts named as requirements by steps, and step cycles are reported as manifest parse errors (#3222).
- A bare `use <id>` dependency import binds the entry shared by its library artifacts marked `default = true` (#3222).
- Multiple default library artifacts may share an entry, `bin` artifacts never publish one, and full-path imports need no default (#3222).
- `mach init --lib` marks its single `static` artifact `default = true` so the scaffolded library provides the defaulted public entry bound by bare `use <id>` imports, leaving the rest of the scaffold unchanged (#3226).
- Vector operations require an explicit target capability row, with each ISA declaring supported (operation, lane kind, lane width) rows positively (#3120).
- Missing or malformed vector operations and lane shapes no longer default to packed instruction support (#3120).
- `riscv32` defaults to documented `rv32imac`, accepting `ilp32` and refusing `ilp32f` and `ilp32d` conventions (#3127).
- Hardware float on RV32 requires explicitly configuring `rv32imafdc` (#3127).
- Linking refuses RISC-V objects whose attributes or header flags require extensions absent from the selected target (#3127).
- Mach RISC-V object attributes declare `zicsr` and `zifencei` alongside selected single-letter extensions (#3127).
- Every dependency action selects its project with `mach dep <action> <path>`, using `.` for the current project.
- Dependency names follow the project path argument, and missing or extra operands are refused.
- `mach dep pull` retains existing local copies while `mach dep update` refreshes them.
- Dependency commands preserve repository Git history.
- Query products validate their inputs transitively before reuse, own their diagnostics, and release replaced or failed candidates through their finalizers (#3220).
- Equal recomputed dependencies keep their revision, while changed diagnostics with equal bytes stay observable (#3220).
- External revisions and target changes invalidate dependent queries, ensuring a failed dependency never leaves a stale successful product (#3220).
- Importers depend on a dependency public surface, allowing body-only edits to reuse cached typed results (#3220).
- Builds decode each origin module typed surface once per surface being built (#2299).
- Resolution results are remapped once per operation (#2299).
- Semantic analysis and lowering computations acquire origin definitions once per phase (#2299).
- Record and union field graphs are verified once per type projection (#2299).
- Performance log and benchmark results showing sema dropping from 212 ms to 75 ms and lower from 261 ms to 117 ms on a 43-module artifact are recorded on PR #3252 (#2299).
- Editor analysis returns an owned diagnostic and source snapshot with explicit phase and target selection (#2999).
- Raw query products enforce checked serial-view lifetimes in editor sessions (#2999).
- Closing a buffer retires its overlay, source payload, and cached dependents while retaining its `FileId` (#2999).
- Buffer slots are reused, and checked editor teardown preserves resource ownership on preparation failures (#2999).

### Fixed

- The windows-x86_64 target reserves a 16 MiB stack, so the parser's 2048-level nesting bound (8.2 MiB of win64 release frames) is answered with a diagnostic instead of `STATUS_STACK_OVERFLOW`, and the release-profile unit suite runs on windows in CI again (#3325).
- `mach fmt` and `mach init` keep the transaction layer's lock sentinel, claims directory and backup container under `out/.mach-txn/<relative path>` instead of beside the sources they rewrite, so a formatted tree gains no `.mach-txn-lock` or `.machtxn.*` entries (#3310).
- `mach fmt --check` locks nothing and creates no control home, and `mach init` into an absent destination locks through an ephemeral home under the temporary directory so the parent directory receives no sentinel (#3310).
- `.gitignore` covers `.mach-txn-lock` and `.machtxn.*` against a pre-fix formatter (#3310).
- `mach doc` publishes each page through the project's control home, so `doc/` and every directory under it gains no `.mach-txn-lock`, claims directory or backup; an `--out` outside the project is rooted as before (#3310).
- `mach doc` documents only the root project's modules: a dependency's pages and index rows are no longer generated into the consumer's tree (#3321).
- A narrow integer divide or remainder is widened to the target's declared ALU floor rather than a fixed 32 bits, so the spirv target divides 8-bit and 16-bit lanes at their own width and the quotient keeps the lane type; `vec/rows_i8` and `vec/rows_i16` leave `test/golden/spirv/SKIPS` and carry the column (#3318).
- `mach doc` writes under `doc/` rather than `doc/api/`: the index is `doc/README.md` and each page is `doc/<module path>.md`; `--out <dir>` is unchanged (#3321).
- The dependency conflict diagnostic's example `[dep.<id>]` table escapes its `git`, `ref` and `path` values as the manifest writer does, so a host path with backslashes reparses as written (#3317).
- Four unit tests that encoded an x86_64-linux host (a two-target union fixture with no default, an absolute out probed through a host-invalid joined path, and a fixture path written into a scaffolded `mach.toml` unescaped) are host-independent, and the aarch64-linux and x86_64-windows test legs pass again (#3317).
- Test return values are constrained to a status in `0..255` across test protocols, preventing return codes of 256 or multiples of 256 from being masked as passing exit status 0 on Linux and Darwin (#3241).
- A literal-shaped `ret` outside `0..255` in a test body is a compile error at the `ret` naming the value, such as `test result 256 is outside the status range 0..255` (#3241).
- The test dispatcher folds runtime results outside `0..255` to `255` before exiting, ensuring failure reporting with identical status across every host (#3241).
- In-tree tests that previously accumulated more than eight failure bits now return the ordinal of the first failing check (#3241).
- The test status range decision is recorded on PR #3297 (#3241).
- Comments sharing a line with code are no longer taken as the doc run of the declaration on the next line (#3225).
- Inline code comments never join with comments on following lines into a single doc run (#3225).
- `#[deprecated]` warnings on dotted type paths split by line comments containing dots use the trivia-skipping path reader to place the warning directly on the identifier at its own line and column rather than inside the comment with a span extending onto the next line (#3129, the #3229 obligation).
- AArch64 inline assembly parsing retags register-count forms of `lsl`, `lsr` and `asr` to the `lslv`/`lsrv`/`asrv` variable-shift class instead of parsing them under the immediate-shift row (#3126).
- Constant-time validation classes AArch64 register-count shifts as variable shifts rather than assuming they require no trust, without changing verdicts on current targets (#3126).
- Release builds inline qualifying small helpers and `#[inline]` functions across module boundaries, acquiring bodies into importer-owned lowering storage and expanding them in place (#3110).
- Lowered dependency modules yield a `Q_INLINE_BODIES` product containing qualifying bodies under the size threshold that are not recursive, `noinline`, `scalar` or naked (#3110).
- Cross-module inlining emits no copy, leaves remaining calls and taken addresses naming the provider symbol, preserves assembly payloads, effect flags, secrecy and debug metadata, and charges growth in live instructions and owned bytes (#3110).
- `#[inline]` functions are no longer monomorphized into importing modules and are no longer part of the lowered module surface (#3110).
- Provider body edits reach importers through `Q_INLINE_BODIES`, halting invalidation propagation when extracted inline bodies are unchanged (#3110).
- An `#[oblivious]` function body is expanded only into an `#[oblivious]` caller so its instructions never leave a constant-time validated function (#3110).
- System V x86-64 argument and return classification treats padding-only eightbytes in aggregates as NO_CLASS so empty eightbytes consume no register, matching GCC and Clang (#3263).
- Over-aligned aggregates such as `#[align(16)] rec { a: u8 }` pass and return only in populated registers, preventing C callees from reading subsequent arguments from wrong registers and preventing returned objects from copying leftover register garbage into tail padding (#3263).
- System V x86-64 argument stores zero every logical byte that no register piece delivers (#3263).
- The System V x86-64 eightbyte walk flags struct members and array elements positioned at unaligned offsets and classifies the aggregate as MEMORY class, passing it on the stack and returning via hidden pointer to match GCC and Clang (#3266).
- A `#[packed]` record whose fields happen to sit at naturally aligned offsets retains register classification under System V x86-64 (#3266).
- Packed record ABI classification on Win64 (passing non-power-of-two sizes by reference) and AAPCS64 (classifying records by size alone) remains unchanged (#3266).
- Secrecy provenance for by-value aggregates attaches to individual byte ranges rather than treating the aggregate home storage address as secret (#3263).
- Call arguments, returned values and parameters carry the union of the aggregate object secret byte ranges, and aggregate homes are never seeded secret (#3263).
- Aggregate transport runs with the object secrecy so that every carrier and caller copy is secret (#3263).
- Release profile scalar replacement taints each field slot from the typed accesses to that field rather than from the whole object, keeping a public field of a record with a secret field public in both profiles (#3263).
- Memory for table names collected while parsing `default = true` entries in `[target.*]` and `[profile.*]` tables is released after manifest parsing (#3222).
- Bracket syntax following an imported name resolves according to the imported declaration own kind (#3121).
- An imported value retains its subscript interpretation across dependency changes without requiring parse tree rewrites (#3121).
- Name resolution reports one phase row per build instead of re-reporting every module for each deferred comptime pass (#3231).
- Module resolution times accumulate across deferred comptime passes (#3231).
- Comptime evaluation distinguishes unknown internal tags from unsupported values.
- Comptime evaluation rejects comparisons of reflection descriptors that lack equality semantics.
- Native encoder failures preserve full opcode values and report owned diagnostics.
- Selected target instructions are validated within their own opcode domains.
- Unknown syntax, operator, IR operand, backend instruction, operand and register class tags report internal failures with their catalog name and numeric value.
- Verifier diagnostics own their text and propagate allocation failures without losing tag or source location information.
- Constant expressions evaluate nested scalar casts while preserving integer widths and signedness (#3122).
- A failed global initializer rejects compilation instead of publishing a zero value or caching a successful lowered product (#3122).
- Integer vector division `/` is supported end to end, with each lane following scalar division and preserving signedness (#3122).
- Vector division rejects secret operands during constant-time validation (#3122).
- Target architectures lacking packed integer divide instructions automatically scalarize vector division (#3122).
- Test listing stops immediately after collecting tests without generating or linking machine code or producing a test executable (#3230).
- Dotted import, re-export and type names resolve identically with spacing or comments around dots (#3229).
- Diagnostics on dotted paths retain original source spans when spacing or comments surround dots (#3229).
- Unresolved imports report diagnostics at their own source coordinates instead of emitting an unlocated message (#3229).
- Internal module load failures remain classified as internal errors instead of collapsing into user rejection diagnostics (#3229).
- Relocatable linking preserves native sections, symbols, imports, attributes and relocation relations across ELF, Mach-O and COFF (#3119).
- Final linking resolves absolute symbol definitions separately from image-relative symbols (#3119).
- Closed catalogs reject unknown members under one policy that names the catalog and member, distinguishing malformed input, a declared capability a target or format does not honor, and an impossible internal state (#3124).
- Build planning, driver setup and request hashing reject unknown request catalog values before use (#3124).
- Object images, cache entries and query surfaces refuse a section kind, relocation kind, constant kind or symbol kind outside its catalog as malformed input (#3124).
- A relocation kind that an image format lacks is reported as unsupported by that format, never as an internal failure (#3124).
- Section and relocation kinds are defined via descriptor tables that every format and the linker derive from, allowing new kinds to be added as rows rather than fallback defaults (#3124).
- An unknown constant-time operation class is refused instead of answering as needing no capability (#3124).
- The CLI, editor and x86-64 packed encoder return structured errors rather than panicking on a kind outside their catalog (#3124).
- An automated census keeps the default-picking site count for boundary-crossing catalogs at zero (#3124).
- Instruction selection preserves each register operand required register bank.
- Post-allocation verification independently rejects wrong-bank operands, including conversions, moves, and memory addresses.
- Memory promotion removes unreachable blocks before rewriting locals, preserving valid IR when an unconditional loop leaves a dead cleanup or return path.
- The COFF weak-body linker test publishes into private temporary directories, preventing contention with parallel publication tests and reporting the failing stage.
- Instruction-selection guards read the selected machine model.
- RV32 full-register conversions are recognized as copies and removed by register coalescing, including when RV32 and RV64 targets are selected in the same process.
- CI rebuilds its audited compiler from published 4.26.5 artifacts and source commits reachable from main after withdrawal of the 4.30.0 release.

### Removed

- The python corpus driver (`test/lib/`), `engines.conf`, `tools.lock`, `ci-legs.sh`, `ci-tools.sh`, `test-corpus.py`, `test/vecrows/`, `test/link/run.sh` and its `lib/`, `test/memory.py`, `test/census.sh` and `test/census/`, `doc-agreement.py`, `doc-examples.py`, `determinism.sh`, `test/checked-types/`, `version-vendor.sh`, the fuzz runner, `.github/scripts/`, and the `test-main`, `darwin-lane` and `compiler-memory` workflows (#3316).
- The `clobbers` field on `isa.Inst` is removed (#2212).
- Implicit instruction writes derive from `asm.Mnemonic.implicit` and opcode descriptors, eliminating zero-filled effects that read as having no clobbers for every instruction (#2212).
- The unreleased `try` grammar production from the withdrawn 2026-09-08 design is removed from the parser, restoring `try` as an ordinary identifier (#3131).
- Source programs using the withdrawn `try` syntax produce a parse error instead of an internal compiler failure (#3131).
- `doc/language/try.md` and all references to flow-sensitive proofs, compiler-known `res`/`opt`/`err` tags, and function-scope `def` declarations are removed from the language reference (#3131).
- The `:^` and `:^T` declassification spellings are removed in favor of `expr:>T` which always names its public result type (#3226, #3112).
- `:^` is no token: `x:^` and `x:^u32` lex as a colon followed by a caret and fail at the enclosing statement's terminator check (#3226, #3112, #3324).
- Declassifying an operand typed by a generic parameter defers target-type equality checks from the template to each concrete instance (#3226, #3112).
- The `$mach.abi.sysv` comptime reflection alias is removed; the ABI is spelled `$mach.abi.sysv64` and `sysv` is an unknown tag (#3226, #3112, #3324).
- Comptime path evaluation removes the diagnostic store previously maintained for `$mach.abi.sysv` deprecation warnings (#3226, #3112).
- Manifest keys `name`, `description` and `mach` under `[project]` are removed and are unknown keys in root and dependency manifests alike (#3226, #3112, #3324).
- Manifest keys `emit_ir` and `emit_asm` under `[profile.*]` are removed and are unknown keys in root and dependency manifests alike (#3226, #3112, #3324).
- The manifest parser no longer records deprecated keys and the driver emits no deprecation warnings for them (#3226, #3112).
- Comptime reflection properties `$project.name` and `$project.description` are removed and are unknown `$project.*` paths (#3226, #3112, #3128, #3324).
- A rejected rooted comptime path reports the path own error message at the path instead of falling through to generic errors on the root identifier (#3226, #3112, #3128).
- First-declared target, profile and artifact fallbacks are removed, prohibiting any selection by table order (#3226, #3112, #3222).
- Manifests declaring multiple targets without a host match, multiple profiles, or multiple matching artifacts with none marked `default = true` are refused when a command must select one (#3226, #3112, #3222).
- Selection refusal messages name the configuration axis, the required `default = true` key, and the selecting command-line flag (#3226, #3112, #3222).
- Internal build requests no longer carry a by-table-order selection bit (#3226, #3112, #3222).
- An `#[embed]` decorator whose resolved path escapes the project root is refused with an error rather than read with a warning, and the driver skips the path so files outside the project are never opened (#3226, #3112).
- The embed path containment check compares the project root and resolved file in a unified coordinate system, preventing false escape refusals when running `mach build .` with relative paths (#3226, #3112).
- Alias dependency keys are removed: a `[dep.<key>]` whose realized project declares a different id is refused by `pull`, `verify` and build commands, requiring the manifest key, directory under `dep/` and project id to match (#3226, #3112).
- Realized nested dependency directories `dep/<id>/dep/<x>/mach.toml` are refused with a diagnostic naming the directory to delete, while empty gitlink directories continue to pass (#3226, #3112).
- `mach.lock` is removed: a file of that name in the project root is an unrelated file no command reads; the committed gitlinks under `dep/` are the pins (#3226, #3112, #3324).
- The driver content-conflict diagnostic for two keys realizing one id is removed as unreachable with aliases gone, while selector clashes continue to be reported by `mach dep` (#3226, #3112).
- The implicit `lib.mach` entry for an artifact-less dependency is removed (#3226, #3112).
- A bare `use <id>` import of a dependency declaring no artifacts is refused because it has no public module, while full-path imports remain supported without artifacts (#3226, #3112).
- Support for the MOS 6502 target architecture is removed, deleting its instruction set (`target/isa/mos6502/`), ABI member, registry rows, freestanding OS row, `$mach.arch.mos6502` tag, the `target_unavailable` tuple capability, golden corpus column, and fuzz seed (#3226, #3112).
- A `[target.*]` manifest table naming `mos6502` as its `isa` or `abi` is refused as an unregistered name at target resolution (#3226, #3112, #3324).
- The architecture catalog is updated to version 2, reserving arch id 4 as `MOS6502_WITHDRAWN` (#3226, #3112).
- The width legalization pass driven by the MOS 6502 target is retained as shared infrastructure for targets such as riscv32 (#3226, #3112).
- The comptime manifest defines table, its binding step, and its slot in the build fingerprint are removed (#3131).
- Unrecognized `$mach.build.*` property paths are refused at the use site as unknown paths (#3131).
- The compiler no longer recognizes any pre-5.0 spelling by name: the migration diagnostics for `:^`, `$project.name`, `$project.description`, `$mach.abi.sysv`, the unread manifest keys, `mos6502`, `mach.lock`, backtick decorators, comptime attribute setters and C-style variadic `...` are deleted, and each form fails at its site with that site's ordinary diagnostic (#3324).
- `mach dep sync`, the alias of `mach dep pull`, is removed along with the `DepActionSpec.alias_of` slot; `sync` is an unknown dep action (#3324).
- The unused `classify` slot on `AbiVTable` and `abi.with_legacy_classifier` are removed (#3324, #3124).

## [4.30.0] - 2026-09-07

The transition release that becomes the seed for 5.0.0. Replacement language
and manifest forms ship alongside the legacy forms retained for migration
until 5.0.0. This is not a guarantee that every previously accepted project
still builds:
two CLI flags are removed, compiler and manifest checks reject invalid forms
that previously passed, and MOS 6502 is unavailable for ordinary builds.
The "Changed", "Fixed", and "Removed" sections describe those compatibility
limits, including the refusal to take addresses of temporaries.

### Added

#### Language

- `expr:>T` is the declassification form. It produces the same node as `expr:^T`, the target type is required, and every declassification diagnostic now names `:>T`. The `:^` and `:^T` forms remain accepted.
- A typed literal suffix is honored. `7u32` has type `u32`, inference reports the suffix type instead of the `i64` or `f64` default, a conflicting context is a type error with no implicit conversion, and the value is range-checked against the suffixed type with the negated bound checked under a unary minus. An `f32` suffix rounds at its width at compile time.
- `$each` iterates an imported constant array (#2157).

#### Manifest and dependencies

- The dependency model is a flat closure owned by the root project. Every member lands at `dep/<id>` one level deep as a git submodule, the committed gitlink is the pin, and the manifest key, the directory under `dep/`, and the project id are one name. A consumed dependency's own `dep/` is never initialized.
- A package declares only what it uses directly. Its dependencies' dependencies reach the root's `dep/` through closure computation. An identity reached through two chains with different selections stops the command and prints both chains and the root declaration that decides.
- `mach dep verify [<path>]` runs the build's dependency checks as a command without changing anything, and names a directory under `dep/` that is not in the closure.
- `mach dep add`, `mach dep remove`, and `mach dep update` validate before mutation and use native submodule operations. The manifest is published last. A later failure preserves completed Git state for inspection. `update` alone moves selectors. A failed clone exits 3.
- Dependency verification reads the index, not HEAD, so `mach init` followed by `mach build .` works with nothing committed. A project nested inside an unrelated repository realizes dependencies as plain clones and verifies against the checkout.
- A `path` dependency is copied into `dep/<id>` as ordinary files, never symlinked or automatically staged. Local path dependencies need no Git repository.
- `mach init` scaffolds on `std.runtime`, declares `[dep.std]` at `branch/main`, and realizes it as a submodule. `--no-deps` publishes the scaffold and prints the `mach dep pull` it skipped.
- `default = true` on `[target.*]`, `[profile.*]`, and `[artifact.*]` selects among several declarations. Selection never reads table order. Zero declared profiles get the built-in `debug` and `release`, and one declared profile selects itself.
- An artifact's `need` names build steps, other artifacts, or `*` globs over both. A required artifact is planned before its consumer, on the consumer's target when the requirement declares it and otherwise on every target the requirement names, and `{artifact.<id>.out}` expands to its output path relative to the project root, including inside `#[embed]`. A failed requirement fails its consumer by name.
- `env` on `[target.*]` names a consumer environment owned by the target's ISA. SPIR-V defines `vulkan1.0` through `vulkan1.3`, which fix the SPIR-V version word and cap the capability set.
- `timeout_seconds` on `[step.<name>]` bounds a build step. Its process group is terminated at the bound and the build fails naming the step.
- `[link.X]` gains `include = "always"` (the default) and `include = "referenced"`, so a dynamic library is named in the image only when a live import references it (#2800).
- Build steps resolve ordinary relative fields under their execution root and `{project.out}` fields under the consumer's output root, with escapes rejected. `MACH_TARGET_ISA`, `MACH_TARGET_OS`, and `MACH_TARGET_ABI` are set exactly once in every step process.

#### CLI

- `--timeout_seconds <n>` on `mach test` bounds each spawned test process and its process group independently. A timed-out test is its own reported kind, counted on the summary line and in the JSON summary, and the suite exits 1.
- `--timeout_seconds <n>` on `mach run` bounds the run. A terminated run exits 3.
- Every command is described once by a closed schema and parsed in one pass. Help renders exactly the schema the parser consumes.
- An environmental failure, such as a directory that could not be created or a clone that failed, is its own outcome with exit code 3, distinct from a rejected program and from a compiler defect.
- A diagnostic excerpt is windowed to 120 characters around the span, with 40 of context before it and `...` on each cut side. Column numbers are unchanged.
- `mach test` distinguishes an infrastructure failure (exit 2) from an ordinary test failure (exit 1).

#### Standard library

The pin moves from 0.28.1 to std 1.0.1, the audited transition dependency.

- 0.28.2: `Vector[T]` clears released storage metadata and survives repeated teardown.
- 0.31.0: libc-free linkage. An ordinary linux binary carries no `PT_INTERP` and no dynamic section, and the compiler adopts the normalized io error surface.
- 0.35.0: `std.filesystem.transaction`, contained directory operations on `Root`, process supervision against a deadline with group termination and a retried interrupted wait, an advisory whole-file lock, and the `std.allocator` fail-at-N testing allocator. The compiler's publication and subprocess layers moved onto them and `src/filesystem/` is gone.
- 0.35.1: every darwin `libSystem` import names its library.
- 0.35.2: the TOML reader bounds nesting at 64.
- 0.36.0: `R.Void` and `R.ok_void`, a success that carries nothing.
- 0.36.1: `R.void_of`, narrowing a result to `Void`.
- 0.37.0: the `transaction.prepare` producer returns `Result[Void, str]`. The `ok(false)` abort arm is gone and `err` is the only abort.
- 0.37.1: `root_remove_tree`, root-anchored recursive removal with a depth bound of 256.
- 0.37.2: the TOML inline-table conflict path frees its parsed value through a local binding instead of taking the address of a call result. A heap-owning string test covers the release.

- 1.0.0: explicit filesystem identity, cooperative publication ownership,
  Windows Unicode process/filesystem boundaries, extensible descriptor storage,
  and audited native resource lifetimes. This major establishes std's public
  API and Semantic Versioning policy. Its future v5 migration is std 2.0.0.

### Changed

- The unshipped initialization journal uses a single `.machinit.*` layout without protocol versioning.

#### Language

- `$mach.abi.sysv` resolves to `sysv64` with a deprecation warning naming the registry spelling.
- Run-time and compile-time conditions accept exactly `u8` with one as truth. Union builds resolve compile-time gates per target tuple with isolated bindings, and a cross-module reader of a tuple-gated constant is refused rather than handed a first-tuple value.
- Arithmetic and bitwise binary operators require both operands to share one type. Comparisons keep the mixed-width rule and shifts keep a free count width.
- A record or union declared volatile makes every access to its fields a volatile access, through any access shape.
- Omitted fields in a partial record or union literal zero-fill at run time, at compile time, and in constant data alike.
- Floating-point types are rejected at semantic analysis on a target whose machine model declares no float support, naming the type and the target.
- An exceptional integer division traps on `riscv64` and `riscv32` as it already did on `x86_64` and `aarch64`, instead of producing the ISA's defined result.

#### Manifest and dependencies

- `mach.lock` is neither read nor written. The committed gitlinks under `dep/` are the record.
- A `[dep.<key>]` whose key is not the realized project's id is accepted with a note naming the rename.
- The manifest is a closed schema at the document root too. An unknown top-level table is rejected as an unknown key inside `[project]` already was.
- Several targets, profiles, or artifacts with none marked `default = true` still select the first declared, with a deprecation warning.
- An `#[embed]` path that escapes the project root warns.
- `#[embed]` resolves through one resolver shared by every phase, and a templated argument resolves against the project root.
- Manifest-controlled paths, including outputs, artifact outputs, local links, step paths, and `-o`, must be canonical project-relative descendants, checked again after template substitution.
- Dependency, target, artifact, profile, and link names share one portable identifier grammar.
- Build steps and test children are process-group leaders, so their descendants die with them.
- `mach dep add` and `mach dep remove` preserve everything in the manifest they did not deliberately change and refuse an ambiguous edit.

#### CLI

- `mach clean` enumerates every declared target, profile, and artifact through the build planner's own resolution. A template beginning with a dynamic component used to clean nothing.
- `mach clean` and `mach dep` remove through a root capability that refuses a path escaping the project root or reached through a symlink.
- `mach run` honors `-o`, and rejects the build-only options it used to accept and ignore, naming the first offending token.
- `mach test` rejects `--emit`, and `--quiet` suppresses the build banner for `build` and `test`.
- `mach dep sync` is a deprecated alias of `mach dep pull`.
- `mach init` into an existing project root replaces only the files it owns, recoverably.
- Executable resolution accepts a searched candidate only when it is executable and expands windows extensions.
- `-g` on a target without a debug model fails the artifact instead of emitting none.
- The build fingerprint covers the whole target tuple, including object format, debug model, stack reserve and commit, and the step environment, and closed-catalog fingerprints carry versioned framing. Caches from earlier releases are invalidated once.

#### Compiler

- The parser bounds recursive descent at 2048 levels and refuses deeper input with a diagnostic naming the limit, instead of exhausting the stack.
- `name[` as a generic argument list or an index expression is decided by parsing each reading once and keeping the winner, so a nested chain costs its square instead of two to its power. Diagnostics are byte-identical.
- Fourteen untrusted boundaries have fuzz corpora replayed by the ordinary suite in both profiles: the lexer, the parser, the manifest, inline assembly, relocation application, RISC-V attributes, the IR verifier, MIR validation, DWARF input, the SPIR-V carrier, and the ELF, COFF, Mach-O, and archive readers.
- Compile-time gates have one evaluator with a typed verdict. An undecided gate terminates with a located error naming the constant it waits on, a gate whose constant is declared later in the module is decided on retry, and a stalled fixpoint no longer prints an unlocated sentence.
- A statement-scope gate whose condition cannot be evaluated reports a diagnostic instead of selecting the inactive arm.
- Failures below the driver carry a closed kind instead of message text. Compile-time evaluation fails with a kind, lowering and query failures carry reported-or-message, and no consumer branches on an error string.
- Every compiler-controlled output is published through `std.filesystem.transaction`: object files, archives, executables, IR and asm artifacts, step stamps, manifests edited by `mach dep`, `mach doc` pages, and scaffolds. A failed or partial write leaves the previous file byte-identical.
- Load and phase results, module-slot registration, and layout field tables publish whole or not at all.
- One configuration reaches execution. A manifest edited between planning and execution is refused rather than mixed.
- The test link runs through the query engine, keyed on the selected test set.
- IR structural verification runs between every stage in every build.
- One closed IR operation descriptor per opcode owns operand roles, effects, constant-time class, and lowering route, and every opcode-property consumer reads it. Inert on generated code.
- Emission order is an explicit product, and blocks ending in the target's trap form are placed last.
- Diagnostics are built and committed atomically into an immutable store, and the renderer prints fixes.
- Register allocator output is verified before frame planning.

#### Targets

- The MOS 6502 target is withdrawn from ordinary build planning. Selecting it returns an unavailable code.
- Linux operating-system policy, the dynamic interpreter and multiarch directories, is declared per architecture.
- Every target component registry derives from one descriptor table, and the SPIR-V calling convention has a catalog id.
- The `$mach` target namespaces enumerate the registries, so every registered name resolves and no unregistered name does.

### Fixed

- Path-only dependency verification leaves its unused Git inspector empty, so cleanup never attempts to free a static string.

- Patch x86-64 ELF imported-address GOT references through the existing relocation backend, preserving displacement addends and field-width overflow checks.

- Run expected-trap child programs inside their private fixture directories and remove those directories afterward, keeping QEMU core dumps out of the checkout (#3132).


- Allocate ELF imported-address slots by actual use, including functions also called through the PLT. Preserve unique dynamic symbols and emit RISC-V pointer relocations with the ABI-defined type.

- Isolate publication test outputs in private directories so concurrent linker and object-writer fixtures do not contend for one temporary-directory lock.


- Resolve RISC-V GOT high/low relocation pairs through pointer-width GOT slots, preserving the high relocation target for both RV32 and RV64.

- Separate aggregate object sizes from ABI register widths. Copy partial pieces through initialized owned carriers, bound split stack tails to their logical bytes, and prepare all return carriers before assigning registers.


- Retain files while hashing and reject replacement paths or changed file metadata before publishing their digests.

- Inventory local dependency sources before copying, exclude a destination inside an ancestor source, and refuse stale destination entries before writing. Pull missing path dependencies without requiring or staging a Git index.

- Pair compiler output, initialization and cleanup with the std filesystem ownership API. Reserve build destinations before workers start and retain directory ownership through publication and recovery.
- Only `mach init` requests repository creation, with `--no-git` to opt out. Dependency commands preserve project history and unrelated staged work, use native submodule operations, and retain checkouts unless removal explicitly requests `--purge`.
- Anchor absolute initialization paths beneath their native existing parent and keep staging and recovery bound to the held directory.

- Bound common aggregate snapshots by machine-width pieces and avoid redundant alignment branches on targets with explicit ordinary-memory unaligned access support.

- Calls prepare argument values and owned aggregate copies before filling physical argument registers, keeping bulk-copy scratch available and preserving direct, indirect, hidden-result and variadic placement (#3109).
- Native aggregate copies and zero initialization lower through bounded MIR loops. Copies preserve snapshot semantics for self and partial overlap, use exact byte extents, and retain secret-data markers without payload-dependent control flow (#3109).

- Aggregate reads capture their bytes when evaluated, preserving values across later argument effects, assignment destination evaluation and return cleanup (#3210).

- Reclaim vector scalarization maps and lane work after each function while retaining emitted operands in IR-owned storage.
- Loop-invariant motion and scalar replacement reclaim analysis and rewrite plans after each function or transformation round, while emitted IR operands retain module ownership (#2299).
- Optimization releases mem2reg, constant-folding, algebraic, common-subexpression and dead-code work tables after each function, and verifier scratch after each check, instead of retaining them in the lowered IR arena (#2299).

- Three Windows corpus disassemblies now reflect the verified vector carrier ABI, including direct eight-byte payloads and exact twelve-byte staging (#3199).
- Deferred gate and generic type probes keep their incomplete outcome, and identifiers already rejected by resolution retain their source error. Actual allocation failures and unvisited committed bindings remain internal errors (#3115, #3130).

- Manifests own one synthesized native target across repeated resolutions and release it on destruction. Early parse failures also release recorded deprecated keys (#3116).
- Mach-O executables describe embedded DWARF as file-only data with no memory protection and no relocation, allowing native dyld to load debug builds (#3202).
- Windows vector calls now use one explicit carrier per byte extent: integer bits at 2/4 bytes, `__m64` at 8 bytes, a 128-bit intrinsic at 16 bytes, and an exact-size byte aggregate otherwise. Direct calls, typed indirect calls, parameter capture and returns agree, including hidden result-pointer argument shifts and caller-owned aggregate copies (#3199).
- Keep the Windows stack-probe runtime fixtures at exact one-page and two-page frames in both build profiles by using explicitly volatile cold storage. The existing prologue-byte and recursion assertions remain unchanged.

- Reload a spilled read/modify/write destination before its first source use, preserving shared scratch identity and reusing the reload for repeated aliases (#3215).

- The frame-location link oracle checks every DWARF description sharing a machine range, preventing false failures for backed variables (#3197).
- Two union-loader fixtures exercise the selected native semantic projection while preserving all six target tuples, transitive reachability masks, and errors in unreachable foreign branches (#3193).
- Build steps normalize native output roots, snapshots, and declared staging paths before comparison, preserving contained Windows drive and UNC outputs. Absolute output templates retain their leading-marker requirement, and directory declarations use native component boundaries (#3195).
- Code generation releases each module's MIR, register-allocation, encoding and debug scratch after preserving its completed object image, instead of retaining scratch across the worker batch (#2299).

- Windows and Darwin corpus disassemblies now reflect the audited aggregate and vector ABI, scratch-register preservation, canonical boolean, trapping remainder, inline, vector-loop and Darwin x18 fixes. All 77 updates were independently decoded and reviewed against native C-reference results (#3179).

- Darwin CI installs the Homebrew LLVM formula selected by the committed oracle major, so a newer Homebrew stable release cannot break the pinned disassembly lane (#3181).

#### Language and frontend

- Embed containment checks preserve allocation and I/O failures as internal phase errors, release temporary paths, and pass canonical relative paths to the filesystem boundary on Windows (#3209).

- Oversized vector diagnostics allocate one owned message and preserve allocation failure instead of overwriting the first formatting result (#3204).

- Frontend phases carry explicit accepted, rejected and internal outcomes. Recoverable syntax errors retain their AST without claiming acceptance, and allocation failures in diagnostics, type interning and generic substitution remain internal even after a user error. Build classification no longer infers failure kinds from diagnostic counts (#3115, #3130).
- `?` on a temporary (a call result, literal, cast, operator result, array, record or vector literal, or a field or element of one) is refused, naming the operand kind. It used to compile to a pointer into dead stack.
- A whole record or array declassified with `:>T` or `:^T` reached the middle end as an aggregate strip and was refused.
- A `$if` whose condition short-circuited to true lost its width and was deferred forever, so every identifier in its body reported unbound.
- A module guarded by a declaration-free target gate was compiled for the selected target under `mach test` instead of being marked and skipped.
- The recursive-type and union-secrecy checks passed a module when their scratch allocation failed. Both fail closed, and the recursive walk's depth bound is 1024.
- Four secrecy and generic proofs answered "not secret" for a type they could not resolve.
- A secret parameter bound directly into inline assembly was marked public.
- The inline-assembly taint scanner ignored implicit operands, so a compare-and-exchange on a secret accumulator and the flags branch after it passed.
- Two modules each declaring a generic parameter as their first declaration collapsed onto one type, so a diagnostic named a parameter spelled in an unrelated file.
- A forwarded re-export resolved only when it appeared before its use, and a renamed re-export did not link.
- A generic specialization lost `#[scalar]` and `#[noinline]`.
- A generic call was queued for specialization before its arguments were checked.
- Eight parser defects: a bare carriage return did not end comments or literals, recovery ate a decorator, an unclosed decorator still attached, flat recovery ignored nesting, the strip operator accepted only identifiers, error spans ended past the consumed token, a directive absorbed an assignment, and the parser made no progress on an unexpected token.
- A fatal parse left the cursor in place, so every enclosing loop walked the rest of the file a token at a time.
- Bracket-ambiguity resolution overwrote the live tree, and a lost recoverable syntax error let a malformed module report success.
- An out-of-range literal on the right of a commutative operator compiled while the same literal on the left was rejected, `u64` maximum cast to double folded to minus one, a folded left shift went negative and dropped shifted-out bits, and a folded reinterpret cast did not reinterpret.
- A folded float truncation rounds at the destination width.
- Inline parameter substitution carries use-site secrecy, and the two remaining secrecy-blind primitive queries in sema and DWARF strip it.
- A `volatile`, `packed`, or `align` decorator whose registration failed was silently dropped.
- A module rejected while its diagnostic could not be stored was reported as accepted, and a diagnostic append's result was discarded at 31 sites.
- Phase failure classification read session-wide state, so one module's diagnostic made a later module's internal failure look already reported.
- The editor's resolve and analyze built an empty dependency set, so any file importing another module failed to resolve.
- Editor project lookup accepts both Windows path separators at source-directory boundaries and within the project prefix, so native and mixed-separator buffer paths retain their project dependencies (#3188).
- Implicit module discovery and glob matching descended hidden directories that never asked for them.
- Import-depth cost was superlinear: the query shard scanned every entry, closure scratch was re-zeroed per call, and dependencies were recorded twice.
- Generic instance and revalidation lookups were linear scans.

#### Middle end

- Floating remainder preserves negative zero when a negative exact multiple is reduced to zero, matching comptime evaluation at both float widths (#3164).
- The vectorizer could mutate the function and then decline, and its remainder guard hardcoded a signed compare over a wrapping bound.
- Loop versioning's disjointness check authorized the fast path on aliasing memory when a bound wrapped.
- A once-called callee whose address escapes was inlined as free, and a small callee could be duplicated without bound.
- Dead-code elimination dropped an integer division or remainder that can trap.
- A by-value copy of a volatile record is a volatile copy.
- Scalar replacement and the instruction cloner read a pointer after the append that relocated it.
- A recursive query request returned a blank entry as a completed value. Cycles are reported as a chain and dependency capture fails closed.

#### Backends

- x86_64: a fixed scratch register collided with an operand of an inline-assembly wide add, memory-destination shifts encoded register-direct, RSP was accepted as a SIB index, the SSE2 `i64x2` compare staged below RSP, realigned frames dropped callee-save records, and vector callee-save obligations were missed.
- x86_64: an out-of-range immediate or displacement was truncated instead of refused, and the `XCHG`, `XADD`, and `CMPXCHG` memory forms dropped their write-back.
- x86_64: a rejected port operand left a prefix byte in the output.
- aarch64: integer vector division emitted floating division, SP was accepted where only XZR encodes, mixed-width assembly operands were accepted, GOT page relocations were refused, and call and jump relocations were conflated.
- aarch64: a NEON lane index past the lane count aliased a different lane, and X18 reservation was wired behind a false guard.
- riscv: branch relaxation is bounded by a proven round count and releases its mark table on every path.
- riscv: an ISA attribute string's numbers wrapped, so an object declaring `rv4294967360` merged into an rv64 link, and an arch naming no extension was accepted.
- Constant-time validation classified an unknown opcode or an out-of-range register as public. Both are rejected, operand kinds fail closed against the catalog, and selected instruction forms carry their timing class.
- Cross-compiling to aarch64 or riscv64 linux baked in the x86_64 dynamic interpreter.
- An indirect call was never treated as possibly external, so a foreign callee's by-reference aggregate aliased the caller's local (#3063).
- The packed vector width read a constant instead of the machine model.
- Target-declared special registers were rejected as rewritten operands after allocation.
- SPIR-V: layout round-up reports overflow as unrepresentable.
- Debug info: an inline-site relocation table sized off a flat count overflowed the heap, a two-byte-pointer target wrote four-byte addresses, a base register above 31 clamped, and a nil register-mapping pointer was called.

#### Linker and object formats

- Three of four link-input classes accepted a file on its name alone. Every input is read and checked against the selected target's format and machine.
- Relocation traits were fail-open. The catalog is closed to the kinds application admits, and a producer refuses an unknown kind before queuing it.
- The archive symbol index was never parsed. It is read with every declared value validated.
- Counts and offsets in the COFF, Mach-O, and ELF readers, the linker, debug info, SPIR-V emission, encoding, frame layout, and the front-end pools are checked. A COFF relocation-count sum overflowed and wrote past its allocation, a Mach-O segment's section count walked past the buffer, and a grow loop spun forever at a wrapped capacity.
- Signed address arithmetic in relocation application refuses an unrepresentable value, and aarch64 scaled relocations check alignment and instruction form.
- RISC-V pc-relative `HI20`/`LO12` pairs are indexed by the encoder and carried into the object, so the linker no longer rederives them by scanning labels.
- Debug-string relocation remapping honors symbol offsets and plans referenced suffixes, and abbreviation dedup requires equal length and bytes.
- Two contributions claiming one output range are rejected naming both.
- An object writer's planned size and the bytes it writes must agree, and a short write is an error.
- `NEEDED` entries are emitted only for declared imports that a live relocation references.
- A link mode other than executable, relocatable, or shared is rejected, and a difference relocation's subtrahend is retained.
- Object images are validated at every publication boundary, and a parser that fails publishes nothing.

#### Driver and build

- Planner template lookups borrow successful artifact outputs, release diagnostic scratch, and preserve allocation failures (#3208).

- Initialization reports rollback and cleanup failures independently and retains its recovery journal until every required operation, including coordinator close, succeeds (#3174).
- `mach run` validates artifact execution through the native command boundary, allowing Windows executables while retaining Unix execute-permission and native image rejection (#3184).

- Native driver fixtures resolve host executables, compare complete native paths, select a genuinely foreign target and check both sides of target-gated orphan collection (#3176).

- Initialization stops on inventory path allocation failure instead of publishing a file above its intended nested destination (#3171).
- Initialization preserves Windows drive and UNC roots and converts native path components to canonical transaction-relative paths (#3169).
- Manifest dependency editing allocates escaped TOML strings at their exact owned size, so ordinary values release their full allocation (#3160).
- Build steps inherit the planner environment and apply declared overrides with host-correct name identity. Target variables remain authoritative, environment changes invalidate cached steps, and allocating failures release exact owned extents (#3146).
- CI's vendored-version and checked-type fixtures use contained source snapshots at the compiler's std pin, and release additivity builds use project-relative output paths (#3135).
- The worker-count determinism fixture exports its declared Linux entry symbol on every native host while retaining debug output and the one-versus-six-worker byte comparison (#3191).
- Tracked dependency symlinks resolve in canonical package-relative space on Windows, preserving contained chains while rejecting escapes and cycles (#3187).

- Root dependency overrides select the realization's source kind, URL and exact selector before verification, including when a transitive edge is visited first (#3138).
- Link fixture build steps preserve the harness-selected toolchain PATH, including CI's versioned LLVM directory and native Windows compiler paths (#3141).
- A required artifact planned under `mach test` was built as a test cell.
- `--quiet` on `mach build` was ignored.
- `BuildPlan` borrowed its request.
- `mach doc` selects the artifact the way `mach build` does, takes `--bin` and `--lib`, and renders the session's diagnostics, so the first-declared-artifact deprecation warning and program errors are shown. A project with several artifacts was refused even when only one supported the target, so the init scaffold and the compiler itself could not be documented.
- Two `[target.*]` tables marked `default = true` are refused when the manifest is read, naming each table. A host match used to hide the conflict.
- An artifact `link` entry naming no `[link.*]` table is a manifest error naming the artifact and the declared tables. It used to be skipped silently at link time.
- `[project].name`, `description` and `mach` and `[profile].emit_ir` and `emit_asm` are accepted with a deprecation warning naming the key, the table, and the 5.0.0 refusal, in root and dependency manifests alike, and are never read. A root manifest used to refuse them and a dependency's to discard them silently.
- `mach init <dir>` derives the default project id from the last component of the destination. An absolute or slash-terminated directory was rejected as an invalid id, and `mach init .` was rejected outright.
- The bare-import error for a dependency whose artifacts name different entries says so. It used to point at a manifest key that does not exist.
- An option a command does not accept is refused by name. `mach doc` used to parse and ignore `-o`, `--profile`, `-v` and every code-generation flag, and `mach run` did the same with `--lib`; help and the parser now read one acceptance mask per command and option.
- `mach doc --out` with an absolute path writes there. It used to be joined under the project root.
- `mach test` on a project with several artifacts and no `default = true` prints the first-declared-artifact deprecation warning. The selection carried no flag into the build, so the warning was recorded nowhere.
- A test build whose artifact selection fails, two artifacts marked `default = true` for instance, fails at planning with the manifest error. It was reported as an internal error, and the planner's requirement pass swallowed the selector's failure.
- `-O1` is refused on the same path as every other unknown option, with its removal message, by every command. Only `build` and `test` refused it, on raw argv.

### Removed

- `-O1`. It was identical to `-O2`. Selecting it is rejected with a message naming the two real levels.
- `--verify-ir`. IR verification is mandatory.

### Planned for 5.0.0

- The `:^` and `:^T` declassification forms are rejected with a migration diagnostic. Write `expr:>T`.
- An alias dependency key, a `[dep.<key>]` whose key is not the realized project id, and a nested realization are rejected with migration diagnostics.
- A `mach.lock` file is rejected with a migration diagnostic.
- `$mach.abi.sysv` is removed. Write `sysv64`.
- Several targets, profiles, or artifacts with none marked `default = true` are refused.
- `[project].name`, `description`, `mach` and `[profile.*].emit_ir`, `emit_asm` are refused.
- `$project.name` and `$project.description` are removed with those manifest keys (#3128).
- An artifact-less dependency no longer gets an implicit `lib.mach` entry. Declare an explicitly defaulted library artifact.
- An `#[embed]` path outside the project root is refused.
- The MOS 6502 target is deleted.
- `mach dep update` proposes SemVer selection among tagged releases within one major and above every tested floor.

## [4.26.5] - 2026-08-27

### Fixed

#### target(linux): dynamic ELF loader and shared inputs ignored the selected ISA (#3104)

Linux dynamic executables now record glibc's ISA-specific interpreter path for
x86_64, aarch64, and riscv64. ELF shared inputs are also checked against the
selected target's `e_machine`, so cross-links reject host-architecture libraries
instead of retaining their SONAME in an invalid target image.

## [4.26.4] - 2026-08-23

### Fixed

#### of(coff): probed prologues fell out of the unwind-info pattern, understating large-frame .xdata (#3096)

Found during the #3091 investigation: the PE writer synthesized each function's
`.pdata`/`.xdata` by pattern-matching prologue bytes, and it only knew the
small-frame shape `push rbp; mov rbp, rsp; sub rsp, imm`. A probed prologue -
any frame over one page, emitted as the `mov r11, total` page-walk - fell out
of the pattern after the push, so every such function's unwind record carried
a bare `UWOP_PUSH_NONVOL RBP`: no allocation, no save codes. Anything that
unwinds through such a frame - SEH dispatch, `RtlVirtualUnwind`-based stack
walks, debuggers without full symbols, profilers - recovered an RSP short by
the whole frame and read wrong non-volatile values. The #3091 field binary had
123 such frames. Realigned frames (an over-aligned local's `and rsp, -N`)
fared worse: no record at all.

The fix is the declared-over-derived shape the target axes already use: the
prologue's facts are known at emission, so the x64 encoder now records them -
the push, ONE allocation of the total (the probe walk is an implementation
detail of how RSP moved), the frame-pointer establishment for realigned
frames, and each callee-save offset - on a per-function record that rides the
object image through codegen re-homing and the link merge to the PE writer,
which builds `UNWIND_INFO` from the record. The byte-matcher is deleted: a
record-less function (frame-omitting leaf, `#[naked]`, foreign code covered by
its own `.pdata`) contributes no unwind data, never a pattern-matched guess.

The records also survive the disk object round-trip, which is not a corner: the
test dispatcher always links from written `.o` files and warm incremental links
do the same, so an in-memory-only record would silently vanish from exactly
those binaries. The COFF emitter serializes the records into a mach-private
`.mach.frames` section - name-keyed by function symbol, so the weak COMDAT
split cannot skew them - and the parser restores and strips it. Getting there
also surfaced that every object parser filled the caller's image field by
field, leaving fields it predates as heap garbage; a parsed object's garbage
`frame_count` summed to a terabyte-scale allocation that linux overcommit
absorbed and windows commit charging refused. Parsers now zero the whole image
at entry, closing that field-drop class for good.

A structural test cross-checks every emitted prologue shape's `.xdata` against
the prologue's own bytes, a round-trip unit test pins the `.o` seam (weak
function included), and a windows-gated runtime suite has `RtlVirtualUnwind`
itself recover a probed frame's caller exactly.

## [4.26.3] - 2026-08-23

### Fixed

#### link(pe): the default stack reserve was 1 MiB, an eighth of every other target (#3091)

A windows-x86_64 release build access-violated at a fixed call depth, in a
function that had already succeeded six times in the same run, while the same
code ran clean on linux. The reported hypothesis - missing stack probes - was
investigated and REFUTED: the win64 backend has emitted correct inline per-page
probes since v1.5.1, verified by disassembling the field binary itself (118
probe walks, every one page-ordered), and a swept-alignment runtime suite that
visits all 256 entry-RSP page residues in fresh stack territory now proves the
discipline on the native windows CI leg every run.

The consistent mechanism is plainer: PE images defaulted to the conventional
1 MiB `SizeOfStackReserve`, while linux and darwin main threads get 8 MiB. A
call path whose cumulative frames clear 1 MiB - wider win64 frames, plus
whatever a GPU driver spends on top - dies on windows and nowhere else, at a
depth, independent of the code executing: the field signature exactly. The
default is now 8 MiB on windows too. Reserve is address space, not committed
memory, so the change costs nothing at runtime; a target can still state its
own `stack_reserve` (#2990).

## [4.26.2] - 2026-08-23

### Fixed

#### ct: no assertion over a timing measurement remains, of any kind (#3092)

The smoke tests #3070 kept in place of the removed timing gate still asserted
that measured means were finite, positive, ordered numbers - billed as structural
and deterministic. Positivity was neither: `x86_64-darwin`'s monotonic clock
ticks in microseconds, the smoke batches ran below one tick, and an all-zero
class mean was a truthful reading of the instrument that failed the 4.26.2
release gate on scheduling luck - the exact failure mode #3070 exists to forbid.

The assertions are gone entirely, not recalibrated: the smoke tests now run the
harness and print its table, and can only fail if the harness itself crashes.
They remain the documented entry point for taking a real measurement (raise the
counts, read the table), per `doc/language/secrecy.md`.

#### dist: install.ps1 failed on Windows PowerShell 5.1 (#3086)

The windows install one-liner (`irm https://machlang.org/install.ps1 | iex`) died
with `Cannot find type [System.Net.Http.HttpClientHandler]` on the shell it is
most likely pasted into: the latest-tag probe built a `System.Net.Http.HttpClient`,
and that assembly is not loaded by default on Windows PowerShell 5.1, so the
installer only ever worked in PowerShell 7. The probe now uses `HttpWebRequest`,
which every PowerShell loads.

Three more 5.1 gaps closed in the same pass: TLS 1.2 is or'd into the protocol set
(github refuses older, and 5.1 can start without it), the banner color gates on
`SupportsVirtualTerminal` (5.1's console would print the escapes literally), and
the download passes `-UseBasicParsing` and suppresses the progress bar in a child
scope. Shipped as a hotfix to `main` (#3087), since machlang.org serves the script
from `main` raw; this release records it.

## [4.26.1] - 2026-08-23

### Fixed

#### ct: no test gates on a timing measurement (#3070)

`mach.lang.ct.probe` asserted a constant-time verdict against thresholds over
measured wall-clock time. That failed the 4.26.0 release gate on `x86_64-darwin`
and passed a re-run of the identical commit. The null control was flat, so the run
believed it could discriminate, while its means sat at 126k-159k against the
probe's 12k-38k: a quiet control at 126k ns certifies nothing about noise at 12k
ns. The thresholds had been calibrated on one linux box and the relative cost of
these probes is a microarchitecture property.

The gate is gone rather than recalibrated. A better threshold lowers the
false-failure rate without bounding it, and a required check that can fail
nondeterministically is worse than no check. The harness stays and is exercised on
every run at tiny sample counts, asserting only that it executes and produces
finite, positive, ordered numbers, which is deterministic and still fails if it
rots. The measurements themselves are taken deliberately by a person, as
`doc/language/secrecy.md` now says.

The three deterministic restorations from #2944 are untouched, including the
x86-64 flags probe.

#### sema: a wide type graph was reported as a mixed-secrecy one (#3080)

A union whose variants place `^` at exactly the same positions was rejected for mixing
secret and public storage, and a `::` / `:~` between two such types was rejected for
changing the qualifier - both on graph size alone:

```
error: union variants must agree on secrecy: overlapping fields are part secret `^`
       and part public, which would alias the same storage at two classifications
```

The deep secrecy-placement comparison walks the two types in LOCKSTEP, so its cycle
guard records PAIRS of nominals. That set held 128 of them behind a linear rescan, and
a comparison that entered a 129th answered "these two do not place `^` identically".
The two siblings this release retired (#3065, #3066) reported the checker's own limit
when they filled; **this one made a substantive claim about the program instead**, so
the same fixed bound surfaced as a secrecy defect the author had to go looking for and
could never find. Graph *width* is what reaches it: two 200-field records compared
field for field enter 201 pairs, while a chain long enough to fill the set is refused
first by the layout walk's own depth bound.

The pair set now belongs to the interner beside the `TypeId`-keyed one, borrowed in the
same stack order and retired by the same epoch, keyed by the two ids packed into one
word - so its capacity is the allocator's, and its membership test is a hash probe
rather than the rescan that made the comparison quadratic in entered pairs. It stays
monotone, which is what it always was despite its comment: the set is both the cycle
guard and a memo of pairs already settled, and every graph that fit under 128 pairs
gets the answer it got before.

**This completes the fixed-bound walk family.** All three of the secrecy checker's
graph walks are now sized to the type universe, and none of them can be exhausted by a
program's size.

The rule itself is unchanged: a genuine placement difference anywhere in a graph of any
size is still found and still reported as a secrecy violation, and a cyclic graph still
terminates. A comparison that genuinely cannot be recorded - now only an allocation
failure - still fails closed, but says so as a limit of the compiler rather than as a
`^` in the program.

#### sema: a `val` initialised from a module-qualified path was not constant (#3075)

A module-level `val` whose initialiser reached through a module reference was not a
comptime constant, so it could not be used where one is required:

```mach
use pkg.inner.sizes;

val CAP: usize = sizes.SLOTS;

rec C { slots: [CAP]u8; }   # error: array length is not a comptime constant
```

The same constant spelled inline (`[sizes.SLOTS]u8`) folded, and so did a `val`
initialised from the same constant imported as a bare symbol - which is what made the
defect read as an array-length problem rather than what it was.

**The divergence was one pass earlier than the diagnostic.** The load walk builds each
module's comptime environment, folding every module-level `val` initialiser in source
order and binding the ones that fold; an initialiser that does not fold is deliberately
skipped, and the requirement is enforced at the use site. It installed no
module-member resolver, so *every* module-qualified path in an initialiser failed with
"only comptime-evaluable after name resolution" and the name was never bound. Sema then
answered the qualified path directly, through the resolver it does install, but
answered the NAME out of an environment the value had never reached.

The load walk owns the import graph, so it can answer such a path itself, and now does:
`use` records the local name a module-binding path introduces, and the walk installs a
resolver that reads the member out of the origin module's export list. Resolution is
structural - an identifier naming a module reference - because no resolve result exists
that early, and the export list *is* the visibility guard, since a private `val` is not
in it. A path that still does not name an exported constant answers nothing and folds
to the same skip as before, so nothing that used to load stops loading.

The same resolver now covers a declaration-scope `$if` gate at load and in the union
walk, which had the identical hole.

#### sema: a parenthesised `c1 - c2 * x` as a right operand lost the subtraction (#3073)

An `f32` binary operation whose right operand was a parenthesised
`floatlit - floatlit * expr` computed the wrong value, silently:

```mach
fun bad(a: f32, b: f32) f32 { ret a * (3.0 - 2.0 * b); }

# bad(2.0, 0.5) should be 4.0
#   opt = 2  ->  6.0      (the `- 2.0 * b` term is gone)
#   opt = 0  ->  garbage
```

Literal coercion is offered as a *try*: `unify_literals` first offers the whole
`2.0 * b` subtree the `f64` its untyped `3.0` sibling defaulted to, and falls back
to coercing `3.0` toward `f32` when that declines. But the descent committed each
literal **as it was visited**, so `2.0` was retyped `f64` before `b` declined the
attempt, and the decline left the stale slot behind. Every surrounding node then
settled correctly at `f32`, so lowering emitted a `mul f64 (f64, f32)` feeding an
`f32` subtraction - mixed operand widths the backend read as garbage at `-O0` and
the release fold collapsed into dropping the `- 2.0 * b` term at `-O2`.

The trigger needed exactly that asymmetry. Spelled as the **left** operand (or a
call argument, a `ret` value, an annotated `val`), the statement-level
expected-type coercion re-walked the subtree toward `f32` afterward and repaired
the stale slot by accident; as the right operand of a binary op, the repair walk
declined at the non-literal left sibling before ever reaching it. The same shape
in `i32` carried the same stale `2: i64` and returned the right value only because
integer truncation of a small constant is lossless.

Coercion is now two-phase: a probe pass decides the whole subtree's outcome
without writing a single `expr_type` slot, and only a whole-tree success runs the
committing pass. A declined offer - whatever it managed to coerce along the way -
now leaves the tree exactly as it found it. A regression test asserts the
guarantee at the IR level: every lowered arithmetic instruction's operands carry
exactly the instruction's own type.

#### sema: `val` was immutable by documentation only (#3074)

Assigning to a `val` was accepted everywhere. A module-level one compiled clean and
faulted at runtime, because codegen had placed it in read-only data and nothing along
the way objected:

```mach
val i: i32 = 0;
#[symbol("main")]
fun entry(argc: i64, argv: **u8) i64 {
    i = 2;          # no diagnostic; SIGBUS / SIGSEGV when the binary runs
    ret 0;
}
```

A **block-local** `val` was the worse half of the same hole: its storage is an ordinary
frame slot, so the write succeeded and the binding silently held a second value, with
no runtime symptom to notice. There was no immutability check in the assignment path at
all — the language's central distinction between `val` and `var` was enforced by
nothing.

Sema now refuses a store whose destination is a `val`'s own storage, wherever it lands
and however it is spelled: the binding itself, a field or element inside it
(`g.a = v`, `arr[i] = v`), a module-qualified reference (`lib.K = v`), and a `val`
imported from another module, whose mutability is read from the declaration its origin
module owns. The diagnostic names the binding and the rule.

Writing **through** a pointer a `val` holds stays legal and is not a special case:
`val p: *T` binds the address immutably, not the storage it addresses, so `@p`, the
`p.field` auto-deref and `p[i]` write the pointee and end the walk. Function parameters
are unaffected — they are mutable bindings, not `val`s.

An owner ruling closes the design question the pointer exemption raised: there will
be no read-only pointer type, and a write through any pointer that reaches a
`val`'s storage is undefined behaviour, now stated in `doc/language/val-var.md`
(#3082).

#### sema: the generic-union instance walk hit a 256-entry wall (#3066)

The walk that checks every generic-union instantiation for mixed secrecy kept its
visited (nominal, arguments) pairs in a fixed 256-entry set, so a module whose type
graph reached a 257th nominal got a wall of "cannot prove" diagnostics about the
checker rather than about the program. The set is now borrowed from the type
interner and sized to the type universe, the same mechanism the deep-secret walk
adopted in 4.26.0, so the two walks stay symmetric.

The walk was also worse than quadratic: every annotation opened its own walk, and
each nominal it entered re-searched its whole reachable field graph for generic
parameters through another linearly-rescanned set. Membership is now O(1) and the
generic-parameter answer is memoized per nominal (root-only, retired by field
epoch), taking a 400-type cyclic fixture from 13.0s of sema to 77ms.

#### fe: a CRLF source file lost its doc component block (#3072)

`is_space` in the doc-comment parser accepted only space and tab, so on a file
saved with CRLF line endings the `# ---` separator line kept its trailing `\r`,
measured one byte too long, and was never recognised: the whole block read as
summary prose with zero components, and every description span kept a stray
control byte. Editor hover, `mach doc` and the docstring lint all read the same
spans, so on Windows-authored files every parameter and return description
silently disappeared. `\r` is now in-line whitespace, and a test pins the LF and
CRLF forms of one block to identical spans.

## [4.26.0] - 2026-08-22

### Added

#### test: the four host-executed measurements the integration suite carried are back (#2944)

Retiring the integration suite reclassified 109 of its 174 cases, and four were neither
a codegen question the corpus answers nor a front-end question a unit test already
asserts. Each measured something that only means anything on the machine it executes
on, which is exactly why the corpus cannot carry it: the corpus builds for a target and
reads what came out, and none of these is a property of the bytes. All four are now
host-executed unit tests, gated on the host's own os and isa, and a leg that cannot run
one **declines by name** rather than asserting something it did not measure. The
decline is a separate `test` declaration rather than a branch inside a shared body,
because a passing test's captured output is suppressed unless the run asks for it, so
the name is the readout and it shows in `--list`.

**The x86-64 flags probe.** `mach.lang.target.isa.x64.probe` runs each of the
twenty-five rows in `x64/encode.mach`'s transcribed table twice, once with RFLAGS
preset all-set and once all-clear, and compares what the CPU did against the
transcription. That table is the security surface the `#[oblivious]` inline-asm model
rests on, and `defines_flags` is the only fact that CLEARS a taint, so a row that drifts
from the silicon is a permission rather than a refusal. The existing
`agrees_with_measured_hardware` test makes the transcription bear on the
classification; this makes it bear on the machine, which is the half that went with the
suite. The probe now assembles through mach itself rather than through a C compiler, so
an encoder that folded `shl rax, 0` into a shift-by-one fails here too.

**The dudect-style timing harness.** `mach.lang.ct.probe` and `mach.lang.ct.dudect`
restore the two-mode measurement, and `doc/language/secrecy.md` cites a harness that
runs instead of marking its claims as measurements taken once. Every gate is a
refutation, because that is all a timing measurement can do: each mode carries a
planted leak that must be detected and a constant-time reference that must not separate
the way the planted one does, so a mode that has stopped measuring fails through its own
control rather than reading as a pass. Gates are separations between the class means,
never `|t|`, which collapses under load while the means do not move, and each gate
subtracts a null control measured in the same run rather than comparing against a
constant, so common-mode noise leaves the verdict instead of being absorbed by the
threshold. That null control also decides whether the run counts: it cannot leak, so any
separation it shows is the machine rather than the code, and a run in which it separates
by as much as a leak has to declines, because a differential measurement without
discriminating power has no verdict in either direction. The address-trace mode samples
one call at a time over a table larger than the last-level cache, which is the sampling
latency mode cannot substitute for.

The thresholds were calibrated inside a parallel `mach test`, which is the only
environment they have to hold in and which the retired shell harness was never run under.
Doing that surfaced three things the obvious shape gets wrong. The fixed class always led
its round, and the leading sample absorbs the round's first cache and scheduler
transition, so a probe that cannot leak still came out 7 to 11 percent slower on that
class; the order alternates now. Both null controls were far cheaper than the probes they
bounded, so the cheapest probe in the set was setting the precondition for every other;
both are cost-matched now. And the address probe read one line per call, which is eighty
nanoseconds of cache miss inside a sample whose clock overhead is several hundred, so its
planted leak and its null control overlapped under load; it reads sixteen now, which is
also what a table-driven cipher does per round.

**The two inline-asm syscall conventions.** `mach.lang.target.isa.asm.host` executes an
inline-asm body that cannot return, and an inline-asm console write, per os and arch.
The non-returning half asserts an ABSENCE, since the body ends the test process with
status 0 and reaching the statement after it is the failure, and a wrong kernel-entry
number falls into the trap after it, so it fails rather than hangs. The write asserts
the kernel's own answer rather than the bytes on the console, which is strictly more
than the golden saw. windows declines both: it has no syscall ABI, and its console
write goes through a kernel32 import, so its premise fails rather than its expectation.

#### link: a C function taking a `va_list` parameter has a portable binding (#3004)

A C function that takes a `va_list` **parameter** could not be bound, because mach had
no spelling for the type. The common shape is a logging callback, and it is a fixed
3-arity function with no `...` in it:

```c
typedef void (*TraceLogCallback)(int logLevel, const char *text, va_list args);
```

Binding it needs one thing only: a parameter type that is ABI-correct in that third
slot, which mach receives, never reads, and hands straight to `vsnprintf`.

`#[abi_type("va_list")]` on a bodyless `def` declares it, and the SELECTED TARGET
supplies the layout:

```mach
#[abi_type("va_list")]
def VaList;

ext fun vsnprintf(buf: *u8, n: usize, fmt: *u8, ap: VaList) i32;
```

**The layout is declared per (os, architecture), never derived.** `va_list` is a plain
pointer on System V x86-64, Apple arm64, Microsoft x64 and RISC-V lp64d, and a 32-byte
8-aligned composite under AAPCS64. Darwin and linux compose the very same `aapcs64`
convention vtable and disagree about it outright, so no calling convention can answer
and no machine model implies it - it sits on the os vtable beside the Apple
variadic-stack rule and for the same reason. An OS listing an architecture it declares
no layout for is refused at registration rather than defaulted to a pointer: a pointer
is right four times out of five, which is exactly the shape that ships silent
corruption on the fifth.

**The scope is forward-only, stated as an exclusion.** There is no `va_start`, no
`va_arg`, no `va_end`, and no way to construct one. Reading one needs `va_arg`, and
mach has no callee that walks its own argument tail because it has no runtime
variadics. A local binding, a record or union field, a global, a return position, a
pointer or array of one, and a cast in either direction are each refused where they
are written, naming the exclusion.

### Fixed

#### sema: a large type graph was mistaken for a secret one (#3065)

A program containing no `^` anywhere was rejected for secrecy, once at every pointer
erasure it performed, with a diagnostic about a concept it never used:

```
error: cast: a secret-welded pointer cannot be erased to the untyped `ptr`
  = note: secret memory is reached only through secrecy-typed pointers; erasing `^` to
    `ptr` would let a public alias read it
```

The deep-secret walk carried a fixed 256-entry visited set and treated a graph that
filled it as possibly-secret. **Failing closed is right for a walk that has run out of
room; the defect was that the room was a constant**, which made the exit reachable by
program size rather than by the allocator. A game's ECS scene record, which
transitively names fourteen component stores, crossed it at 257 distinct nominals -
one over. Adding a fifteenth component to a program is not a secrecy event, and neither
is any other way of growing a type graph.

The visited set now belongs to the interner that owns the type table every `TypeId`
indexes, one epoch-stamped slot per `TypeId`, so its capacity grows on the same axis
the graph does and a walk can only run out of room when the allocator does. Marking and
testing are O(1), which also retires a linear rescan that made each walk quadratic in
graph size. A full self-build is about 6% faster.

The rule itself is unchanged: a real `^` anywhere in a graph of any size is still
found, and a cyclic graph still terminates.

#### abi: a C callee wrote through into the caller's object (#3063)

A C function that overwrites a by-value aggregate parameter overwrote the **mach
caller's own object**. Silent memory corruption: the call links, returns, and leaves
the caller's data rewritten.

```mach
rec Wide { a: i64; b: i64; c: i64; d: i64; }
ext fun clobber(w: Wide) i64;   # the callee's writes reached the caller's `w`
```

```
x86_64-linux    byval intact=1 2 3 4      <- control, correct
aarch64-linux   byval intact=-1 -2 -3 -4  <- the caller's object was overwritten
```

AAPCS64, the RISC-V psABI and the Microsoft convention all pass an aggregate too
large for registers as the address of a copy **the caller allocates**, so the callee
may overwrite its parameter freely. System V passes one over sixteen bytes by value
on the stack instead, where the copy already exists - which is why x86-64 is a real
control rather than a leg that happens to pass.

**Two ends, one copy, and only one of them was mach's.** `CLASS_BYREF` passed the
address of the argument's own storage, and a mach callee then gave every parameter
storage of its own and copied the incoming aggregate into it at entry. While both
ends are mach the two are indistinguishable. A C callee copies nothing, so at an
`ext` call it was handed mach's object directly.

That is unobservable for a callee which only reads its parameter, which is the
overwhelmingly common case and is why the defect survived. It needs a callee that
WRITES to its by-value parameter to show, and a `va_list` is the by-value parameter
every consumer advances - which is how #3004 found it.

The caller now allocates a frame temporary at the aggregate's own alignment, copies
into it, and passes the temporary's address. Gated on the `ext` boundary, because
this is a divergence between two conventions rather than a defect in one: an
internal call already copies, at the callee, and copying at both ends would add one
redundant copy per aggregate argument to every mach-to-mach call. Unifying on
caller-copy internally and dropping the callee-side copy is arguably the cleaner
model and is a separate decision - it changes the internal convention on every
target, including the two that were already correct.

#### driver(dep): `mach dep pull` realises the project you name, not the one you are standing in (#2936)

`mach dep pull` accepted a path positional and then ignored it, hardcoding its project
root to the current directory. A pull aimed at a project you were not standing in
reported on the current directory instead and materialised nothing for the one named,
and the build that sent you there refused by naming `mach dep pull` - the command that had
just no-opped. The advice looped.

The positional now resolves through the same rules `mach build <path>` uses, and a bare
`mach dep pull` is unchanged. Fixing it exposed a second defect the hardcoded root had
kept invisible: a path dependency's symlink target was computed from the source path as
reached from the working directory, while the link is read from inside the project, so a
pull run from elsewhere wrote a link that dangled. `DepNode` carries both frames now, and
the link a pull writes is identical whichever directory it ran from.

`update`, `add`, `remove` and `list` remain current-directory-only: their positional is
already a dependency name, so giving them a project path is a grammar decision tracked
separately (#3061).

#### test: corpus layer A records a skip for an object format it has no oracle for (#2956)

Layer A handed every format to an external oracle - ELF, COFF and Mach-O to
`llvm-readobj`, SPIR-V to `spirv-val` - except `raw`, which it passed after asserting
only that the file existed and was non-empty, which the caller had already checked. That
is a cell that cannot go red, and the matrix is what the project reads to answer which
surfaces are covered. `Outcome` carries a third verdict now, so the cell reads `SKIP` and
the run fails on an uncovered column with no `SKIPS` entry. No target's pass count
changed.

#### docs(manifest): the accepted-tuple table lists `riscv32` and the RISC-V ABI family (#2947)

The table omitted `riscv32` and five of the nine registered calling conventions, so a
reader writing a manifest from the doc could not reach RV32 at all and would pick the
wrong RISC-V ABI: #2777 made `lp64` mean soft float and the linux default `lp64d`, and
`lp64` was the only RISC-V entry the doc offered. The table now matches what `mach info`
prints in both directions, and the family is explained where a reader choosing one will
see it.

#### chore(ci): the artifact actions run on Node.js 24 (#2983)

Twelve jobs across four workflows emitted a deprecation annotation for
`actions/upload-artifact@v4` and `actions/download-artifact@v4` being forced onto
Node.js 24. Both are on their current majors now, with the producer and consumer
pairings checked against the intervening breaking changes.

## [4.25.0] - 2026-08-21

### Fixed

#### link(macho): a C common symbol is allocated instead of demanded as an import (#2974)

An external Mach-O common symbol - `N_UNDF | N_EXT` with a non-zero `n_value` - was read
as an ordinary undefined import, so a native x86_64 Darwin link of a vendored C
dependency failed with:

```
dynamic import _ma_atomic_global_lock has no #[library] attribution
```

The symbol is a **tentative definition** in the foreign object, not a dylib import.
Apple Clang emits one for every uninitialized file-scope C global unless the translation
unit is compiled `-fno-common`, so it arrives whether or not anyone chose it - and the
message named the symbol correctly and the problem not at all.

`n_value` on such a symbol is the requested SIZE rather than an address, the one place
in the nlist encoding where it does not mean "where", with the alignment as a log2 in
`n_desc`. Both are now preserved in the neutral model as `SYM_OBJ_FLAG_COMMON` plus
`Symbol.align`, alongside `SYM_OBJ_FLAG_EXTERN` - a common IS undefined until the linker
allocates it, so every consumer that means "needs resolving" keeps working and only the
one deciding HOW it resolves has to know the difference.

**The allocation belongs to the linker, and arrives as an ordinary input image.** A
tentative definition asks the linker for storage, and every object declaring the name
asks for the SAME storage rather than its own - so the commons are gathered once, ahead
of everything that resolves a symbol, and appended as one synthesized `.bss` input.
Symbol resolution, dead-stripping and every format's own collection then apply to it
with no side path, because from that point it is not distinguishable from any other BSS
definition.

Coalesced by MAX size and alignment, which is the C rule: taking the first size seen
under-allocates the moment a later unit declares a larger type, and allocating per
object multiplies the storage and leaves the copies unaliased, so two writers of the
same name would not see each other.

A real definition of the name wins outright and the common allocates nothing. A strong
definition and a tentative one are not a duplicate-symbol collision; the tentative one
exists precisely to yield to it. A relocatable output allocates nothing either, since it
carries its symbols through unresolved and the eventual link is where the storage is
decided.

#### link(macho): an x86_64 SUBTRACTOR relocation pair is parsed and resolved (#2973)

Mach refused a normal Apple Clang x86_64 object outright:

```
error: macho: unsupported relocation type 5
```

`macho.mach` defined x86_64 relocation types 0-4 and 6-8 and had no representation for
`X86_64_RELOC_SUBTRACTOR` at all. Apple Clang emits it constantly as an adjacent
SUBTRACTOR + UNSIGNED pair - most visibly for a switch jump table, whose entries are
label differences rather than addresses so the table is position-independent - so a
vendored C translation unit compiled with `-O2` could simply fail to link.

**The difference is now a first-class relocation.** `RK_DIFF32` / `RK_DIFF64` resolve
`sym - sym2 + addend`, and `Relocation` gains `sym2`, read only for those kinds so a
zero-initialized record stays correct everywhere else. Two symbols is the fact rather
than an encoding detail: folding the pair away in the reader is only right when both
sides are defined in the object being read, so a reader that folded would be correct
until the first object that is not a jump table.

The reader mirrors the paired-relocation mechanism `ARM64_RELOC_ADDEND` already used -
the first entry stashes the subtrahend, the second does the work - including the
accounting that matters: two entries become ONE record, so the relocation count must
not count the consumed entry or the image carries a zero-filled trailing relocation.

The linker folds the subtrahend into the addend, since `sym - sym2 + A` is
`sym + (A - addr(sym2))`, which reuses the existing absolute appliers and their
overflow checks rather than threading a second target through every ISA. The 32-bit
form resolves through the SIGNED absolute, because a difference is signed whichever way
the two labels are ordered.

A difference against a symbol the link does not define is refused with its own message.
That is correct rather than a limitation: the loader chooses that address, so the
difference is not a link-time constant and no relocation could make it one.

Malformed pairs are refused individually - a missing second half, a second half that is
not an UNSIGNED, halves patching different addresses, two SUBTRACTORs in a row - because
the value written depends on both halves, so guessing at one would silently patch the
wrong arithmetic.

Mach's own writer emits no SUBTRACTOR, so a difference reaching the Mach-O writer still
refuses by the existing unsupported-kind path rather than writing something wrong.

#### test: Mach-O gets an external reader on the lane that gates merges (#2957)

`test/engines.conf` gave both darwin rows `main` cadence, so `ci-legs.sh pr` emitted no
darwin leg and corpus layer A - the step that runs `llvm-readobj` over a mach-produced
object - ran on a pull request over ELF and COFF only. A change to
`src/lang/target/of/macho.mach` could reach `dev` with **no external tool having parsed
its output**; the first external read was the release merge. Between releases mach was
its own only reader of a format it writes, and darwin is a shipping target.

COFF is why that is not theoretical. `x86_64-windows` had a leg that had never once
started, so nothing external had read a mach PE either - and the very first layer A run
found the long section-name form written right-justified and space-padded, which binutils
tolerates and llvm rejects outright. Every object with a constant pool was unreadable,
invisible for as long as it was because no external reader had looked (#2952).

The registry gains a `decode` column: a runner that BUILDS AND READS a row on the pr lane
without executing it. Both darwin rows name `ubuntu-latest`, so their Mach-O objects are
cross-built and decoded on every pull request while execution stays on the metered mac
runners at release cadence. The metered-runner reason for that cadence was real and is
untouched.

**The rule is enforced, not just written down.** `config.py` refuses a registry where a
`main`-cadence row has no `pr`-cadence reader of its object format, so a future metered
row is a visible decision rather than an accident.

Demonstrated the way #2952 was: breaking the Mach-O `cputype` turns the x86_64-darwin
column red on the pr lane and leaves aarch64-darwin green - a selective failure rather
than a broken harness - and restoring it returns 728 cells green. No new toolchain: the
llvm tools layer A already requires are the ones that read it.

#### test(link): the c-variadic golden samples both register-slot floats (#3043)

The `floats` line reported `out[0]`, `out[3]` and `out[7]`. On win64 only the first four
POSITIONAL slots have registers, and the two fixed parameters take two of them - so of
those eight doubles only `out[0]` and `out[1]` ride a register and can expose a broken
`float_dup_gp`, the rule that duplicates a tail float into the integer register of its
slot. Eight doubles read like broad coverage of the register/stack boundary and, for
that rule, were a **one-value check**: `out[1]` is equally broken by the same defect and
was never printed.

Found by mutation-testing the leg #3005 enabled, not by a failure. Nothing was wrong;
the margin was simply thinner than the case looked, and the next person to weaken the
rule had one printed value standing between them and a green run.

`out[7]` stays as the stack-side control - a mutation that moved it too would mean
something different and worse.

#### test: a failed lowering pass counts as an error, so char-width regressions actually regress (#2949)

`ut_lower_clean` reported "no errors" by counting the DIAGNOSTIC SINK after running the
lowering pass, and discarded the pass's own result. A pass that fails by **returning** an
error rather than filing a diagnostic - the always-on IR verifier's conversion-width
refusal, for one - was therefore invisible to it.

The consequence: every `ut_lower_clean` case guarding that class was passing vacuously.
Reintroducing #2982's defect (`lower_lit_char` stamping every character constant 8 bits
instead of reading the type sema settled) left the whole suite green, while a real build
of the same source refused it with exactly the reported error. The fix was correct; there
was simply nothing holding it.

The helper now treats a failed pass as an error. The guard it exists for fails when the
defect is reintroduced, which is the property it was always assumed to have.

#### codegen: a frame larger than the target's stack reserve is refused (#2991)

A function whose own stack frame is larger than the target's whole stack reserve can
never execute, on any input. mach emitted it and said nothing.

Both numbers were already in hand at build time - the encoder receives the frame size
to decide whether to emit a stack probe, the object writer writes the reserve - and
nothing compared them. A game's `main` needed 1,107,824 bytes against the
1,048,576-byte Windows reserve, overrunning it by 59,248 bytes before executing a
statement. The build was clean, the PE was structurally valid, and the image died in
its own prologue on every Windows machine. It shipped that way for months, because
linux gives the main thread eight megabytes and hides it.

```
error: frame: `main` needs a 1107824-byte stack frame, which its target's
1048576-byte stack reserve cannot hold; raise `stack_reserve` on the target, or move
the large locals off the stack
```

An error rather than a warning because it is a PROOF: one frame against one reserve,
no call graph, no input dependence, no false positives. The rejected alternative is
whole-call-graph depth analysis - recursion and indirect calls make cumulative depth
undecidable, and a heuristic that reports chains which cannot happen trains people to
ignore the one report that is exact.

Equal is refused and one byte under builds: a frame exactly the size of the reserve
leaves nothing for the caller that entered it, its return address, or the guard page
below.

The check lives with the frame layout rather than in an encoder, so it is one rule for
every ISA rather than an x86-64 fact. It reads the reserve the image will actually get:
what the target stated (#2990), else the format's own default, else nothing. A target
whose stack the image does not bound - every ELF one, and a Mach-O image with no stated
reserve, which takes dyld's default - is not checked at all, because a bound mach did
not choose is not a bound mach may refuse a program against.

#### target(riscv32): a 64-bit reinterpret across the register banks is lowered (#2904)

`f64 :~ i64` did not compile on riscv32, and the diagnostic named neither the cause nor
the instruction that was missing:

```
error: legalize: operation wider than the target ALU is unsupported (MIR_MOV, 8 bytes wide)
```

A cross-bank move is as wide as **both** banks. `fmv.x.d` moves all 64 bits between an
`f` register and a GP one, so it needs a 64-bit GP register and is RV64-only - while
rv32gc's D extension still puts doubles in `f0-f31`. The write is ordinary and the
register form does not exist.

The reinterpret is now expanded at MIR lowering into a frame round trip - a store in
the source's bank and a load in the destination's, since the bits are the same in
either one:

```
bits   (f64 :~ i64):  fsd fa0,-0x10(s0)  ->  lw a0,-0x10(s0) ; lw a1,-0xc(s0)
unbits (i64 :~ f64):  sw a0,-0x10(s0) ; sw a1,-0xc(s0)  ->  fld fa0,-0x10(s0)
narrow (f32 :~ i32):  fmv.x.w a0, fa0
```

which is what a C toolchain emits on this target. Nothing downstream needed a new
clause: the float half is an ordinary float move against a MEM operand, which the
encoder already handled because a spilled side reaches it the same way, and the integer
half is an ordinary wide integer move that `be.codegen.legalize` already splits.

**The fact is declared, not derived.** `MachineModel.xbank_widths` names the widths an
ISA crosses between its float bank and a GP register in one instruction, asked through
a single accessor the way `vec_mem_widths` is. Deriving it from `flen_bits` and
`gpr_width` gives the right answer on the riscv members by coincidence and the wrong one
on x86-64, where a 128-bit XMM would imply a 16-byte crossing `movq` does not perform.
rv64 keeps `fmv.x.d` / `fmv.d.x`; rv32 declares 4 alone, so `f32 :~ i32` still takes
`fmv.x.w` and only the 64-bit case goes through memory.

The assumption that let this survive was a comment: *a conversion is the one instruction
with a value in each bank*. A bit reinterpret is the other, and it is corrected in place
rather than deleted.

Verified by EXECUTION on the riscv32 reference core, not by matching mnemonics: a
payload whose halves differ and whose high half has the sign bit set round-trips in both
directions. A lowering that swapped the halves, read the slot at the wrong offset, or
sign-extended one of them emits the same instructions and a different value.

### Added

#### manifest: a target can set the image stack size (#2990)

The PE stack reserve was a literal `0x100000`, so a mach project could not ship a
Windows program needing more than a megabyte of stack. No flag, no workaround, while
every other linker exposes it (`/STACK`, `--stack`, `-Wl,--stack`) - and mach owns the
PE it writes.

Found from a real program: a game's `main` needed a 1,107,824-byte frame against the
1,048,576-byte reserve, so the image died in its own prologue on every Windows machine
while running fine on linux, which hands the main thread eight megabytes. The stack
probe was correct throughout. Only the reserve was unreachable.

```toml
[target.windows]
isa  = "x86_64"
os   = "windows"
abi  = "win64"
stack_reserve = 0x800000
stack_commit  = 0x1000
```

Both optional; omitting them reproduces today's bytes exactly. They sit on the target
beside `base` because all three are image memory-layout parameters expressible only on
some object formats - and because a reserve is address space rather than committed
memory, so a small tool inheriting a large program's reserve costs nothing.

**Only some formats carry one.** PE keeps both in its optional header, Mach-O keeps a
reserve in `LC_MAIN.stacksize`; ELF has nowhere to put one and a raw flat image has no
header. Either key on a target whose resolved object format carries none is refused
when the manifest is read, naming the key, the target and the format - and **every
declared target is checked, not only the one being built**, because a key checked only
in the cell being built is a key that silently does nothing until someone builds the
other cell months later.

On Mach-O the value reaches only a position-independent image. A non-PIE one enters
through `LC_UNIXTHREAD`, which has no stacksize member, so a stack size requested there
is refused at link rather than dropped. That is a property of the image SHAPE rather
than of the format, is not knowable when the manifest is read, and is therefore checked
in the writer - two facts, two checks, each where its fact is known.
## [4.24.0] - 2026-08-21

### Added

#### diag: a diagnostic carries its fix as an edit, not only as English (#3023)

A mach diagnostic already tells you what to do about it. `help` carries a spelling
correction, or `value::Type`. An editor cannot act on prose: to offer a one-keystroke
fix it has to pattern-match the compiler's English and rebuild the edit from it, which
couples the quick fix to diagnostic **wording** - every rephrasing upstream breaking it
silently, with no compile error and no test failure to catch it. mach-lsp declined to
build that, correctly. The compiler already holds the answer at the point it composes
the sentence, and threw the structure away.

`Diagnostic` now carries `fixes`, alongside `help` rather than instead of it. Terminal
rendering is unchanged.

```mach
pub rec Edit { loc: Location; replacement: str; }
pub rec Fix  { label: str; edits: *Edit; edit_len: usize; edit_cap: usize; }
```

**Edits are a list.** They apply together or not at all, and the ordinary cast case
needs two: `(` before the expression and `)::T` after. Applying half of that produces
source that does not parse, so a one-span shape would either exclude the case or make
a consumer correlate two separate fixes and hope. Alternatives - cast the value versus
change the declaration - stay separate `Fix` entries, because those are a choice a
person makes rather than one atomic edit.

An empty span is an insertion and an empty replacement is a deletion, both falling out
of the one shape. A fix always carries at least one edit, since `attach_fix` takes the
first, so "a fix with nothing to apply" is not a state that exists.

Two producers ship with it:

- an unresolved identifier or type name with a near match replaces the misspelling
- a no-implicit-widening mismatch inserts the cast, **parenthesizing when it must**

That second one is the whole design in miniature. `::` binds tighter than the binary
operators, so appending `::i64` to `a + a` yields `a + a::i64` - source that compiles,
casts the wrong operand, and leaves the original error standing. And the range comes
from the AST node, not from the diagnostic's span: a reporter picks its span to
underline what reads best, and a `val` declaration's runs past the initializer to the
`;`, which put the first draft's insertion after the semicolon.

A cast is offered only when it would actually compile. `::` will reinterpret any two
same-size values, so between two unrelated records it is legal - and offering it would
turn a real type error into a silent bit pun. A fix that produces a new error, or a new
wrong program, is worse than none: the editor's keystroke is taken on trust.

Fixes travel through `clone_tail` and `append_all`, so a cached module's replayed
diagnostics keep them. Otherwise a quick fix would blink out of an editor on an
unrelated keystroke, with no error message and nothing for a user to report.

Consumer tracking: briar-systems/mach-lsp#165.

#### frontend: a C-variadic function is nameable as a type (#3003)

`ext fun printf(fmt: *u8, ...) i32` already parsed. The identical shape written as a
type did not:

```
error: C-style variadic `...` was removed in v2.0.0
```

That message was a leftover. The form was not removed, it was **narrowed** to `ext`
declarations - so the diagnostic stated a true-in-2.0 thing that is false today, and
stated it at the one spelling that ought to work. A C-variadic function could not be
stored in a variable, passed as a callback, or held in a table.

```mach
def Printf: fun(*u8, ...) i32;

val p: Printf = printf;
p("%d\n"::*u8, 42);
```

The flag was already modelled everywhere except the parser that would set it: it is
part of the interned type's structural identity, hashed and compared, carried through
to the IR function type, and `check_call` reads it off the **type** rather than off the
declaration. The ABI layer classifies from the signature too, so an indirect
C-variadic call needed no backend work at all.

`fun(*u8, ...) i32` and `fun(*u8) i32` stay distinct types and do not unify. A call
through the first places its tail by the target's variadic rule and a call through the
second does not, so unifying them would reach a C callee's `va_arg` with arguments laid
out the ordinary way - a wrong **value** at run time, not a link error.

A leading bare `...` is refused in a type exactly as it is on a declaration, since a
C-variadic callee finds its tail relative to its last fixed parameter. That is a
property of the signature, not of where the signature is written.

Verified by executing an indirect call against a real clang-built `va_arg` callee, not
by diffing an object: the whole failure mode here is a call that links and runs and
hands the callee the wrong bytes.

### Fixed

#### test(link): the c-variadic and narrow-stack-args cases now run on windows (#3005)

Both cases carried `skip: x86_64-windows`, word for word, deferring the same question:
does the runner expose a bare `cc`? So win64's variadic rule - a tail float duplicated
into the integer register of its positional slot - and its stack-argument rule were
checked only by the compiler's own unit tests, which compare mach's model of the ABI
against itself and cannot catch the model being wrong.

The guess was wrong in both. CI already exports `CC=gcc`. What actually failed was the
step's own command: a `[step]` cmd runs through the **platform** shell, which on windows
is `cmd.exe /s /c`, and cmd.exe cannot execute `../../lib/cc.sh`. Every windows run died
with `'..' is not recognized` before a compiler was ever consulted. The rest of the suite
already had it right - every `pe-*` case invokes its script as `sh <script>` - and these
three cc.sh cases were the outliers.

One wrong guess had exempted two cases, so answering it once restored both.

Verified to DISCRIMINATE, not merely run: breaking `float_dup_gp` on a throwaway branch
fails the case with a golden diff against MinGW's real `va_arg`, while `narrow-stack-args`
passes under the same mutation. The margin is thinner than the case looks, which is
tracked separately as #3043.

#### chore(changelog): stray `[Unreleased]` headings stranded inside released sections (#3039)

`CHANGELOG.md` carried `## [Unreleased]` headings *inside* already-released sections -
between 4.23.0 and 4.22.0, and again between 4.22.0 and 4.21.1. A reader of the
published 4.23.0 section saw an "Unreleased" heading in the middle of it, above entries
that shipped in 4.23.0.

The cause was the merge workflow, not the release step. Each pull request prepended its
own `## [Unreleased]` block rather than appending under the existing one, so several
accumulated between releases; the release step renames only the first, and every other
became an orphan.

Repaired by folding each stray into the release above it and merging duplicate `###`
subsections. Every body line is preserved byte for byte - only headings moved.

A CI check now enforces the invariant: at most one `## [Unreleased]`, and it must be
the first `## [` heading. It fails on the pull request that adds the second one, while
the fix is a single heading deletion - rather than at release time, when the two have
already merged. This class of mistake is invisible in a diff, because each PR's own
diff looks correct in isolation and the damage exists only in the merged file.

#### sema: the C-variadic contract follows a call chain, not just one hop (#3031)

#3029 made the C promotion rule survive monomorphization for a call one hop from the
C-variadic callee. Two hops still passed an unpromoted value:

```mach
fun log1[A](fmt: *u8, a: A)  i32 { ret printf(fmt, a); }
fun wrap2[A](fmt: *u8, a: A) i32 { ret log1[A](fmt, a); }

wrap2[u8]("%d\n", c)     # compiled
```

Neither instance was recorded, for two different reasons. `wrap2[u8]`'s arguments are
public scalars and its body calls no C-variadic callee **directly**; `log1[A]` is
recorded from `wrap2`'s template but with an abstract argument, and an all-abstract
instance is pruned. So the concrete `log1[u8]` never existed as a recorded instance -
the only thing that could create it was a re-validation of `wrap2[u8]`, which was
itself never recorded.

The reachability walk is transitive now: a body reaches a C-variadic tail if it calls
one, or calls a function whose body does. A visited set terminates it on recursive and
mutually recursive call graphs, and exhausting the visit cap answers **no** rather than
yes - a miss leaves a check unrun on a chain deeper than the cap, while a false
positive re-infers a body with nothing concrete and duplicates its template-time
diagnostics.

In the pack mode (#3025) the recursion follows only calls that CARRY a spread, since
that is how a pack propagates: an ordinary call to a pack function puts none of this
pack's elements on any contract.

Measured at no cost: 48.95s of build CPU against a 49.14s baseline.

#### driver: a module path is normalized before overlay and source lookup (#2998)

Module loading composed `<root>/<src>/<name>.mach` verbatim, so a manifest carrying
`src = "./src"` produced `<root>/./src/beta.mach` while an editor supplies the
canonical `<root>/src/beta.mach`. The same file, two strings - so the overlay lookup
missed, the **stale on-disk text was parsed instead**, and the unsaved buffer was
silently ignored. No error; yesterday's source.

The composed path is normalized once at the single place it is built, using
`path.clean` from mach-std 0.28.1, so the disk read and `load_source`'s SourceFile
registration agree on one spelling and one file gets one FileId.

That alone would only have moved the mismatch. The two sides that meet in the overlay
table pick their spelling **independently** - an editor keys a buffer from a URI it
decoded, the driver composes a path out of manifest text - so canonicalizing the half
the compiler controls leaves the editor's half free to disagree. The key is therefore
canonicalized at the table's own boundary, in `set_overlay`, `clear_overlay` and
`overlay_get` alike, which makes it canonical by construction rather than by every
producer happening to agree.

Normalization is purely lexical - no filesystem I/O - which is the right strength for
comparing two spellings of one path, and keeps it off the syscall path in a loop that
runs once per module.

Unblocks briar-systems/mach-lsp#141.

## [4.23.0] - 2026-08-21

### Fixed

#### sema: the C-variadic promotion rule survives monomorphization (#3029)

C promotes anything narrower than `int` to `int` and `f32` to `f64`. Mach adds no
implicit conversions, so a narrow value in a C-variadic tail is refused with the cast
named - and that rule was silently skipped whenever the value's type arrived with an
instantiation:

```mach
fun log1[A](fmt: *u8, a: A) i32 { ret printf(fmt, a); }

log1[u8]("%d\n", c)     # compiled; printf read 32 bits of a register holding a byte
```

One line away, the identical value passed directly was refused correctly. The rule
was only ever decided against the **template parameter** `A`, which is not a narrow
integer because it is not an integer at all, so it declined.

The cause was a layer out. `record_instance` prunes an instance whose arguments are
all public scalars - its filter asks whether an argument can reach a *secret* - so
`log1[u8]` was never recorded, its body never re-visited, and no gate ran for that
instantiation. Same class as #2465, which added its own clause for `$if
($is_record(T))`: a rule whose answer differs per instance, for arguments the secrecy
filters do not care about.

A body that calls a C-variadic function is now recorded, so the tail is re-checked
against each instance's concrete types. **The filter is precise rather than
conservative**, and deliberately: recording every generic that calls anything re-infers
bodies with nothing concrete in them and reports their template-time diagnostics a
second time, which `generic_instance_reached_through_generic` pins. Promotion-clean
instantiations are unaffected, and one fixed-arity generic wrapper per arity remains
the way to wrap a C variadic.

Measured at no cost: 45.57s of build CPU against a 45.72s baseline.

#### sema: a comptime container no longer masks the C-variadic filter (#3025)

The instance-recording filter #3029 added answered "yes" for any body holding a `$if`
or `$each` rather than walking its arms. Every body with a comptime container looked
like it reached a C-variadic tail; the codegen corpus caught it, refusing
`fold_pack`'s `u8` element in a body that calls no foreign function at all. The arms
are walked now. The conservative direction is wrong on this filter in both of its
uses.

### Added

#### sema: a comptime pack can be forwarded into a C-variadic tail (#3025)

Mach has no runtime variadics, so wrapping a C variadic function could only be done
one fixed arity at a time - a generic wrapper per argument count. `va...` now forwards
into a C tail, which is what every report that reached for a pack was trying to write:

```mach
ext fun printf(fmt: *u8, ...) i32;

pub fun logf(fmt: *u8, va: ...) i32 { ret printf(fmt, va...); }

logf("%d %f\n", 1::i32, 2.5);
```

Lowering already spliced a pack's concrete slots into the flat argument list without
caring what shape the callee was, so the tail placement goes through the target's
`VaModel` exactly as a written-out tail does. What was missing was the type rule.

**WHERE THE CONTRACT LANDS IS THE DESIGN.** A C tail promotes anything narrower than
`int`, and mach adds no implicit conversions - so a `u8`, which may sit in a pack
perfectly legally, may not enter a C tail. But a pack element is only nameable where
it ENTERS the pack: `TYPE_PACK` is interned payload-free, so the spread site can see
no element types at all. The rule is therefore applied at the call that BUILDS the
pack, beside the secrecy gate that already walks the same elements for the same
structural reason - which also puts the diagnostic on the author's own argument
rather than on a `va...` inside a wrapper they may not have written.

The obligation attaches only where the pack actually reaches C. An ordinary mach
variadic still takes a `u8` element, because entering a pack carries no width
obligation of its own - the obligation comes entirely from the forwarding.
## [4.22.0] - 2026-08-21

### Changed

#### link: an in-memory link hands back the image and its symbol addresses (#2892)

`linker.link_images_captured` performs the same link `link_images` does - identical
merge, symbol resolution, relocation patching and layout - and stops one step short
of the file, handing back the image bytes, the base they were laid out at, and the
address the link assigned to every symbol.

**Those addresses were computed and then thrown away.** `link_modules_core` builds
them to populate `.symtab` and discarded them at the write, and a flat image carries
no symbol table, so the only address a consumer could name in a written one was the
base - which the entry symbol occupies. One linked image therefore admitted exactly
one entry point.

That limit had a cost in the rv32 reference-core harness: eleven wide-integer probes
could not run from a linked image at all and fell back to the UNLINKED `.text`, where
`.data` is absent and no relocation has been applied, so nothing touching a global
could be executed. **Every rv32 probe now runs from the linked image**, entered
directly at the address the link gave it - which is what keeps the harness the
independent party on the calling convention rather than routing probes through a
dispatcher that would use the compiler's convention on both sides.

The capture is image-producing formats only: `emit_exec_image` is nil elsewhere and
the call refuses rather than inventing an answer for a container format, where "the
bytes" is not a question with one answer. The flat writer's layout and its
enter-at-the-base rule are now one body shared by the file path and the in-memory
one, so an image held in memory cannot differ from the one a build would have
written.

### Fixed

#### link(coff): every deduplicating COMDAT selection is honored, so C++ libraries link (#3024)

Linking any C++ library failed on a symbol no source ever wrote:

```
msvc:   error: multiple definition of '??_7Fl_Pixmap@@6B@'
mingw:  error: multiple definition of '_ZTI9Fl_Widget'
```

Both are **vague-linkage** symbols - an MSVC vftable and a GCC typeinfo. Every
translation unit that needs one emits its own copy, and the linker keeps one and
discards the rest. COFF says so with COMDAT, and COMDAT has six *selections*
describing how to choose.

**Mach honored exactly one of them.** `IMAGE_COMDAT_SELECT_ANY` was the only value
spelled anywhere in the tree, so a definition under any other selection stayed a
strong symbol and collided with the next copy. A compiler picks the selection per
construct, which is why this landed precisely on C++ and why two different
toolchains failed at the same point in different ways: MSVC spells a vftable
`LARGEST`, GCC reached mach under another.

`ANY`, `SAME_SIZE`, `EXACT_MATCH` and `LARGEST` all mean "one of N wins" and differ
only in what they additionally promise about the losers. Mach keeps the first, which
is what its weak-symbol resolution already does and is observationally identical for
the definitions these describe - a vtable emitted from one header is the same object
in every translation unit that emitted it.

`NODUPLICATES` still collides, because that is the selection a compiler picks
precisely to say a second definition is an error. `ASSOCIATIVE` deduplicates for now
and is written down as a decision rather than a fallthrough: its real meaning ties a
section's fate to another COMDAT, which needs section GC to express, and mach
discards no sections - so the symbol half is correct and the unreferenced-section
half waits for GC.

## [4.21.1] - 2026-08-20

### Fixed

#### sema: a comptime pack on a body-less `fun` is refused where it is written (#3002)

`va: ...` and a bare trailing `...` look alike and mean unrelated things. The first
is a NAMED parameter carrying a mach comptime pack, monomorphized into one instance
per call-site type list, each taking a mangled name that carries that list. The
second is the C variadic an import declares. Only the second can cross a foreign
boundary.

Combining the first with a body-less `fun` compiled clean through codegen and failed
at LINK, naming a symbol the source never wrote:

```
error: dynamic import 'raylib.raylib.TextFormat$pack$i32$i32' has no #[library] attribution
```

It is refused at the declaration now, and the refusal names the form that works.
That matters more than the refusal: the two reports this came from (#3000, #2968)
were not blocked by the language - calling a C variadic function has worked since
v2.0.0 - they were blocked by not knowing the other spelling existed.

Neither correct form moves. `ext fun printf(fmt: *u8, ...) i32;` and
`fun fold(h: u64, va: ...) u64 { ... }` are both still accepted, which is what keeps
this a diagnostic rather than a narrowing of the language.

#### link(coff): MSVC's biased REL32 relocations are read (#2992)

Mach defined the x86-64 COFF relocation types 1-4 and 10-11 and skipped **5 through
9**, so linking an ordinary MSVC-built library failed outright:

```
error: coff: unsupported relocation type 8
error: coff: unsupported relocation type 5
```

Those five are `IMAGE_REL_AMD64_REL32_1 .. _5`: plain `REL32` with the target taken
N bytes past the next instruction byte, which MSVC emits whenever the instruction
carries an immediate after the displacement field. Nothing exotic - ordinary calls
and jumps - which is why any library of size hits them, and why the same project
failed on type 8 against MSVC and type 5 against UCRT.

They are one family with `REL32` rather than five new kinds: the abstract kind and
the field width are `REL32`'s, and the only difference is the extra term the addend
loses, read off the type itself. The write side needs nothing - mach never emits a
biased REL32, it only has to read them.

## [4.21.0] - 2026-08-20

### Changed

#### sema: a layout intrinsic adopts the width its binding declares (#2934, #2946)

`$size_of` / `$align_of` / `$length_of` / `$offset_of` folded to a flat `u64`, so
`val POINT_SIZE: i64 = $size_of(Point);` — **the example in
`doc/language/comptime-intrinsics.md`** — did not compile, and the prose beside it
promising the binding's width was simply false.

A layout measurement is now an **untyped comptime integer, exactly like an integer
literal**. It names a constant the compiler already knows, so putting it in a
narrower binding is a choice of representation rather than a conversion — the same
thing `val x: u8 = 5;` has always done. It is refused, never truncated, when the
measured value does not fit.

**This is what stopped every 32-bit target compiling.** `mach-std` selects
`usize` from `$mach.build.pointer_width`, which was always correct — 4 on
riscv32 — so `usize` was `u32` there while `$size_of(usize)` stayed `u64`, and
`memory.mach`'s `val step: usize = $size_of(usize);` failed inside the dependency
before any user code was reached. On a 64-bit target the two happened to be the
same type, so mach-std had been compiling **by coincidence**. It now builds for
riscv32/ilp32 with no change to mach-std itself.

The measurement is not repeated to do this: the coercion folds through the same
`layout_fn` resolver an array length and a `$if` gate go through, so a size
measured in a binding and the same size measured in a gate cannot disagree. The
fold is speculative and stays silent, so `$size_of(T)` inside a generic body — no
layout until the instantiation supplies `T` — commits the width and is
range-checked when the instance is checked.

`$offset_of` moves with its siblings but is checked later: a field's offset is
decided at lowering, so that is where its value is verified against the binding.
That check is new, and closes a hole it exposed — a 300-byte offset placed in a
`u8` was previously written as 44, silently.

An out-of-range diagnostic now names what was actually written: `literal 300` for
a literal, `value 300` for a measurement or a folded comptime path.

## [4.20.1] - 2026-08-20

### Fixed

#### driver: a reload cycle no longer leaks every dependency's parsed manifest (#3010)

#3001 fixed the retained reload cycle for a project with **no dependencies**. Its
regression fixture declares no `[dep.*]`, so it never reached dep resolution, the
cascade scan, or the per-dep export-step walk - each of which parses a
dependency's `mach.toml` of its own and dropped the table.

The shipped 4.20.0 fix therefore read a clean zero on the fixture and leaked
**~29.5 KB per cycle on any real project**. Measured on mach itself, 225 modules
and one `[dep.mach-std]`, through a counting allocator: 29577 bytes per round
before, zero after.

Four sites: `free_cascade_scratch` released the `tables` array but not the tree
under each slot, `resolve_dep` released none of its eight return paths, the
sub-dep scan dropped its table at the end of the block, and the per-dep
export-step walk plus the two `load_config` entries owned tables they treated as
borrowed. Three test helpers leaked the same way, which matters because a leaking
helper can mask a real leak in a counting-allocator test.

**The new fixture declares a real vendored dependency and asserts `dep_count > 0`
before measuring**, so it cannot quietly degrade into the no-dep fixture it exists
to complement. That assertion is the actual fix here: the defect was not that four
teardowns were missed, it was that the only test covering them could not fail.

## [4.20.0] - 2026-08-20

### Fixed

#### driver: a retained session's reload cycle returns to a steady state (#3001)

`analyze_project` + `dnit_project` on one retained `Session` grew RSS without
bound, ~7.4 MiB per cycle against a 222-module project. A language server runs that
cycle once per edit, so the growth was proportional to how long an editing session
lasted: mach-lsp reached ~550 MiB after 40 edits of one file and kept climbing.

**The report named the retained-analysis path, and 96% of it was the manifest
reload.** Measuring the two halves separately - the same allocator counting bytes,
the manifest loaded once outside the loop for one of them - split 7993 bytes per
round into 7646 in `load_manifest` and 347 in `analyze_project`. Both are fixed;
the cycle is now byte-for-byte flat.

**The parsed TOML table was never freed.** `load_manifest` parsed `mach.toml` into a
`toml.Table` and dropped it, because `std.data.toml` had no teardown to call
(briar-systems/mach-std#474 adds it). `manifest.parse` interns every string it
keeps, so the `Manifest` borrows nothing from the table and it can be released as
soon as the parse returns.

**Diagnostics were rendered on the success path.** The manifest parser composed a
`[target.linux]`-style label for every table it validated, and passed *fully
rendered error messages* into helpers that use them only on failure - so a
successful parse built and discarded a complete set of diagnostics. `parse_str_array`
and `parse_resource_path` now take the label and key and render only when something
actually fails, which is both the leak fix and the reason the work was pointless to
begin with.

**Expanded output paths were dropped after interning.** `resolve_build_unit` and
`check_collisions` expanded `{target.name}`/`{profile.name}` templates, interned the
result, and leaked the rendering. `join_path_canonical` leaked both of the trimmed
halves it joins, on every call.

`join_path_canonical` also returned a *borrowed* argument in its two degenerate
cases and a fresh allocation otherwise, so whether the caller had to free the result
depended on values no caller can inspect. It now always returns an owned string.

The regression test asserts an **exact** zero, not a threshold: a cycle that runs
once per keystroke has no such thing as an acceptable per-cycle residue, only a
longer wait before it matters.

#### Vendored frontends retain Mach's compiler version (#2954)

The driver, `$mach.version`, debug-info producer string, and CLI now read one Mach-owned
release constant instead of the embedding project's `[project].version`. A frontend
vendored by another tool therefore reports Mach's version rather than its host package's
version. Release tests pin the constant to Mach's own manifest.

### Added

#### Tooling can retain compiler-owned frontend analysis (#2996)

`driver.analyze_project` now runs load, resolve, and sema without executing build
steps or backend phases, and returns the retained project graph. Optional module
FQN roots enter the compiler's normal DFS, so open editor buffers outside the
selected artifact closure receive the same overlays, imports, comptime constants,
diagnostics, and semantic analysis as ordinary project modules.

### Changed

#### Project manifests no longer declare a minimum Mach version (#2953)

The undocumented `[project].mach` key and its toolchain-version check have been
removed. The check read the embedding project's version when the compiler frontend
was vendored, so it refused every ordinary `4.x` requirement under tools such as
mach-lsp. Root manifests now report `mach` as an unknown project key; dependency
metadata bearing the removed key is ignored. No replacement is planned here.
## [4.19.0] - 2026-08-10

### Changed

#### Artifact builds compile only their reachable module graph (#2967)

An ordinary artifact build now roots source discovery at that artifact's `entry`
and follows its active transitive `use` and `fwd` edges. Unreferenced files and
entries belonging only to another target no longer have to compile for the selected
build cell, so one project can contain disjoint host and accelerator artifacts.

`mach test` remains the deliberate whole-source check and collection path, while
tooling unions continue to root every declared artifact entry. The driver represents
those three contracts as explicit artifact, test, and union root policies rather
than independent widening flags.

### Fixed

#### Target-split executables select the right artifact on every host (#2955, #2961, #2981)

Whole-source builds no longer make the first artifact declaration load-bearing.
The manifest layer now owns primary selection for both current and legacy driver
paths and chooses the first artifact that declares the resolved target, while an
explicit artifact remains authoritative and retains the existing incompatibility
diagnostic. A single-product command such as `mach run` also infers an unnamed
artifact when exactly one declares the target; multiple runnable artifacts remain
an ambiguity rather than an order-dependent guess.

`mach init` now demonstrates the extension contract it documents. Binary scaffolds
use disjoint non-Windows and Windows artifacts, producing `bin/<name>` and
`bin/<name>.exe` respectively, while library scaffolds keep one all-target artifact.
mach's own manifest uses the same split, so `mach build .` on Windows produces
`bin/mach.exe` without an output override and `mach test .` needs no artifact flag.

#### Character literals lower at their coerced integer width (#2982)

Semantic analysis could coerce a character literal into its surrounding integer
type, but lowering still emitted the literal as `i8`. Wider arithmetic therefore
reached IR verification with mismatched operands, and a later conversion could be
classified from the coerced type while operating on the narrower value. Character
literals now take their IR width from the resolved expression type, matching integer
and floating-point literal lowering.

#### Final link requirements retain their exact allocation extent (#2977)

Filtering a link requirement's symbol claims now finalizes ownership in one place.
When shrinking to the exact retained count fails, the build returns an allocation
error and releases the original buffer instead of recording a pointer with an extent
the allocator did not create. Successful finalization records the exact allocation
used by teardown.

## [4.18.3] - 2026-08-10

### Fixed

#### Exported dependencies keep every symbol claim for a shared library (#2975)

The dependency cascade deduplicated link requirements by source, loader name,
and logical library, but discarded the later requirement in full. When two
native dependencies imported disjoint symbols from the same system library,
only the first dependency's claims reached the linker. The missing claims then
surfaced as unattributed dynamic imports even though both manifests declared
the library correctly. A Windows application combining GLFW and WASAPI exposed
the defect through their shared `kernel32.dll` requirement.

Exact duplicate requirements now retain a stable union of their symbol claims.
Each claim array remains independently owned while dependency manifests are
released, and allocation failure leaves the retained requirement unchanged.
The PE cascade regression covers both root-to-dependency and
dependency-to-dependency collisions on shared DLLs.

## [4.18.2] - 2026-08-09

### Fixed

#### SPIR-V copy-only merge values keep their declared type (#2939, #2969)

Phi destruction replaces an SSA phi with one `MIR_MOV` into its result on every predecessor edge. Those moves are sized for a physical register, not a typed value: an immediate `i32` edge may use four bytes while a vreg edge uses the eight-byte machine word. The SPIR-V emitter skipped copies while finding type authorities, propagated what it found, then fell back to each move's width. A component made entirely of copies had no authority to propagate and could therefore allocate one merge variable as `i64` while the value stored or compared through it remained `i32`. Mach either wrote a module `spirv-val` rejected or caught its own mismatch and refused a valid shader.

Each source-derived MIR vreg now retains the raw, module-local IR type id of its parameter or instruction result. The metadata is inert for machine targets. SPIR-V consults it only for copy destinations still untyped after concrete definitions and typed sources have propagated, so a comparison result remains a SPIR-V boolean while a copy-only phi component takes its declared numeric type. A second propagation types any synthetic temporary introduced while sequentializing a parallel-copy cycle; move width remains only the last fallback for genuinely synthetic values.

The exact loop-carried integer shader from #2969 now builds, and the three corpus cases quarantined by #2939 are restored to SPIR-V structural validation and golden coverage.

#### The darwin corpus legs could never have run (#2965)

`test-main.yml`'s darwin legs take a cross-built binary from the seed job rather than building in place, so they never run the `mach dep pull` a from-source build does, and their checkout has no `dep/`. Every other leg gets that pull for free from its own build, which is why the gap existed only on the two darwin rows and only became visible when those rows started running the codegen corpus at all.

It surfaced as a red leg rather than a quietly smaller run because the corpus refuses to start when a dependency it needs is absent, instead of skipping the cases that need it. That is the behaviour that made a missing step legible as a missing step.

The 4.18.1 release itself was unaffected: CD builds and publishes on the tag and completed with all five binaries, and this is the release-cadence test workflow that runs on the push to `main` beside it.

## [4.18.1] - 2026-08-09

### Fixed

#### A SPIR-V function body truncated its parameters instead of refusing (#2923)

Emitting a function body filled the per-block register file with `for (i < param_count && i < 16)`, so a function reaching that point with more than sixteen parameters had every parameter past the sixteenth silently dropped and read an empty register slot instead. It was unreachable only because `emit_function` refuses first, which made a load-bearing correctness guard look like defensive clamping: any change to that refusal turned it into wrong code with no diagnostic. It now refuses on its own terms.

The bound was also stated in four places rather than one, which is the defect #2748 closed reappearing at the site that fix did not reach. The cross-module call path carried a bare `> 16` rather than the named constant, so the two agreed by construction rather than by checking.

**The constant's own documentation was wrong, and that is what sent the issue at the wrong layer.** It said sixteen came from the emitter assembling signature operands into fixed arrays, so removing the bound read as a buffer resize. The real reason is the argument register bank. `abi/spirv.mach` is an identity convention where the argument at position `i` is classified into register `i`, since SPIR-V passes composites natively and has no frame to spill into, so a parameter position is a physical register id on this target. The shared MIR lowering caps those at `MAX_GP_ARG_REGS`, also sixteen. SPIR-V's own universal limit is 255, and reaching it means decoupling a parameter from the register model rather than widening a buffer.

That shared cap turned out to be unguarded in a way no target owner would expect. `abi_gp_arg_reg` reads a convention's bank into a fixed `[16]isa.Register` and range-checks the index **after** the fill, so a convention publishing a wider bank overruns that array before anything rejects it, from a one-line edit in a target's own file. A test now walks every registered convention against a deliberately oversized scratch and fails if any publishes a wider bank, and it refuses to pass if it checked nothing.

#### A COFF long section name was space-padded, and llvm refused the object (#2952)
The PE/COFF long section-name form is a slash followed by an ASCII decimal offset into the string table. mach right-justified the decimal in the seven bytes after the slash and padded the left with spaces, so a name over eight bytes came out `"/      4"`. binutils reads that by skipping the spaces. llvm does not: `llvm-readobj` and `llvm-objdump` both answer `invalid section name` and decode nothing, so every `x86_64-windows` object carrying a section name that long was unreadable by the tools the corpus is grounded in while `mach build` reported success. `.rodata.cst` is eleven bytes, so this reached every object with a constant pool.

It went unnoticed because nothing external had ever read a mach COFF object. The corpus's `x86_64-windows` column has no goldens on a linux developer host, which declines the target, and its CI leg had never started (#2948), so the first layer A run on that target is what refused. That is the same shape as the ELFCLASS32-on-Elf64 writer that motivated layer A: a format only its own reader had ever checked. The field is now pinned by byte in a unit test, because two readers disagreeing about padding is precisely what stayed invisible.

#### A float constant typed through an alias says why it does not fold (#2937)

`#2918` made a comptime float carry the IEEE width its payload is at, which means the pre-type passes have to read that width from the annotation spelling. That is exact for a literal `f32` or `f64`, because a primitive wins over scope in type position, and it is not readable when the type arrives through a `def` alias: no type exists yet to read the alias through. Such a binding is therefore skipped rather than bound at f64, which would export a constant that disagrees with the one the program computes.

The skip is right. What was wrong is that it left no trace, so a use of the name at that stage reported `identifier is not a comptime constant in scope` - which is false in both halves. `X` is a comptime constant and it is in scope, and only its width is unreadable this early. A reader acting on that message goes looking for a declaration that is already there and already correct.

The pass that skips is the only place that knows why, so it now records the name and the use site reports the reason. Nothing else changes: the value still folds wherever types are known, a name that was never declared still reports absence, and a later pass that does bind the name reports nothing at all.

Following the alias by name in the loading pass would answer sooner and would be wrong: at that stage nothing says which declaration a spelling denotes, and reading a name-keyed table for the answer is the mistake #2764 documents.

#### A folded cast records the signedness of the type it casts to (#2935)

`int_ct` in the lowering fold built its `CTValue` without setting `int_unsigned`, and a `var` record default-initialises to zero, so every constant produced by a folded cast claimed to be signed - including a cast to `u64`. The field exists to tell a negative value from a magnitude above i64 range, and those two share a bit pattern, so a wrong answer there is unrecoverable by anything downstream. Its two sibling constructors, `make_int_value` and `ct_float`, each set every discriminating field they own.

It changes no output today, and that is stated rather than assumed. `int_ct` is reachable only from `convert_const_scalar`, whose single caller reads the destination type for signedness rather than the field, and every other reader of `int_unsigned` is fed by `comptime.eval`, which does not route through it. Compiling the tree with a compiler built before and after produces byte-identical objects, 225 of them, on x86-64.

The issue this closes was filed describing a different defect: that a comptime integer is not evaluated at its declared width, so `val X: u8 = 200 + 100` errors rather than wrapping. That does not reproduce. The constant wraps at its declared width and agrees with the same computation at run time, including through division and shift, which are the operations where narrowing once at the end would differ from narrowing at each step. The refusals in the comptime evaluator fire at i64 and u64 range, matching the literal-range rejection they were built beside, and a `u8` computation never reaches them.

#### The compiler was silent both times a pass dropped a value and missed a use (#2930, #2931)
`#2749` was an `i32x4` accumulator on x86-64 that came out holding the multiplier. `#2917` was a conditional float merge on riscv64 that read its register undefined. Both were silent wrong answers, both were found by running a program, and `--verify-ir` exited 0 on both reproducers. The pass mistake behind them is ordinary. Being undetectable was not.

The instruction pool keeps every instruction a pass ever created, detached ones included, so an operand naming a dropped value still resolves and reads as an ordinary use. Only the block lists say what reaches the back end, and nothing measured operands against them. The one check that could have was dominance, which walked block bodies and terminators and never phi lists, and returned early for a phi on top of that, so a phi incoming naming a dropped value was invisible twice over. It also rode the `full` flag, so it ran only in the post-DCE stages.

`VC_DANGLING_OPERAND` now builds the live set once per function from the block lists and scans every live instruction's operands against it. It needs no dominator tree and no reachability, so it is always on and holds at every pipeline stage rather than only some of them. Dominance no longer exempts a phi: an incoming is measured at the END of the predecessor the pair names, which is the point the value has to be live out of for the edge copy to read it.

Phi destruction had the matching hole and is what turned the IR defect into wrong code rather than a build failure. `lower_block_phis` searched a phi's operand pairs for the predecessor edge it was emitting and, finding none, moved on with no copy and no error, while the four other malformed inputs in the same function each fail the build. Out-of-SSA is total, so a merge register that is not defined on every path in is a malformed input rather than a case, and it now errors with the phi's block, the predecessor and the result vreg, since the pass that dropped the incoming is well upstream of MIR lowering.

Both are diagnostic. Object output is byte-identical per target across x86-64, aarch64 and riscv64.

### Changed

#### A cross-platform executable needs one artifact per extension convention (#2959)
An artifact's `out` is one literal string and every target in `targets` resolves it the same way, so an executable that ships on Windows and anywhere else cannot use `targets = ["*"]`. `bin/app` gives Windows a file it will not run until someone renames it, and `bin/app.exe` gives linux and darwin a binary called `app.exe`. The answer is two stanzas with disjoint `targets` lists, which works today and needed no compiler change: mach does not append an extension behind the author's back, and a template variable for it was considered and rejected as more magic than it buys.

`doc/manifest.md` now says so on the `out` row and in a section that shows the two-stanza form with what it costs. The stanzas differ only in `out` and `targets`, so a `link` or `need` added to one and not the other diverges on Windows alone. Every new target has to be added to the right list by hand, since neither can use `*`. And the artifact name differs between them, so `$bin.name` reads `app` on most platforms and `app-windows` on Windows.

mach's own `mach.toml` had the defect it now documents. It declared `out = "bin/mach"` with `targets = ["*"]`, so a Windows build from the repository's own manifest produced an extensionless `bin/mach`. CI never caught it because every Windows leg passes `-o` explicitly, so the manifest's `out` was never what named the Windows binary and the project worked around its own bug. The manifest is now split, and `mach build . --target windows-x86_64` with no `-o` lands at `bin/mach.exe`.

Splitting mach's own manifest is what found #2961, and is deliberately not part of this change. `mach build` enumerates artifact-by-target cells and filters them, so each platform gets its own stanza with nothing named on the command line, but `mach test` links the whole source tree and answers "which artifact is primary" separately, in more than one place, and only the planner asks whether the artifact supports the target. On a host the first-declared stanza does not declare, a test run refuses. The documentation states that limitation where it recommends the split, and the repository keeps its single artifact until the selection has one owner, rather than shipping a shape its own test command cannot run or the flags that would hide it.

#### The integration suite is retired, and a linking suite replaces the part the codegen corpus cannot reach (#2903)
`int/` and `tools/` are deleted. The unified codegen corpus at `test/` answers what the compiler computes - 91 cases through structural validation, golden disassembly against an external decoder, and differential execution against a C reference at both pipelines on every target with an engine - and 57 of the 176 integration cases were asking that same question in a per-project shape that cost a directory tree and minutes of CI each. The suite held 176 case directories under 174 distinct names, since `shell` and `step` each existed once under `regression` and once under `surface`.

**It catches what it was built for, demonstrated rather than asserted.** `convert/f2u_high` converts floats above 2^31 and 2^63 to unsigned, which is the range the rest of the convert group deliberately stayed below while #2909 was open. Reverting that fix's encoder change and rebuilding makes the case disagree with the C reference at both pipelines while `convert/f2i` stays green, which is the coverage gap and its closure in one measurement. The boundary itself is not probed for evidence: at exactly 2^31 and 2^63 the x86 integer-indefinite value equals the correct answer, so it agrees with a broken lowering and is kept only as a control beside the values above it.

Bringing the corpus up to current `dev` moved six goldens for reasons the compiler changes own: the x86-64 float-to-unsigned expansion (#2909) in `convert/f2i`, `float/special_f32` and `float/special_f64`, the rv64 conditional float merge (#2917) in `vec/vec_scalar_mix`, and comptime floats evaluating at their declared width (#2918) in `comptime/ct_runtime_agree` and `convert/f2f`.

It also found two defects nothing else had. `cmp/branch_nest` built and validated for spirv before 46cd5558 and does not after, and `float/cmp_f32` and `float/cmp_f64` clear the #2910 boundary they were skipped for only to stop at the same merge-slot fault (#2939). `mem/rec_layout` reaches a refused pointer-to-record parameter (#2940) now that #2914 no longer stops it earlier. Twenty spirv skips came out because the defects they named are closed, so 78 of the 91 cases carry that column against 58 before. The four `cmp/cmp_*` cases go back to brace-literal arrays, which they had been written around while #2911 was open, so the mach source and its C reference are line for line again.

The other 65 are not codegen facts and no checksum reaches them: an import table, a GOT or IAT slot, a Mach-O load command and section type, a `PT_GNU_RELRO` span, an archive member selection, a `.symtab`, a raw flat image, and an object, archive or import library that clang, gcc, llvm-ar or mingw produced. Those move to `test/link/`, which asks that one question and refuses everything else.

**The rule the split was made against**: an integration case earns its place only where the property cannot be observed by building and looking on a developer's own machine. Cross-compilation, linking and foreign toolchains qualify. A front-end diagnostic, a comptime fold, a reflection walk, an inline-asm body and an optimizer decision do not, and cases for those are gone rather than moved. All 111 that did not move to `test/link/` are classified by disposition in the pull request: 57 the corpus now answers, 37 that are front-end or middle-end facts the compiler's own tests assert, 14 driver and toolchain checks that are simply gone because building and looking observes them, and 3 that are coverage genuinely lost rather than replaced. Those three are the x86-64 flags probe, the darwin and linux syscall conventions an inline-asm `noreturn` body depends on, and the console write `syscall-inline-asm` measured. #2944 restores them, together with the dudect timing harness that lived under `int/ct/` and was never a case.

**One registry.** `test/engines.conf` is now the single source of truth for both suites and for CI. It grows a `cadence` column, and the workflow leg set is generated from it, so registering a target is one row and no workflow edit - which the file's header already promised and CI was the last place to make false. A CI leg is a runner rather than a target row, because the corpus driver already selects every target a host can serve: the five `ubuntu-latest` rows are one job covering all five, not five jobs rebuilding the same compiler. A runner whose rows disagree about cadence is a refusal rather than a silent pick.

**A leg is a machine and a target is what a case builds**, and those are separate axes because a cross-compilation case exists precisely where they differ: `pe-import-claim` runs on `x86_64-linux` and builds `x86_64-windows`, and reading its import table needs no Windows runner. Rows with `engine none` - spirv, mos6502, riscv32 - are targets and never legs. There is no flag that overrides an engine: a run claiming it exercised a leg has to have exercised it, which the old suite's `--runmode` override made negotiable.

**Two lanes that could stop running now cannot.** Checking that every case declares the `[target.<t>]` block each leg builds, and that a pinned run can resolve every git dep any case declares, were separate scripts a workflow step invoked. #2353 and #2729 are each a year of a lane believed to be running that had never once started. Both now run inside the driver before it builds anything.

**The pin source collapses to the repo's own `mach.lock`.** The second lock existed for one dependency of one case that cloned a sibling repository over the network, and an upstream rename in that repository turned every open pull request red (#2831). That case is not in the new suite, and the driver refuses a pinned run naming a dependency the root lock does not record.

**A pin nothing can install is a wish, and every leg proved it.** The runner images carry llvm 18 and spirv-tools 2025.1 on ubuntu and llvm 20 and no spirv-tools on windows, against pins of llvm 22 and spirv-tools 2026.3, so all three legs refused to start (#2948). The refusal was right and stays. `tools.lock` gains a `source` row per pinned tool saying where that version is obtained, `run.sh --tools` prints the rows a given selection reaches, and `ci-tools.sh` installs from exactly that, so no workflow carries a copy of a version and none can install one thing while the driver demands another. LLVM comes from apt.llvm.org on linux, the llvm-project release on windows, and homebrew on darwin with the major it produced checked against the pin rather than trusted. SPIRV-Tools comes from Vulkan SDK 1.4.357.0: SPIRV-Tools tags no 2026.3 release and attaches binaries to none of its releases, and LunarG's apt repository is amd64-only and several SDKs behind, so the SDK tarball is the only thing that serves the pin, which `tools.lock` records along with why.

**Which leg carries a target is the registry's answer, and now it is the only one.** The corpus driver selected by host capability, and a target with `engine none` needs no execution host, so `spirv`, `riscv32` and `mos6502` were recomputed on the windows and arm runners as well as the one `engines.conf` assigns them. Two rules read one file and disagreed. The `runner` column is now the assignment and host capability is only a check: `run.sh --runner <label>` covers exactly the rows the registry gives that label, refuses loudly naming any row this host cannot serve rather than substituting a set it can, and names every row it was not assigned, so a leg a run was never applicable to and a leg it was dropped from do not look alike. Each CI job passes the label of the runner it is already executing on and no target list at all, since a workflow that names a leg is a workflow that can claim a leg it never ran. **Windows accordingly needs no spirv-tools**, and that is the reason rather than a side effect. What it removes from the windows and arm legs is an incidental cross-host check that a compiler built there emits the same module as one built on x86_64, which the corpus never claimed and which belongs in an explicit comparison rather than in a selection accident.

**The four targets no developer host can execute now have goldens.** `aarch64-linux`, `x86_64-windows` and both darwin targets were never selected on the linux host that blessed the corpus, so layers A and B had never run for them and their columns would have failed on the first green leg rather than reported. Layer B needs no execution, only the object and an external decoder, so all four are blessed from one host: 364 goldens, and the first layer A run over them is what found #2952.

Every run of either suite writes a coverage matrix naming the engine behind each cell, and every CI leg uploads both.

Three things kept their behaviour and changed address. `int/observability.md` is `doc/design/test-observability.md`, since the relationship between a defect class and the observation that can see it was never a property of a harness. `int/lib/check-determinism.sh` is `test/determinism.sh`, since it guards the incremental build path rather than integration. And `int/lib/cc.sh`, the host and cross C toolchain resolver every foreign-object case builds through, is `test/link/lib/cc.sh`.

Two measurements lost their guard and say so where they are claimed. `doc/language/secrecy.md` recorded a dudect-style timing harness at `int/ct/`. It ran on demand and never in CI, and it is gone, so the empirical claims there are now marked as measurements taken once. The x86-64 flags table in `x64/encode.mach` was transcribed from a probe run against real hardware, and nothing re-runs that probe. Restoring it belongs in a host-executed unit test, since the experiment only means anything on the ISA it executes on.
## [4.18.0] - 2026-08-08

#### A whole `#[uniform]` or `#[storage]` block crosses a call by value (#2922, #2926)
Handing a descriptor-bound block to a helper, `o = from_uniform(block)`, was refused for `spirv`, and so was assigning one whole record to another before #2911 landed. Reading a block's members one at a time worked, which is what made the refusal look like a design position rather than the two lowering faults it was.

The first is an address materialization. A global in a value position had its symbol LEA'd into a register before the argument or return placement was made, which is a repair for a machine whose move records no relocation for a symbol operand. On a logical-addressing target it destroys the only reference the emitter can name, so `MIR_GEP` off a symbol arrived where a whole-object transfer should have. It is now gated on `MachineModel.flat_addressing`, the same axis that gates the float materialization (#2655) and the aggregate member walk (#2649), so the transformation is gated rather than the target. Every machine target's output is byte-identical, object for object, across five targets.

The second was hiding behind the first. A descriptor-bound block's storage is declared with a **Block-decorated struct carrying its member offsets**, which is a different type from the plain struct the same `rec` has in a signature or a local, and the two cannot share an id because the decorations are part of the type's identity. A load that re-derived the type from the IR produced an `OpLoad` whose result type did not match its pointer: a module `spirv-val` rejects and the compiler wrote without complaint, for a whole-block copy that already compiled. A load now reads the variable's own declared type and `OpCopyLogical` carries the value to the type its position or its destination takes, which is the operation SPIR-V defines for exactly that crossing and which is defined only between logically matching types.

One more fault came with them. The emitter's write scan lists the operand positions that only READ, and it listed them for `MIR_LOAD` and `MIR_GEP` alone, so a whole-object read through `MIR_MEMCPY` or `MIR_AGG_LOAD` counted as a store: a `"readonly"` storage block passed by value was refused for being written, and a storage block read whole lost the `NonWritable` decoration that lets a vertex stage read it without `vertexPipelineStoresAndAtomics`.

The refusal's own text is gone with the rule it stated. It said an aggregate assignment lowers to a byte copy, which stopped being true when `MIR_MEMCPY` (#2911) and `MIR_AGG_LOAD` / `MIR_AGG_STORE` (#2914, #2915) gave the target whole-object transfers, and a copy between two objects whose types do not match logically is refused by `emit_memcpy` under the reason that is actually its own.

### Changed

#### A target owns its own type definitions, and `#[spirv_op]` becomes `#[op]` (#2888)
The compiler knew what a sampler was. `src/lang/type.mach` carried a name grammar (`[i|u](sampler|texture|image)<dim>[ms][array][shadow]`), an `ImgForm` reader, a `TypeImage` payload, dimensionality and form enums, and a word list to print a handle back. None of it belonged to a language, and the consequence for a shader library was that it could not add a handle type, could not name a dimensionality, and could not add an instruction without a compiler release.

The operations half of this moved in #2891. This is the types half. `TargetDefs` grows a type-constructor table beside the operation one, with the same contract and the same two readers: the front end closes the value set so a misspelled constructor is a compile error at the declaration, and the back end mints the type from the same row. A row carries an operand LIST rather than just an arity, because a constructor may compose over another type, and an entry is either a literal word or the tag of the constructor a type operand must name. It also carries a refusal hook, which is how a target says why it cannot emit a combination its constructor spells.

A **bodyless `def` carrying `#[handle(target, constructor, operands...)]`** declares a type the owning target mints:

```mach
#[handle("spirv", "image", TEXEL_F32, DIM_2D, NO_DEPTH, NONARRAYED, SINGLE_SAMPLED, SAMPLED)]
pub def Texture2D;

#[handle("spirv", "sampled_image", Texture2D)]
pub def Sampler2D;
```

`def` is the carrier rather than an empty `rec` because it already means "this name denotes a type" and promises no fields and no storage. An empty `rec` promises storage, fields, copyability and nestability, and an attribute retracting all four would make the declaration form assert the opposite of the truth.

`Sampler2D` **names** the image it wraps rather than restating that image's operands, so there is one statement of the shape and the two cannot disagree. That required a real change to how a decorator argument is read, since an argument is an expression position and a bare type name was refused with `` `Inner` is a record type, not a value ``. The change is scoped to this directive and to an argument that names a handle: a type name in `#[align]` is still refused exactly as it was.

The rules a handle carries are fixed and closed, never varied per declaration, and each follows from the one fact the directive states, that the program does not own the representation: no fields, no indexing, no construction, no local binding, no record or union field, no pointer or array around one, and an extent the target declares. On a target that mints no such type the declaration is inert, so a library of handles still compiles for a CPU.

The four refusals the old grammar carried by name survive, re-keyed to the operand that causes each rather than to a spelling, so a depth image, a multisampled image, a `Rect` / `Buffer` / `SubpassData` dimensionality and a storage image are each refused at the declaration with what SPIR-V would need instead. Two further checks close the operand words themselves, which a grammar did not need: an operand is any comptime word a declaration folds, so a value outside the set the target emits would otherwise be written into the module verbatim.

**The name grammar is gone in the same change.** `sampler2d` and its relatives no longer exist, `src/lang/type.mach` loses 495 lines and carries a target-neutral `TYPE_HANDLE` whose payload is a constructor tag and opaque operand words it never reads, and `#[spirv_op(set, name)]` is now `#[op(target, set, name)]` with no alias. Carrying the target as a string in the source rather than in the directive's name is what leaves the front and middle ends unaware of anything but the machinery.

A textured shader emits a **byte-identical module** across the migration: the sampled-image fixture built with the old spellings and with the new declarations produces the same 3984 bytes, and `spirv-val --target-env vulkan1.3` accepts both.

#### A refused layout intrinsic now says which position refused it, and why (#2857)
`a layout intrinsic has no value in this position: it measures a type, which only a type position resolves` was true of every position and is now true of one. A **declaration-scope** `$if` still cannot measure, because it selects which declarations exist and that is decided before any type is laid out, so it says that instead and points at the position that does work. `$offset_of` is named apart, since it is unavailable for a different reason - a field offset is decided at lowering - and a message about type checking would be a stale explanation the moment the resolver exists.

Two limits are filed rather than left implicit: `$length_of` still does not fold in a gate (#2875), and no declaration-scope gate can see a type at all, which is shared with type queries and comparisons (#2876).

#### A target now owns the operations it defines (#2888)
The compiler knew what a SPIR-V instruction was. `src/lang/spirvop.mach` sat outside the target holding 41 hand-written string comparisons that mapped an instruction name to a number, and the front end read it directly. Adding an instruction meant editing the compiler, so a shader library could not add one at all.

The table now hangs off the ISA vtable and the target fills it. It reaches the front end as data on the comptime context beside `pointer_width`, for the reason stated there: it is a target machine fact the frontend needs, and the frontend has no target. So `fe` names no back end, and unlike before it holds no SPIR-V numbers of its own. `src/lang/spirvop.mach` is gone, and the IR carries the set tag and opcode under target-neutral names.

An instruction's arity is now checked, which nothing did before. The decorator's contract is that operands come from the parameters in order, so a declaration whose parameter list is the wrong length assembled the instruction with the wrong operand count. The family looks uniform and is not: `Reflect` takes two operands where `Refract` takes three, and `FMin` two where `FClamp` takes three.

Emitted output is unchanged. Every machine target is byte-identical, 224 objects each across x86-64, arm64 and riscv64, and the SPIR-V fixtures emit the same bytes.

This is the first piece of #2888. Type constructors, the `#[handle]` and `#[op]` declarations, and the bodyless `def` are not here.

### Fixed

#### A float converted to an unsigned integer is value-preserving across the whole range (#2909)

x86-64 has no unsigned truncating convert, and `encode_float_conv` ignored the destination's signedness, so `MIR_FP_TO_SI` and `MIR_FP_TO_UI` both selected the signed `CVTTSS2SI` / `CVTTSD2SI`. Every source value at or above `2^31` for `::u32`, or `2^63` for `::u64`, exceeded the signed destination range and returned the x86 integer-indefinite value silently. `(3000000000.0::f64)::u32` gave `2147483648` where `doc/language/operators.md` promises a value-preserving conversion wherever the value is representable, and it is.

A sub-64-bit unsigned destination now converts at 64-bit width and the store keeps the low bytes. A 64-bit unsigned destination takes the two-arm sequence: below `2^63` it converts directly, and at or above it converts `x - 2^63` and adds `2^63` back. The boundary is a pooled constant read by both the compare and the subtract, a scratch register holds the biased copy so an allocated source is never written, and a NaN source takes the direct arm because `UCOMIS` sets CF when unordered.

The boundary itself is the trap this hid behind: at exactly `2^31` and exactly `2^63` the indefinite value equals the correct answer, so a test probing only the boundary passes while the entire range above it is wrong. riscv64 was correct throughout, because `fcvt.wu.d` and `fcvt.lu.d` exist and were selected.

#### A comptime float is evaluated at its declared width (#2918)

`CTValue` held a float in a bare `f64` with no width, so every float constant was computed at double precision whatever its declared type, and narrowing happened only at the far end when the constant was emitted at its IR type. A constant and the identical computation performed at run time therefore disagreed: `val B: f32 = A - 16777216.0` folded to `3f800000` where the running program produces `00000000`.

The value now carries the IEEE width its payload is at, beside the signedness the integer side already had. An untyped float literal adopts the context width, so an all-literal `f32` chain is an `f32` chain from its first literal, and every operation reconciles its operands to the shared width and rounds both operands and the result. Rounding once at the end is a different and still-wrong answer: `1.0/3.0*7.0 - 2.0` at `f32` gives `3eaaaaab` rounded once, indistinguishable from rounding nothing, and `3eaaaab0` rounded at each step. Mismatched declared widths are refused rather than folded at a guessed width, since mach has no implicit widening.

#### A conditional float merge is written on both edges on riscv64 (#2917)

The vector placement stage rewrote each block's phi operands and terminator immediately after filling that block, against a replacement map that is only complete once every block is filled. A lane read's replacement is recorded when its own block is walked, so a use in a lower-indexed block kept an identifier that no longer existed, and phi destruction then emitted a copy only for the incoming it could resolve and none for the other edge. The merge register was read unwritten on the not-taken edge, at `-O2` only, on a target with no 128-bit vector unit.

The per-block rewrite is replaced by one whole-function pass after the fill loop, which is the mechanism the gap-operator stage already grew for the same defect class.

#### The IR verifier holds an aggregate bitcast to one size (#2899)

`check_convert_width` judged a bitcast by `type.bit_width`, which answers `0` for pointers, arrays, structs, unions and functions, and bailed on the zero, while the sibling class check asked only that both sides were aggregates. Between them nothing held an aggregate bitcast to one extent, so a 16-byte struct reinterpreted as an 8-byte one passed the verifier and reached codegen. The reason it had stood is that an aggregate's size is a layout answer needing a target, and the verifier was never given one: it now carries `VerifyOpts`, and the equal-size test runs before the zero-width bail so a zero-sized aggregate is judged like any other.

#### A shader built at `-O0` and was refused at `-O2` (#2921)
Three sequential array loops in one function built cleanly for `spirv` at `-O0` and at `-g`, and `-O2` refused them: `a loop whose exits do not reconverge on one block is not yet supported by the SPIR-V target`. `-O2` is what ships, so a shader that only compiles at `-O0` does not work, and a profile that reorders and simplifies must not turn an expressible function into an inexpressible one.

Two defects, both raised by the same case, and they answer different questions.

The **auto-vectorizer had no business running on a logical-addressing target**. It rewrites an element-wise loop into a runtime-guarded vector copy plus a scalar remainder, and both halves are byte-oriented: the alias guard compares the two ranges' END ADDRESSES, and the fast copy re-reads an element pointer as a packed vector. SPIR-V has neither -- its pointer names one object at exactly one pointee type -- so the rewrite produces IR the back end cannot express at all. The pass asked only `has_v128`, which spirv answers yes because it really does have vector types and vector operators. Having vector registers and addressing memory as bytes are two questions, and the pass now asks both: `flat_addressing` gates the transformation, so every machine target keeps its vectorization byte for byte and the logical one stays scalar.

The **structurizer's loop-merge search was also too weak**, independently. What the versioner produces is a guard picking between two copies of one loop, both branching straight to the block after them. That flow is reducible and every loop in it has exactly one exit, so SPIR-V can express it: neither header dominates the shared block, but a block interposed on a loop's own exit edge is dominated by that header by construction, and the loop reconverges there while the shared block stays the selection's merge. The reconstruction already had that mechanism for a merge block another construct had claimed, and simply did not reach for it here. It refused instead, which is what the reported error was.

The vectorizer's shape is the one the reconstruction met first, so fixing only the structurizer moves the refusal to the access chain rather than removing it, and fixing only the gate leaves a legal shape refused for the next pass that produces one. A gep whose whole index list is a leading `0` also stopped reporting itself as `an access chain of more than 8 levels`, which it never was.
}

#### A SPIR-V value is typed by what defines it, not by a MIR width (#2919, #2920)
Two modules the compiler wrote while reporting success, and that only the external validator refused. A `for` loop whose counter is 8 or 16 bits allocated the counter as a 64-bit variable while its increment and its bound stayed narrow, so the comparison mixed bit widths. A `:~` between two 16-byte vector types declared an `OpTypeInt 128`, which SPIR-V has no form for, beside an `OpBitcast` that was itself typed as the vector it read rather than as the one it produces.

Both reconstruct a type from a **MIR byte width** at a point where the value's real type lives somewhere else. A phi merge materializes its constant at the machine word because a sub-word write to a machine register leaves the upper bits unspecified, which is a statement about a register file SPIR-V does not have. The emitter already knew a copy is not the source of type truth and skipped register copies, but not immediate ones. A conversion reconstructed its source type unconditionally, and interning a type declares it, so a 16-byte source width put a scalar integer in the module the instruction never read. And `compute_vec_lane` describes an instruction by its first vector operand, which is right for every instruction whose two sides share a shape and wrong for the one whose operand shape is exactly what it discards.

**The emission point now refuses rather than writing an invalid module.** `type_int` and `type_float` return 0 for a width SPIR-V has no type at, on the same terms `type_vector` already returns 0 for a component count no Shader module may declare, and the arithmetic and comparison forms refuse an operand whose own type is not the one its position declares. A width guard alone could not have seen the loop counter, where every individual type was legal and only the pairing was wrong.

Every machine target's output is unchanged byte for byte: 675 objects across linux-x86_64, linux-arm64 and linux-riscv64, plus a vector-reinterpret fixture built for all three, which is the shape the shared lane descriptor touches and which mach's own source does not contain.

#### An aggregate is passed and returned by value on the SPIR-V target (#2914, #2915)
`fun sum(p: Pair) u32` was refused for `spirv` with an addressed-memory diagnostic, and `fun make() Pair` failed earlier still with a bare `spirv.emit: unreadable move source` that named no opcode, no function and no position. A shader API where a record cannot cross a call in either direction is not a finished one.

Both come from the shared ABI lowering describing every aggregate placement in **bytes**. An argument was copied into an outgoing stack frame in 8/4/2/1-byte chunks, and a return was materialized into a caller-supplied sret slot and copied out of it. SPIR-V has no frame to build the first in and no pointer to follow for the second, and it never needed either: a composite is passed by value natively, as an `OpFunctionParameter` of the record's own type, and returned by value as an `OpReturnValue` of it.

The lever is the calling convention, which is where every other aggregate placement is already decided. `abi.CLASS_AGG` says the object travels as **one value** in an argument or return position, at its own type, and the spirv convention returns it for an aggregate. It is deliberately not a machine-model property: the addressing model does not settle a calling convention, and sysv64 and win64 already disagree about aggregates on one machine. A future target that passes composites whole declares the class in its own convention file and inherits the whole path.

MIR carries the transfer whole through `MIR_AGG_LOAD` and `MIR_AGG_STORE`, the calling-convention siblings of `MIR_MEMCPY` (#2911). Neither carries a byte count, unlike `MIR_MEMCPY` and `MIR_MEMZERO`, and that is the contract rather than an omission: those two are expanded into a sized run on a flat target, there is no expansion of these anywhere, and a byte count is exactly the fact the class exists in order not to use.

The unlocated internal error was a diagnostic bug in its own right, so it is fixed independently of the feature. Every refusal the SPIR-V emitter raises from inside instruction emission now goes through `mir.instr_refusal`, internal errors and declared unsupported features alike, so each one names its opcode, its function and its source position.

Every machine target's output is unchanged byte for byte: 224 objects each on linux-x86_64, linux-arm64, linux-riscv64 and windows-x86_64, and 225 each on darwin-aarch64 and darwin-x86_64.

#### A comparison result crosses a call and a return boundary on the SPIR-V target (#2910)
`mix(h, x == x)` compiled for `spirv` handed the `OpIEqual`'s `%bool` straight to an `OpFunctionCall` whose callee declares `%uchar`, and `ret x == x` from a `u8` function returned one out of a `%uchar` function. `spirv-val` rejected both. Neither is float specific: an integer comparison did it too.

A SPIR-V comparison yields an `OpTypeBool`, which is abstract and has no storage layout, so it cannot be an argument or a return value where a byte is declared. Every other target computes a comparison into a 0/1 byte in a register, where the value widens by zero extension and nothing has to be reconciled. The emitter already converted at every position that knows the type it is converting to: a store to a variable, a store through a pointer and a store into a record member all emitted the `OpSelect` that turns the boolean into the declared type's 0 and 1.

The two positions that did not are the two that go through the ABI pre-coloring's nominal register file, and they share one cause. That file is written by moves emitted at the machine word, which cannot type the value, so it already carries an immediate unmaterialized and mints the constant at the use site with the width the declaration asks for. A boolean now rides the same way: the register slot records that it holds one, and the use site - the `OpFunctionCall` that knows the callee's parameter types, or the `OpReturnValue` that knows the function's result type - widens it, or leaves it alone where the declaration is itself a boolean. Comparisons are still typed as booleans, so `OpBranchConditional` keeps receiving the real `%bool` the specification requires there.

#### `$length_of` folds in a comptime gate, and a gate folds the same way in both passes (#2875)
`$if ($length_of([4]f32) != 4)` was refused, in a function body and at module scope alike, with `` `$offset_of` has no value in a comptime condition `` against an operand that is plainly a fixed array. `$size_of` and `$align_of` had folded in a gate since #2857, so the one layout intrinsic that counts elements was the odd member of the set.

Lowering walks a `$if` chain by evaluating every gate again, so a layout gate is measured twice: once by sema, choosing which arms are type-checked, and once at lowering, choosing which arms become code. Lowering's layout resolver answered `$size_of` and `$align_of` and returned "not mine" for `$length_of`, and the evaluator renders that as `$offset_of`'s refusal. It now answers the count from the operand's `element_count` over the sema type, which is where an element count belongs: how many elements a type holds is a property of the spelling and is the same on every target, unlike a size, which is measured through the IR against the target's layout.

That exposed the second half. Lowering reads the operand's type out of the slot sema stamps on it, and the ordinary sema fold, the path a plain layout gate takes, folded the gate without typing it first, unlike the two folds beside it. So the operand carried no type at lowering, where `$length_of` read no count and `$size_of` silently measured **zero**: `$if ($size_of([4]f32) == 16)` type-checked its true arm in sema and then lowered its false one, with no diagnostic from either pass. A gate sema folds is now a gate sema typed, so the two passes read the same measurement and select the same arm.

#### `--pie` and dynamic linking on a loaderless OS are refused by name (#2898)
`mach build --pie` on a freestanding ELF target failed with `elf: PIE program headers exceed the one-page header reservation (too many load segments)`. That was wrong in both clauses. There were four load segments, not too many, and the reservation was not a page: freestanding declares `page_size = 1` because bare metal has no paging, so the check refused whatever the image contained. On riscv32 a third answer arrived first, the ELF32 dynamic-image message. None of the three named the reason.

The reason is one sentence. A position-independent executable exists to be relocated by a program loader when it maps the image, a dynamically-linked one to have its imports resolved by one, and a shared library to be loaded into something else. `os = "freestanding"` has no loader at all, so each of those is a category mistake in the request rather than a layout that did not fit, and someone passing `--pie` to a bare-metal build should be told which mistake they made rather than shown a segment count:

```
error: link: a position-independent executable needs a loader to relocate it, and os = "freestanding" has none
error: link: a dynamically-linked executable needs a loader to resolve it, and os = "freestanding" has none
error: link: a shared library needs a loader to map it, and os = "freestanding" has none
```

The refusal reads `os.OsVTable.mapped_by_loader` (#2895) in the linker, at the one line that picks the writer family, so the fact stays in one place and any future no-loader OS inherits it without an object-format writer being touched. It also settles the underflow #2895 left standing: `header_segment_vaddr` frames the header block a page below segment 0, which at a base address of 0 wraps to the top of the address space, and the PIE and dynamic ELF writers still computed it unconditionally. They were kept off it only by the reservation check happening to fail first. With the request refused before a writer is chosen, neither writer is reachable on a loaderless target at all, so the precondition holds by construction rather than by arithmetic accident.

Every linux, darwin and windows image is unchanged byte for byte, `--pie` included, as are freestanding `of = "elf"` and `of = "raw"` static images.

#### A freestanding target can select `of = "elf"` and link, on every architecture (#2895)
`os = "freestanding"` declares `page_size = 1`, and that is deliberate: bare metal has no paging, so segments carry no alignment obligation and 1 packs them tightly in a flat image. The ELF writer read that length as the size of the one-page reservation the ELF header and the program-header table have to fit inside, so the test was `64 + n*56 <= 1` and every freestanding ELF image was refused no matter how few segments it had. The objects were written correctly; only the link step failed, on x86_64, aarch64, riscv64 and riscv32 alike.

Behind the refusal sat a second fault that the refusal was hiding. `header_segment_vaddr` frames the header block one page **below** segment 0, which at a base address of 0 and a page of 1 is `0 - 1` - an underflow to the top of the address space. Relaxing the check alone would have traded a loud link error for a leading `PT_LOAD` mapping the header block at `0xFFFFFFFFFFFFFFFF`: an image that links and is malformed, which is worse.

Both come from applying a loader construct to a target with no loader. The leading `PT_LOAD` covering the header block exists so a **program loader** can read the program headers back out of the mapped image - `PT_PHDR`, PIE self-relocation, dynamic linking. A bare-metal image has none: the reset vector enters at the entry point and nothing parses a header at run time. So a loaderless image now emits no header segment at all, and the header block stays file metadata that is never mapped. That is also the only shape available at base address 0, where there is nothing below segment 0 to map it in.

The gate is a fact the OS states about itself - `os.OsVTable.mapped_by_loader`, carried to the writer through `of.ImageOptions` - and deliberately not `page_size == 1` read as a sentinel. A page size is a length in bytes and whether an image is loader-mapped is a property of the platform; spelling one as the other is the same unit confusion that produced the bug. Every linux, darwin and windows image is unchanged, byte for byte, as is `os = "freestanding"` with `of = "raw"`.
#### A cast that converts nothing emits nothing (#2881)
`lower_cast` chooses a conversion from the source and target pair and fell through to a bitcast whenever the two shared a width, so a cast whose operand already had the destination type emitted a reinterpretation of a type as itself. In SPIR-V that surfaced as `OpBitcast %ulong %ulong_2`, an instruction with no effect, which is how it was found.

It was never only cosmetic. An identity bitcast is an opaque SSA definition, so the value behind it stops being a constant: `~(0::usize) / 0xFF` in `std.memory.raw_fill` - the byte-splat every `raw_fill` performs - lowered to a runtime `div` on every target, because `0::usize` on a literal already typed `usize` put a bitcast between the constant and the fold. Seventy such divisions disappear from the compiler's own image.

The fold is keyed on the two IR types being EQUAL rather than on their widths matching, which is the distinction that makes it safe: a same-width cast that genuinely reinterprets - an integer and a float, where the bitcast is what carries the general/float register-bank crossing to the backend - has two different IR types and still emits. It sits in the lowerer's conversion selection rather than in `builder.emit_bitcast`, because choosing no instruction is a selection decision and the builder's callers, including the IR verifier's own width test, are entitled to emit exactly what they ask for.

Secrecy is unaffected. `OP_BITCAST` is classified a secret move, so an identity bitcast was a link in the taint chain the `#[oblivious]`-required check reads, but sema forbids `::` and `:~` from adding or dropping `^`, so a cast and its operand always agree on secrecy and the operand's own definition is already stamped. A secret compute reached through an identity cast is still required to declare `#[oblivious]`.

#### An RV64-only mnemonic in an `asm riscv32` body is refused rather than assembled (#2864)
`ld`, `sd`, `addw` and the rest of the `*W` group do not exist at XLEN 32, and an `asm riscv32` body naming one assembled it anyway. The image carried an instruction the hardware does not implement, so the mistake surfaced as an illegal-instruction trap at run time instead of a diagnostic at build time - a wrong answer through a green build, which is the failure mode this target class exists to catch.

The cause was a split authority. One mnemonic table served both machines and the rows carried no width, so the assembler knew the spelling and the encoder knew the machine and neither asked the other. The fix states the fact once, on the instruction: every `MachOp` declares the register widths it exists at, and both the assembler and the encoder read that. A mnemonic is refused because the instruction it names does not exist here, which is why an alias, a pseudo spelling and a row the suffix decoder synthesizes all inherit the answer without being listed anywhere - `sext.w` and `amoadd.d` are refused on rv32 for the same reason `addiw` is.

The set is per instruction rather than a minimum register width, so an RV32-only form is expressible when one arrives rather than a reshape of the layer. A form the module does not classify admits nothing, so appending an instruction without stating its machines refuses it loudly instead of admitting it everywhere quietly, and a unit test walks the shipping table and the decoder's whole synthesized range to hold that.

The shift-amount field went the same way: it is as wide as the register it shifts, so `slli a0, a1, 32` is refused on rv32, where its sixth bit would have landed in `funct7` and decoded as a different instruction. `slli a0, a1, 31` still assembles, and every RV64-only spelling still assembles under a `riscv64` tag.

`doc/language/asm.md` no longer tells the reader to gate these spellings themselves.
#### A CI leg no longer fails because an unrelated apt repository is down (#2885)
`apt-get update` exits non-zero when any configured repository is unreachable, including repositories the job never installs from. The runner image carries Microsoft's and azure-cli's lists preinstalled, and a 403 from them failed `int pinned (linux)` while every Ubuntu repository the job actually reads fetched fine. It cleared on a rerun, which is worse than a hard failure: it teaches everyone reading CI that a red `int pinned` is probably noise.

Package installation moved into one composite action the four sites call. The update's verdict is no longer the step's, and the install's is - a package a leg genuinely needs and cannot find still fails it, loudly, which is the signal the update was standing in for. Dropping the unused third-party lists first would work today at the price of a list of other people's repositories to maintain against a runner image nobody here controls; the install is the check that needs no such list. It lives in the action rather than at each call site so a leg cannot be added under the old shape.
#### A wide global is executed and value-checked on the rv32 reference core (#2883)
The rv32 harness loaded `.text` alone out of the unlinked object image, so no program touching a global could be executed: `.data` was not in the core's memory at all, and a global reference on rv32 is an `auipc` / `lw` pair against `%pcrel_hi` and `%pcrel_lo` that the linker patches, so even with the data present the address would have been zero. That is why the #2867 repair - one native access per lane at successive addends on the same symbol - had no in-tree value check and had to be verified against an external interpreter.

The harness now runs the build through the shipping linker, the same call `mach build` makes for a flat-image format, and loads the whole linked image. The probe is entered at the image base, where a flat image begins execution and where the linker places the entry symbol, so the harness still lays out the arguments itself rather than reaching the function under test through a compiled wrapper that would agree with the compiler by construction. The image loads at the harness's own base rather than the link's, which works because rv32 reaches both code and data pc-relatively.

A wide global is loaded, stored, added and subtracted over the lane-crossing value sweep, with every answer checked against host arithmetic, and with the 32-bit sign boundary held in a second global. The store is checked three ways so a wrong lane addend cannot cancel itself out: read back in the same call, read again in a later call so the value had to reach memory, and followed by a re-read of a neighbouring global that the store must not have damaged.

The remaining eleven probes still run from the unlinked `.text`, because a flat image carries no symbol table and so admits exactly one entry point. That is #2892.
#### An ELFCLASS32 object is now Elf32 all the way down, not a 32-bit class byte on 64-bit bytes (#2861)
The ELF writer took one thing from the target's pointer width - the class byte in `e_ident` - and then wrote Elf64 structures regardless. Every size, every field offset and every field width after byte 4 was a 64-bit literal. A 4-byte-pointer target therefore produced a file that announced ELFCLASS32 and then contradicted itself in its own header, which is worse than refusing: a reader trusts the class byte and misparses everything after it. The reader half had the same shape, walking Elf64 offsets without ever consulting the class byte it had just read.

The geometry now lives in one record. `ElfLayout` states one class's structure sizes and alignment, `layout_for` derives it from the pointer width on the write side and `layout_from_class` from the class byte on the read side, and a set of `write_*` / `read_*` helpers own where every field goes - callers pass values and never offsets. So the class byte and the geometry come out of one call and cannot disagree.

Two of those fields **move** rather than narrow, which is the part a "write a pointer-sized field" rule would have got wrong while looking right: `Elf32_Phdr` puts `p_flags` after `p_memsz` where `Elf64_Phdr` puts it right after `p_type`, and `Elf32_Sym` puts `st_value` / `st_size` before the three small fields rather than after. A segment header with correct addresses and its permissions written at the 64-bit offset loads with no access at all and faults at the first instruction, nowhere near the mistake. `r_info` is a third case again - neither a width change nor a reorder, but a different packing, with eight bits for the relocation type instead of thirty-two. A type that does not fit is now named before any output is allocated rather than truncated into a different, valid relocation.

DWARF had the same defect one layer up. `address_size` was already derived from the pointer width and `emit_addr` already wrote 4 or 8 bytes, but every relocation attached to those fields was a hardcoded `RK_ABS64` - an 8-byte write over a 4-byte field, corrupting whatever followed it. The kind now comes from `of.abs_kind_for_pointer_width`, the same call the data-pointer path already used, so the relocation width and the field width are one decision.

`riscv32` is registered on the ELF format as a result: an rv32 relocatable object and an rv32 static executable are both accepted by `readelf -a`, `llvm-readobj --all` and `llvm-dwarfdump --verify` with no errors. The three dynamic writers - PIE, shared objects, dynamically linked executables - lay their tables out in ELF64 throughout and now refuse an ELFCLASS32 target by name, because an Elf32 dynamic image needs `Elf32_Dyn`, a 4-byte GOT slot, rv32 PLT stubs and the rv32 dynamic relocation types, none of which exist. That is #2894, and the refusal says so rather than emitting an image that looks valid and is not.

Output is byte-identical on `linux-x86_64`, `linux-arm64` and `linux-riscv64` at debug, `-g`, `--pie` and release.

#### An `i64` global compiles on rv32 instead of crashing the compiler (#2867)
A wide global feeding wide arithmetic on riscv32 killed the compiler with SIGSEGV and no diagnostic, and the same construct without the arithmetic produced a refusal. Both came from one place. Lowering folds a global straight into the access as a symbol operand, so a `MIR_LOAD` or `MIR_STORE` on one carries no memory operand at all, while `legalize` entered its memory path on the opcode alone and then indexed the memory operand it assumed was there. The index was `-1`: one shape read a wild pointer and faulted, the other read one slot past the operand array and refused off whatever it found. The refusal was never a decision.

The pass now decides that a memory access is one by finding the address, not by reading the opcode, and it recognizes the two forms an address takes: a memory operand walked by displacement, and a symbol walked by addend. So a wide global is no longer refused either - it is legalized like any other fixed base, one native access per lane at successive offsets on the same symbol, which is what a 64-bit value on a 32-bit machine has always cost. An access whose address is neither form falls through to the named refusal for its opcode rather than into an expansion that cannot describe it.

mos6502, the other target that legalizes to a narrower ALU, is unaffected: an `i64` there needs a frame slot and the pass refuses the wide `MIR_ALLOCA` before any access is examined.

#### A shader indexing with a `u32` no longer requires `shaderInt64` (#2878)
A SPIR-V module whose arithmetic was entirely 32-bit declared `OpCapability Int64`, because every array index was widened to the target's pointer width before it reached the emitter. That is right for a byte-addressed machine, where an index is scaled by the element size and added to a base address and so must fill a machine word. SPIR-V addresses logically: an `OpAccessChain` index selects a member, nothing scales it, and the widening bought nothing.

It cost a device requirement. `shaderInt64` is an optional feature, so a shader that performed no 64-bit arithmetic was refused outright by `vkCreateShaderModule` on hardware without it, and was invalid usage on hardware with it unless the application had enabled the feature. Downstream this was worked around by requesting the feature unconditionally and refusing to start without it, which narrowed the hardware the application ran on.

The index width is now taken from `MachineModel.flat_addressing`, the same axis that already gates float address materialization and aggregate member walks (#2655), so the transformation is gated rather than the target. A genuinely 64-bit index still declares `Int64`, since that is what the program asked for. Every machine target's output is byte-identical.

#### riscv64 images claimed an instruction set they did not have (#2828)
`.riscv.attributes` carried an arch string taken from a per-ISA constant. A constant describes what mach's encoder emits, and an image is not what its encoder emits - it is that plus every object linked into it. A mach image containing a clang object built for `rv64gc` claimed no compressed extension and none of the z-extensions it actually held, so a disassembler configured from the image decoded its compressed float loads as `<unknown>`. This is the same class of false claim `e_flags` carried before #2813, one section over.

Nothing states a string now. An image's claims are derived from the two facts that decide them - the resolved ABI and the emitted bytes - and a linked image's are merged from its inputs. `BuildAttributes` no longer has an arch field at all, so a constant is not merely unused but inexpressible.

The merge rule is the arch's, because a union is right for the ISA string and wrong for everything else. Stack alignment must agree or the inputs cannot be linked. Unaligned access is a permission, so the image permits it if any input needed it. A privileged-spec disagreement leaves the image unable to state one, so it states none. A tag mach does not model survives only while every input that states it agrees. No shared layer can know which tag takes which rule, so the seam hands the arch the whole attribute body and reads none of it; the ELF layer keeps only the container, which the ARM EABI defines identically.

`obj.rehome_remap` copies the body rather than aliasing it. Rehoming exists precisely because the source allocator is going away, so a field holding a pointer into it needs a copy and not an assignment - the note on that function now separates the two failure modes, since a missed scalar reverts to zero on the parallel path while a missed pointer segfaults somewhere else entirely.

#### Two modules could claim one descriptor set and binding with no diagnostic (#2843)
Within one module a repeated `(set, binding)` is a typo its author can see. Across modules it is neither: two shared libraries can each declare `#[uniform(0, 0)]` without either author seeing the other, and the shader importing both is where the conflict first exists. `spirv-val` does not catch it, because two variables at one pair are well-formed SPIR-V and the conflict is with the pipeline layout, which is not in the module.

The pair is now checked over the set one entry point reaches, across the descriptor roles rather than within one, since a `#[uniform(0, 0)]` and a `#[storage(0, 0)]` are two descriptor types claiming one slot. The Location overlap check widened the same way, and both diagnostics name the declaring **module** when it is not the one being compiled - a message naming two `camera`s tells the one person who can act on it nothing.

### Added

#### A declaration-scope `$if` that declares nothing can ask about a type (#2876)
`$if ($size_of(MeshUniforms) != 64) { $error("MeshUniforms must be 64 bytes"); }` at module scope was rejected: the gate was folded while names were being resolved, and no type has a layout yet at that point. The layout check people actually want to write - a wire format, a uniform block, two records that share a slot - had nowhere to live except a runtime test that only fires if someone runs the suite.

A declaration-scope `$if` now runs at one of two times, and what its arms contain picks which. A chain some arm of which **declares something** is decided while names are resolved, because what it decides is which declarations exist, and every later stage reads that set - a genuinely circular question to ask a type about, since the type universe is built from the declarations the gate is choosing. A chain no arm of which declares anything contributes no name and no type whichever arm wins, so nothing depends on deciding it early: it is decided during type checking, where its gate measures a type, queries one, or compares one. The measurement runs through the same path a function-body gate uses, so a size measured in one position and the same size measured in another cannot disagree.

Which time applies is decided **syntactically, over every arm** - `$if`, every `$or`, and a trailing `$or {}` - before any gate is evaluated. One declaring arm anywhere keeps the whole chain at the earlier time. A per-arm rule would make the stage that runs the gate depend on which arm the gate selects, which is not knowable at the stage that would have to choose. Because a `use` is a declaration, conditional imports - by far the commonest declaration-scope `$if` - are untouched, as is the refusal a declaring chain gives a type question, now naming the arm that declares as the reason.

The cost is stated rather than left to be discovered: `$if` runs at one of two times depending on its contents, written into `doc/language/comptime-control.md` and onto the deferral itself. The one visible consequence is ordering - a reached `$error` under a deferred chain is reported during type checking, so an unrelated resolution error in the same module is now reported before it rather than after.
#### The riscv32 float path is executed rather than only emitted (#2874)
A histogram of a broad rv32 corpus shows `fld`, `fsd`, `fadd.d`, `fsub.s`, `fmul.d`, `fdiv.d`, `fmv.w.x`, `fcvt.w.d`, `fcvt.s.d`, `fcvt.d.w` and `fcvt.d.s`. Not one of them had ever been executed. The reference RV32 core modeled RV32I and M and refused a float **by name** - honest about its coverage rather than skipping what it did not model, which is what made the gap visible instead of silently green - so every float assertion this target had was that codegen emitted something, and none was about what the emitted bytes compute. That is the same shape that let four integer defects sit in rv32 through a passing suite.

The core now models the closed RV32F and RV32D set from the manual: the float register file with its NaN-boxing rule, the loads and stores, the arithmetic, the compares, `fclass`, the sign-injection family, `fmin` and `fmax`, the whole `fcvt` family and the four fused multiply-adds, each written out as the number the manual gives next to the mnemonic it gives, importing nothing from the encoder. The ten RV64-only float opcodes are refused by name, so the core can **say** it met an `fcvt.l.d` on a 32-bit target rather than computing an answer the hardware would have trapped on.

IEEE 754 is the deliverable rather than the instruction count. NaN-boxing is enforced on both sides, so an improperly boxed single-precision operand reads as the canonical quiet NaN as the manual says - the FLEN-versus-XLEN asymmetry that already produced two frame defects on this target. The float-to-integer conversions follow the RISC-V rules rather than the host's, which are undefined exactly where RISC-V is defined: NaN converts to the destination maximum, out-of-range saturates, and a value in (-1, 0] is zero and is not out of range.

An executed sweep runs the conversions, the arithmetic, the compares and the precision changes over both NaNs, both infinities, both zeros, a subnormal, the saturation boundaries and a tie that rounds to even only if the rounding is right, with every answer checked against the host's own float unit and never against mach's riscv64 target. It runs on `ilp32`, `ilp32f` and `ilp32d`, because where an `f64` rides differs across the three, and the probe's own interface is entirely integer so the harness can lay out arguments identically for all of them and still reach the float unit inside.

#### riscv32 converts between a 64-bit integer and a float, open-coded (#2860)
RV32 has no instruction for it. `fcvt.d.l`, `fcvt.lu.d`, `fcvt.s.l` and the rest of the family name a 64-bit GP operand through their `L` selector, and no RV32 register is that wide, so `i64 -> f64`, `f64 -> u64` and their six siblings had no encoding and were refused by name. `be.codegen.legalize` could not supply one either: it splits a wide integer into native lanes and threads carries between them, and a conversion is a **single rounding of the combined value**, not two lane conversions recombined afterwards, so the model the pass is built on does not apply to it.

The conversion is now open-coded from 32-bit conversions and float arithmetic, rather than lowered to the soft-float helpers (`__floatdidf`, `__fixdfdi` and their twins) a C toolchain would call. The helpers are correct by construction and are a fraction of the code, and they were rejected because they introduce a **runtime dependency this backend has nowhere else on this target**: a freestanding RV32 image, which is the configuration mach's RISC-V targets exist for, would then need a libgcc-shaped runtime linked before an `i64 -> f64` worked at all. The conversion would be missing on exactly the target that wanted it most. The tradeoff is recorded where the expansion is written, because the price of the choice is that a rounding mistake is a silent wrong answer instead of a failure.

Each direction is an identity that rounds exactly once. `i64 -> f64` is `f64(hi) * 2^32 + f64(lo)`: each lane converts exactly, the scale is a power of two, so the closing add is a sum of two exact values. `f64 -> u64` is a truncating split whose two scalings and one subtraction are all exact, and which inherits the saturation and NaN rules **from the native 32-bit `fcvt` in each lane** rather than testing for them, so `NaN` lands on the destination maximum and a negative input on zero without a compare in sight. `f64 -> i64` converts the magnitude that way and then clamps and negates, which is what puts `NaN` and `+inf` on `INT64_MAX` and `-inf` on `INT64_MIN`.

The `f32` forms may **not** take the `f64` result and narrow it. That is a double rounding and it is not innocuous here: a 64-bit integer can round in `f64` to exactly an `f32` midpoint without being one, and ties-to-even then breaks the wrong way. The value is first rounded to odd at a fixed 11-bit granularity when it needs more than 53 bits, which leaves the `f64` carrier exact and makes the narrowing the only rounding. A sweep over values constructed to sit on that midpoint catches the naive version at every exponent from 2^54 up, and passes as written.

The four arms fire only where the conversion's float side rides a float register bank, so mos6502 - one register class, floats in integer lane groups - keeps its refusal, and every 64-bit target is untouched: x86-64, aarch64 and riscv64 objects are byte for byte what they were.

#### A storage binding nothing writes is emitted `NonWritable`, and can say so (#2879)
A `#[storage(set, binding)]` buffer that a stage only reads was emitted with no `NonWritable` decoration, so every consumer had to enable `vertexPipelineStoresAndAtomics` to read one from a vertex stage. The read-only case is the common one - a joint palette, an instance buffer, a light list - and it is the case where the decoration is free and its absence costs a hardware requirement.

The emitter now decides it from the module. A storage binding no emitted body stores through is decorated `NonWritable`, over the same emitted closure every other whole-module rule here is stated about, so a store from a drawn-in library body counts exactly as a local one does. The analysis is a **proof rather than a search**: two positions read - a load's address and an access chain's base, whose result is then subject to the same question - and every other appearance of the binding or of a pointer derived from it counts as a write. A missing decoration is therefore possible and a wrong one is not.

`#[storage(set, binding, "readonly")]` states it explicitly, and a store through such a binding is a compile error naming the line that wrote it, on every target rather than only on a SPIR-V build. That is what the qualifier buys over the inference: an accidental write does not produce a wrong module, it produces a correct one that quietly widens the pipeline's requirements, and the qualifier turns it into a diagnostic. The emitter refuses a write it can still see after lowering - an address handed somewhere it cannot follow - so the decoration cannot become a promise the module breaks. The memory qualifier rides after the descriptor pair rather than in a second decorator name, so a further qualifier is one accepted spelling and no new interface role.

Everything else is unchanged: of boom's seven shaders, the six with no storage binding are byte-identical, and `skinned_vert` differs by exactly the one decoration.

#### A layout intrinsic can be measured inside a comptime `$if` (#2857)
`$size_of` and `$align_of` are constants, but they could not appear in a `$if` condition, so the thing most worth asserting about a layout - a **relationship** between two of them - could only be a runtime test. Two records a renderer writes into one slot at a fixed offset must be the same size; if they diverge, one shader reads its colour out of the middle of a matrix, with no diagnostic at any layer. A test catches that only if someone runs the suite. A `$error` catches it in the build that introduced it.

`$if ($size_of(A) != $size_of(B)) { $error("..."); }` now compiles inside a function body, as does a comparison against a literal and an intrinsic folded into a larger expression.

The measurement is not new and deliberately is not duplicated: the comptime evaluator gained a resolver seam, and sema answers it through the same `fold_layout_intrinsic` a type position already used, so a size measured in an array length and the same size measured in a `$if` cannot disagree. Lowering installs its own resolver beside the type-query one it already had, because a chain gated on a comptime parameter or inside a generic body has its arm selected at monomorphization and never reaches sema's.

Resolve reaches the position through a mechanism that was already there: `bind_comptime_if` defers a chain it cannot fold yet, binding every arm and leaving arm selection to a later pass, which is what a type comparison has always done. A layout gate joins that list rather than introducing a second rule.

#### RV32 is a target (#2778)
mach compiles for 32-bit RISC-V. `isa = "riscv32"` with `abi = "ilp32"`, `"ilp32f"` or `"ilp32d"` resolves a full machine description, and `$mach.arch.riscv32` and the three `$mach.abi.ilp32*` tags exist so a body can be guarded for it.

Nothing about the RISC-V backend was duplicated to get there. One `build_riscv` fills either arch's vtable, register machine, relocation seam and model from the register width it is handed; the register numbering, the psABI roles, the selection pack, the encoder, the printer and the attribute derivation are shared unchanged. On the convention side the three ilp32 members differ from their lp64 twins in exactly one declared fact, `xlen_bits`, and a test builds each pair and compares every other field rather than asserting that in prose.

The width facts are the machine's and are read as such. `max_alu_width` is 4 on rv32, which puts an `i64` above the ALU and sends it through the same lane-splitting `legalize` pass that serves the 6502's 8-bit one. FLEN stays 64 because rv32gc has the D extension, so a float register is twice the width of an integer one - the pair that a single "word size" gets wrong, and the one the frame layout now reads as two separate strides.

**What rv32 does not do yet, and says so.** The ELF writer stamps ELFCLASS32 from the pointer width while emitting Elf64 structures, so `of.elf` deliberately does not cover this arch and an rv32 linux tuple is refused at resolve time rather than producing a file whose class byte contradicts its layout (#2861). rv32 composes with the `raw` flat image today. Converting between a float and a 64-bit integer has no RV32 instruction and no lowering, so both the encoder and `legalize` refuse it by name with the issue number rather than emitting an RV64 opcode the hardware would trap on (#2860).

#### A shader can use an interface variable declared in another module (#2843)
#2823 let a shader call a function defined in a shared module, but the shader could not use an **interface variable** one declared. A library that owned anything beyond pure math had nowhere to put its descriptor set: a drawn-in body naming its own module's `#[uniform(...)]` found nothing, and the access was refused as computed addressing.

The cause was that `Emit.root` was the module being compiled and every global resolved against it, so `declare_interface`, `iface_slot_of`, `global_var_id` and the block-layout helpers could only ever see the root's. Globals now flatten into one unit-wide table exactly as functions did, `GlobalEnt` carrying the `(member, index)` pair, and every per-global array is indexed by a table index. A global's type ids are read against **its own module's** type table, which is what the `(member, index)` pair exists to make possible - reading them against the root's would resolve each id to whatever type sits at the same index there, which is a wrong type silently rather than a failure. An extern shadow is never entered in the table for the same reason: it is minted against the consumer's type table, so its type id means nothing outside the module that made it.

A drawn-in module contributes globals by **reachability, not membership**, the rule the function table already stated. A shared module may declare a whole descriptor set, and a shader importing it for one helper does not inherit the rest. The root is exempt: its interface list is the module's pipeline contract, declared whole. Existing single-module shaders emit byte-identical modules.

The driver half closes the module set over cross-module **global** references, not only function ones. A shader that reads a shared module's uniform and calls nothing in it must still draw that module in, and before this it could not resolve the variable at all.
## [4.17.0] - 2026-08-08

### Fixed

#### mach's riscv64 objects were not psABI-conformant, so no foreign linker would consume them (#2828)
A `R_RISCV_PCREL_LO12_I/_S` is required to name a **label at the paired `auipc`**, not the symbol being addressed. mach named the symbol, so `ld.lld` refused every object outright, one error per pair, before resolving anything: `relocation points to a symbol '.Lconst.0' in a different section '.rodata.cst'`. Nothing was wrong at runtime, because mach's own linker and its own producer agreed with each other. That agreement was the problem, and it is the same self-consistency that hid #2797 until a foreign object was used.

riscv64 codegen now mints one `.Lpcrel_hi.N` label per `auipc` and points every low half at it, which is the spelling the psABI states and the only one a foreign linker accepts.

The pairing normalization moved out of the ELF reader and became a **declared seam**: `isa.RelocSeam` gained an optional `normalize_image` hook that the linker runs over every input once, before anything reads a relocation, skipped for a relocatable link. That matters more than where the code sits. The reader only ever saw objects arriving from disk, so an image handed straight from codegen never passed through the chase, and once the low half named a label with a zero addend an unnormalized image would have resolved to a flat zero - reintroducing #2797 from the opposite direction. One rule now applies to every riscv64 image entering the linker regardless of provenance, and the reader's two spellings collapse into one.

Two places fabricated a symbol type rather than reading one, both true only while every text symbol happened to be a function entry: `pack_symbols` OR-ed a function flag into every mark, and the ELF writer fell back to the section kind. A mark now states its own type and an untyped symbol writes `STT_NOTYPE`.

The change also exposed a defect in shared code that had been latent because its precondition was rare. Dropping a duplicate weak function refused whenever **any** symbol sat inside its interval, so the moment every `auipc` in such a body carried a label, no duplicate weak body was ever dropped again, and a `-g` link described a discarded body with a second contradictory DIE. The rule is now that a local nothing names cannot keep anything alive: a local resolves by index rather than by name (#2520), so only a relocation in its own module can reach one, and a debug-sourced relocation does not count (#2572).

Measured rather than estimated: 31 mach objects plus a clang probe went from **228 `PCREL_LO12` errors and no binary** to zero errors, a linked binary, and correct values read back. Objects grow **8056 bytes, 3.00%**, for 215 labels at 37.5 bytes each. The labels are local and never reach an image, so a linked binary carries none of them.

The `.riscv.attributes` section is still stamped from a constant describing what mach's encoder emits rather than what the linked image holds, so a compressed float load can still fail to decode from it. That is the same class of claim one section over, and it is tracked on this issue rather than closed with it.

#### `--emit-asm` printed two different global references identically (#2839)
`&g.lo` and `&g.hi` printed the same line while the objects relocated against `g` and `g+8`. A reader comparing the printed assembly against the object had no way to see the difference, which is the same failure as #2821 arriving through a different field.

The addend is now carried once, on `isa.Operand` beside the symbol id, and read by the printers. No encoder reads it, exactly as no encoder reads the symbol id, which is what makes the change provably byte-neutral: 1344 files across three targets at both profiles, none differing.

The field holds **what the line must spell**, which is not the operand's offset and not the relocation's addend. Those coincide nearly everywhere and diverge at two real sites, both load-bearing. riscv64's `%pcrel_lo` relocates with its own distance back to the `auipc` folded in, so the pair's constant belongs to the `%pcrel_hi` and the low half must spell none, or it doubles. aarch64's GOT pair always relocates with addend zero, because a GOT relocation cannot carry one and the offset rides a trailing `add` instead, so `:got:g+8` would name an instruction that assembles to different bytes than the object holds. Each such site carries its reason inline.

The ambiguity was demonstrated rather than asserted. With the fix reverted and the new tests in place, every expectation was flipped to the old output and the whole suite passed, which proves the two states genuinely printed the same string.

#### A sub-128-bit vector stored to a global was written from the wrong register bank on aarch64 (#2838)
`g = a + b` for a global of a vector type narrower than the vector register emitted `str x2` for a sum that was sitting in `v2`. The two registers share an index and nothing else, so the global received whatever the general-purpose register happened to hold, which reads back as stack-address noise rather than as the lanes. Local and stack-record-field destinations were correct throughout, and x86-64 compiled the same source correctly, so the defect was aarch64 with a global destination and nothing else.

**It never shipped.** The direct sub-width vector access added in #2716 was the first lowering to send a vector value to a global destination, so the regression is unreleased and 4.16.0 is unaffected. That is also why it survived review: a fixture built with the released compiler cannot reproduce it.

The cause was a resolver that did not check what it was resolving. `req_gpr` accepted any `MIR_OP_PREG` and returned `isa.regid_index`, which strips the class tag off a composite register id, so a vector operand came back as the general-purpose register that aliases its index. `req_vec` was the same function with different error text. That defeats the entire purpose of the composite id, which exists so that the encoder can read a register's class straight off the operand and a float value can never be silently encoded as a move of the GP register sharing its number. **x86-64 already carried the equivalent check**, in `encode_mem_operand`, with that rationale written out beside it. This was two targets failing to meet a standard the third had already set, which is why the guard now lives in all four resolvers on both targets rather than at the call site that happened to expose it. riscv64 has no caller that reaches it today, and the check is what keeps that a fact rather than a coincidence.

The ordering fault that exposed it is worth recording alongside the fix, because both directions had it and only one was dangerous. `emit_store_mem` and `encode_load` each place the destination or source kind branch above the register class dispatch, so a symbol operand skips the bank decision. The store miscompiled in silence. The **load** direction failed the build outright with `encode: expected a memory operand`, refusing a valid program that x86-64 accepts, because `resolve_mem` validates its operand kind before using it. One resolver checked and one did not, and that is the entire distance between a build error a user reports in an hour and a wrong value that reaches production. Both arms now dispatch on the value's register class, and the folded-global load and store select the SIMD and FP form family, so a vector value reaches memory as `str d2, [x16, :lo12:sym]` and a global vector source loads as `ldr d0`.

Emitted bytes move on aarch64 only, and only for a sub-width vector reaching a global. The compiler's own source contains no such construct, so its objects are byte-identical on all three targets before and after.

The regression test keys on the **destination kind** rather than on a vector shape, since destination kind is the axis the dispatch was missing from and every lane count fails and passes together. Its observable is bit 26 of the load and store word, the V bit naming the register file, because the miscompiled store is frameless and is a genuine `str`, so neither a frame-presence assertion nor a mnemonic could tell it from the correct one. That is precisely how `int/surface/vector-subwidth-direct` stayed green over a live miscompile, and `int/surface/vector-subwidth` could not see it either, because it only ever builds local and stack-field destinations.

One existing assertion had to be corrected in the process. `access_width_refusals_emit_nothing` required `emit_global_store` to refuse a 16-byte store while passing it a vector operand, and it refused only because the bank was being ignored. `fp_access` carries a Q row and `RK_LDST128_LO12` exists, so that store is legal and now encodes. The refusal assertions were rewritten against a general-purpose value, where the absence of a 16-byte integer form is the real rule, with the accepted vector arm beside them.
#### `mach build -v` timed the wrong regions, so `codegen` read as microseconds for work that took seconds (#2816)
The phase readout printed `codegen 222 modules 343us` for a phase that actually took 670 ms under a thread pool, and 3.7 s on a serialised build. `optimize` had no row at all and had not had one since `c785ca39` folded lowering and optimization into a single query. The rows covered 51 % of the wall on a pooled build and 48 % serialised, with no statement anywhere that they were a partition or that they were not.

A wrong number is worse than a missing one, and this is the shape of why: an absent `optimize` row invites the question, while a confident `343us` answers it falsely and survives unexamined. `codegen` was timing the **cache adoption** that follows the pool rather than the pool that does the work, from `b558af4b`.

Spans now bracket where work is **dispatched** rather than where a pass function happens to sit, so `lower_phase` covers lowering and optimization together and `codegen_phase` covers the pool and its adoption. Because those two cannot both be plain wall spans, the readout grows one primitive: a span attributed to one phase and deducted from its host, which makes the two rows exactly disjoint and together exactly the whole. An item now carries a `Duration` rather than a start instant, so a worker times its own module and the main thread replays that measurement after the join - the only place a pooled module's cost exists. A phase declares its concurrency and the row prints it, so items that deliberately sum past their row say so instead of implying a partition that does not hold. A recap prints an `other` row for time no phase claimed, so rows plus `other` equal the total exactly and an untimed region appears rather than vanishing.

Six further figures were wrong and are corrected with them: `-vv` codegen items summed to 0.21 ms under a 640 ms row, `link` included writing 222 object files, `emit` was folded into `link` rather than named, and an `--all-targets` recap was cumulative, so the second unit reported the first unit's time as its own.

#### `mach build -v` reported the modules that survived the load phase rather than the modules it loaded (#2850)
Building `dep/mach-std` printed `load 93 modules 96ms`, and at `-vv` printed one hundred and eleven item lines directly beneath that header. Both numbers described the same phase and they disagreed on the same screen. Eighteen of the one hundred and eleven were uncounted, which is 16.2% of the modules and 11.0% of the phase's own measured item time, so the per-module rate a reader derives off the row reads as 1.03 ms where the truth is 0.86.

**This one shipped.** The call dates to `dd267534` on 2026-07-18, so 4.16.0 has it, unlike most of what landed alongside. It reproduces on every unit of `--all-targets`, and it appears for any library carrying per-platform modules, which is to say for the standard library that nearly every project builds against.

The cause is a phase reporting a different population than it processed. `run_load_phase` closed with `p.topo_len`, the front-end work set, while a target-gated orphan is a module the phase reads, lexes, parses, times and prints an item for, and only then deliberately keeps out of that set because its load-time `$error` guard fired under this target. The row's duration and its items covered the loads. Its count covered the survivors.

The count is now what the phase loaded, and the excluded subset is named rather than left to be noticed: the row reads `load 111 modules 98ms (18 target-gated, not carried forward)`. Reporting the larger number alone would have traded one puzzle for another, since a reader would then watch eighteen modules vanish before `resolve` with nothing to explain it. That suffix does the job the existing `(16 threads)` suffix does, which is to stop a number that is true from supporting a conclusion that is false.

**Not a regression from #2816.** That work moved spans to where the work is dispatched and left this count untouched. The two are separate claims about the same readout: one about which region a row times, this one about which population a row counts.

The audit reasoning is the part worth keeping, because it is reusable. #2816 recorded row counts as correct on the grounds that every counted module really is processed. That is sound, and it establishes one direction of a biconditional. The direction that fails is the unstated converse, that every processed module is counted, and nothing in the table marked which half had been checked. The fixture then hid the difference: every measurement in that work was taken on the compiler's own self-build, whose tree contains no target-gated module, so `load` and `resolve` both read 228 and matched perfectly. A fixture where two candidate rules return the same number cannot distinguish them, and it validates whichever one is written. That is the same shape as `narrow-stack-args`, where an argument at offset zero validated any scheme that drops the offset entirely.

So the regression test builds a tree that contains a target-gated module, asserts the relationship between the counts rather than any literal, and asserts that the drop is non-zero, so the fixture cannot quietly decay back into the case where the two rules agree. Every other phase was checked the same way, by comparing each row's count against the items printed under it on a build that has target-gated modules. `resolve` and `sema` report the topo set and walk exactly it, `lower`, `optimize` and `codegen` report the emit set and walk exactly it, and `emit` reports the objects it wrote. All of them match, and the test now pins that property for each of them rather than only for the phase that was wrong, so a phase added later has a standard to meet instead of a precedent to break by accident.

#### Every duration mach measured on darwin was zero, so `mach build -v` printed `0ms` for every phase (#2854)
`mach build -v` on darwin reported `0ms` on every row, `0ms` for `other`, and `0ms` for the recap total, and the test runner reported the whole suite as `(0ms)`. Nothing was slow and nothing was wrong with the readout. The clock underneath it was stopped.

mach-std's darwin backend called syscall 427 for `clock_gettime`. XNU has no `clock_gettime` syscall at any number, because the public `clock_gettime(3)` is implemented in userspace over `mach_absolute_time` and the commpage rather than as a trap, so hunting for a number was never going to work. 427 is `fsgetpath`. The call failed on every invocation, the wrapper zeroed its output, and both clocks returned the epoch. It has been that way since mach-std `f19a4ce` on 2026-03-11, which replaced a working `gettimeofday` implementation - carrying a `TODO` correctly stating that darwin has no such syscall - with the one that does not exist. **It shipped in 4.16.0.**

The fix is mach-std 0.26.0, which routes darwin's clocks, sleep, threads and filesystem through libSystem, verified natively on both macOS arches rather than cross-compiled and assumed.

Nothing caught it for five months because no test read a duration back and asserted on it. #2816's two readout row tests are the first that do, and darwin runs only as the `dev` to `main` release gate, so this is the first time the two ever met. That is also why the failure arrived as two opaque bound violations rather than as a statement about the clock, and why a test now asserts the clock advances before the rows that rest on it.

**Darwin executables now link `/usr/lib/libSystem.B.dylib` and carry `LC_LOAD_DYLINKER`, `__STUBS` and `__GOT`, whether or not `--pie` is passed.** Previously a darwin image reached the kernel through raw traps and so happened to be `MH_NOUNDEFS` with no dynamic loader at all. `--pie` has never selected whether dyld runs and does not now; the import list does. The `macho-framing-static` case was named for that coincidence and its comment asserted it as a rule, which the case's own observable never checked, since it reports segments and the entry command and no load command. Both goldens are updated and both comments now say what actually separates the two layouts, which is the rebase stream and with it `__DATA_CONST`.

#### mos6502 reserved eight-byte stack slots and spill slots on a one-byte machine (#2818)
Shared backend code decided argument-slot granularity, spill-slot size and spill-slot alignment from a literal `8` rather than from `MachineModel`. On the three shipped 64-bit targets that literal is right, so this looked like latent cleanup ahead of a 32-bit target. It was not: mos6502 has a one-byte machine word, so every outgoing stack argument consumed an eight-byte slot it never had, and every general-purpose spill reserved eight bytes for a move that writes one. Fixing it moves that target's ABI, and both halves of the compiler agree on the new layout, verified by executing emitted bytes on a reference 6502 core.

Twelve width decisions now read the model. Three of them turned out not to be the machine word at all, and two of those sit in one function: `stack_arg_align` aligns a by-reference argument to the **pointer** width while the granularity floor three lines below is the machine word. One literal, one function, two different questions that coincide today. The third, a vector register width in the register allocator, is left literal and documented rather than parameterised without a way to verify the byte movement.

Float operations are also gated out of width splitting. The existing gate keyed on a vector flag that was only ever a proxy for the register bank, so gating on the class subsumes it rather than sitting beside it, and the gate is applied at the lane planner too - the planner and the gate must read one authority, or the plan describes a split the rewriter never performs.

The 6502 test harness had to change with it, and that is the more interesting half. It held its own `UT_MOS_ARG1 = 8`, with a comment asserting that the mos6502 convention rounds a stack argument to an eight-byte slot. No such rule existed. The harness carried a second copy of the compiler's constant and agreed with it by construction rather than by checking it, which is the same defect one level up, inside the thing meant to catch it. It now derives the offset.

#### `--emit-asm` printed lines that name a different instruction than the object holds (#2821)
The three assembly printers render the `isa.Inst` an encoder built, so a field the printer omits is a field an assembler fills from the form's default - and a default is not necessarily what the encoder chose. On riscv64 the float-to-integer converts are emitted round-toward-zero and printed with no rounding mode, so `llvm-mc` assembles the printed line to `d3 75 05 c0` while the object holds `d3 15 05 c0`. The line named a different instruction. Every float form the encoder emits was checked against the assembler's default for that form rather than assumed, and exactly one family diverged.

On x86-64 a `REP`-prefixed string move printed identically to the unprefixed one. That form is encoded but nothing currently selects it, so it is stated as latent rather than dressed up as a live defect.

Every field of every operand kind was given a verdict per ISA, including the ones that were already correct, and the ambiguities were demonstrated rather than asserted: with the fix reverted and the new tests in place, each expectation was flipped to the old output and the suite still passed, which proves the two states genuinely printed the same string. The remaining gap is named rather than patched - a secret taint and the other metadata that leaves no trace in the bytes cannot be shown by a surface that renders the encoder's output, and belongs to the IR validator instead.

#### A constant aggregate's pointer leaf recorded a fixed 64-bit relocation regardless of the target's pointer width, refused loudly on mos6502 and silently wrong wherever a narrower-pointer target's applier does not check (#2835)
`pack_agg_relocs` recorded `of.RK_ABS64` for every pointer leaf inside a constant aggregate initializer - a `str` literal, an address-of-global, a function pointer - with a doc comment asserting the kind is "format-independent, so no target is needed." Format-independent it is; *width*-independent it is not. mos6502 (2-byte pointers) refuses the kind outright: `error: relocation 'abs64' not supported` on a module-level `val` holding one function-pointer leaf, while the identical source builds a clean object on every 64-bit target. The width ladder already existed - `RK_ABS64`, `RK_ABS32`, and `RK_ABS16` (added by #2280 for exactly mos6502's pointer width) - the emitter just never consulted it.

`of.abs_kind_for_pointer_width(w)` is the one authority now: it maps a pointer width in bytes to the `RK_*` kind whose patched field is exactly that wide, and its inverse `of.is_pointer_abs_kind(kind, w)` answers whether a relocation already in hand is the target's own pointer-abs kind. `pack_agg_relocs` calls the former, keyed on `isa.IsaVTable.pointer_width`, instead of hardcoding `RK_ABS64`. Four `be.linker` predicates that matched `r.kind == of.RK_ABS64` to mean "an in-image absolute pointer" - DWARF code-address classification, DWARF tombstoning, a Mach-O in-place import bind, and PIE base-relocation collection - now call `is_pointer_abs_kind` instead, so narrowing the emitter could not turn a loud build error into a silent wrong address on some future narrower-pointer target whose relocation applier does not refuse an oversized write the way mos6502's does (the asymmetry #2835 named: a shared RISC-V reloc seam across XLEN would write eight bytes over a four-byte field on `rv32`/`ilp32` and say nothing).

No emitted byte changes on any of the three 64-bit targets, verified by comparing object output byte-for-byte between the unpatched and patched compiler: every one has `pointer_width == 8`, so the selector returns `RK_ABS64` exactly as before and nothing moves. mos6502 now builds the reproducer from a fresh compiler and produces a correctly 2-byte-patched pointer field - hand-verified by inspecting the emitted flat image, since `int/` carries no mos6502 case (it is neither in `mach.toml` nor `int/targets.conf`) and none was added under the freeze. `mach.lang.target.of.abs_kind_for_pointer_width` and `mach.lang.target.of.is_pointer_abs_kind` pin the width ladder and the predicate's agreement with it directly.

#### riscv64 ELF headers claimed a soft-float non-compressed ABI for images that were neither (#2813)
Every riscv64 object and image mach wrote carried `e_flags = 0x0`, which on RISC-V means *soft-float ABI, no compressed extension*. Both halves were false: the back end passes floats in `fa` registers under `lp64d`, and a linked image holds whatever compressed instructions its inputs held. Five ELF writers each wrote a literal `0` into the field, which is not a defaulting bug but **one fact stated five times**, and all five statements were wrong.

The cost was real rather than cosmetic. `ld.lld` refuses to combine a mach object with a clang one at all (`cannot link object files with different floating-point ABI`) before it looks at a single relocation, so the header alone made mach's riscv64 objects unusable by any foreign linker. And a soft-float/hard-float mismatch produces *exactly* the row of believable zeros that #2771 and #2797 both wore, so a header that lies about it is actively expensive to debug around.

Both bits now come from the only honest source each has. **The ABI bits are the ABI's**: `isa.machine_flags` derives them from the resolved convention's own `float_arg_bits`, which the riscv family already sources from each member's `flen_bits`, so there is no second table of convention names to drift from the first. **The feature bits are the bytes'**: this encoder emits no compressed instruction, so an object mach writes honestly claims none, while a linked image ORs the bit across its inputs the way a real linker accumulates it. An arch that declares no derivation has no flags word and carries 0, which is the truth for every arch but riscv64.

The linker now also **checks its inputs against the target** instead of writing a header that contradicts half its own bytes, naming the object that disagrees: `object 'probe.o' was built for a double-precision hard-float ABI, but this link targets 'lp64', so every float argument crossing that boundary would read back as garbage`. That is the same disagreement `ld.lld` reports, caught where it can still be explained rather than where a float reads back as 0. The ABI-bit mask is asked of the arch rather than written into the linker, so a variant added later needs no edit here, and any bit outside that axis is carried through rather than judged.

One field on `of.ObjectImage` carries it, set from the ABI when the back end builds an image, parsed off the header when the reader loads one, combined across inputs when the linker writes one. The parallel-codegen path re-homes an image field by field onto the session allocator, so it copies the word explicitly - a field added to the record that nobody adds there is silently dropped for every parallel build while a serial one keeps it, which is how this defect first hid during development.

Verified by hand across all three riscv ABI variants, object and image, using the same `e_flags` reader `int/lib/cc.sh` already applies to the clang side: `lp64` reads `0x0` soft, `lp64f` reads `0x2` single, `lp64d` reads `0x4` double, and a mach+clang image reads `0x5` (double-float plus the RVC bit its clang input contributed). All three still run. A mixed mach + clang `ld.lld` link no longer stops at the float-ABI header check; it now proceeds to the separate psABI relocation-spelling problem tracked as #2828.

#### A constant-folded integer feeding an integer-to-float conversion failed to compile on riscv64 and arm64 (#2812)
`si_to_fp` / `ui_to_fp` reached the riscv64 and arm64 encoders with an immediate integer source whenever it was provably constant - `fcvt.{s,d}.{w,l}[u]` and `SCVTF` / `UCVTF` both read a GP register and have no immediate form, so both refused it outright with `error: encode: expected a register operand`. Found on a release build (`me.pass.constfold` proving a runtime sum constant); it turns out the shape is reachable from `debug` too, whenever the IR builder itself can already prove the source constant at build time - the defect was never tied to `-O2`, only to whichever path first proves a source constant. x86-64 never noticed, because it happened to resolve the source through code that materializes an immediate as a side effect nothing wrote for that reason - the only backend that worked, worked by luck.

The operand SHAPES a generic MIR opcode admits are now a stated part of the shared MIR contract (`mir.operand_requires_reg`) rather than a fact three encoders each had to rediscover: a slot no register backend has an immediate form for is one the shared lowering fills with a register, the same treatment a symbol operand already got. x86-64's own output moves as a result - one extra register-to-register move per conversion, because `R11` is a reserved, non-allocatable scratch register and can no longer receive an immediate baked in at encode time - and that is accepted as the fair cost of removing the accidental-correctness path rather than worked around.

A deeper, related gap is out of scope here and left as a note rather than a new issue: a provably-constant integer-to-float conversion should arguably fold to a float constant outright at IR build (`si_to_fp f64 100: i8` becoming `100.0`), in which case neither the encoder refusal nor the extra x86-64 instruction would exist on any target.

#### A failed `#[library]` pin said the library was not in the link when it was (#2800)
`import 'X' pinned to library 'glfw' not among the link's dependencies` was reported for a `glfw` the manifest **did** provide. The linker is handed loader names for the link's dynamic half and bare paths for its static half, so a `source = "local"` entry's logical name never reached it at all, and the only check it could run reported the half it could not see as absent.

The message cost a day of investigation before anything was fixed. It named the manifest, so the report went at the export cascade - which was never broken, and is now pinned by a regression case that passes on the compiler that introduced it. The actual fault was a misspelled entry point (`glfwGetInstanceProcAddr` for GLFW's `glfwGetInstanceProcAddress`), which the message said nothing about.

Which message a user saw was decided by accident, too: the same broken program read `undefined symbol` on a link with no shared library in it and the false `not among the link's dependencies` the moment any unrelated one joined. Two different statements about one program, one of them untrue, selected by something neither of them mentions.

The driver's single walk over the link inputs now records each entry's logical name and whether it resolved static or dynamic, and the linker reads that one account rather than inferring the link from the half it was handed. A failed pin resolves to one of two truthful statements - the library is in the link **as a static input**, which defines symbols rather than importing them, so the symbol is undefined; or the library is genuinely nowhere in the effective link set, in which case the refusal stands and now lists what the link does provide. Both paths that can reach a failed pin call one decision function, so the wording no longer depends on the link's shape: the two int cases that differ only by an unrelated dynamic dependency assert **byte-identical** goldens, and a third holds the genuine refusal so the fix cannot become a blanket permit.
#### A type mismatch between two same-named types from different modules said `expected P, found P` (#2288)
A nominal type is interned by `(origin, decl)` and rendered by its bare name, so `rec P` declared in two modules produced exactly this:

```
error: type mismatch: expected P, found P
```

The two types are genuinely different and the diagnostic could not show it - the message names the defect and tells the reader nothing about it. That is the failure this epic exists for, arriving in a diagnostic rather than in a dump.

The disambiguation is a property of the **pair**, not of either type, so it lives at the reporting site rather than in the type renderer: qualifying every nominal at every site would make every ordinary diagnostic noisier to fix a case that is rare. When the two renderings collide, the note names each side's defining module instead of the cast advice, which could not apply between two unrelated records anyway:

```
error: type mismatch: expected P, found P
  = note: these are two different types that share the name `P`: the first is declared in `dcase.main`, the second in `dcase.lib`
```

Every diagnostic that names two types routes through **one** decision point, so this is not a patch at one message site. It reaches the assignment mismatch, the `:~` size mismatch (which collapsed the same way - `P (16 bytes) vs P (1 bytes)`), and `incompatible operand types`, whose collision is unreachable today only because aggregate arithmetic and `==` are refused before the message is built. A generic instance is disambiguated too, since `Box[u8]` from two modules renders identically for the same reason.

Found while auditing the surfaces #2288 lists, by producing both sides of each distinction and diffing rather than by reading the printer. The rest of the type renderer came out clean under the same treatment: secret against public (`^u32` / `u32`), generic arguments, vector lane signedness (`i32x4` / `u32x4`), aggregate against scalar at equal width (`[8]u8` / `i64`), packed against unpacked, over-aligned against natural, and function arity all render distinguishably.

Alongside it, `ut_diag_note_has` - the note-reading sibling of the test harness's `ut_diag_has`, which scans a diagnostic's `message` only. A note is a separate field, so until now **no test in the tree could assert anything about a note's text** and every note the compiler attaches was unpinned. That is the same asymmetry #2297 found between `ut_lower_ok` and the sink-reading helpers, arriving through a different door, and it is worth stating plainly: two arms of this change's own test, written against `ut_diag_has` with a bare module name as the needle, passed against the unpatched compiler because some unrelated note in the same compile mentioned that module. They assert the surrounding phrase now, and all five arms fail without the fix.
#### The IR verifier now checks that a conversion is well-*typed* for its own opcode, not merely well-*formed* (#2808)
The verifier constrained a conversion's **arity** - `OP_TRUNC` / `OP_SEXT` / `OP_ZEXT` / `OP_BITCAST` all sit in the "exactly one operand" bucket - and `VC_TYPE_AGREE` covered operand agreement for binary ops, branch conditions, load/store/gep bases and `ret` against the signature. Nothing related a conversion's **result width** to its operand's, so it checked that a conversion was well-formed and never that it meant what its opcode says. A width-changing `BITCAST`, a `TRUNC` whose result is *wider* than its operand, a `SEXT` / `ZEXT` whose result is *narrower*, and any of the three at *equal* widths were all accepted.

`instruction.mach` states each of these relations on the opcode itself - `OP_BITCAST` is documented as a "same-size bit reinterpretation" - so every one of them is a self-inconsistency in the IR's own type model. #2373 shipped exactly that: `bitcast i32 %p0: i8`, a four-times width change, with `--verify-ir` exiting 0 on the reproducer, reaching users as a `^i8 -1` widening to `255` and a widened `^u8` reading uninitialized register residue.

New violation class `VC_CONVERT_WIDTH`, and it is **always on** rather than gated behind `--verify-ir`: the widths ride on the instruction and its operand with no dataflow needed, and a conversion is exactly where a front-end classification error lands, so it names the site (function, and `path:line:col`) instead of letting the defect reach codegen.

A width the type table alone cannot state is deliberately **not judged**. `type.bit_width` answers 0 - meaning *unknown*, not zero-width - for a pointer, a function type, an aggregate and void, and a pair with an unknown side is skipped. This is not laxity, it is the arm that makes the rule shippable: a `::` cast between a pointer and an integer lowers to a `BITCAST` whose pointer width is the *target's*, which the verifier does not carry, and guessing it turns correct programs into violations. Removing that guard fails the standard library's own `raw_fill` on the first build, which is how it was confirmed rather than assumed.

Because the rule is always on, its blast radius is proven by a clean self-host plus the whole int corpus on all three register targets, not by a fixture set. Each relation is separately mutation-tested: the backwards direction refused, the right direction clean, varying only the widths.

#### riscv64 never read a foreign object's pc-relative target off its paired `auipc` (#2797)
A `R_RISCV_PCREL_LO12_I/_S` does not name the address it loads. The psABI has it name a **label at the paired `auipc`**, and the target is read off the `R_RISCV_PCREL_HI20` sitting at that label. mach never followed that indirection: it took the low half's own symbol as the target - which for this spelling *is* the `auipc`'s address - and measured from `patch_va - 4`. The displacement collapsed to `auipc_va - (patch_va - 4)`, a number about where the two instructions sit with the target nowhere in it.

**This broke every foreign object unconditionally, at every hi/lo distance.** Byte-adjacent halves - exactly the layout the `patch_va - 4` rule assumed - resolve to a flat `0`, which is not the assumption holding but the target having dropped out; halves one instruction apart resolve to `-4`. Neither is the address the pair names. The earlier reading of this as a spacing problem ("a newer compiler puts nothing between the halves, so it is fine") is wrong and worth correcting explicitly, because it implies newer toolchains are unaffected.

**Silent, and it read as zero.** The wrong address held a zero, so a pooled scale factor loaded as `0.0` and every product with it came out exactly `0` - a whole row of believable values rather than a crash. `int/surface/narrow-stack-args` and `int/surface/c-variadic` failed this way on `linux-riscv64` in CI while passing on a developer host, and the difference is **fixture shape, not toolchain vintage**: the newer clang builds that probe's `10.0` with `lui`+`slli` and emits no relocation at all, so it has no pair to resolve wrongly, while clang 18 pools the constant and gets one. A probe that pools under *any* clang fails under all of them. Two earlier fixes chased this from the C compiler's flags instead (#2771's `-mabi=lp64d` pin is separately necessary and stays), and #2797 itself read the identical low-12 immediates on nine consecutive `fld`s as a shared `auipc` - they are simply equal displacements, since the constants and the pairs are both eight bytes apart, and each `fld` has its own `auipc`.

The pairing is now a **per-instruction fact carried on the relocation** rather than a rule re-derived from instruction adjacency. The producer folds this low half's own distance back to its `auipc` into the addend, so `S + A - P` names the `auipc`'s pc for a low half exactly as it names the patch site for a high half, and the applier assumes nothing about where the `auipc` sits. `push_pcrel_lo` states it at emission time by finding the high half it pairs with and carrying that half's own addend forward (so one of the two owns the constant, and they cannot drift apart); the ELF reader states it for a foreign object by following the psABI label, at the boundary where that spelling is the only spelling. A low half with no `auipc` to pair with is refused rather than encoded against a guessed one. This also fixes mach's own inline-asm `%pcrel_lo`, which was equally wrong for any pair with an instruction between the halves.

`int/surface/riscv-pcrel-pair` builds the shape deliberately and is non-trivial on every axis a pairing can silently get right by luck, because `int/surface/narrow-stack-args` - the case this was found through - is trivial on all of them: its one pooled constant sits at section offset 0, with a zero addend on the high half, four bytes from its low half, so it proves the chase happens and nothing about what the chase carries. The new case's pooled scale is the SECOND constant in its section (a dropped symbol offset shows in one row and not the other), its two stores make clang put a non-zero addend on the high half (`kl + 10`, `kd + 18`, invisible whenever an addend is 0), its pairs sit 4, 6 and 8 bytes apart, and the stores reach `R_RISCV_PCREL_LO12_S` where the loads reach `_I` - one resolution path, but a shared path is only covered where something exercises it. It rather than relying on a probe written for something else still containing one, and reads four doubles, four longs, and a pooled scale factor back **by value** - it fails on the unfixed compiler with `doubles n=4 0 0 0 0` and `stored longs=0 doubles=0`. Beside the values it reports three emitted facts, each named for what it actually measures: that the fixture's own object still contains a psABI-spelled low half at all (`label-pairs`, since clang folds a `const` array into immediates and the shape disappears); that no load anywhere in the linked image resolves to an address off its own access width (`misaligned`, which reports 8 and 4 on the pre-fix builds and is what catches this on the image alone); and that none of those addresses lands in the text range (`text-relative`, a true invariant that reads 0 both before and after this fix, kept because it fails closed for a pair resolved onto code and stated separately rather than folded in as though it were doing the catching).

#### A PIE executable and a shared object carried no section headers at all, so `.symtab` (#2772) never reached the two image kinds that need it most (#2807)
`readelf -h` reported 0 section headers on every PIE executable and every shared object, on every ELF target, at both profiles, with or without `-g` - confirmed independently of the #2772 verification pass that added `.symtab` to a static, no-flags executable. A shared object is the image a profiler most needs to symbolize, since the interesting frames in a mixed process are usually in libraries; PIE is the default for ordinary distribution on most modern targets. #2772's own justification - `perf` printing raw addresses instead of names without a `-g` rebuild - applied unchanged to both, and neither got any of it.

The cause was narrower than "PIE and shared never got the feature": the shared section-header-table machinery (`debug_sht_plan`/`debug_sht_write`) all three of `emit_pie_exec`, `emit_shared`, and the real-dynamic-link branch of `emit_dyn_exec` already call had no symtab parameter at all, so there was no trigger that could ever turn the table on for a `-g`-less build - only `debug_count > 0` could, and a release image has none. The existing suppression when nothing needs naming (no debug sections, no allocated sections worth naming alone) **is deliberate** - a release image stays byte-lean by design, and that predates `.symtab`; the fix adds a real symbol table as an independent, second reason for the table to exist, leaving the original suppression's rationale (an empty table for its own sake) untouched.

`debug_sht_plan`/`debug_sht_write` now take the same `symtab`/`symtab_count` pair `emit_exec` has taken since #2772, and `linker.mach` builds `.symtab` entries unconditionally for every executable link (static, PIE, and real-dynamic) and for a shared object, rather than only when writing a static executable. `of.DynExecFn` and `of.SharedFn` grew the same two arguments `of.ExecFn` already carries, so COFF and Mach-O's writers accept and ignore them for conformance, exactly as they already do for `ExecFn`'s pair.

A `.symtab` entry's `st_shndx` names its containing load segment by index (`build_symtab_bytes`, #2772), which `emit_exec`'s own bespoke section table has always registered a `PROGBITS` header for; the shared `debug_sht_plan`/`write` path never had to before, because `emit_pie_exec` and the real-dynamic branch of `emit_dyn_exec` passed no allocated sections in at all. Adding a symbol table without also registering the segments it points into would have shipped a table `nm` scanned into `A` (absolute) rather than `T` (defined text) - structurally present, functionally useless to `addr2line -f`. Both writers now emit one `PROGBITS` header per load segment plus a `.dynamic` header (closing a `readelf -h`/`-l` cross-check `emit_shared` already satisfied), gated on a symtab actually being present so a debug-only (`-g`, no symtab is never the case in practice, but the writers are still called that way directly in their own unit tests) build keeps its pre-#2807 shape.

`.symtab`/`.strtab` sit strictly after every `PT_LOAD`'s file extent, the same byte-additivity `debug_sht_plan` already held for debug sections and #2772 measured for the static writer - carrying a symbol table changes zero loaded bytes and zero runtime footprint on either image kind. Two new integration cases (`int/surface/symtab-pie`, `int/surface/symtab-shared`) reuse `int/surface/symtab`'s own fixture and producer unchanged, asserting `addr2line -f` resolves a mid-function address - not just a function's entry point, the fact `st_size` and not just presence proves - to the right name, per ELF ISA, at both profiles, without `-g`; each fails against a compiler built before this fix with exactly the symptom above (`symtab_present=no`). The shared-object producer's own `readelf -sW` scan is now careful to read from `.symtab` specifically: a shared object also carries `.dynsym` naming the same functions with `st_size` always 0 (that table has never had a size writer, its own separate gap and out of this fix's scope), so a scan that did not distinguish the two tables would silently pass by matching the wrong one's zero size.

#### Every static ELF carried two PT_LOAD segments claiming the same address (#2795)
The static writer mapped the ELF header and program-header table **at** `segs[0].vaddr`; the PIE and dynamic writers mapped them one page **below** it. So every static executable mach has ever produced had two `PT_LOAD` segments covering the same virtual address - the header block and `.text` both at `0x400000` - on all three ELF targets.

**The image runs correctly**, which is why nothing caught it: the loader maps segments in order and the later mapping wins. It is wrong only to a reader, and mach's linked executables carry no section headers, so program headers are all a reader has. `gdb 17.2` aborts outright at process start; a crash reporter or symbolizer doing the same derivation would have been **silently wrong** instead, which is the worse failure and why this is critical rather than cosmetic.

The two paths computed one fact in two places and agreed only by accident. The header-segment base is now a single definition all three writers call, and `header_fits_reserved_page` guards the static path too - it never needed the guard before only because it had no reserved page to overrun. The regression test asserts the general property that **no two load segments overlap in virtual address**, over the emitted headers rather than about one specific pair, so it fails closed for whatever the next segment-layout change does.

#### A scalar `f32` passed in an integer register read back as `NaN` on riscv64 (#2777)

`capture_slot_reg` took the move width for a value captured out of an incoming argument or return register from the machine word rather than from the value, so an `f32` arriving in `a0` was reinterpreted with `fmv.d.x` (a raw 64-bit move) instead of `fmv.w.x`. RISC-V requires a single-precision value in an `f` register to be NaN-boxed, and the raw move does not box, so every subsequent `fmul.s`/`fadd.s` on it produced `NaN`. The placement side already took its width from the value, so the two directions were asymmetric — which is why `f64` in an integer register was correct (its width happened to equal the machine word) and `f32` in an `fa` register was correct (it never took the integer path).

Only reachable once a soft-float member existed, so it was latent rather than a regression. It is the first defect found by the width-versus-register-width split that #2778 exists to stress.

#### A release build now carries a real ELF `.symtab`, so `perf` and a crash reporter can resolve a function name without a `-g` rebuild (#2772)
Mach emitted no `.symtab` in any build, release or `-g`: `nm` reported nothing, `perf` could not symbolize a profile, and a crash address from a shipped binary mapped to a function only by rebuilding with `-g` and doing a DWARF lookup against the exact matching build - two ordinary workflows a shipping game needs, neither possible before this.

A static ELF executable (`emit_exec`) now carries `.symtab` + `.strtab` with every defined function's mangled name, final virtual address, and byte size, collected by `build_symtab_entries` from the same merged-symbol data `build_exec_functions` already reads for PE unwind tables, and serialized by `elf.build_symtab_bytes`. Function symbols only, not globals: functions cover profiling and crash triage, and a data symbol table costs more file size for less of either. Sizes are real, not zero-filled - `nm` alone cannot see a `st_size` gap, but a profiler attributing an address *inside* a hot loop can, so this repo's own `int/surface/symtab` case asserts a mid-function address resolves correctly, not just a function's entry point.

Trails every `PT_LOAD` segment exactly like `int/surface/debuginfo`'s DWARF sections already do (`readelf -SW`/`-lW` confirm `.symtab`'s file offset never precedes a loaded segment's end), so a release image's runtime bytes are unchanged - the loader ignores non-allocated sections and a release build stays byte-for-byte the same program, just no longer anonymous to a debugger or profiler reading its container. This is a real, measured trade against the previous byte-identical *header-less* release image, though: a build that carried no section-header table at all now carries one whenever it carries a symbol table (which is every static build now), and the compiler's own release binary - a large, real program with 8,408 function symbols - grew by about 611 KiB (7.3%) for it. `perf record`/`perf report` on a release build built with this change resolves `[.] main` by name where it previously showed a raw address; `addr2line -f` on an address in the middle of a function's body (not just its entry) resolves to that function, proving `st_size` is correct and not merely present.

Scoped to ELF's plain static executable writer (`emit_exec`) for now: a PIE/dynamically-linked executable (`emit_dyn_exec`) and a shared library (`emit_shared`) do not carry a symbol table yet, and neither does Mach-O (`LC_SYMTAB`) or PE/COFF (its own, mostly-obsolete-under-PDB symbol table) - both accept the same `of.SymtabEntry` channel for `of.ExecFn` conformance and ignore it. `of.SymtabEntry` (name, final vaddr, byte size, STB_LOCAL/STB_GLOBAL linkage) is the format-neutral shape a future writer for either reads from, so extending coverage is wiring a serializer, not redesigning the data.

#### `--emit-asm` names the symbol an inline-asm statement actually references, instead of a different real one (#2788)
On x86-64, `--emit-asm` rendered every symbol operand inside an `asm` block wrongly. A memory operand naming a symbol printed a **different, real symbol from the same module** - `[rip + _rt_argc]` came out as `[rip + dbggdbcase]` - and a direct `call symbol` printed a bare `call` with nothing after it. The emitted object was correct in both cases; only the printed text was wrong.

That matters more than it looks, and it cost real investigation time. `--emit-asm` is what someone reaches for when debugging inline asm, which is exactly the code where falling back on reading the source and assuming the obvious is not available. A bare `call` is at least visibly broken; a plausible wrong symbol name gives a reader no signal at all that the output is untrustworthy - an agent chasing an inlining defect followed the printed operand and had to discover independently that the text disagreed with the object.

The cause was one missing thread, in two places. The inline-asm path interned the referenced symbol's name only at *relocation* time, after the instruction had already been built and encoded, so the `isa.Inst` the printer renders from carried no symbol at all: a rip-relative operand went out with `sym_id` 0 (which resolves to a real interned string, hence a real symbol name), and the direct-transfer form was built with no operand whatsoever. The name is now interned once, before the instruction is built, and the same `StrId` reaches both the Inst the printer renders and the relocation the linker reads - so the printed name and the relocated name cannot be two different strings. Naming the direct transfer's target costs no bytes, because `encode_call` / `encode_jmp` write a placeholder rel32 on the direct arm regardless, and it makes the inline-asm `call sym` exactly the `isa.Inst` the compiler-selected one already built - which is why *that* one always printed its target.

aarch64 and riscv64 were already correct; both already threaded the interned id into the printer notification. That is precisely why the new `int/surface/asm-symbol-operands` case covers all three ELF legs rather than the one that was broken: the printers are separate per ISA, so a fix in one says nothing about the others, and the two that were right now have that pinned. The case pairs the symbol names the assembly text prints with the ones the object's relocations name, in file order, so a printer that regresses to naming a *different real symbol* fails it, not merely one that names nothing - and it runs the program too, since a reference that reached the wrong symbol would be a wrong answer as well as wrong text. Objects are byte-identical across the fix, checked directly.

Two existing unit tests asserted the built instruction had **no** operand for `call main` / `jmp main`. Those pinned the defect, and are now the assertions that it names its target.

#### A C `[step]` cross-builds for its leg instead of silently assuming the host toolchain targets it (#2741)
`int/surface/narrow-stack-args` and `int/surface/c-variadic` shelled out to the bare host `cc` to build a probe object, which happens to target the leg on every CI runner (each builds natively) but not on a developer cross-building locally - `mach --target linux-arm64` on an x86-64 host still ran the host's x86-64 `cc`, silently linking an x86-64 object into an aarch64 image. That surfaced as `error: relocation 'plt32' to 'float_tail' overflows` on narrow-stack-args and a qemu `Illegal instruction` on c-variadic, neither of which names its actual cause.

Both cases now build their probe object through `int/lib/cc.sh`, a general contract for any case with a C `[step]`: it uses the host's own `cc` when the host already targets the leg (preserving the point of these cases, which is to catch a *real* toolchain's ABI diverging from mach's model of it - Apple arm64's stack-argument rule, for one), and falls back to `clang -target <triple> -c` otherwise, since mach does the link itself and a cross-compiled object needs no sysroot or cross-linker to satisfy it. A leg cc.sh has no route for (no host match, and clang is missing) fails the step loudly, naming what's missing, rather than surfacing downstream as an opaque link error.

This also lets both cases build for `linux-riscv64` for the first time, previously exempted only because the host-`cc` gap made it impossible; narrow-stack-args passes there cleanly. c-variadic's riscv64 leg stays exempted, but now for a real reason instead of a stale one: every variadic float/double argument comes back as `0`, a genuine mach ABI bug in riscv64's variadic lowering that this cross-build gap had been hiding coverage of (#2771).

`int/run.sh` also now prints a `SKIP <case> [<target>] (exempt, see case.conf)` line for a case's `exempt:` legs, which previously left no trace in the run's output at all - a leg a case never applies to and a leg it was silently excluded from looked identical.

`m`, the bootstrap output `mach build . -o m` (CONTRIBUTING.md's own instruction) produces, is now gitignored.

#### A whole-variable load from a shader interface variable is typed by the variable (#2794)
The SPIR-V emitter typed a loaded value from the move's byte width and register class rather than from the object it read. That agrees with the variable's own type for every shape that has a width, which is why it went unnoticed; it cannot express one that does not, and an opaque image handle has no width at all. Inferring one gave a sampled-image load an integer result type - an `OpLoad %ulong` from a sampled-image variable, which a validator rejects and the compiler was happy to write. The store side had always read the variable's type; the load side now does too.

#### A comptime identifier names the declaration it resolves to, not the spelling (#2764)
The comptime environment is keyed by **name**, and `comptime.eval_ident` looked a bare identifier up in it directly. Resolution identity was never consulted, so a binding was matched by what it is called rather than by which declaration it is. A block-local `val N` shadowing a module-level `val N = 9` therefore read back the **module** constant: `var xs: [N]i64;` under a runtime local `N` compiled as `[9]i64`, and the out-of-bounds diagnostic it later raised named a length the source never wrote.

The evaluator now decides each identifier on the symbol the resolver bound to it. Every pass that owns a name-resolution map installs the same hook, and all of them answer from **one** function, `resolve.symbol_is_runtime`.

That collapses the two rules that existed to compensate for the old reading. `resolve.check_gate_shadowing` is **removed**: it caught a case the evaluator would otherwise get wrong, and there is no such case left to catch. The constant index bound (#2751) no longer walks its operand for runtime leaves before folding, because the fold now fails on them by itself. `sema`'s `$if` gate walk keeps its per-kind diagnostics — a reader needs to hear "parameter" for a parameter and "value" for a binding — but delegates the decision.

Consolidating them surfaced a disagreement the copies had been hiding. An `$each` loop variable is a **comptime** binding that resolve declares as a `SYM_VAL` bearing the comptime flag, and a rule keyed only on module scope classified it as runtime. The constant index bound consequently declined to decide any index driven by one, so `xs[e]` over an element out of range compiled clean and read past the array. It is now refused. `$` marks a comptime binding whatever its kind, and the rule says so once.

A comptime binding that shadows a module constant still resolves innermost-first, which is the half of this that had to be preserved rather than changed: a `$param` or an `$each` variable named after a module constant denotes the inner one.

#### A `#[uniform(...)]` block's offsets are checked against the SPIR-V layout rules (#2746)
A descriptor block's member offsets were emitted straight from mach's own record layout, and exactly one of the rules Vulkan imposes on that layout was checked. A block whose members disagreed emitted a module a consumer rejects, with no diagnostic — a `rec` inside a block followed by a scalar produced **overlapping members**, and a `rec` inside a block is the natural way to write a camera or a material.

std140 gives a struct member a base alignment of 16 and rounds its extent up to a multiple of 16; mach aligns a record to its largest member and does not round. A vector narrower than the vector register aligns to one lane in mach, where both std140 and std430 align it to two or four, so an `f32x2` or an `f32x3` member was a reachable disagreement in the **storage** posture too, which had been thought correct by construction.

Every emitted offset is now held to the two conditions the specification states — a multiple of the member's base alignment, and past the end of the member before it — and an array stride to the element's extent rounded up to the array's base alignment. The two postures differ only in the 16-byte roundings std140 applies to an array and to a struct.

A disagreement is **refused, never repacked**, which is the posture the one existing check already took and the reason it gave is the one that matters: the block's layout is the host's contract, and repacking would move the members out from under a host writing by `$offset_of`. The refusal names the member, the offset mach gives it, the offset the rules require, and which of the two conditions failed.

#### A fragment stage's integer or 64-bit input carries its `Flat` decoration (#2747)
Vulkan requires `Flat` on any fragment-stage `Input` of integer or 64-bit float type, because such a value cannot be interpolated. The emitter declared no `Flat` decoration at all, so every one of those was an invalid module. The decoration is now decided over the set of variables each stage can **reach**, which the per-stage reachability pass already computes.

Vulkan also **forbids** `Flat` on a vertex-stage `Input`, so one module-scope variable read by both a vertex stage and a fragment stage has no valid decoration and is refused rather than decorated for one of them. The two readings are not the same value anyway: a vertex stage's input is a vertex attribute and a fragment stage's is the interpolated output of the stage before it.

A `Location` was emitted verbatim and never checked. mach knows each variable's type and so knows how many locations it consumes, and two whose spans overlap within one stage are now refused naming both, rather than surfacing as a validator message naming an `OpEntryPoint` operand index.

#### Recursion and a 15-parameter signature are refused rather than emitted (#2748)
There was no whole-module well-formedness stage, so a rule about the module — its call graph, its id validity — had nowhere to live, and two reachable from ordinary source emitted invalid modules silently.

A SPIR-V execution model has no call stack, so a cycle in the static call graph is refused before any body is emitted, naming the chain and saying why. This is checked rather than left to `spirv-val`, whose cycle rule is scoped to entry points: a **library** module carrying a cycle validated clean and would have failed in whatever consumer linked it into a pipeline. One had been sitting green in the integration suite.

The parameter limit was two independent literals that disagreed: `emit_function` refused above 16 while `type_fn`'s fixed operand buffer failed above 14 and returned a 0 nobody read, which reached `OpFunction` as the reserved never-valid id. The limit is now stated once as `types.MAX_FN_PARAMS`, both sites read it, 15 and 16 parameters build and validate, and a 0 from `type_fn` is reported instead of passed on.

#### A dead local's stale value survives past its real live range at opt0, and a `ret` statement's line-table row duplicates at function entry (#2779)
Two opt0-only debug-info defects `int/surface/debugger-gdb` (#2756) caught by driving a real `gdb` session, neither visible to structural DWARF validation because both artifacts are internally consistent, well-formed DWARF that simply describes the wrong thing.

**A variable's `DW_AT_location` was scoped to its lexical extent, not its true live range.** The opt0 allocator reusing a genuinely-dead local's storage is correct codegen (confirmed by checking the runtime value with no debugger involved), but the DWARF location for that local was never bounded to end where the reuse happens, so a debugger stopped after that point read the new occupant's value as though it were still the old variable's. Root cause: `gather_vars` built a variable's location ranges from its own bindings only, so a variable bound once and never rebound kept a stationary location valid to the function's end regardless of what physically happened to its storage afterward. `bound_storage_reuse` now truncates a range to the point some OTHER variable's binding, in the SAME inline site, claims the identical physical home - a stationary home a debugger could no longer trust past that point now reports unavailable instead. Scoping the search to the same inline site is load-bearing, not an optimization: at opt2 with heavy inlining, two variables in unrelated inline instances can land in the same register with no real relationship, and comparing across sites produced exactly that false positive while building this fix's own regression coverage.

**A `ret <expr>;` statement's line-table row was duplicated at the function's own entry address.** `lower_phis` (out-of-SSA phi elimination) runs once, after every block in the function has already been lowered, and stamped its synthesized merge-copy instructions from `ctx.cur_loc` - a cursor left stale at the function's LAST lowered statement by the time phi elimination ran, for every predecessor block's edge regardless of where in the function that predecessor actually was. `break file:22` on a function whose `ret` genuinely lives at line 22 could silently resolve to its entry instead, with no ambiguity warning, reading whatever was left in an uninitialized register. Fixed by stamping from the predecessor block's own terminator location instead, which was already correct when that block was lowered and never went stale.

`int/surface/debugger-gdb` gained two debug-profile-only probes proving both fixes together, asserted as a pair per each bug's own shape: a variable that genuinely dies mid-function now reports unavailable, while a sibling that stays live keeps reading its real value (a fix that reported "unavailable" for both would pass either probe alone); a second breakpoint on a real `ret` statement resolves to its own address and reads the correct value rather than silently landing at the wrong one. Both bugs are specific to opt0's own location and line-table construction and do not reproduce at opt2, so the case's golden is now per-profile (`expect.debug.txt` / `expect.release.txt`) rather than the one `expect.txt` every other `gdb-session` case still uses.

#### A loop-carried vector accumulator through an unpacked operator came out holding the wrong value (#2749)
The gap expansion (#2726) replaces a vector operator the target has no packed form for with per-lane scalar work and an assembled vector, then points that operator's uses at the assembled value. It rewrote those uses one block at a time, immediately after expanding that block's body. That is correct for every use that follows its definition, and wrong for the one that does not: a loop header's phi names the value the **latch** defines, so its back-edge operand is a forward reference no block order removes.

The phi kept naming the deleted operator. MIR lowering turned the phi edge into a copy from a virtual register nothing defines, and the accumulator came out holding whatever that register happened to be. Measured on x86-64, a loop-carried `i32x4 * i32x4` returned the **multiplier** where the product belonged. aarch64 was right throughout for a reason unrelated to the defect - NEON has `MUL.4s`, so nothing expands there at all - which is why an entire suite of straight-line vector cases passed on every leg while this was live. The lane-access expansion had the identical defect one pass over.

Substitution is now a whole-function step in both passes, after every block has been expanded, because the ordering it needs does not exist.

#### A float or integer memory access refuses a width the target has no form for (#2766)
A memory access takes a byte width and picks a machine form from it. On aarch64 and riscv64 that pick was a boolean selector with a trailing default, so a width the target has no form for silently got some other form's bytes rather than a diagnostic, the same shape #2733 removed from the float move, negate, arithmetic, compare and conversion encoders, one family over.

riscv64's `fp_mem_funct3` answered 4 with `flw`/`fsw` and **everything else** with `fld`/`fsd`. RV64D has exactly those two float access forms and no vector extension is enabled, so a 16-byte float access had nothing to encode to at all, and it encoded to `fld`, moving eight bytes and losing the other eight. aarch64's `emit_fp_mem` handled 16 in its own arm and then fell through to `use_d = width == 8`, so a 32-byte access took the **S** form and moved four bytes of a slot the surrounding code had already sized at 32.

The fix is a contract change on the access family, not a check at today's callers. The defaulting helpers were shared with the **integer** path, aarch64's `ldst_lo12_kind`, `width_shift` and the three `ldst_base_*` base-word tables were five parallel ladders that each named the narrow widths and each ended in the doubleword row, so validating only the float arms would have left the identical shape live next door under a different name. Each family now comes off **one** form table: aarch64's `int_access` / `fp_access` return a row carrying all three addressing-mode base words, the imm12 shift and the `:lo12:` relocation kind together, and riscv64's `int_mem_funct3` / `fp_mem_funct3` return the funct3 or an error. A width with no row is refused. `emit_mem_access`, `emit_fp_mem` and `mem_access_needs_no_scratch` report rather than emit, and the Q arm that used to sit ahead of the aarch64 default is now the same three lines as S and D, because the difference between them was only ever the row.

The census found the same defect on **x86-64**, which the issue did not name: `emit_float_load`, `emit_float_reg_or_slot_load`, `emit_float_store` and `float_const_operand` each read `mov_op = MOVSD; if (w == 4) { mov_op = MOVSS; }`, so every width other than 4 took the eight-byte MOVSD. It was inert only because `encode_fp_mov` returns its vector arm above them. Nothing in the helpers said so, and `emit_float_load` is reached separately by the arithmetic and seed paths. aarch64's `emit_fp_const` carried the same `use64 = width == 8`.

Every refusal is **driven from a unit test** with a width it must refuse, and the assertion is that the output buffer stayed **empty**, not merely that an error was returned. That distinction is load-bearing here: both `emit_mem_access` implementations materialize an out-of-range offset into the scratch register before the access word, and a folded global emits its `adrp` / `auipc` high half before the low one, so a check placed at the emission point rather than at the top would leave stranded instructions behind the error. Every legitimate width still encodes byte-exactly against `llvm-mc`, including aarch64's Q form at 16 and the sub-word integer forms at 1 and 2 that share the same helpers.

#### An inline-asm operand longer than a register-name scratch buffer is no longer reported as malformed (#2789)
Each ISA's inline-asm operand parser copied the operand token into a fixed stack buffer before deciding what kind of operand it was, and reported a **well-formed** operand as malformed when the copy did not fit — `[64]u8` on aarch64 and riscv64, `[128]u8` on x86-64. The copy's only consumer was the register-name lookup on the next line; every other branch (a relocation modifier, an address, an immediate, a bare symbol) already read the source region directly and never touched it. Register names are three or four characters; a mangled symbol is not, and dotted mangling's own measured longest symbol (105 bytes) already exceeds the aarch64/riscv64 buffer today.

The buffer is gone, not enlarged: `asm_reg_index` (riscv64), `a64_reg` (aarch64), and `x64_reg` (x86-64) each now compare the register-name table in place against the source region, mirroring the in-place symbol check (`iasm.is_sym_region`) already sitting one branch below them. x86-64's `[symbol]` memory-operand parser had a second, narrower instance of the same shape one layer down: its no-star bracket-content parser copied into a `[32]u8` meant for a base register, and a bare rip-relative symbol reference (`[rip + <symbol>]`, #2788's own repro shape) passed through the same copy, because x86-64's grammar makes a base register and a bare symbol genuinely ambiguous at that position until one or the other is ruled out. Fixed the same way. aarch64 and riscv64 were checked and do not have this second problem: `off(base)` and `[Xn, ...]` both require a register in the base position syntactically, and a bare symbol reaches a structurally different form (`:mod:sym`) that never touches a register buffer.

Verified per ISA with a symbol well past every old limit: it encodes, and encodes **byte-identically** to a short-named operand (instruction bytes never depend on a symbol's name, only its relocation does), with the relocation itself carrying the full, untruncated name. A genuinely malformed operand still refuses, checked alongside the long-operand case so the two cannot be confused.

### Added

#### `int/observability.md`: what a behavioural golden can never observe, and which surface can (#2822)
A behavioural test builds a program, runs it, and diffs its output, and every such test is blind in the same ways. Nothing said what those ways were, so the blindness was rediscovered one defect at a time. The document names each class and the surface that can see it, and every entry is a defect this repo already paid for rather than a piece of testing advice.

Two overlapping `PT_LOAD` segments at one address (#2795) could never change any program's output, because the loader resolves the ambiguity and the program is correct - and gdb aborting was luck, since a profiler doing the same derivation would have been silently wrong. A pc-relative pair resolved without chasing its label (#2797) needed a **foreign** clang-18 object, because mach's own writer and reader shared the assumption and every mach-only case agreed with the bug. A float access substituting another width's form (#2766) was settled by byte comparison against `llvm-mc`. Eleven mach-std failures on darwin existed for months behind a green CI that cross-compiled and executed nothing, one of them a wrapper whose `if (rc < 0)` error check could never fire because `pthread` does not use errno, so a failure returned as success.

The sharpest section is the one asking which of those defects genuinely needed an integration test. Four of seven did not: #2795's guard is a property assertion over the ELF writer's own emitted headers and needs nothing linked or run, #2766 is settled by an external assembler in a unit test, `e_flags` is a field assertion, and the `pthread` wrapper is checkable from the pthread contract alone. Two genuinely did - Apple's arm64 stack-argument rule is stated only by Apple's toolchain and hardware, and what a current kernel does is not derivable from our source. So most of these were not missed because a behavioural golden is blind, they were missed because **nothing looked at the emitted artifact at all**, which is a unit-test-shaped gap. An integration test earns its place only when the fact it asserts is owned by something outside this repo.

It also records the degenerate-fixture trap, generalized from `int/surface/narrow-stack-args`, which is described and deliberately left unchanged: **offset zero validates any scheme that drops the offset**, because adding nothing is indistinguishable from adding correctly. Alongside the two operating rules already in force - demonstrate a new case failing against the unpatched compiler before adding it, and assert values and effects over emitted shape, goldens over shape being right for `--emit-asm` and encoder output and wrong as a general-purpose assertion.

The document describes the defects and the observation surfaces rather than the harness, so it survives the harness. It is input to whatever replaces `int/`, not a manual for what is there now.

#### A shader can call a function defined in another module (#2823)
`error: a call to a function defined outside the module is not yet supported by the SPIR-V target` for every call leaving the entry module, so a shader project could factor nothing with a body into a shared file. A 4x4 transform written over vector columns — the thing every vertex shader in a project needs — had to be copied into each one.

The gap was not a loop that stopped early. The emitter was **given** one `ir.Module` and had no way to reach another, so widening it is a change to what the driver hands the whole-module back half, and that is where the fix sits. `codegen.EmitModuleFn` now takes a `unit.Unit`: the module being compiled plus the modules it draws called bodies from, lowered. Membership is the driver's call — it owns the module graph — and what is emitted from each member is the emitter's, because it owns the call graph. A register machine is unaffected and is handed nothing: it has a linker, and lowering a module it will not emit would be waste.

The emitter flattens every defined function in the unit into **one table**, and every id, reachability mark and call resolution keys on a table index. A same-module call and a cross-module call are then the same code path, with the boundary visible in exactly one place: a callee's signature is read against the type table of the module that **defined** it, since an IR type id means nothing against anyone else's — the referencing module carries only a signature-only shadow whose parameter list is empty.

What is emitted is decided by reachability, not by membership. A shader module emits the closure of its **entry points**, so importing a large shared module costs the helpers actually called and nothing else, and two entry points reaching one helper emit it once. A library module has no entry points, so its own functions are its roots and it publishes exactly what it did before. Every whole-module rule — the recursion check from #2748, the per-stage interface rules — now runs over that same emitted set rather than over a second, quietly different one.

The refusals that remain say **which** thing they are instead of sharing one message. Recursion drawn in across a boundary names the chain, qualified with the module it came from (`case.helper.step -> case.helper.step`) so the reader is sent to the right file. A foreign `ext` import says it is foreign and that no mach body exists to draw in — a different fix from a different message. A callee no module in the build defines says so, and names where the emitter looked.

`spirv-val` could not have caught any of this: a helper duplicated per entry point, an imported module's unreachable half dragged along, a call resolved to the wrong same-shaped helper, a drawn-in copy exported under a name its owner already publishes are all modules it accepts. So the tests read the **emitted instruction sequence in process**, off the object codegen returns — the functions a shader carries and the calls between them. A shader's internal helpers have no name in the module, so the fixtures give every function in the tree a distinct arity and an arity is then a name: "no five-parameter function here" is exactly "the unreachable helper did not come along", said in the only vocabulary the module has.

#### aarch64 emits the B and H views of a V register, so a two-byte vector moves in one instruction (#2716)
`vec_mem_widths` declared 4, 8 and 16 on aarch64 while the architecture also has B and H views of the same V register. The gap was not neutral: declaring 1 and 2 anyway turned an `i8x2` copy into `internal compiler error: aarch64 has no float memory access form for this width`, because the model claimed a capability the encoder did not have. That is what an aspirational declaration produces, and it is why the field describes **what the back end emits** rather than what the ISA has.

The encoder emits them now — `ldr`/`str`, `ldur`/`stur` and the register-offset forms at B and H, every word byte-exact against `llvm-mc -triple=aarch64` and re-checked by disassembling the emitted object — so the declaration grew to match. That order is the rule, never the reverse. `copy_i8x2` goes from a stack frame, a 16-byte scratch slot and a chunk walk to `ldr h0, [x2]` / `str h0, [x1]`.

They join the plain `ldr`/`str` mnemonic rows rather than taking `ldrb`/`ldrh`: those name a W destination and have to say which part of it they wrote, while `ldr b0, [x1]` transfers exactly the register named. The width-refusal test moved with the forms — 1 and 2 are now asserted **accepted** at their exact words, and 0, 12 and 32 stay refused, which is the property that test exists for.

#### A vector of any lane count compiles on every target, whether or not a vector register can hold it (#2727)
`f32x5`, `f32x8` and `f32x16` were refused **by name** at the front end on every target: `vector `f32x8` is 256 bits wide, more than this target's 128-bit vector width`. That read a realization fact as a legality rule, and it was incoherent besides — rv64gc has no vector unit at all, scalarizes every vector it is handed, and still refused `f32x8` on the ground of a 128-bit SIMD width it does not have.

The surface now admits `TxN` for any element and any `N` from 2 to 65535, identically on every target. The only refusals left are the degenerate one-lane vector and a lane count past what the compiler represents, and neither mentions a target. `vector_bits` keeps its real job — deciding **how** a shape is realized — and has no say in whether it can be spelled, so a target that gains ymm/zmm/SVE gets better code rather than new spellings.

Realization is decided per value by one authority, `isa.fits_vector_register`. A shape that fits a vector register keeps exactly the codegen it had. One that does not is placed in memory and worked a lane at a time by `me.pass.scalarize` — which stopped being a per-target pass and became a per-value one, so a target with no vector unit (every value claimed) and a target meeting a shape too wide for its register (only that shape claimed) are now the same rule rather than two mechanisms. An `i32x4` next to an `f32x8` still selects one packed instruction.

Layout: `$size_of` is lane-derived at every width (`f32x8` is 32 bytes), and `$align_of` gains a third rung — an over-width vector aligns to the **vector register width**, 16 rather than 32, because it is placed as several register-width pieces and there is no 32-byte vector load for a larger alignment to serve. Every convention (SysV, AAPCS64, win64, lp64) gives an over-width vector the memory class: a hidden pointer in, the indirect-result pointer out.

Verified by lane values rather than by sizes, on all three ELF legs and both profiles: `i32x8`'s eight lanes checked individually after an add (a sum cannot tell a rotation from a correct result), sub/and, the non-power-of-two `i32x5` and `i16x7`, `f64x4`, a **loop-carried** `i32x8` accumulator through a phi, guard fields on both sides of a wide vector and around `i32x5`, `[3]i32x8` strides, and an over-width vector passed to and returned from a call. `f32x8` also compiles and validates on SPIR-V, where the same authority routes it to the `OpTypeArray` realization an over-**count** shape already took. The two fixed 16-lane buffers that the lane-count bound had made safe (`MAX_GAP_LANES`, `MAX_VECTOR_LANES`) are now allocations.

Two diagnostics were wrong in passing and are fixed with it. The build note read `scalarized N vector operations (target has no SIMD)` on x86-64, sending the reader to check a capability the target plainly has — scalarization has been per-operation since #2726 and is now per-shape too, so it reads `with no packed form on this target`. And `simd = "require"` said `target packs no more than the lanes its vector form holds at this lane width` for both a lane-count ceiling and a width one; it now says which of the two causes it was.

#### A sub-width vector crosses to memory in one instruction where the ISA has one, instead of always going through a scratch slot (#2716)
`i32x2` and `f32x2` cost a stack frame, a 16-byte scratch slot, a whole-register spill and a chunk walk through a GP register to move eight bytes. `copy_i32x2` on x86-64 was 13 instructions and a 32-byte frame; it is now 5 instructions and **no frame**, one `movsd` each way.

Which widths can cross between a **vector register** and memory in one instruction is a declared per-ISA capability (`vec_mem_widths`), read only through `isa.moves_vector_memory`. x86-64 has `movss`/`movsd`/`movups` at 4, 8 and 16; aarch64 has `ldr`/`str` at the S, D and Q views. A width listed there also promises that a load of it **zeroes the lanes above it**, which is what lets the direct load keep the guarantee the scratch round trip provided: the lanes a type does not have read as a defined 0 rather than as frame residue.

The 12-byte shapes stay on the scratch path, and that is the finding rather than a gap: the issue proposed gating on lane alignment, a predicate that is **true for every shape mach can spell** (every lane width is a power of two no greater than 8, so the greedy 8/4/2/1 walk is lane-aligned by induction — its `i16x7` counterexample is arithmetically wrong, the 4-byte chunk at offset 8 covering lanes 4 and 5 exactly). A vacuous guard would have licensed a chunked direct access that neither baseline can encode: `pinsrd`/`pextrd` are SSE4.1 against an SSE2 baseline, and aarch64's single-structure `ld1 {v0.s}[2]` is a form this encoder does not emit yet. Both are pure additions later; until then the round trip covers those shapes, on a declared capability rather than by accident.

Asserted on the emitted code (`int/surface/vector-subwidth-direct`, frame verdicts per shape per leg), because the lanes were already right — a run-and-compare case cannot see this at all.
#### An adversarial vector-correctness sweep across axes nothing else reaches
Vectors have shipped three silent miscompiles in recent memory - `f32x3` shipped with no operation ever run through it, `vec_lane_count` carried a 128-bit assumption no CPU backend reads, and #2749 (merged tonight) had both vector-operator expansions substituting a loop-carried phi's uses one block at a time, missing the back-edge operand - and CI was fully green through every one, because the 42 `vector_runtime` cases all cover the ten 128-bit shapes in straight-line code.

`int/surface/vector-carry-and-boundary` puts real lane values through the combinations neither that suite nor the existing `vector-subwidth` / `regression/2749-gap-op-loop-carried` fixtures reach: sub-width and float-lane loop-carried accumulators (including `*`, #2749's own operator, at a shape its fixture never tried), bitwise and comparison-into-mask operators in the carried position, a sub-width vector through two call boundaries as both argument and return, a struct containing a vector returned BY VALUE rather than merely constructed locally, two adjacent vector struct fields with no scalar guard between them, a runtime-indexed array of vectors, and four vector arguments live in one call. Every lane is hand-computed and checked individually, never compared against another target's output - #2749's own bug had two targets agreeing with each other and both being right for reasons unrelated to the defect.

The sweep found no new defect. Only `mul_loop3` (`*`, loop-carried, at `i32x3`) is an actual regression pin against #2749, and only on `linux` (x86-64) - verified by running the case against a compiler built from the commit immediately before #2749's fix merged, where it reads wrong there and correct on `linux-arm64` / `linux-riscv64` (for reasons unrelated to the defect, the same shape #2749's own i32x4 case had, with which targets are "right for the wrong reason" swapped). Every other probe reads correct against that same pre-fix compiler: real coverage of untested combinations, not additional regression pins, and the case's own comments say so rather than implying otherwise.

Over-width shapes (256-bit+) are refused at the front end on the commit this was written against and are not attempted here; #2805 / #2806 are expected to make them legal, and whoever lands that should extend this case's probes to a wide shape rather than add a new one.

#### A shader can bind and sample a texture (#2794)
The GPU decorator set covered `#[input]`, `#[output]`, `#[builtin]`, `#[uniform]` and `#[storage]`, and none of them declares an image. A shader that reads a texture could not be written at all, which is the remaining blocker for porting boom's shaders off GLSL - every one of them samples a texture.

`#[sampler(set, binding)]` binds an **image handle**, at the same descriptor addressing `#[uniform]` uses, so nothing new appears at the descriptor level and a host binds one the way it binds a block. A handle type is a **form** rather than a fixed list, on exactly the terms a vector spelling is: `[i|u] ("sampler" | "texture" | "image") <dim> ["ms"] ["array"] ["shadow"]`, plus a bare `sampler`. `sampler2d` is a combined sampled image; `texture2d` and `sampler` are the separately-bound halves; `1d`, `3d`, `cube`, `array`, and the `i` / `u` sampled scalars are each one row in that grammar and nothing else.

The type carries every `OpTypeImage` operand rather than baking in a 2D combined-sampler assumption, which is what makes the awkward members cost a row apiece instead of a rewrite. The separately-bound form is the proof of it: a handle there is two descriptors and the sampled value is computed rather than loaded, and it needed no new machinery.

Sampling is a `#[spirv_op(...)]` declaration, not a new language form, because a sample IS one SPIR-V instruction the way `sqrt` and `dot` are - `#[spirv_op("core", "OpImageSampleImplicitLod")] fun sample(s: sampler2d, uv: f32x2) f32x4;`. The decorator's existing contract (result type from the declared return, operands from the parameters in order) admits `OpSampledImage` unchanged too, whose operands are two *different* handle types.

Several well-formed spellings are **read and refused by name**, so no member of the family is half-supported or silently miscompiled, and none can be claimed later by an unrelated declaration: `...shadow` (depth-comparison sampling, which needs a reference operand this cut has no form for), `...ms` (fetched per sample rather than sampled), `rect` / `buffer` / `subpass`, and `image...` (a read-write storage image). Each error names the member it refused. A handle behind a pointer, inside an array, in a local binding, wearing another interface role, or with no `#[sampler]` at all is refused with its own sentence.

The observable is the emitted instruction stream, not the validator's verdict: an `OpTypeImage` whose `Dim` came out 2D where the source wrote `sampler3d`, whose `Arrayed` came out 0 where it wrote `array`, or whose `Sampled` came out 2 rather than 1 is a module `spirv-val` accepts describing a different image. `int/surface/spirv-sampled-image` names all seven operands of every image type, the descriptor each handle is bound at, and the handle *type* each sample instruction reads.

#### A generic instance can be named as a value, so a generic can be stored, passed, returned, and addressed (#2342)
Type arguments were spellable only in **callee** position. `ident[i64](x)` worked, but `ident[i64]` in a value slot was read as the index expression `ident[i64]` and died in resolve with `unresolved identifier \`i64\`` - accurate for the parse that actually happened, and misleading about the intent. So a generic function could not be put in a `fun(i64) i64` binding, passed as a callback, returned, or placed in a table, and `?ident[i64]` was not the address of anything. The only way to get a function value out of a generic was to wrap the call in a non-generic function and take *its* address.

`f[T, ..]` with no call after it now denotes the monomorphized instance itself and types as the **instantiated** signature, so all four uses work and `?f[i64]` is that instance's address. The instance is reached through the same `enqueue_instance` path a call site uses, so the two spellings enqueue the identical instance under the identical linkage name and neither can reach the bare template - the predicate #2302 depends on is satisfied by construction rather than by a second author. A bare `f` is still not a value and still has no address (#2305): a generic is a template, not code, and only an instance denotes a function.

The parse is the same two probes the callee form already ran, with the same four outcomes, so there is no second disambiguation to drift. That does mean **every** bracket in the language now goes through them, where before only `x[...](...)` did, and the reading that was always a subscript has to stay one. Resolve decides the value form with a deliberately *narrower* predicate than the callee form's: only a name resolving to a function **declaration** takes type arguments in value position. The callee form's predicate accepts any imported symbol, which is harmless when a `(` follows and wrong without one - it would rule `mod.ARR[i]`, an imported array subscripted by a name, a generic instance. Both directions are pinned, in one module and across modules, and the whole int suite plus the self-host fixpoint is the acceptance for the blast radius.

Where the payload is a type spelling and nothing else (`arr[*i32]`), there is no subscript reading to fall back on, and the error is now reported against the object - `type arguments in value position name a generic instance, but this does not name a generic function` - rather than as a parse failure on the `*`. A payload that is a value and nothing else (`f[0]`) is untouched and keeps #2305's `not indexable: a function has no elements`.

#### `#[inline]` crosses a module boundary, so an atomic costs its instructions and not a call as well (#2231)
Every caller of `std.sync.atomic` is in another module, and until now a dependency's function body never reached an importer at all. A `fetch_add` was a `call` to a function whose whole content is four instructions, and #2258 had already removed the stack-slot staging around it, leaving the call as the entire remaining cost the issue named.

The body of a dependency's function flows into an importer only when the function is a **template** - generic, comptime-param, or pack-tailed - because those have no single concrete body the defining module could emit. `#[inline]` is now the fourth member of that same axis, and the first one an author asks for rather than the type system forcing: it declares that the body is part of the function's public surface, so an importer may materialise it. The machinery is the one monomorphization already used - the instance worklist, the drain, and `append_function`'s upgrade of the call site's extern into the definition - with zero type arguments.

**The linkage is what keeps the function one function.** The copy is emitted `PUB | WEAK` under the origin's own mangled name, not as a private clone, so the defining module's strong definition wins at link time and every reference in every object binds to that single address. A private clone would give `?atomic.load` a different answer per module, which is a silent wrong answer rather than a missed optimisation.

**The incremental firewall gained a correspondingly shaped hole, deliberately.** `Q_LOWERED_SURFACE` (#1859) excludes regular function bodies from its fingerprint so an impl-only edit in a dependency does not re-lower its importers. An `#[inline]` body is now **included**, because an importer holding IR built from the old body is holding stale code - a miscompile that appears only on an incremental build and never on a clean one. The test that used to pin the absence of cross-module inlining, and said in its own comment that it must flip when the feature landed, now asserts the invalidation instead.

Measured on x86-64, release, a loop of 3M iterations over store / load / fetch_add / fetch_sub with six values live across each barrier, interleaved runs: **25.0 ms -> 21.1 ms (-15.5%)**, identical output. The staging that remains is inherent to a `{name}` binding, which denotes a frame slot, so removing it is a different feature (a register-constrained asm operand) and not this one.

Carrying an `asm` body across the clone is the other half, and it is the design from draft PR #2678 rebased onto current `dev` and re-measured: `ir.clone_asm_payload` copies an `OP_ASM`'s `Function.asm_blocks` entry onto the clone, remapping the map key and each `{name}` binding's alloca, and deep-copying the bindings array since `module_dnit` frees it per `OP_ASM`. `instruction:asm_is_at_least_as_conservative_as_call` pins the property the whole change rests on: inlining removes the CALL and leaves the `OP_ASM`, so the ordering an atomic relies on survives only because `is_pure` excludes both.

Two new integration cases, because one of them cannot see the feature: `2231-cross-module-inline-asm` checks every value at both profiles on all three ISAs and passes identically against a compiler that does no cross-module inlining at all, which is the point. `2231-cross-module-inline-shape` reads the **emitted call count** per function through a new `call-shape` producer, and against `dev` it reports `calls=1` on exactly the two lines that are the feature while `#[noinline]` and undecorated callees keep their calls. Memory orderings are untouched and remain sequential consistency everywhere.
#### BREAKING: `riscv64` is a family of ABIs, `lp64` now means soft float, and the linux default is `lp64d` (#2777)

Mach declared exactly one RISC-V calling convention, named `lp64`. It did not implement lp64. It implemented **lp64d**: a scalar `double` was placed in `fa0`, which is the hard-float rule. The name said soft float and the emitted calls were hard float, so nothing you could read in a manifest described the code that came out, and any judgement about interop made from `abi = "lp64"` was made from a name that was wrong. The riscv64 leg never caught it because it runs under qemu against mach's own code and links nothing foreign, so caller and callee were consistently wrong together.

`abi/lp64.mach` is replaced by `abi/riscv.mach`, which implements the psABI family once. A member is a `RiscvAbi` descriptor of declared facts (XLEN, FLEN, the integer register file size, the argument-register counts) and a single shared classifier reads them, so there is no per-member branch anywhere and adding a member is a descriptor plus a `register` call. Three members ship:

| abi | float arguments |
|---|---|
| `lp64` | soft float, every float in an integer register |
| `lp64f` | `f32` in `fa0`-`fa7`, `f64` in the integer bank |
| `lp64d` | `f32` and `f64` in `fa0`-`fa7` |

The whole float-argument rule is one comparison against the member's declared FLEN (`width * 8 <= flen_bits`), so soft float is that rule at zero rather than a second code path, and `lp64f` — the member a hard/soft boolean cannot describe at all — costs nothing. `lp64e` and the `ilp32` family are described by the same contract and deliberately **not** registered: each needs a base ISA that does not exist yet (a 16-register RV64E file, or `ARCH_RISCV32`, #2778), and a convention registered without an ISA that can back it would compile and emit calls the hardware cannot make.

**The linux default for riscv64 is now `lp64d`**, which is what `riscv64-linux-gnu` means by "riscv64". This is the interop-correct default: every riscv64 Linux distribution is built on lp64d, so a mach object under any other member passes a double in `a0` where every system library expects it in `fa0` — a mismatch that produces wrong values rather than a link error. Freestanding also defaults to `lp64d`, matching the psABI its ISA declares; a bare-metal image that leaves the FPU off should now spell `abi = "lp64"`, which is finally a real convention rather than a name that emitted hard-float code anyway.

An ABI that needs a float extension the target lacks is now **refused when the target resolves**, naming both sides and both widths, rather than emitting code that cannot execute. The ISA declares what it has (`MachineModel.flen_bits`) and the convention declares what it needs (`AbiVTable.float_arg_bits`), and the gate is those two declared widths compared — so it covers a new convention or a new ISA with no table of names. `lp64q`, which needs the Q extension rv64gc does not have, is refused on this path; `lp64d` composes on the same one.

Manifests spelling `abi = "lp64"` for riscv64 keep building, but now select **soft float** and emit different code. Change them to `abi = "lp64d"` to keep the previous behaviour; every manifest in this repository was updated.

C-variadic calls are **refused on every RISC-V member** rather than placed. The psABI's unnamed-argument rule differs per member (a tail `double` takes `a0` under lp64d where a named one takes `fa0`, and the soft-float members differ again), so implementing it would multiply the family's descriptions rather than add to them, for a call form with no user in mach or mach-std. `RiscvAbi.variadic_float_bits` is declared and carries a sentinel so the rule can be filled in later alongside the others; a refusal is exact and cheap to replace, a wrong placement rule is neither. mach's own `va: ...` parameter pack is a different mechanism, expands at compile time, and is unaffected.

### Changed

#### BREAKING: linkage names are dotted and readable

Every symbol Mach emits changes spelling. The mangled name is now the source FQN as the source spells it, with generic arguments after a `$`:

```
_M3std5types6string7str_lenN7str_len   ->  std.types.string.str_len
_M3std5types6optionN12unwrapI3ptrE     ->  std.types.option.unwrap$ptr
_M4mach4lang6internN26"intern.roundtrip"  ->  mach.lang.intern."intern.roundtrip"
```

**What this breaks.** Object files, static libraries and shared libraries built by 4.16.0 or earlier do not link against ones built by this release: every non-`ext`, non-`#[symbol]` symbol has a different name. Rebuild the whole closure. Anything that named a mangled Mach symbol from outside the compiler breaks with it — a C declaration bound to `_M...` by hand, an inline-asm reference to a mangled name, a linker script or `--wrap` naming one, a symbol allowlist, a profiler or crash-report filter matching the `_M` prefix.

**Who should care.** Almost nobody. `ext fun` foreign symbols and `#[symbol("...")]` names are literal and always were, so the entry point, the `_rt_*` runtime symbols, every C import and every hand-written asm target are all untouched. If you never wrote `_M` anywhere, a rebuild is the whole migration.

**The scheme.** The module path and the bare name are joined by `.`, exactly as the source FQN reads, and there is no prefix — a mangled name always contains a `.` and a C identifier never can, so the old `_M` reserved-space guard bought nothing. A generic argument is introduced by a run of `$` whose **length is its nesting depth**, so nothing needs a closing bracket and a shallow instance stays short:

```
f[Map[Vec[i64], str], u8]  ->  m.f$m.Map$$m.Vec$$$i64$$str$u8
```

Types spell themselves: `p$u8` is `*u8`, `sec$u32` is `^u32`, `arr4$u8` is `[4]u8`, `fn$$i64$$u8` is `fun(u8) i64`, a record is its own dotted origin FQN, a comptime value is its literal (`tag$7`, `tag$n3`, `true`, `"text"`), and a variadic pack instance carries a `pack` marker before its element list. `.` and `$` are both accepted in an inline-asm symbol name, so every emitted symbol stays nameable from `asm` — which the old scheme also managed, and which a readable scheme has no excuse to lose.

Names did **not** get longer. Over the compiler's own release build — same tree, same profile, 11660 distinct symbols either way — the longest goes from **108 bytes to 105**, and the count over the **63-byte inline-asm operand limit** falls from **1543 to 668**. A length prefix costs one or two digits per path segment where a dot costs one character, and the `_M` goes away, so a dotted name is shorter despite being readable. (That cap is a pre-existing limitation with a misdirecting diagnostic — an over-long operand is refused as "malformed" — and is not touched here.)

Fixing the scheme fixes every reader at once — IR dumps, diagnostics, `--emit-asm` headings, linker messages, `objdump`, `perf`, `DW_AT_linkage_name` — rather than teaching a dozen display sites to substitute a friendlier name one at a time, and the places with no source name to substitute are covered too.
#### An inline-asm body that cannot return no longer claims it does (#2791)
`std.system.panic`'s `panic_os` issues `SYS_exit_group` and then traps. Its own comment says the trap "is unreachable and kept only as a guard; it is NOT the terminator." Lowering ran the block on past it into an epilogue, so the function's CFG asserted that control returns from `exit_group`, and everything reasoning over the CFG inherited that. It was invisible while such a body was never inlined - the dead epilogue sat at the end of its own function - and became a caller's problem the moment a body like it could be spliced in.

**The fact is derived from the mnemonic row, and cannot be declared.** `hlt`, `brk` and `ebreak` are modeled instructions with table rows, so the compiler already holds it. The inline-asm effect model says a modeled instruction's facts come from its mnemonic row and cannot be overridden, and a `:: noreturn` clause would be exactly that override - on a claim the compiler *acts on*, where the standing rule is that a declaration buys allocation quality and never verification. So there is no declaration to get wrong and nothing rests on the author. The first person who wants a clause here should read this paragraph instead.

**Conservatism runs the opposite way from every other fact in the model**, and the direction is the whole design. A wrong `writes` costs allocation quality; a body wrongly judged non-returning makes lowering **drop everything after it**, which deletes live code. So an unreadable body, a raw `.byte` payload, a body defining a numeric local label, an ISA wiring no analyzer, and a whole-module emitter with no register machine all report that control returns - the behaviour every target had before, never worse.

**Stated limit:** a body that ends the thread of control *without* a trap - a bare `exit_group` syscall with nothing after it - still reads as returning. That is unchanged behaviour rather than a regression, but "cannot return" now has a machine meaning, and the gap between it and an author's intent is where the next surprise lives. The trap is what makes the fact checkable, and mach-std already writes one on all three ISAs.

Nothing downstream needed teaching: `lower_stmt_list` already stops at a terminated block, and the inliner only wires a continuation from a callee's returning paths.

**This is not the fix for the gdb abort that led here.** That was an overlapping-`PT_LOAD` defect in mach's own ELF writer (#2795), unrelated to control flow.

#### The realization authority answers a lane-count ceiling as well as a lane width (#2749)
`isa.packed_width` answers a question keyed on the lane **width**, and a SPIR-V Shader module's constraint is a lane **count**: `OpTypeVector` takes 2, 3 or 4 components at every element type. For 8-bit lanes the authority reported a 128-bit packed form, meaning sixteen lanes, which no Shader module may declare - so the authority and the emitter gave different answers about the same shape, and the emitter refused `i8x16`, `u8x16`, `i16x8` and `u16x8` by name.

Under #2488 a vector type and a lane-wise operator are legal on **every** target and only the realization varies, so a refusal was the wrong answer. The machine model gains `max_vector_lanes`, folded into the authority so no caller consults two facts and picks the wrong one: every machine target declares no ceiling and its answers are unchanged, asserted rather than assumed; SPIR-V declares four, so 8-bit lanes report a 32-bit packed form and a wider shape takes the scalar expansion. The four by-name refusals are deleted rather than left unreachable, and a vector past the ceiling is realized as an `OpTypeArray` of its lanes - the logical-addressing analogue of a machine target splitting a vector across registers.

`simd = "require"` now names the lane count as well as the lane width, because a target can pack the same operation at one count and scalarize it at another.

The vectorizer takes its lane count from the same authority instead of `16 / element-bytes`, so it cannot form a shape the target would immediately take apart again.

#### Sub-word integer arithmetic on SPIR-V produced a module no consumer accepts (#2749)
The 4-byte ALU floor is a **register machine's** contract: a sub-word operation leaves the bits above its width undefined, and a spill saves the whole word, so computing narrower would persist residue. SPIR-V has no register file, and its arithmetic opcodes are typed - so computing an 8-bit add at 32 bits emitted an `OpIAdd` whose operand and result types disagree, which `spirv-val` rejects. Any `i8` or `i16` arithmetic reached it.

The floor is now a declared model fact (`alu_min_width`) rather than a constant with two derivations layered on it: 4 on a register machine, 1 on the 8-bit 6502 whose word is one byte, and 1 where there is no register file at all. Machine-target output is byte-identical.

A scalar comparison feeding arithmetic is likewise reconciled: SPIR-V's comparison yields a boolean with no numeric representation, which per-lane mask construction needs as a 0/1 value. That is the scalar counterpart of the `OpSelect` widening a lane-wise compare's mask already used.

#### A float literal narrowed to `f32` is folded at its own width (#2752)
A float literal is carried as a comptime `f64` bit pattern from the lexer onward, so an `f64` constant narrowed by an explicit `::f32` reached the back end as a double-width materialization plus a runtime convert. Two instructions, and on x86-64 an FP scratch register, for a value known at compile time. `me.pass.constfold` now folds an `FP_TRUNC` whose operand is a `VAL_CONST_FLOAT` into the constant.

The fold is a **retype**, not a value change. A `VAL_CONST_FLOAT` carries its `f64` pattern whatever its type says, and the back end reads the width off the type: `lower_value` narrows through `f64_to_f32_bits` at width 4, exactly as `pack_globals` already did for a module-scope global. So this moves *when* the round-to-nearest-even happens, not what it rounds, and nothing downstream can double-round it either, because every float fold in the pass is gated on `is_f64` and an `f32`-typed constant is inert there.

The **widening** is deliberately not folded, and a test pins that. An `f32`-typed constant still carries the unrounded `f64` pattern, so retyping it to `f64` would produce the double nearest the literal where the machine produces the double nearest the `f32`. That is a value change, and folding it correctly needs a narrow-then-widen round trip through a single-to-double conversion `float` does not have.

Measured on a six-kernel `f32` micro-benchmark covering the ways a narrowing can arise, release profile, `#[noinline]` on every kernel:

| target | kernel instructions | constant-pool symbols |
| --- | --- | --- |
| x86-64 | 30 to 24 | 4 to 3 |
| aarch64 | 33 to 30 | 2 to 1 |
| riscv64 | 33 to 30 | 3 to 1 |

`int/surface/float-emit` moves on every target, and the movement is the residual its own commentary already named: `main` goes 2 to 0 on x86-64, which is exactly the `CVTSD2SS` and the scratch load feeding it, and 6 to 4 on aarch64 and riscv64, the same pair spelled as a constant materialization into the FP scratch plus the `FCVT` that read it.

Two things the issue expected turned out not to need changing. The front end already types a suffixed or contextually-typed literal at `f32` directly, so `x * 0.1f32`, `x * 0.1` in an `f32` context and `val k: f32 = 0.1` never produced an `FP_TRUNC` at all; only an explicit `::f32` of an `f64`-typed value did. And `fe.comptime` needed no matching fold, because a `val` initializer, an array element and a record field are already narrowed at their own width when the global is packed, which the emitted `.rodata` bytes confirm.

This also makes the constant pool's four-byte `CONST_F32` entry reachable from source for the first time.

#### The FNEG sign mask and aarch64's `fmov` immediate reach the constant pool (#2754)
Two constant materializations the pool did not reach, both because the ISA form that would consume one was not modelled by the encoder. They are independent and both landed here.

**The x86-64 FNEG sign mask.** An IEEE-754 negation is a sign-bit flip, and the mask it XORs against is one of two values in every program that negates a float. It was rebuilt at every negation through the GP scratch, `movabs r11, mask` then `movq xmm15, r11` then `xorps`: three instructions, twenty bytes and a general-purpose register, for a constant. `encode_xorps` gains the memory-source form it lacked (the same `0F 57 /r` opcode with a ModRM memory operand) and the mask is interned once per width per module, so a negation is one `xorps work, [rip + .Lconst.N]`.

The entry is a **16-byte, 16-byte-aligned** vector, and that is forced rather than chosen: XORPS is the aligned 128-bit form, so it reads sixteen bytes and faults on a misaligned operand. An entry at the float's own width would be wrong twice over. The high lane is zero because XORPS touches it and a negation must leave every bit outside the sign exactly as it found it. This is the pool's `CONST_VEC` kind and its alignment rule getting their first real consumer, and the test reads the shape out of the pool rather than asserting it from the interning call.

**aarch64's `FMOV` scalar immediate.** A64 can build a float constant in one instruction, with no bank move and no memory reference, for the set `±(1 + m/16) × 2^e` with `m` in 0..15 and `e` in -3..4, which is the set numeric code writes most often. The form was not modelled at all, so `1.0`, `2.0`, `0.5` and `-1.5` each cost two instructions. `fmov_imm8` is the `VFPExpandImm` decode read backwards, and `emit_fp_const` takes that arm ahead of its siblings because nothing below it can match one instruction.

The predicate checks both conditions, not just the exponent. A pattern whose mantissa has a bit below the four the field carries looks encodable from the exponent alone, and the form would silently drop those bits. The test pins the boundary at the edges rather than in the middle: one exponent step below the floor, one above the ceiling, and a fifth mantissa bit all fall through to another form, and the two in-range ends encode.

Measured on a kernel of three negations and five constant uses, release profile, `#[noinline]` on every kernel:

| target | negation instructions | constant-use instructions | .text | .rodata |
| --- | --- | --- | --- | --- |
| x86-64 | 18 to 9 | 20, unchanged | 442 to 406 | 40 to 72 |
| aarch64 | 9, unchanged | 25 to 20 | 332 to 280 | 0, unchanged |
| riscv64 | 9, unchanged | 25, unchanged | 380, unchanged | 32, unchanged |

The x86-64 read-only growth is the two 16-byte mask entries, one per width, shared by every negation in the module: at three negations that is close to a wash on size and a clear win on instruction count and register pressure, and it improves with every further negation. riscv64 does not move on either half, which is correct: its negation is a single `fsgnjn` that needs no mask, and it has no immediate float move form.

`int/surface/float-emit`'s `maxabs` moves 4 to 2 on x86-64, which is exactly the mask's bank move and the XOR that read it. The two that remain are the `t < 0.0` comparison materializing its zero, a different constant and one the pool deliberately never takes.

Also fixed while here, both without a separate issue: `encode.intern_const` refused to check its interner and dereferenced a null one, crashing inside `intern` rather than naming the encoder that asked, and now reports instead.

And aarch64's memory-access family no longer carries a **width-0 pseudo-width**. Every entry point in it used to open with `if (w == 0) { w = 8; }`, a convention from when a MIR pseudo could reach an access, which #2766 left in place as the one substitution it did not remove. Nothing reaches it: routing 0 into a refused width instead left the whole aarch64 surface green, the unit suite, every `int` case on `linux-arm64` in both profiles, and the compiler's own source cross-built for `linux-arm64` and `darwin-aarch64` at both optimisation levels. A default nothing exercises is not a safety net, it is a silent doubleword waiting for the first caller that means something else by 0, so 0 is now refused like any other width the target has no form for and the refusal is driven from a test that fails with the fallback restored. `is64` keeps its own 0 rule, which selects an ALU register form rather than a memory form and which a pseudo with no value width legitimately reaches.
## [4.16.0] - 2026-08-08

### Added

#### A real gdb session drives the DWARF the compiler emits (#2756)
`int/surface/debuginfo` proves the `-g` image is structurally valid (`llvm-dwarfdump --verify` clean, `addr2line` round-trips); it cannot prove the DWARF describes the right thing, because a location list can be valid and still name a register the value has already left. Nothing in the harness drove an actual debugger, so that half of debug info was never checked.

`int/surface/debugger-gdb` now does: one `gdb --batch` session per `opt` level breaks on a call inlined at release only (`#[inline]`, which the debug pipeline's no-inlining-pass makes a real call there instead) and reads its parameter back from whatever register or stack slot the location list names, breaks mid-loop on a local that stays register-resident for the whole loop and reads a running sum this case's own case.conf computes by hand, and confirms a local that is written and never read carries no location at either profile - "optimized out" is the correct answer there, not a gap. A single `step` off a loop body line is asserted to land on the condition check, then back into the body, by source line rather than instruction count.

Scoped to the `linux` leg only: gdb is what a Linux runner carries (no lldb here), and this is the one leg whose result was read by hand against the source. `linux-arm64` runs gdb natively in CI and could plausibly carry this case too, but that leg's session was never exercised or hand-verified, so it - along with `linux-riscv64` (qemu-user has no ptrace story a host gdb can attach through), `windows`, and both `darwin` legs - stays explicitly unverified rather than assumed to work.

#### An integer vector multiply works on every target (#2726, #2721)
`i32x4 * i32x4` was refused at the language level on **every** target, citing x86-64's SSE2 baseline, where `pmulld` is SSE4.1. That refused it on aarch64, whose NEON hardware has the instruction, and on riscv64, which has no vector unit at all and would have lowered it to four ordinary scalar multiplies.

The legality of a vector operation is a **target-independent** fact; only its realization is target-dependent. The rule lived in three places and now consults one authority, `isa.packed_width(model, op, is_float, lane_bits)`, which answers the width of the target's packed form and zero where there is none. Sema no longer asks the question at all, because it is not a legality question. Where a packed form is missing the operation takes the existing per-lane scalar expansion, and `simd = "require"` reports it naming the operation and lane width.

The authority is keyed on **lane width**, never lane count or total width, so splitting a wider-than-register vector into chunks does not change the answer. It declares **gaps rather than presence**, because a presence table would be roughly eighty rows per target and the row that mattered would be the missing one.

Also pinned as part of this: aarch64's NEON integer-multiply arrangements are now byte-exact against the ARM ARM, and a 64-bit lane arrangement reaching the selector is a defined encoder error rather than an emitted `mul v.2d`, which is unallocated. The word's comment previously claimed it was "legal only on .8h", which was wrong in both directions.

#### `$is_secret(T)`, so a reflection walk can act on secrecy instead of refusing it (#2694)
Every comptime predicate asks about the shape **under** a `^`, so all of them answer false for a secret. `$is_record(^u64)` and `$is_record(u64)` were therefore the same answer, and a `std.derive` walk could only ever meet a secret field as a fallthrough it had to refuse. That is a refusal, not a decision, and it blocked all three things a derive actually wants: a formatter that redacts a secret field, a hash that refuses one (a data-dependent fold is a leak in the shape of a digest), and an equality that selects the constant-time comparison rather than the early-out whose timing is the secret.

`$is_secret(T)` is the positive question, and it joins the predicate family exactly: comptime-only, one type operand, gate position, answered per instantiation inside a generic. It is the family's one exception to the stripping rule, and the exception is coherent rather than special-cased — the other three ask about the wrapped storage, this one asks about the wrapper. The doc's stripping table names it as such.

The contract is **outermost only**, the same line the shape predicates already draw, so the four cannot disagree about what a type is. `^*u8` is true (the pointer is the secret), `*^u8` is false (a public address to secret storage), `[N]^u8` is false, `^^T` is true because `^^T` collapses to `^T`, and a record with a secret field is false — the field is secret, and `$is_secret(f.type)` is where a walk meets that.

There is deliberately no transitive "contains a secret anywhere" query. Folding it in would make the common case wrong: a formatter gating on a transitive answer would redact a whole record over one field, and could not tell which. Where the transitive question is genuinely wanted through a reference it composes instead, `$is_secret($pointee_of(f.type))`. `$pointee_of(^*U)` stays refused, which is right — `$is_secret` has already answered true there and a walk should stop.

A walk that skips a secret field is pinned by the flow rules rather than by convention: reading one into a public accumulator does not compile, so a gate that answers wrongly is a compile error rather than a silent disclosure. The regression case relies on exactly that.

#### A constant pool, so a float constant is loaded rather than rebuilt (#2248, #2700)
A constant wider than an ISA's immediate forms has to live in memory somewhere. Every back end here instead rebuilt one from instructions at every use, inside loop bodies included: x86-64 spent `movabs r11 ; movq xmm, r11` (two instructions, 15 bytes, and a general-purpose scratch) because SSE has no immediate form at all, aarch64 spent up to four `movz`/`movk` words plus a bank move, and riscv64 spent `emit_li`'s recursive shift-and-add - five to seven words for an arbitrary `f64`, since its widest immediate is 32 bits.

The pool lives in the **shared encode state**, not in a back end. It interns a constant under its full identity - kind, width, alignment, and every byte - so two uses share one entry while constants that merely resemble each other do not, and bit patterns are compared rather than the values they denote, so `-0.0` and `+0.0` stay distinct. Each entry is packed into its own read-only section with a local symbol and marked coalescable, so byte-identical entries from **different modules** collapse to one placement at link time, reusing the machinery `#[embed]` dedup already had.

Alignment is decided in one place and carried to the section unchanged. No encoder re-derives it, which is what will keep an aligned load legal at a width **wider than a register**, where an entry is read in register-width pieces at power-of-two offsets from its own base.

Pooling is a decision, not a reflex, and the targets disagree on purpose. x86-64 pools every non-zero constant, because with no immediate form the alternative is never cheaper even at a single use, and folds the entry straight into the operation that reads it: `mulsd xmm, [rip + .Lconst.0]`. aarch64 and riscv64 pool only what they cannot build in fewer instructions than a load takes - an all-zero constant reads the zero register in **one** instruction, and a pattern one `movz` or one `lui` builds stays in registers rather than touching memory for the same two instructions.

Measured, on programs that run:

| | before | after |
|---|---:|---:|
| five-term Horner loop body, x86-64 | 31 instructions / 164 bytes | 22 / 109 |
| the same program's wall time | 60.1 ms | **41.9 ms** (1.43x) |
| a four-constant kernel, x86-64 | 17 instructions | 9 |
| the same kernel, aarch64 | 25 | 13 |
| the same kernel, riscv64 | 41 | 13 |

The compiler's own code is not float-heavy, so it barely moves: compiling one source tree with both compilers, `.text` falls 354 bytes for 24 bytes of new `.rodata`, and every one of the 58 float-constant rebuild pairs in its objects is gone. The win is in numeric code, and this is what it is worth there.

### Changed

#### The `#[packed]` vector refusal now waits on one thing, not two (#2728)
The refusal is sequencing rather than policy, and it was waiting on two conditions: evidence that an unaligned vector access is correct on real silicon, and #2687's aggregate-layout half. The first is now settled.

`int/surface/unaligned-vector` stores and loads `i32x4`, `f32x4`, `i32x3` and `f32x3` at deliberately misaligned offsets. A store probe reassembles every lane from four byte loads and a load probe writes the bytes by hand, so neither reads back through the access it measures, and a sentinel in the bytes on both sides of each extent catches the truncated and over-wide stores a lane check alone cannot see. It is correct in both profiles on every **native** leg: `linux-arm64` on `ubuntu-24.04-arm`, which is the row that matters because aarch64 has 128-bit forms with alignment requirements, plus `linux` and `windows` on x86-64. Nothing faults, no lane is dropped, no neighbour is disturbed. `linux-riscv64` passes and is deliberately not counted: it runs under qemu-user, and riscv64 declares no 128-bit vector support, so the access there is a scalar expansion rather than a vector access.

The refusal itself is unchanged. Its diagnostic and `doc/language/decorators.md` now name what actually remains.

### Fixed

#### A constant out-of-bounds index is refused, on every target (#2751)
`var xs: [4]i32; ret xs[9];` compiled cleanly on x86-64, aarch64 and riscv64, and on SPIR-V emitted an `OpAccessChain` with `%uint_9` into a four-element array that `spirv-val` did not catch either. The length is part of the type and the index is a constant, so the violation was decidable with no analysis at all. It had simply never been asked.

Sema now asks it, keyed on `type.element_count` — the one definition of "how many elements a type holds", the same answer `$length_of` gives. Keying on the count rather than on the syntax is what makes the spellings free: a `def` alias, an array field of a generic instance, an array nested in a record or in another array, and a `^`-qualified array all name the same interned array type, and all get the same refusal. A vector's lane count is a statically known length too and now takes the identical rule and the identical message, replacing the vector-only wording it had before.

The diagnostic names the index, the type and the length: ``index 9 is out of bounds for `[4]i32` of length 4``.

Scope is deliberate. Only a **constant** index against a **fixed** length is checked, which needs no dataflow. A runtime index is not checked, and a pointer is not checked at all — `*T` carries no length to measure against.

Folding the index now decides on **resolution identity** rather than on name text. The comptime environment is keyed by name, so a block-local `var n` that shares its name with a module-level `val n` used to fold to the module constant. That was already visible on the vector path, where `v[n]` with a local `n = 1` was reported as an out-of-bounds lane against a module-level `n = 9`; it now reports the dynamic-lane refusal it should always have given, and an array indexed by such a local is correctly left alone rather than refused. The runtime-binding rule the `$if` gate check already carried is now one shared definition.

#### The debug-info validator's warnings are now an observable, not a wall (#2755)
`int/surface/debuginfo` read `llvm-dwarfdump --verify`'s exit status, which is zero on warnings. So "no diagnostics at all" and "no errors, plus a standing wall of about 200 warnings on every `-g` image" both rendered `dwarfdump_verify=clean`, and the golden recorded the second while claiming the first. That is how a validator stops validating: the next real warning arrives into a stream nobody reads.

The case now reads the stream. It reports `errors`, `warnings` or `clean`, and lists each residual warning text with only the per-CU section offset elided, so a failure names itself in the diff. Exactly one class is filtered, with its reason written beside it, and every other warning of any class now fails the case where before none could.

That filtered class is the duplicate itself, and it is deliberate. DWARF 5 §6.2.4 numbers file entries from 0 and §6.2.2 still gives the line state machine's `file` register an initial value of 1, and a single-file compile unit cannot satisfy both. binutils resolves it the way §6.2.2 says: measured on binutils 2.47, `addr2line` reports `mangled line number section (bad file number)` on every compile unit of a table whose only entry is slot 0, including clang's own `-gdwarf-5` output. gcc emits the duplicate and llvm-dwarfdump warns on gcc's output identically. `dwarf.mach` now records that, because the obvious repair trades a cosmetic warning from one validator for a real decode failure in every libbfd consumer. It is also validator-version dependent - llvm-dwarfdump 18 does not report it and 22 does - so leaving it in the observable would have made the golden a statement about the runner's llvm package rather than about the compiler.

#### An unencodable float move produced a wrong move instead of a diagnostic (#2733)
All three register machines answered a float-move width they do not implement by **substituting 8** and encoding anyway. `if (w != 4 && w != 8) { w = 8; }` sat in x86-64's `encode_fp_mov`, aarch64's `encode_fmov` and riscv64's `encode_fmov` - the same line in the same role on each - so a move the compiler could not encode became an 8-byte move that dropped everything above the low lane, with no error anywhere. A defensive fallback that produces **wrong output** is worse than no fallback: it converts "the compiler was asked something it cannot do" into "the program computes the wrong answer", which is the worst failure a back end has.

It had already cost real debugging. During #2687 three layers each answered one fixed-size ladder, and the middle layer's honest refusal was **masking** this one - widening that refusal alone compiled cleanly and then silently dropped the top lane of every stack-passed vector. That refusal was the only thing standing between this default and a shipped miscompile.

Every float encoder on every register machine now refuses a width it does not implement, and the census turned up two more sites than the issue named. x86-64 carried a **second** silent narrow in `encode_float_const_mov`, where a wrong width pools an f64-sized image of a constant that is not an f64 - and the constant is the value the program computes with. And the float **conversions** on all three targets carried the same substitution in a shape no search for the ladder finds: they read `dw == 8` / `src_w == 4` and took the other form for everything else, with no ladder to grep for. Arithmetic, negate and compare already refused on all three, and are now pinned by the same tests.

**The refusals are driven, not argued.** Each one is called directly from a unit test with a width it must refuse, and the assertion is that the byte sink stayed **empty** - "returned an error" and "emitted nothing" are different properties, and only the second distinguishes a refusal from an emit-then-error. Arguing that no caller reaches a site is exactly what let this sit. x86-64's `encode_fp_mov` reports its backend bugs rather than ending the process itself to make that checkable at all; the process-terminating decision moved to its single caller, unchanged in behaviour.

The aarch64 calling convention's two `make_slot_hfa(reg, 1, 16, size)` literals are on the same path and are now written as what they are: the **V register** width, not the vector's. A `f32x3` is twelve bytes and rides a whole register, so "correcting" the literal to `size` breaks it - which is measured, not supposed. What the literal did hide is the vector too wide for one register that #2727 makes legal, which would have been handed V0 and a piece describing half of it; those now spill by value and return indirectly.

#### `--emit-ir` shows a float constant, not its truncated integer magnitude (#2753)
Every float constant in an IR dump rendered as the integer part of its magnitude, so the surface could not show any distinction living below the decimal point, at the top of the range, or at the bottom of it. `1.5` and `1.75` both printed `f1`. A positive infinity printed `f9223372036854775808`, which is also what the finite value 2^63 printed, so an infinity read as a plausible finite number and the two were indistinguishable. The smallest denormal printed `f0`.

The middle end never lost any of this: `me/pass/cse.mach` value-numbers float constants by bit pattern and `me/pass/algebraic.mach` declines to fold `x + 0.0`, precisely so the IR keeps IEEE distinctions apart. Only the view collapsed them, which matters because a dump is what someone reads when they already suspect a float bug and the fraction is the evidence.

Constants now render through `std.format.write_f64` in shortest round-trippable decimal, so `f1.5`, `f1.75`, `f5e-324` and `f9.223372036854776e18` are each themselves, and the non-finite classes spell themselves as `finf`, `f-inf` and `fnan` rather than borrowing an integer. A NaN whose payload is not the canonical quiet one renders its full bit pattern as `fnan:0x…`, since a payload is a distinction the middle end keeps too. Signed zero still renders `f-0` and `f0`, which #2274 established.

The reason recorded in the code for the old rendering - that std had no float formatter - had gone stale; `printer.mach` already imported `std.format`. The unit test that pinned `-1.5` to `f-1` and `2.5` to `f2` was enforcing the defect rather than any intended behaviour, and now pins the real rendering across the IEEE classes, built from bit patterns rather than decimal literals. Objects are byte-identical: this moves nothing but the dump.

#### A riscv64 `-g` local is described where it actually lives (#2759)
Every `-g` variable in a frame slot was described at the wrong address on riscv64, by exactly the bytes the prologue reserves at the top of the frame. The debug-info producer recorded the raw slot offset while the encoder biases every slot access down past the ra/s0 record and the callee-saved GP and FP areas, so a debugger read `s0 + slot.offset` where the machine had written `s0 - reserved_top + slot.offset`. In a function with callee-saves live that lands in the save area: measured on a fixture with six callee-saved GP and three FP registers, the reservation is 88 bytes, the variable is at `s0 - 104`, and `DW_OP_fbreg -16` pointed at the saved `s0`. Silent, because the value has the variable's type and a plausible magnitude.

One layout fact was derived twice, and the two derivations agreed on x86-64 and aarch64, whose reservation is zero. That is why it went unnoticed, and it is the same shape as #2715, #2725 and #2735.

There is now one derivation. `MirFrame.fp_dist` - the bytes between the frame pointer and the slot region's base - is stamped once by the target's own encoder alongside `base_dist`, its stack-pointer-side twin, and both the encoder's own slot accesses and the `DW_OP_fbreg` offset read it. `frame.slot_offset` no longer takes a caller-supplied bias, so there is no longer a reader that can forget to apply it.

`int/regression/2759-riscv64-fbreg-bias` pins it by crossing the two halves against each other: every `DW_OP_fbreg` offset must name an address the same function's emitted code addresses from the register `DW_AT_frame_base` names. Reading the offset alone cannot see this, since a producer with its own derivation is self-consistent under the bug. The case runs on all three ELF legs, and against the unpatched compiler it is green on x86-64 and aarch64 and red on riscv64 alone.

`.text` is byte-identical with and without `-g` on every target, and `.debug_info` is byte-identical before and after on x86-64 and aarch64.

#### An over-aligned stack local is over-aligned at run time (#2735)
`#[align(32)]` and above worked on a global and did nothing on a local. The slot's offset was a correct multiple of the requested alignment, but it was measured from the frame pointer, and the only alignment that reaches the frame pointer is the ABI's 16-byte call boundary. So the address was a multiple of 32 exactly when the process stack happened to start on one, which depends on the environment block and therefore changes between runs of the same binary. `$size_of` already reported the padded size, so the storage was sized for a promise the placement did not keep.

A function whose frame contains an over-aligned slot now gets a prologue that masks the stack pointer down to the largest alignment that frame needs, and its locals, spills and callee-save area are addressed from there. The frame pointer stays exactly where the ABI put it: incoming stack arguments and the frame record hang off it and belong to the caller, and after a mask only one of the two pointers is still a fixed distance from the caller's stack. Debug info follows the same split: such a function's `DW_AT_frame_base` names the stack pointer, which is the register its recorded offsets are measured from.

The decision is recorded once, on `MirFrame`, and every encoder reads it. So is the distance from the stack pointer to the slot region's base, which aarch64 and riscv64 had each been re-deriving for inline-asm `{name}` operands since #2689.

The cost falls only on functions that ask: one masking instruction and up to `N - 16` bytes of frame. A function with nothing over-aligned emits a byte-identical prologue to before.

#### A sub-width vector could not reach a SPIR-V shader's interface, or be declared as a zeroed local (#2744, #2758)
`#[input(0)] var a: f32x3;` could not be read or written at all. Neither could an `#[output]` or a `#[builtin]` of `f32x2` or `u32x3`, and neither could a local declared without an initializer - `var v: f32x3;` was refused at every **read** of the slot while `var v: f32x3 = a;` beside it was fine. `f32x4` and `f64x2` worked throughout. A vec3 vertex attribute is one of the two live needs #2687 names, and a vertex attribute that cannot be read is not one.

Both were the same lowering. A vector whose memory footprint is narrower than its register cannot cross between the two in one access on a byte-addressed machine, so #2687 routed every such move through a register-width scratch slot walked in 8/4/2/1 chunks - and applied it on **every** target. Under logical addressing there is no register and no byte footprint: a value is one value at one type. Running the round trip there costs three things the target cannot express at all - a scratch slot the vector is not typed at, byte-sized chunk accesses of it, and a reinterpreting load back out - and it destroys the direct symbol reference the emitter reaches an interface variable through.

It is now gated on `MachineModel.flat_addressing`, the same lever #2655 used for the float address materialization that made scalar `f32` varyings unreachable for the same kind of reason. **No machine target changed**, asserted rather than assumed: `int/surface/vector-subwidth` builds byte-identical on linux-x86_64, linux-arm64 and linux-riscv64 in both profiles.

The refusal that reported this was worse than the defect it reported. It keyed on the address's origin and then sent three of the four origins to one sentence about module-scope interface variables, so a program holding no module-scope variable at all was told that a module-scope variable is reachable only when it carries an interface role - sending two readers to a role they had already written. Every origin has its own arm now, and the one for an interface variable that *does* carry a role says what is actually wrong: the access reached the back end as computed addressing rather than as a direct reference, which is a lowering that ran where it should not have and not a limit of the declaration.

#### The `uvec3` compute built-ins were refused on a rule #2687 deleted, and no built-in's type was checked (#2745)
`#[builtin("global_invocation")]`, `local_invocation` and `workgroup_id` were refused by name, on the ground that SPIR-V specifies them as three-component unsigned vectors and every mach vector is exactly 128 bits, so `u32x3` could not exist. That stopped being true when #2687 landed, which left the diagnostic a false statement about the language and a compute stage unable to know which invocation it is.

The wider hole was that **no** built-in's declared type was checked, at any of the eight. `#[builtin("position")] var p: i32;` was accepted by the emitter and rejected by `spirv-val`, and nothing covered it.

So the refusal inverts into the check its own comment said it wanted. One table gives every built-in the type SPIR-V specifies for it, and a variable declared at anything else is refused by a message naming both the declared type and the required one. Adding a built-in is a row in `builtin_selector`, a row in `builtin_storage` and now a row here, and it cannot be added without the third. Signedness is not checked because nothing can distinguish it: IR carries an integer's width and nothing else, and the emitter writes `OpTypeInt n 0` for both spellings.

`GLSL.std.450 Cross` becomes a row alongside it. It is defined only for three-component float vectors, so it was cut pending exactly this ABI work.

#### Every SPIR-V operation on a sub-width vector was mistyped (#2743)
A vector narrower than 128 bits reached the SPIR-V target correctly as a type and was computed on as if it had four lanes. `fun add3(a: f32x3, b: f32x3) f32x3 { ret a + b; }` built with no diagnostic and emitted `OpFAdd %v4float` inside a function declared `%v3float`, which the Khronos validator rejects. Arithmetic, bitwise, comparison-to-mask and lane writes were all affected, on every shape that is not exactly one 128-bit register, and a vector literal was the single spelling that failed loudly - as an internal error with no source location, because it is the one site that counted operands.

The MIR lane descriptor carried an element class and an element byte-width and **derived** the lane count as `16 / element-bytes`. That is the 128-bit assumption #2687 removed from the language, still standing in the one representation it did not reach. It is sound for the ten shapes that are 128 bits and wrong for every other one.

The descriptor now carries the lane count as a supplied fact. It is a `u32` packing the class, the lane width and the count, with sixteen bits of count rather than the four a 128-bit register would need, because the hardest member is the **over**-width vector of #2727 rather than the sub-width one at hand. Its constructor takes the count positionally, so a descriptor cannot be built without one, and the IR type accessor that feeds it now reports the count alongside the class and width for the same reason - a caller holding the width but not the count is exactly the shape that invented one.

**No machine target changed.** x86-64, aarch64 and riscv64 select an instruction from the lane class and width and write a whole register, so none of them ever read a lane count, and all three were correct on the bug. That is why it survived: SPIR-V is the only target that must *name* a vector type, so it is the only place the count is observable, and the eleven `int/surface/spirv-*` cases were 128-bit shapes by construction.

`int/surface/spirv-vector-narrow` covers `f32x2`, `f32x3`, `i32x2` and `u32x3` through arithmetic, bitwise, compare-to-mask, lane read, lane write, construction, control flow and calls, validated by `spirv-val`. The unit test over the descriptor changed too: it asserted `16 / element-bytes` back at itself, which is how a derivation pins its own defect.

#### The pinned integration lane can run (#2729)
`int/run.sh --deps pin` stopped on the first SPIR-V case on every target, because no lock recorded a commit for `mach-shader`. The lock was not stale, it was the wrong set: the root `mach.lock` is written by `mach dep pull` from the **root manifest**, so it can only ever cover the compiler's own dependency closure, while `int` builds a larger one. Two cases declared a dep the root has no reason to.

So the pin now reads two sources with disjoint coverage. The root `mach.lock` stays authoritative for anything the compiler also builds against, which is what keeps `mach-std` to one place to bump, and the new `int/deps.lock` covers only the difference. `int/lib/update-deps.sh` writes it from what `mach dep pull` resolves, so no ref-to-commit mapping is reimplemented outside the compiler.

The lane failing was the smaller half. `--deps pin` exists because a case floating a ref can change verdict with zero changes in this repo (#2592), and it is what a release gate and a bisect run, yet its inputs were only ever validated by running it, and the one pinned run in CI is the main-cadence darwin gate, whose leg set contains neither case that declares the missing dep. `int/lib/check-deps.sh` now checks the whole condition statically on every PR - coverage, that the two locks stay disjoint, that no pin outlives the case that asked for it, that cases declaring one dep agree about it, and that a branch ref is `branch/main` - and a pinned linux run of the full suite joins the PR lane. Every run also prints the mode and, when pinned, every lock entry it consulted, so a floating run cannot be read afterwards as a pinned one.

#### A sub-width vector can cross a function boundary (#2687)
4.15.0 shipped `f32x3` working inside a function and refused at every call boundary. Passing or returning one reported `CLASS_FP scalar of unsupported size`, which made the shape unusable in practice: a shader-math or vertex-building library is nothing but functions taking and returning these.

The cause was the same one #2697 fixed one layer down, and there turned out to be **three** layers of it. A value's register width and its memory footprint are different numbers that agreed for every vector until lane-derived layout made them differ, and each layer answered both questions with one fixed-size ladder:

- `op_width_of` fell through to the general-purpose word, losing lanes (fixed in 4.15.0)
- `fp_move_width` refused outright, which was honest and total
- `encode_fp_mov` **silently narrowed** a 12-byte move to 8

The middle one was masking the third. Widening it alone compiled and then dropped the top lane of every stack-passed vector with no diagnostic. So the ABI now asks the two questions separately: a register move uses the target's vector width, and every register-to-memory access uses the value's own extent through the scratch round trip, because no ISA here can issue a 12-byte access and the encoder quietly narrows one that claims to.

Classified per target from `MachineModel` facts rather than assumed to follow x86-64, and **nothing is refused**. Apple aarch64 is the case that breaks the obvious fix: it gives a fixed stack argument its natural size, so the slot is exactly 12 bytes with the next argument packed against it.

The SPIR-V half of #2687 remains open.

## [4.15.0] - 2026-08-07

### Added

#### A vector narrower than the vector register works (#2697)
`f32x3` and every other sub-register-width shape were refused by name, because codegen could not carry one. `op_width_of` answered a **single number** for two different questions, a value's register width and its memory footprint. Those coincide while every vector is exactly 16 bytes, and stop coinciding the moment a lane-derived layout makes one 12. A 12-byte vector truncated to 8 on a move, and carrying it at the register width instead overran its slot and clobbered the next field.

The two questions are now separate. The hole was never "non-power-of-two" as first supposed: it is any size **strictly between the target's general-purpose register width and 16**, which is a target-dependent range rather than a property of the number.

So `rec Vertex { pos: f32x3; uv: f32x2; }` is genuinely **20 bytes**, and `[N]Vertex` is a real vertex buffer rather than a padded array indistinguishable from one built on `f32x4`.

**A sub-width vector cannot yet cross a function boundary.** Passing or returning one is a clean refusal naming the ABI classifier, not a miscompile. #2687 carries that half.

#### A project can declare the toolchain it needs (#2714)
A manifest could not say which compiler it required, so a project using a feature added last week failed on an older toolchain with an ordinary parse error pointing at the feature rather than at the version. `[project].mach` takes a semver minimum, validated when the manifest is read:

```toml
[project]
mach = "4.15.0"
```

Checked for the root project and for every dependency, so a dependency that outgrows the running compiler says so in its own name rather than failing somewhere in its source.

#### `#[packed]`, a record laid out with no padding (#2715)
`#[align(N)]` only ever raises alignment, and nothing did the inverse, so any shape whose layout is decided elsewhere — a C struct, a file header, a wire frame, a vertex whose stride the buffer fixes — could not be described as a record at all. `#[packed]` on a `rec` or `uni` places every field immediately after the previous one, adds no tail padding, and takes no alignment from its fields.

It **composes** with `#[align]` rather than conflicting: packed decides padding, align decides the record's own alignment. It is **not transitive**, matching C — an inner record keeps its own internal padding and is merely *placed* without any, which is the rule that composes and the one a reader is most likely to assume wrongly.

Three refusals, and one of them turned out to be two:

- **The address of a packed field.** `?r.b` would yield a `*u32`, which states alignment 4 to everything downstream while the storage has none. The access is fine; the pointer *type* is what is untrue, and it travels. The predicate walks the whole access chain, so `?r.arr[0]`, `?r.inner.x` and `?p.b` through a `*Packed` are refused too. `?r` on the whole record stays legal — a `*Packed` describes an align-1 pointee correctly. Fail-closed on purpose: refusing is relaxable once alignment can ride in a pointer type, permitting is not tightenable.
- **Atomics on a packed field**, which needed no rule of its own. Atomics are not a language surface in mach — `std.sync.atomic` is ordinary functions over `*i64` — so a pointer is the only route an atomic has to a field, and the address-of rule already refuses to hand one out. Pinned as an `int` case so the coupling fails loudly if atomics ever become an intrinsic over an lvalue.
- **Vector fields**, including through an array or a nested record. The reason is evidence, not arithmetic: an unaligned *scalar* access is measured on hardware and that measurement is what `#[packed]` rests on, while an unaligned *vector* access has no equivalent measurement and is the case where an emulator is least trustworthy. #2687 carries the aggregate-layout half. A sequencing decision, not a permanent rule.

Also refused on a `#[uniform]` / `#[storage]` interface block, whose member offsets are fixed by std140 / std430.

**riscv64 gets a written claim rather than a green tick.** Unaligned access there is permitted-but-may-trap and Linux emulates a trapping one in the kernel, so a packed field access is expected to be correct and pathologically slow. That cost cannot be measured under qemu-user, which emulates the misaligned load directly and never takes the kernel path. The decorator docs say so rather than leaving a passing correctness leg to be read as a usability result.
#### `$length_of`, and a type operand may be a value binding (#2536)
A program could not ask a value how long it is. `$size_of` took a **type**, and a binding's type has no spelling -- `val LOGO: [_]u8` really is a concrete `[7194]u8` that is simply never written -- so an `#[embed]` could be indexed and passed around and never **iterated**. The only way to learn an embed's length was to declare it as an explicit `[N]u8`, which defeats the inferred form for any asset whose size is not fixed by contract.

Two changes, and they are separable on purpose.

**`$length_of(T)` counts elements where `$size_of(T)` counts bytes.** For `[N]u8` the two answers are equal, and for everything else they are not. Making the caller divide by an element size is exactly the silent-arithmetic error this codebase keeps finding, and the equality at `u8` is what hides it during development, so the distinction belongs in the surface rather than in the caller's head. A vector's length is its **lane count**, which is decided rather than incidental.

Only a fixed array and a vector have an answer. Everything else is **refused rather than guessed**, naming the type: a pointer (`str` included) has a length the compiler does not know, and a record has a field count rather than an element count.

**A value binding is accepted in a comptime intrinsic's type-operand slot**, denoting that binding's type:

```mach
#[embed("assets/logo.qoi")]
val LOGO: [_]u8;

var i: u64 = 0;
for (i < $length_of(LOGO)) { ... }     # 7194 elements
$size_of(LOGO)                         # 7194 bytes
```

This is the **operand slot's** rule rather than a per-intrinsic one -- "does this name a type" is the slot's question, and every intrinsic that takes one asks it identically -- and it is *only* that slot. A name written where a type is expected and resolving to a value is still a mistake in every other position, and accepting it there would turn a typo into a silently-typed binding. The slot is marked where it is produced, by the parser, rather than inferred later from context.

The issue's premise that "a value name and a type name occupy separate registries" does **not** hold: both live in one scope chain, so a name is either a type or a value and never both. There is no ambiguity to resolve, which is why the scoping is by position rather than by lookup order.

A local binding's operand resolves the binding's **annotation node** rather than reading the parallel `decl_type` array, because the operand is reached from `resolve_all_types`, which runs before that array is filled -- reading it would answer TYPE_ERROR for every binding declared after the measurement. Pinned by a case that measures a binding declared later in the file.

The `#[embed]` limitation note on the decorators page comes out with this.

#### `$pointee_of(T)` makes a reference field traversable (#2693)
`$is_pointer(f.type)` told a reflection walk that a field was a reference, and that is where the walk stopped: there was no way to ask what a typed reference points at. `std.derive` refused every reference field at comptime as a result, which blocked the whole family that wants one -- deep equality, owning clone, a hash over pointed-to contents, and a formatter that renders a `str` field, since `str` is `def str: *char` and so a reference field like any other.

`$pointee_of` is a type **constructor**, in the same family as `*`, `[N]` and `^`, rather than an intrinsic call. That is what makes it nest, and nesting is the requirement rather than a nicety: the descent a walk actually performs is `$fields($pointee_of(f.type))`, an operand inside an operand, and a call cannot appear where a type is required.

```mach
$each f in $fields(Node) {
    $if ($is_pointer(f.type)) {
        $each g in $fields($pointee_of(f.type)) { total = total + (@(n.[f])).[g]; }
    }
    $or { total = total + n.[f]; }
}
```

**Everything that is not a typed reference is refused, and the refusal names what it was handed**: the raw `ptr` with its own cause (it is untyped and carries no pointee), `^*U` because `$is_pointer` answers false for it and descending would put the intrinsic back into the disagreement with its own gate that #2692 closed, and any other type by name. A plausible wrong answer here flows into a `$fields` walk that then reports about the wrong record, which is the failure class a refusal exists to prevent.

**`$pointee_of(**U)` is `*U`, one level and not all of them.** An implementation that peeled to the innermost non-pointer passes every single-level case and is wrong here, so it is pinned by value rather than by compiling.

**A latent memo bug surfaced with it and is fixed.** `resolve_type_ref` skipped its memo for `f.type`, whose answer changes per `$each` iteration -- but the rule was written as "this node IS `f.type`" when the real rule is "this node's answer is not fixed by its source text". The two agreed only because `f.type` was spellable at two leaf sites and nowhere else. `$pointee_of(f.type)` is a composite containing one, so the memo would have handed every iteration after the first the first field's pointee. Pinned by a record with two reference fields at *different* pointees, where a stale answer is a clean compile with a wrong field count.

Termination is the caller's problem and is stated as such: unlike the by-value walk of #2691, following references does not terminate structurally, since `rec Grow[T] { p: *Grow[*T]; }` has unboundedly many instances reachable through its pointer.

### Changed

#### Vector operation legality is target-independent, so an unpacked lane op scalarizes instead of being refused (#2726)
`i32x4 * i32x4` was refused at the language level, citing x86-64's SSE2 baseline (`pmulld` is SSE4.1). That refused it on **riscv64** — a target with no vector unit, which scalarizes `i32x4 + i32x4` one line up and would lower the multiply to four ordinary scalar multiplies — and on **aarch64**, whose NEON `MUL` supports `.4s` in hardware. The rule refused work on the targets least able to benefit from the refusal.

The legality of a vector type and of a vector operation are now both target-independent; only the **realization** is target-dependent. Integer `*` is legal at every lane width on every target, and the backend picks the packed form where one exists and the per-lane scalar expansion where one does not.

The rule's three homes collapse onto one authority. `isa.packed_width` answers a realization question — "how wide is this target's packed form for this operation at this lane width, or 0 for none" — declared per ISA beside the other capability facts and reached through the single mid-end door `me.vecform`. **Sema stops asking entirely**, because it was never a legality question. It returns a *width* rather than a bool so #2727 has the number to split by, and it is keyed on the lane width and never the lane count, so a vector wider than the register splits into chunks that each get the same answer.

**`simd = "require"` now applies per operation on every target**, not only where there is no vector unit, and names the lane width:

```
error: simd = "require": vector multiply on 64-bit lanes in '_M4case4mainN5mul64' would scalarize on aarch64
       (target has no packed form for this operation at this lane width); set simd = "scalarize" to build with the scalar expansion
```

A project that set the lever precisely to refuse a silent scalar expansion was previously told nothing about the ones x86-64 and aarch64 perform.

The auto-vectorizer consults the same authority, so it forms a vector multiply only where the target packs one rather than forming one the realization stage would immediately take apart.

### Fixed

#### An inline-asm `{name}` operand ran out of reach in a large frame (#2689)
A `{name}` binding was addressed frame-pointer-relative, and on aarch64 the addressing form's immediate range gave it a reach of **sixteen** slots. A function with a larger frame, or one an inliner had grown, refused to encode. riscv64 had the same limit at 128 slots. x86-64 had none, which is why it went unnoticed.

The reach was not the real defect. The interface itself said *frame-pointer-relative*, freezing one target's addressing choice into the contract every target reads, when which base a `{name}` uses is part of the addressing decision and only the target knows which of its forms reaches. aarch64 and riscv64 now measure from the stack pointer, x86-64 keeps the frame pointer, and asm-bound slots moved to the bottom of the slot region so what separates a `{name}` from its base is the callee-save and outgoing-argument areas, bounded by the ABI rather than by the function.

**New refusal:** an inline-asm body that binds a `{name}` may not write the stack pointer, on targets that measure from it. The displacement is taken once at block entry, so the pointer must still be where it was. The whole block is judged rather than a prefix, because a backward branch reaches an earlier `{name}` again with the moved pointer. Move the stack adjustment out of the block, or drop the `{name}` and stage the address into a register.

#### The NEON integer-multiply arrangement rule was wrong in both directions (#2721)
`arm64/encode.mach` declared the `MUL (vector)` base word as "legal only on .8h (size 1)". NEON encodes that word at sizes 0/1/2 as `.16b` / `.8h` / `.4s` and leaves size 3 **unallocated**, so the comment forbade three arrangements the hardware has and omitted the one real constraint: there is no `mul v.2d`.

The encoder was not wrong yet, because nothing selected the word at another size. That is exactly the #2037 shape — a base word plus a size field that *looks* general, with nothing pinning what each arrangement encodes — and a widening that trusted the word's apparent generality would emit `0x4EE29C20`, an invalid encoding, rather than refuse.

Each permitted arrangement is now pinned byte-exact against the encoding definition, and `neon_3same_size_ok` makes the hole a fact the compiler enforces: a 64-bit integer lane multiply reaching the selector is a defined error emitting no bytes, proved by driving the selector directly rather than by arguing no caller reaches it.

#### Field stores went through a second layout policy that no decorator could reach (#2715)
`mir.lower_ir`'s `struct_field_offset` re-derived every field offset with its own `round_up` over each field's alignment, rather than calling `ir_type.byte_offset` like every other offset consumer. So a `#[packed]` record reported correct `$size_of`, `$align_of` and `$offset_of` — those go through the shared layout policy — while the code that actually **read and wrote the fields** placed them at the **natural** offsets, and nothing errored. A record whose fields fit its packed size wrote its last field past the end of its own storage.

Found by an `int` case whose golden is a **byte image** rather than a set of intrinsics. Pinning `$size_of` / `$offset_of` proves only that the compiler agrees with itself; the bytes are what a C struct or a wire frame is actually compared against. The duplicate walk is deleted — there is now one layout policy, so a future layout decorator cannot be taught to half the compiler.

#### A secret spilled to memory no longer launders past the `#[oblivious]` asm walk (#2706)
The `#[oblivious]` inline-asm walk carried taint as a register bitmask with **no memory domain**, so a secret stored to the stack and reloaded came back in a register the model believed public. That defeated all three leak checks at once - a branch condition, a memory address, and a variable-latency operand:

```
mov rax, {r}
mov [rsp], rax
mov rbx, [rsp]
mov rcx, [rbx]     # a secret-derived address, accepted
```

The direct form was always refused, which made the gate look sound while an ordinary spill walked through it. Memory is now the third taint domain beside the register set and the flags bit, shared across x86-64, aarch64 and riscv64 as the walk itself is.

The domain is one bit for all of memory, and monotone. Per-slot tracking is not sound at this layer: `[rsp + k]` and `[rbp + j]` can name the same byte with nothing relating two base registers, and a slot key is an address rather than an extent, so overlapping accesses of different widths compare as different slots. The failure direction is over-refusal, never acceptance, and a body only loses by it if it stores a secret, reloads some other public value, and then leaks through what it reloaded.

Note for anyone extending the walk: "does this instruction store" cannot be read from the `writes` mask, which names register operands. aarch64 `str` and riscv64 `sd` both declare `AW_NONE`, so a memory domain derived from that mask fires on x86-64 and silently passes every store on the other two targets.

## [4.14.0] - 2026-08-07

### Added

#### A field descriptor's `f.type` is accepted as a generic type argument (#2691)
A reflection walk could descend one syntactic level per hand-written `$each`, because there was no way to re-enter a generic at a field's type. `eq[f.type](...)` was a parse error, `eq(...)` resolved against the template instead of instantiating, and `$type_of(x)` yields a comptime type rather than a value. All three doors were shut, so a recursive derive had to be a hand-unrolled ladder with a depth cap.

`f.type` in a generic argument list now becomes a node carrying the **loop variable's name** rather than a resolved type, because which field it names is decided per iteration by the unroll. A walk is written once and reaches any depth:

```mach
fun eq[T](a: *T, b: *T) bool {
    $each f in $fields(T) {
        $if ($is_record(f.type)) {
            if (!eq[f.type](?a.[f], ?b.[f])) { ret false; }
        }
        $or { if (a.[f] != b.[f]) { ret false; } }
    }
    ret true;
}
```

**Termination is structural rather than bounded by a counter**, and this was verified against the compiler rather than argued from the spec: direct, mutual, and generic-growing-by-value self-containment are all refused as "recursive type has infinite size". A self-reference must go through a pointer, and `$is_record` does not select one. Note `rec Grow[T] { p: *Grow[*T]; }` is accepted and has unboundedly many instances reachable through its pointer -- the by-value walk never follows it, but termination stops being structural the moment `$pointee_of` lands, which is recorded as a precondition on #2693.

If the argument were ever wrong the failure is a diagnostic naming the derivation chain, not a hang: `MAX_CT_INSTANCE_DEPTH = 32` reports "a generic instantiates itself at a growing type argument".

#### A vector literal is built in one instruction where the ISA can (#2640)
A vector literal round-tripped through an array alloca -- four stores and a frame slot to materialize a constant -- which SPIR-V's logical addressing cannot express at all. `OP_VEC_BUILD` takes N lane values and produces the vector, lowering to `OpCompositeConstruct`.

The capability is read at lowering (`has_vec_build`) rather than legalized afterwards, so **no target ever sees an `OP_VEC_BUILD` it cannot select**. Native targets keep the storage path unchanged and their emitted assembly is byte-identical. A malformed build is refused at construction with no flags required, not only by the opt-in verifier.

#### Condition-flag effects are modeled in the asm effect model (#2460)
`#[oblivious]` inline asm refused every conditional branch on x86-64, because the model had no notion of what an instruction does to FLAGS. It now carries five facts per grammar row -- `writes_flags`, `defines_flags`, `opaque_flags`, `reads_flags`, `flags_stated` -- with defaults inverted so the security-relevant surface is 18 rows rather than 60.

A branch on flags derived from a secret is still refused; a branch on flags an instruction fully **defines** from public operands is not. The `defines_flags` distinction is load-bearing and subtle: `inc` and `dec` write ZF but **preserve** CF, so treating "writes flags" as "defines flags" would have accepted `cmp {secret}` / `inc` / `jc`.

**The facts are measured against the CPU, not inferred.** `int/surface/ct-flags-hardware` presets RFLAGS both ways and reads back RFLAGS and the destination register, and its golden is the measurement. Three rows (`popfq`, `iretq`, `syscall`) print `NOT MEASURABLE` -- `popfq` passes the probe as "defines both", which is correct on its own terms and wrong as a classification, because the value comes from the stack.

`setcc` laundering FLAGS taint into a general-purpose register is closed by `reads_flags`. General memory laundering is not, and is unchanged by this work: see #2706.

### Changed

#### mach-std advanced to 0.25.0 (#2710)
Brings `exec.resolve` / `exec.resolve_in`, the `std.derive` recursive tier, and riscv64 library coverage. The manifest already tracked `branch/main`; the lock had simply not been advanced.

## [4.13.0] - 2026-08-07

**Two source-compatibility changes.** A type may no longer be declared with a vector form's name, and the comptime shape predicates no longer see through `^`.

### Added

#### A reflection walk can re-enter itself at a field's type (#2691)

`$fields(f.type)` (#2454) let a walk descend into a record-typed field, but only **one syntactic level per `$each` someone wrote**. Closing the loop needs the walk to re-enter itself at the field's type, and the only spelling for that is a generic call — which did not parse, because a generic argument list reads with the type grammar where `f.type` is indistinguishable from a qualified `module.Type`:

```mach
fun eq[T](a: *T, b: *T) bool {
    $each f in $fields(T) {
        $if ($is_record(f.type)) {
            if (!eq[f.type](?a.[f], ?b.[f])) { ret false; }
        }
        $or { if (a.[f] != b.[f]) { ret false; } }
    }
    ret true;
}
```

Neither of the two alternatives worked either: there is no inference from the argument, so `eq(?a.[f], ?b.[f])` resolves against the template rather than instantiating, and `$type_of` is not a type operand. All three doors were locked, which is why `std.derive` shipped a hand-unrolled ladder with a documented depth cap.

#2454's one-token lookahead now extends to the generic argument list. `f.type` there is a `TYPE_KIND_FIELD_TYPE` node carrying the loop variable's name rather than a resolved type, because which field it names is decided per iteration by the unroll.

**Termination is structural**, so there is no depth limit and none is needed: each descent instantiates at a field's own type, a record's fields are finite, and a record cannot contain itself by value — the compiler already refuses that as a recursive type of infinite size, verified for the direct, mutual, and generic-growing forms. A self-reference must go through a pointer, which is a different type and which `$is_record` does not select.

Two implementation notes worth carrying:

- **A `f.type` node is never memoized.** `resolve_type_ref` caches a syntactic node's resolved type, which is sound only because every other spelling's meaning is fixed by its source text. This one is not: a single node serves every iteration, so caching the first answer gives the second field the first field's type. Pinned by a case with two record fields of different arity, which is a wrong count rather than a silent pass.
- **Both phases resolve it through one helper.** Sema resolves it during its own `$each` unroll; lowering resolves it during the unroll it runs for a walk whose `$fields` operand was an unbound generic parameter at template sema — which is the shape a generic derive actually has. `comptime.field_type_of_binding` is the single implementation, going through the same installed field resolver as the `f.type` value projection, so a descriptor read as a value and the same descriptor read as a type cannot land on different fields.

The lookahead does not absorb real mistakes: a genuinely wrong operand in the same position (`g[nosuchmod.T]`) still reports against the type grammar, a name that is not a `$each` loop variable is reported where it is written, and `type` stays contextual so an ordinary record field called `type` is untouched.

### Changed

#### `^` is stripped only where the question is about storage (#2692)

**This is a contract change, and the contract it changes was unsound.**

`comptime-intrinsics.md` documented `^` as stripped before a shape predicate answers, so `^Pair` was a record. `$fields(^Pair)` refuses, and the doc's own descent idiom pairs the two:

```mach
$if ($is_record(f.type)) {
    $each g in $fields(f.type) { ... }   # descend
} $or { ... }
```

The rule and its counterexample were nine lines apart in the same section. For a `^`-wrapped record field the gate answered yes and the intrinsic it gates then refused the same operand, so a walk written exactly as prescribed failed with `$fields requires a record type` — a message asserting the operand is not a record, immediately after a predicate said it was. No gate could prevent it, because no predicate distinguished `^Inner` from `Inner`.

`$is_record` / `$is_union` / `$is_pointer` now answer about the **outermost** constructor, and `^` is a constructor. All three answer false for `^T`, so a reflection walk refuses a secret rather than descending into secret storage. `$type_name` stops stripping too and spells `^Pair` — its stated purpose is to be the spelling diagnostics print, and a diagnostic prints `^Pair`, so stripping was a drift on the one qualifier where drift matters most.

That leaves one rule for the whole surface: **`^` is stripped only where the question is about storage.** `$size_of` / `$align_of` / `$offset_of` strip, because storage is exactly what they ask. Nothing else does.

Outermost means outermost, which is `type.is_secret` and not `type.carries_secret`: `^*u8` is a secret pointer and answers false, while `*^u8` is a public pointer to secret storage and is still a pointer. `Box[^u64]` is a record, because the instance is not itself secret — its field is, and the field is where a walk meets the question.

**Why this direction rather than making `$fields` accept `^Rec`.** Under that alternative a walk descends into a secret record and each leaf action meets the secrecy gates on its own: formatting is refused at the variadic boundary, comparison is refused as a branch on a secret, hashing is refused as a cast that drops `^`. All true — and a memberwise **copy** is accepted, correctly, since secret to secret is what the lattice permits. Safety would then be a property of which leaf actions happen to exist rather than of the contract, and the next walk whose leaf touches no gate descends into a secret with nothing to stop it. Refusing at the gate puts the guarantee in the contract.

Reasoning by analogy to #2297 (field resolution) and #2373 (cast width) is what produced the old rule. Those are storage questions — a secret occupies its base type's storage and has its base type's fields — and stripping is right for both. A predicate that gates a walk is not a storage question, and carrying the analogy across is the defect.

A walk still has to classify **positively** for this to refuse rather than skip: gate on the shapes you handle and refuse the fallthrough, which is what `std.derive` does and what the docs now prescribe. Because all three predicates answer false for `^T`, "nothing classifies it" is a usable secrecy signal on its own.

Blast radius: no user-level consumer in this repo. In mach-std every consumer is `std.derive`, where a `^`-wrapped record field now fails with derive's own written message instead of the raw intrinsic error.

#### A type may not be declared with a vector form's name (#2687)
`rec u8x16 { a: i64; }` used to compile clean and be silently unreachable: the builtin won every use, and the only symptom was a later error pointing at the wrong thing. `uni` and `def` behaved the same. It is now refused as a name collision.

The guard keys on the spelling rather than on the target's vector width, so `f32x3` and `f32x7` are reserved everywhere. Otherwise a name would be claimable on a 128-bit target and collide on a wider one from identical source.

**Values are unaffected.** A vector spelling is read in type position only, so `val f32x4` remains legal and is not shadowed by anything.

#### GLSL.std.450 extended instructions for shader stages (#2688)
A `#[spirv_op(set, name)]` decorator declares which SPIR-V instruction a function *is*, over two sets: `"core"` and `"GLSL.std.450"`. 33 extended instructions plus core `OpDot`, covering the common-value, trigonometric, exponential, range/interpolation and geometry families. The extended set is imported only when used.

The compiler names no library: it knows how to read the decorator and emit the instruction, nothing more. `briar-systems/mach-shader` provides `shader.math` over these, and anyone may declare their own.

Deliberately shader-only. A decorated function may carry a body, and that body runs on every non-spirv target; a bodiless one called from a CPU build fails at link naming the symbol. A native fallback would make `sh.sqrt` and `math.sqrt_f32` the same function on a CPU and a different one on a GPU, which is the only outcome that never errors.

#### A vector is read as the form `TxN`, bounded by the target's vector width (#2687, partial)
Vector types were a table of ten hard-coded spellings. They are now read as `<element>x<lanes>` and bounded by a new `MachineModel.vector_bits`, which is 128 on every current target.

The bound is a width rather than the `has_v128` capability: rv64gc and mos6502 declare no vector unit and still admit every 128-bit spelling today through scalarization, so gating on the capability would refuse names that compile correctly, and a boolean cannot express a wider future target at all.

A vector's extent is now lane-derived rather than a flat 16 bytes. Size is `lane_size * lanes`. Alignment is the full size when the vector fills the vector register and one lane otherwise -- a vector that fills the register aligns to its whole size because the machine's vector load requires it, and a narrower one is a packed aggregate. All ten former spellings are exactly 128 bits and are unchanged in both size and alignment.

**`vec3` is not delivered yet.** A vector narrower than the vector register is refused by name, because codegen cannot carry one: `op_width_of` answers a single number for both a value's register width and its memory footprint, which is invisible while every vector is 16 bytes and truncating once they are not (#2697). The form, the bound, the layout rule and the documentation are in, and lifting the restriction is deleting one check.

### Fixed

#### A darwin link failed when load commands exceeded one page (#2690)
The Mach-O header reservation was hardcoded at one page, so an image whose load commands exceeded 4096 bytes was refused outright with `macho: dyn-exec header exceeds the one-page reservation`. Nothing in the format caps them there -- `sizeofcmds` is a `uint32`.

The reservation is now computed from the actual load commands and rounded to the target's page size. It grows **inside** `__TEXT`, so `__TEXT` still maps at the image base and `__PAGEZERO` is unchanged; widening the gap below the first segment instead would have slid both down, which is #2599.

Reachable by any objective-c consumer rather than only unusually large images: #2606 stopped coalescing input sections, and every surviving section costs an 80-byte `section_64`. Sixty `#[section]` globals cross the cap on section count alone.

#### SPIR-V access chains, local allocations, and a dead shuffle constant (#2649)
A GEP's index list now survives to a logical-addressing target as member ordinals rather than being folded into a byte displacement, so a struct member read lowers to `OpAccessChain` instead of being unrepresentable. Local allocations and a dead shuffle constant were fixed alongside it.

## [4.12.0] - 2026-08-07

**Contains a critical correctness fix. Anyone on 4.11.0 or earlier should upgrade.**

### Fixed

#### A bit reinterpret confused values with addresses, in both directions (#2670)
`OP_BITCAST` did not distinguish an operand that *is* a value from one carried by its storage address. An aggregate's rvalue is its address; a scalar's or vector's is the value itself. So `:~` across that divide changed the type tag without changing the representation:

- **`a:~i64` over a `[8]u8` evaluated to the array's own stack address.** It does not fault. It is a silent wrong answer that also places a stack address into ordinary integer data, readable and printable with no indication anything is wrong.
- **`x:~[8]u8` produced an aggregate-typed value from a register**, which the store then dereferenced as a pointer. It faults only when the operand's bytes do not happen to form a mapped address, so the observable was "sometimes SIGSEGV, sometimes silent corruption".

Both directions, every target, both profiles. **This predates the 4.9/4.10/4.11 series** — it reproduces on 4.7.1 — so there is no regression window to bisect.

`lower_reinterpret` now materializes the crossing: a **load** when the source is an aggregate, an **alloca plus store** when the destination is. Within one class nothing is materialized, because aggregate-to-aggregate is a pointer retag and value-to-value is the genuine reinterpret the opcode means. The fix is at the producer, so the bad shape never enters the IR.

A new always-on IR verifier invariant, `VC_BITCAST_CLASS`, refuses a bitcast whose operand and result sit on opposite sides of the divide. Always on rather than behind the `repr` gate, because this shape is individually coherent at both ends and wrong only in combination — what review misses and only an invariant catches.

The documentation asserted the property that caused the bug: `mir.mach` said a `:~` was a plain `MIR_BITCAST` "in every direction", reasoning entirely about register banks, with no notion of an address-carried side. Corrected (#2679).

- **The `:~` size check read every `rec` and `uni` as 0 bytes** (#2672), so no record reinterpret compiled at all while `$size_of` reported the correct size. That is why records were absent from #2670's evidence: unreachable rather than working. `::` was affected identically through the same call. Sequenced deliberately after #2670, since fixing it alone would have enabled records straight into the miscompile.
- **An inline-asm `ldr`/`str` offset outside both aarch64 immediate forms clobbered IP0** (#2667), silently destroying a live value in an author's own asm body. A compiler-emitted access may borrow IP0 because it is reserved from allocation; an author-written one may not. Frame-size dependent, so invisible in small tests.
- **Inline-asm `{name}` slots are now laid out nearest the frame pointer** (#2674). They are the one slot kind that cannot be legalized when the offset is out of range, and the reach is smaller than it looks: slots are below the frame pointer, aarch64's scaled `imm12` is unsigned-only, so the whole reach is the unscaled `imm9`'s -256. Thirty-three ordinary locals ahead of an asm block was enough.
- **128-bit vectors reached codegen under `simd = "scalarize"`** (#2654), so nothing using `std` built for riscv64. The scalarizer had no case for a vector-to-vector `MIR_BITCAST`, which the signed-select idiom in `std` produces. mach-std's full suite now runs on riscv64, having never executed there.
- **A manifest `symbols = [...]` claim keyed on the source spelling** while `#[library]` keyed on the link name (#2636), so on Mach-O the two occupied disjoint key spaces and a claim attributed nothing.
- **A target-conditional `#[library]` bound to the arm the target does not take** (#2639).
- **`#[library]` attributions were projected from every loaded module** (#2657) rather than the compiled set, which #2539 had made a live problem rather than a latent one.

### Changed
- **Float loads and stores no longer materialize the address unconditionally** (#2655), gated on a new `MachineModel.flat_addressing`. Native output byte-identical across three targets and both profiles.
- **A structural GEP keeps its index list on a logical-addressing target** (#2649, enabling half), **`MirSlot` carries its allocated type** (#2673), and **`memzero` survives as a whole-object operation** (#2669). Three erasures where MIR discarded structure for a machine reason a logical-addressing target cannot reconstruct. Each proven not to change machine-target output: the entire compiler binary is byte-identical across two of them.
- **The backend's unsupported-instruction refusal names the opcode, the function and a position** (#2656), the last instance of the complaint #2538 fixed for the IR verifier.

### Added
- **spirv**: cross-wired refusals corrected and `OpTypeArray` with `ArrayStride` (#2659), **storage buffers via `#[storage(set, binding)]`** (#2665). A uniform block is std140-shaped and a storage buffer std430-shaped, so the array shapes a uniform must refuse are exactly the ones a storage buffer accepts. Refused rather than repacked, because every offset comes from the compiler's own layout so a host writing by `$offset_of` sees what the shader reads.
- **A vector is allocated at its own type** (#2640, first stage), which also fixed a real **under-alignment on every target**: `types.md` declares a vector's `$align_of` to be 16 and an `[4]f32` slot is 4-byte aligned.

## [4.11.0] - 2026-08-07

Closes out the import-attribution work, makes `mach build` and `mach test` agree about whether a project compiles, and stops the linker emitting debug info it has invalidated.

### Fixed
- **`mach build` silently skipped modules unreachable from an artifact entry** (#2539), so a module under `src` that nothing imported was never checked and a broken one stayed green indefinitely. `mach test` roots its load at the whole source tree and did check it, so the two commands disagreed about whether the project compiled, which is the part that erodes trust in a green build. Resolve and sema now walk every module under `src`; lower, codegen, emit and link still walk only the reachable prefix, so an unreferenced module costs no object code and does not enter the artifact. The cost falls on the front end, which is the cheap half.
- **A `[step]` writing into the module object tree silently clobbered compiled modules** (#2532). `{project.out}/obj/<project.id>/` is where a project's own modules land, and a vendored library whose sources share those names overwrote them, or was overwritten, with the link proceeding on whatever survived. It produced a runtime failure that looked exactly like a miscompilation. Declared step outputs are now validated at manifest load, and undeclared writes into the tree are caught after the step runs.
- **A foreign Mach-O object's DWARF was merged without remapping its unrelocated cross-section offsets** (#2540). The damage was worse than shifted offsets: `.debug_abbrev` is deduplicated across contributors, which is correct where every module's table is byte-identical, but for a foreign unit it substitutes a **different producer's table**. The linker now leaves out the debug sections of a module that does not reference its own DWARF through relocations, keyed on that property rather than on the format, so a foreign ELF object still merges on its own evidence. Two hand-built fixtures turned out not to be representative of a real mach object and were corrected rather than the rule being loosened around them.
- **A target-conditional `#[library]` attribution bound to the arm the target does not take** (#2639). Attributions were projected before any arm was selected, so the last arm walked won. Loud when the losing arm's library is absent, and silent when both are present, where the import is simply attributed to the wrong library.
- **A manifest `symbols = [...]` claim keyed on the source spelling while `#[library]` keyed on the link name** (#2636), so on Mach-O the two occupied disjoint key spaces: a claim attributed nothing, the link failed with the very error the claim exists to prevent, and the claim-vs-decorator conflict check could not fire at all. Found by the darwin release gate.

### Added
- **spirv: interface variables and descriptors** (#2571, partial) — `Input`/`Output`/`Uniform` storage classes with `Location`, `BuiltIn`, `DescriptorSet` and `Binding` decorations, validator-clean. A vertex stage reading a `Location` input and writing `BuiltIn Position` works end to end. Reading a **member** of a uniform block is refused: MIR folds an aggregate walk into a byte displacement and `OpAccessChain` needs the ordinal, which an offset does not determine because unions overlap and nested aggregates share offsets. Filed as #2649, and #2571 stays open on it.

### Changed
- mach-std advanced to **0.24.2** (#2651, #2652). `O_DIRECTORY` had been given `O_DIRECT`'s value on riscv64, so `fs.read_dir` could not open a directory there at all, which is what blocked #2539: front-ending every module makes the compiler enumerate a source tree, and the riscv64 self-host case is the only place a riscv64-hosted compiler runs. The first correction over-generalised and broke aarch64, which swaps the two flags relative to asm-generic; **this repo's native aarch64 leg caught that immediately**, and 0.24.2 restores it.

## [4.10.0] - 2026-08-07

Repairs two defects shipped in 4.9.0, one of them a regression, and lands a large `Result` codegen win, declared clobbers for raw inline-asm encodings, and the first three layers of the SPIR-V backend.

### Fixed

#### Shipped in 4.9.0
- **A target-conditional `#[library]` attribution was rejected outright** (#2630, regressing #2529). The conflict check added in 4.9.0 treated the two arms of a declaration-scope `$if` chain as contradicting each other, so the idiomatic way to write a cross-platform `ext` binding stopped building where 4.7.1 accepted it. Each declaration now carries the comptime-arm path it sits under, and a conflict is reported only between declarations no `$if` chain separates. The rule is decided from the source alone rather than by evaluating conditions: this pass runs before sema, and evaluating here front-runs sema's own diagnostics for a `$size_of` in a declaration-scope condition. A separate pre-existing defect found while fixing it, that such an attribution binds to the arm the target does **not** take, is filed as #2639 and deliberately untouched.
- **The Mach-O section type was dropped across the link** (#2643, completing #2606). 4.9.0 made input section names survive, but an emitted `__DATA,__mod_init_func` carried `S_REGULAR` where its input carried `S_MOD_INIT_FUNC_POINTERS`. dyld finds an image's initializers by scanning for that **type** and never consults the name, so a module initializer was never going to run and nothing reported it. `of.SEC_FLAG_INIT_FUNCS` now carries the fact from parser to writer, stated about the content rather than about Mach-O's encoding of it, and section properties are part of a group's identity so a typed and an untyped same-named section can never share one output section and one flags word.

  The darwin leg's SIGSEGV on `macho-named-sections` was **not** this defect. That fixture's `__objc_classlist` entries were markers rather than addresses, unmapped inside `__PAGEZERO`, and an image declaring `__objc_imageinfo` has every class-list entry dereferenced by libobjc's `map_images` walk, so `ld64` would emit the same crashing binary from the same input. That case is structural only now, and a new `surface/macho-mod-init` links a genuine initializer and asserts the section type on the **linux** leg, so this class of defect no longer needs a darwin runner to be seen at all.

#### Debug info and linking
- **A foreign Mach-O object's DWARF was merged without remapping its unrelocated cross-section offsets** (#2540), producing an executable `llvm-dwarfdump --verify` rejects. The damage was worse than shifted offsets: `.debug_abbrev` is deduplicated across contributors, correct for mach where every module's table is byte-identical, but for a foreign unit it substitutes a **different producer's table**, which is what `invalid abbreviation 115, valid abbreviations are 1-15` was. No offset arithmetic repairs that. The linker now leaves out the debug sections of a module that does not reference its own DWARF through relocations, keyed on that property rather than on the format, so a foreign ELF object still merges on its own evidence. It warns rather than dropping silently.
- **Nothing checked that a DWARF code-address addend stays inside its anchor function** (#2620). #2583's soundness argument rested on an invariant the linker never stated or checked; it is enforced now rather than assumed.
- **An import whose loader name is an import-address alias** is refused (#2527), and **the unattributed-import diagnostic names both attribution routes** (#2528). Both landed after the 4.9.0 branch was cut.

### Added
- **codegen: a `Result` no longer round-trips through the stack** (#2315). SROA never saw `Result` at all: `splittable_at` requires the whole type tree to reduce to scalars, `Result[T, E]` lowers to `{i8, uni{T, E}}`, and `agg_field_count` returns 0 for a union by design, so the candidate was refused at the type test before escape analysis ever ran. A union field is now **one** slot rather than one per member, so every variant still aliases byte for byte and the reinterpretation a union exists to express is preserved exactly. Re-admitting the *shape* is not re-admitting the *layout*, which is what keeps #2239 fixed.

  `result_chain` goes from **19.52x to 2.50x** against `cc -O3` (754 us to 97 us), its kernel from 93 instructions to 61 against C's 19. Whole-suite retired instructions fall 13.5%, and a per-function diff shows only three functions changed anywhere in the benchmark, so the whole gain is this shape. It is **not at parity**: what remains is a boolean materialized and then tested, and the tag compared a second time inside an inlined panic guard. Neither is aggregate traffic. `rec_particle` does not share the cause, settled by its emitted code being byte-identical across the change rather than by argument.
- **asm: a raw encoding can declare the registers it writes** (#2594), as a `::` clause on a data directive: `.byte 0xee :: writes()`, `.word 0xd4000002 :: writes(x0, x1, x2, x3)`. A failed parse degrades the clobber mask to the whole register file, so the escape hatch that makes the surface complete is also what defeats the allocator. The design is **monotone**: a clause may only follow a data directive, and a modeled instruction's effects still come from its mnemonic row and cannot be overridden, so a declaration can only ever narrow the maximally conservative default at exactly the statements where the compiler had no information. It can never contradict a fact the compiler derived, and a wrong one's blast radius is the single statement carrying it. An absent clause keeps today's behaviour byte for byte.
- **spirv: scalar float arithmetic, comparisons and conversions** (#2568), **vector types, lane-wise arithmetic and lane access** (#2569, partial), and **`OpEntryPoint` with execution models via `#[stage(...)]`** (#2570). #2569 stays open on purpose: a vector literal lowers through an array `alloca` read back as a vector through its pointer, and SPIR-V's logical addressing model gives a pointer exactly one pointee type with no pointer bitcast, so no SPIR-V back end can express it. Filed as #2640, whose fix also removes a stack round-trip for constant vector literals on every native target.
- **link: `#[embed]` content is deduplicated across modules in one artifact** (#2541), completing #2507's acceptance. Ordinary globals are untouched, because their distinct addresses are observable.

### Tests and CI
- **int: a floating dep resolved once per case rather than once per run** (#2619), so a suite spanning a mach-std merge could compile some cases against one standard library and some against another while reporting one verdict. Landed after the 4.9.0 branch was cut.
- Four `#[library]` attribution tests asserted a symbol's source spelling, which is the link name only on a format with no symbol prefix. They passed on linux and windows and failed on the darwin release gate, twice, in two separate changes. `ut_names_import` and `ut_import_attribution` now state that rule once so the next test in this area cannot repeat it. The divergence they exposed, between the decorator and manifest-claim attribution keys, is real and is filed as #2636.

## [4.9.0] - 2026-08-07

Three silent-wrong-answer defects, a class of debug info that standard tools rejected, and a run of work on the checks themselves. The recurring theme is coverage that reported more than it verified: several fixes here are for defects that shipped green, and the corresponding tests were the harder half of each change.

### Fixed

#### Silent wrong answers
- **abi: Apple arm64 gave every stack argument an 8-byte slot** (#2598). Apple's arm64 ABI gives each stack-passed **fixed** argument its natural size and alignment; the AAPCS64 base standard rounds every one up to 8 bytes. Mach applied the AAPCS64 rule on every aarch64 target including darwin, so a `darwin-aarch64` call past eight GP arguments with a narrow tail wrote each argument where the callee does not read it. No link error, no crash, just a different argument's bytes. The rule is now resolved from the `(os, isa)` pair by `target.select`, the same seam #2575 established, and the **variadic** tail correctly keeps its 8-byte minimum on both targets, because Apple genuinely has two different rules. The stack walk was 8-byte granular in three places (slot alignment, slot footprint, and the memory access width) and all three had to move together: leaving the width alone would have had a machine-word store overwrite the argument packed against it.
- **link: an import named `__imp_X` was emitted into the PE import table** (#2527). `__imp_` is PE's spelling for the address cell the import table itself synthesizes, so no library exports a symbol under that name. The image linked clean, passed CI, and failed only when Windows loaded it. Refused now, against the format's own prefix so it stays inert on ELF and Mach-O.
- **link: duplicate `#[library]` attributions resolved last-writer-wins** (#2529). Two modules declaring the same `ext fun` under different libraries were settled silently by module order. #2510 had made the claim-vs-claim and claim-vs-decorator cases hard errors and its docs already described "claimed only once" as a global invariant, so the prose asserted a symmetry the code did not have. Decorator-vs-decorator is now an error naming both declarations, and the adjacent unreachable silent-drop branch is an internal error.

#### Debug info
- **debuginfo: `addr2line` rejected the line table** (#2582). DWARF 5 gives the line state machine's `file` register an initial value of 1, which a consumer materializes before any `DW_LNS_set_file`. The encoder interned files from slot 0, so a single-file compile unit declared no slot 1 and binutils rejected the section with `mangled line number section (bad file number)` on every CU. Slot 0 now holds the CU's primary source file, as gcc and clang both emit. **`llvm-dwarfdump --verify` passed the whole time**, which is the more important half: `int/surface/debuginfo` now also runs `addr2line` and takes its stderr as part of the observable, so a structural check can no longer stand in for a consumer.
- **link: DWARF addresses into a discarded weak body were never tombstoned** (#2583). Tombstoning tested `r.addend == 0`, but DWARF names a body's interior as `anchor + inner_offset`, so every inlined-scope range, line row, and location entry reaching a discarded duplicate carried a nonzero addend and resolved against whichever copy survived. On a release `-g` self-build that was 4220 references, 709 of them wrong and 149 resolving past the end of the winning body. The test is now on the effective location, and the sentinel survives addend application. Tombstone count on the same build went from 4353 to 8573, a delta of exactly the 4220 measured.

#### Object formats
- **link(macho): non-PIE darwin x86_64 images were malformed** (#2599). `__PAGEZERO` was a page short of 4 GiB, `__TEXT` was based a page below `DARWIN_BASE_ADDR`, and no load segment carried any section commands at all, so `llvm-objdump -d` produced nothing for the image. The header-page reservation is a property of the object format rather than of position independence, and is now declared as one (`of.header_in_first_segment`); both writers share one framing routine and the two layouts differ only in the entry load command.
- **link(macho): input section names were discarded** (#2606). The merge collapsed loadable sections by kind and dropped their names, so anything a runtime finds **by name** did not exist in the output even though its bytes were mapped. Objective-C was the immediate casualty: libobjc scans `__DATA,__objc_classlist` and `__DATA,__objc_imageinfo`, mach emitted neither, and a statically vendored ObjC library aborted on its first class use. Merging is now grouped by `(kind, name)`, so same-named inputs come out as one contiguous correctly aligned run rather than several sections sharing a name. Canonical names round-trip, so plain code and data still merge and still come out spelled `__text` / `__data` / `__const`. `section_64.align` was written as 0 for every section and now carries the run's real alignment.
- **link: `R_X86_64_REX_GOTPCRELX` (42) and `R_X86_64_GOTPCRELX` (41) were rejected** (#2534). `-fPIC` is the distribution default, so any project vendoring C hit `elf: unsupported relocation type 42`. Both are the *relaxable* spellings of GOTPCREL and carry its arithmetic unchanged, so both are honoured as written. Relaxation is permitted by the psABI, never required, and rewriting the instruction at the patch site is silent when wrong for the sake of one elided load per site.
- **coff: `SizeOfCode` omitted the `.itext` import-stub section** (#2588) while `SizeOfInitializedData` counted every synthesized section. All three content aggregates are now summed off the emitted section table, keyed on each header's own characteristics, so there is no second rule to drift from.

#### Codegen
- **codegen: a record- or f64-returning function ending in a bare `for { }` failed IR verification** (#2523). Lowering closed the fall-through edge with a scalar zero stamped with the function's return type, which is accidentally well-typed for an integer or pointer and ill-typed for an aggregate or float. Two independent defects produced the one symptom: a provably unreachable edge is now left to `unreachable`, and a genuinely reachable fall-through goes through the return type's own zero-init path.

### Added
- **inline asm: aarch64 `hvc`, `smc`, `wfi`, `wfe`** (#2585), and **x86-64 `cld`, `pushfq`, `popfq`, `iretq`, `swapgs`, register and memory operand `jmp`, and `mov` to and from a control register and from a segment register** (#2590). `hvc` and `smc` declare the SMC Calling Convention's x0-x17 rather than a procedure call's caller-saved set, so a PSCI conduit is genuinely cheaper than a `bl`. A control register is not a member of any file the compiler models, so it rides the instruction as the number it encodes rather than as a register id, which is what keeps `mov cr3, rax` from claiming a write it does not perform.
- **inline asm: explicit `byte` / `word` / `dword` / `qword` on a memory operand** (#2595), with a prefix that contradicts the instruction refused rather than ignored. `movzx eax, word [rcx]` no longer needs a wide load and a mask.
- **legalize(mos6502): the six wide comparison opcodes** (#2495), as two algorithms. Equality is lane-wise and order-independent; an ordered relation is a lexicographic walk run from the least significant lane up, which is what makes it branchless in a pass that cannot emit control flow. Signedness touches the top lane alone and `<=` the bottom lane alone, so both surcharges are constant rather than per-lane.
- **build: `--bin X` settles the target when the artifact declares exactly one** (#2604). The second flag carried no information: the manifest had already said it. Several declared targets keep host resolution; several with no host match are refused naming what the artifact does declare.

### Changed
- **diag: IR verifier failures now carry a location** (#2538). They named the check that fired and nothing else, which made a middle-end error close to undiagnosable: localizing #2523 in a 900-line module took a scripted bisection of about forty compiles. The issue expected per-instruction locations to require the debug-info foundation, but that plumbing had landed in the meantime, so this is the full fix rather than the proposed interim. A check that genuinely has no instruction to point at now says so explicitly instead of reading as though it forgot.
- **diag: the unattributed-import error named the one remedy that cannot work** (#2528). A symbol from a static archive member has no declaration to annotate with `#[library]`, which is why #2510 added the manifest `symbols = [...]` key. Both routes are named now, with the symbol's own name spelled into the manifest form.
- **docs: `mach help build` advertised `[bin.<name>]` / `[lib.<name>]`** (#2600), tables the manifest parser rejects. It was the last place in the shipped binary naming the V1 schema, and it read as corroboration for it. The same spelling had propagated into source comments and `doc/language/comptime.md`.
- **docs: the secrecy page named `&T` as address-of** (#2601). Mach spells address-of `?` and dereference `@`; `&` is bitwise-and only.
- mach-std advanced to **0.24.0** (#2626), which settles the OS-layer filesystem contracts: windows `rename` now replaces an existing destination, and `getcwd` honours the caller's capacity on darwin and reports one contract across all three backends.

### Tests and CI
This release changed the checks about as much as the compiler, because several defects above shipped green.

- **int: an executed case reported crash, dyld rejection, and wrong-value exit identically, and discarded the program's output** (#2593). In #2586 the third case was what happened, the message said "execution failed", and the investigation went looking for a loader defect while the program had printed the answer on stdout and the harness threw it away. All six producers that run a built binary now report the exit status, distinguishing signal death from a deliberate nonzero return, and the captured output.
- **int: no fixture pinned mach-std** (#2592), so every case resolved `branch/main` fresh and an integration case, including the darwin release gate, could change verdict with zero changes in this repo. This produced a false lead during the v4.7.1 cut. Runs now record the resolved commit in `int/out/deps.txt` as an artifact, and `--deps pin` resolves against this repo's own `mach.lock` for release-gate runs, so a tag is cut against a known dependency.
- **int: a floating dep resolved once per case, not once per run** (#2619), so a suite spanning a mach-std merge compiled some cases against one standard library and some against another while reporting a single verdict. The first case resolves fresh and every case after it is handed that commit. The harness still never maps a ref to a commit itself, it reuses what `mach dep pull` wrote.
- Two `#[library]` attribution tests asserted the source spelling of a symbol, which is only the link name on formats without a symbol prefix. They passed on linux and windows and failed on the darwin legs. They now leave the prefix out of the match. The divergence they exposed between the decorator and manifest-claim attribution keys is real and is filed as #2636.

## [4.8.0] - 2026-08-07

Adds C-variadic `ext fun`, so a C function taking `...` can be declared and
called correctly on every supported target — including Apple arm64, whose
variadic tail goes on the stack rather than in registers. Also repairs build
steps on Windows, where they had never worked at all.

### Added
- lang: an `ext fun` may declare a C-variadic tail with a trailing `...`, and a
  call through it lowers per target. Apple arm64 is the case that forces the
  feature to be a real ABI decision rather than a parser change: AAPCS64 passes
  named arguments in registers, but Darwin's variant places every variadic
  argument on the stack, so a fixed-arity declaration of `printf` is silently
  wrong there in a way that no diagnostic catches. The rule is pinned to the
  (os, isa) pair rather than to either alone (#2575, #2584).

### Fixed
- driver: build steps run on a native Windows host. mach prefixed each step
  command with `cd /d "<root>" && ` and passed the result as a single argv
  element, which the argv joiner escapes with the CRT convention — an embedded
  `"` becomes `\"`, which `cmd.exe` does not implement. `cmd` stripped the outer
  quote pair, took the rest literally, and `cd` reported `Path not found.` The
  prefix was unconditional, so **every** step failed, and a project root
  containing a space is the common case on Windows. The root now leaves the
  command string entirely: `exec.run_shell` (mach-std 0.23.0) resolves the
  interpreter from `%ComSpec%`, applies the working directory in the child, and
  owns the per-platform quoting, so the two conventions have nowhere left to
  disagree. The POSIX path's matching exposure to a root containing `'` goes
  with it (#2578, #2587, #2602).
- int: the harness drops the step stamp cache before each case build. mach skips
  a step whose stamp matches and whose outputs exist, neither of which depends
  on the compiler, and the harness cleared only `out/int` — so a stamp from an
  earlier run made later runs skip the step engine outright, and a case
  asserting on step output kept passing against a compiler that could not run a
  step at all. A fresh CI checkout has no stamps, so only local iteration saw
  it, in the direction that reports green (#2602).
- int: the x86-64 GOT fixture reads its local GOT slot through both loads, so
  the case asserts the signature it was written to assert (#2586, #2596).

### Verification
- The Windows `[step]` fixtures run on `windows-latest`, **native**, on every
  PR, and were confirmed by name in the job log rather than inferred from a
  green leg. Both the Windows and POSIX cases were demonstrated failing against
  unfixed code before being accepted.
- The C-variadic lowering was checked against clang's own output on all four
  conventions, and against a C object built by the runner's own `cc` on both
  macOS legs.

### Known issues
- Non-PIE darwin x86_64 images are malformed — `__PAGEZERO` is one page short of
  4 GiB, `__TEXT` is based one page below `DARWIN_BASE_ADDR`, and the load
  segments carry no section commands. The `--pie` path, which arm64 darwin and
  every `--pie` x86-64 build use, is unaffected (#2599).

## [4.7.1] - 2026-08-07

A correctness release for the toolchain itself. Debug information no longer
changes the code that is generated, the CI seed resolves from a published
release rather than whatever the client considers newest, and the Windows
resource case that had never built now executes on real Windows.

### Fixed
- link: relocations sourced from debug sections no longer feed the atom
  liveness index, so a DWARF reference reaching across a duplicate weak
  function body can no longer keep that body alive. Building with and without
  `-g` now emits identical `PT_LOAD` segments (#2572, #2577).
- infra: the CI seed resolves through the latest published release, so a draft
  or partially uploaded release can no longer become the seed for every lane.
  Seed resolution lives in one composite action instead of nine call sites
  (#2573, #2574).
- int: `surface/pe-resources-native` declares the required `need` key. The case
  had never built, so PE resource emission shipped in 4.7.0 with no executing
  coverage. It now runs on the Windows leg (#2579, #2580).

### Known issues
- `[step]` build steps cannot execute on a native Windows host. Program
  resolution and `cmd.exe` argument quoting are both wrong (#2578, #2587).
- the darwin x86_64 integration case for GOT indirection fails, because the
  case's own hand-written assembly dereferences a non-relaxable GOT slot once
  where two loads are required. The linker's GOT emission is correct at every
  relocation form and its output is byte-identical once the case is corrected,
  so this is a test defect rather than a compiler one. It does mean the Mach-O
  x64 GOT support added in 4.7.0 has not yet been executed on darwin (#2586).

## [4.7.0] - 2026-08-06

Adds compile-time file embedding, Windows executable resources, and PE subsystem
selection, and makes linking foreign C objects correct on every object format —
the static vendored-C path a real application needs. The foreign-object
relocation core was re-keyed after mis-relocating section symbols, and the
Windows target now reads import libraries, the MinGW static CRT, dllimport
indirection, and x64 unwind tables; Mach-O links real clang output end to end.

### Added
- lang: `#[embed("path")]` embeds a file as a typed byte array at compile time,
  with no runtime I/O (#2507, #2518).
- link: PE executables carry `.rsrc` resources — icon, version info, and an
  application manifest — validated and fingerprinted for warm relinking
  (#2509, #2561).
- link: PE subsystem selection for Windows executables (#2508, #2519).
- link: symbol→DLL import mapping is pinnable per static archive on PE
  (`symbols = [...]`), attributing each import to its loader library (#2514).
- link: COFF short import records are read from import libraries, so archives
  derived from real Windows import libraries link without hand-written symbol
  lists (#2525, #2542).
- link: PE dllimport indirection — `__imp_X` references address X's loader-
  filled slot directly (#2526, #2549); duplicate `__imp_X` references to an
  in-image X share one local pointer cell (#2552, #2555).
- driver: dependency step outputs root at the dependency's own output directory
  instead of clobbering module objects (#2558, #2560).

### Fixed
- link: foreign C objects no longer mis-relocate — relocations key on symbol
  index rather than symbol name, repairing section-symbol resolution across
  ELF, COFF, and Mach-O alike (#2520, #2537).
- link: the MinGW static CRT archives link as vendored Windows CRT (#2530,
  #2551); `mach test` satisfies its generated entrypoint's `main` before
  archive selection, so an unrelated CRT startup member stays unselected
  (#2562, #2564).
- link: foreign x64 unwind tables (`.pdata`/`.xdata`) publish into PE output
  (#2535, #2545), and COFF section-relative debug relocations apply (#2553,
  #2554).
- link: BSD ar extended member names decode (#2543, #2544).
- macho: foreign clang objects link on Mach-O (#2521, #2533) with x86_64
  SIGNED_1/2/4 immediate-store relocations parsed (#2546, #2550), x64
  GOT/GOT_LOAD relocations resolved through synthesized, dyld-bound slots
  (#2557, #2559), and absolute 64-bit references to imports bound in place by
  dyld — the ObjC class-metadata shape (#2563, #2565).
- elf: the object reader admits x86_64's SHT_X86_64_UNWIND `.eh_frame` (#2531).
- codegen: weak-function DWARF entries retain their winning addresses (#2384,
  #2556).

## [4.6.0] - 2026-08-05

Opens inline assembly to the privileged and system instruction families on every
target, adds comptime type reflection, and validates inline assembly inside
`#[oblivious]` rather than refusing it. Also builds every artifact a manifest
declares for the selected target, and legalizes the remaining wide integer
operations on mos6502.

### Added
- asm: the privileged and system instruction families are reachable from inline
  assembly on every target — x86-64 port i/o (`in`/`out`), `cli`/`sti`/`lidt`,
  and `rdtsc`/`rdmsr`/`wrmsr` (#2468); AArch64 `mrs`/`msr`, by register name or
  by `s<op0>_<op1>_c<crn>_c<crm>_<op2>` encoding (#2480); and the RISC-V CSR
  family — `csrrw`/`csrrs`/`csrrc`, their immediate forms, and the
  `csrr`/`csrw`/`rdtime` pseudo-forms, by CSR name or numeric address (#2481).
  A name table can never be complete, so every target accepts the numeric
  escape alongside its names.
- asm: raw-encoding data directives (`.byte`, and the half/word/quad forms as
  each target spells them) are available on every target, so an encoding the
  assembler does not know can still be emitted inline (#2479).
- comptime: type predicates (`$is_record`, `$is_union`, `$is_pointer`, and
  siblings) and `$type_name`, taking a field-descriptor type operand so a
  `$fields` walk can branch on each field's type (#2128, #2454).
- ct: inline assembly inside `#[oblivious]` is validated rather than refused. A
  taint walk over the parsed assembly rejects a secret reaching a branch, a
  secret reaching an address, and a variable-latency instruction on a secret,
  and fails closed on any construct it cannot model (#2230).
- sema: a type-dependent comptime directive is evaluated per instantiation, so
  `$fields` and the type predicates answer for the instance rather than the
  template (#2465).
- build: every artifact a manifest declares for the selected target is built,
  not only the first. `-o` is refused by plan shape — when the plan resolves to
  more than one unit — rather than by target count (#2474, #2484).
- legalize: wide multiply (#2344) and wide sign-extension (#2345) on mos6502,
  built from the lane primitives the width-legalization pass already has and
  costed honestly rather than approximated.

### Changed
- build: per-module optimization runs in parallel across cores. In a controlled
  Linux x86_64 measurement, release `--jobs 16` self-host went 15.45s -> 8.89s
  (-42%) and debug -11%; serial builds are unchanged (#2100).
- arm64, riscv64: an identity conversion selects to a move, so the register
  allocator can coalesce the copy away (#2443, #2392).

### Fixed
- ct: constant-time classification keys on the instruction's code *and* its
  flags. AArch64 `b.<cond>` shares its code with the unconditional branch, so a
  secret-dependent conditional branch was validating clean under `#[oblivious]`
  (#2477).
- asm: the assembly printer is notified from the system-register and directive
  emitters, and the sink from a `.byte` payload, so `--emit-asm` renders what
  the encoder actually emitted (#2467, #2493, #2501).
- sema: a global initialiser that references another global in the same module
  folds (#2486); a type query over an unbound generic parameter is refused
  instead of answering for the template (#2464); type layout resolves on demand,
  so a layout intrinsic folds in a type position (#2442).
- mangle: a type with no mangling encoding fails the compile instead of silently
  writing `'v'`, which collided distinct symbols (#2303).
- regalloc: a same-vreg copy is dropped at every width, on every target (#2395).
- encode: x86-64 encodes an indirect `JMP` through memory rather than taking the
  fallthrough path (#2400); an unnamed relation is refused instead of defaulting
  to one (#2435).
- legalize: `MIR_BITCAST` has a mos6502 arm, and its encoder retag (#2483).
- mos6502: the JSR callee relocation applier is named (#2280).
- link: the output is renamed over the target instead of truncated in place, so
  relinking cannot corrupt a running binary (#2475).
- driver: an absolute `[dep.*]` path is used verbatim, never joined onto the
  manifest directory (#2470); an unresolved path dep names both the dep and the
  fix (#2471).
- lower: the unknown-escape diagnostic carries a location (#2472).
- codegen: the "var does not zero" claim is corrected and the redundant clears
  it justified are dropped; `AbiVTable` and `MirVReg` construction is visible to
  the census (#2335).

## [4.5.0] - 2026-08-03

Retires bmos as a built-in OS in favor of the freestanding + platform-tag model,
and lands a flat image's entry symbol at its base regardless of link order.

### Removed
- target: `os = "bmos"` and the `$mach.os.bmos` selector. A BareMetal target is now
  a `freestanding` target with a `base` load-address override and a `platform =
  "bmos"` tag; the kernel-call machinery lives in the external `mach-bmos` package,
  gated on `$mach.build.platform`. bmos as a built-in OS never composed with the
  standard library (#2408); the platform-tag replacement shipped in 4.4.0. The
  mach-std pin advances to 0.21.0, which drops its bmos arm (#2426).

### Fixed
- link: a raw flat image's entry symbol is placed at the image base regardless of
  module link order, rather than only when the runtime module links first (#2409).

## [4.4.0] - 2026-08-03

Adds an open `platform` tag and a load-address `base` override to the target
manifest, letting a bespoke bare-metal environment be expressed as
`freestanding` plus a platform tag rather than a hardcoded OS in the compiler.
Also preserves Darwin framework and dylib link semantics through the driver.

### Added
- manifest: `[target.<name>]` accepts an optional `platform` string tag and a
  `base` load-address override. `platform` is surfaced to comptime as
  `$mach.build.platform` — an open string (empty when unset) that libraries key a
  backend on — folded before the `$mach.build.<name>` define lookup so a define
  cannot shadow it. `base` overrides the first loadable segment's virtual address
  at link time, deferring to the OS default when 0 (#2426, #2427).

### Fixed
- link: Darwin framework and dylib link semantics are preserved end to end —
  frameworks and named dylibs resolve to stable logical `#[library]` identities,
  dynamic requirements carry typed manifest attribution, Darwin runtime search
  paths are retained, and duplicate static/loader inputs are deduplicated (#2424).

## [4.3.5] - 2026-07-30

A compiler-output and vectorization patch. In controlled Linux x86_64 release
self-host measurements, omitting production test bodies reduced the compiler
from 11,177,984 to 8,884,224 bytes; pruning losing weak bodies reduced it again
to 8,200,192 bytes.

### Added
- vectorize: register-only guarded diamonds in integer loops can be predicated
  into packed mask/select operations on x86_64 and AArch64. Conditional memory,
  float lanes, and unsupported guards remain scalar (#2348).

### Changed
- build: normal production IR no longer contains test bodies or test-only
  generic/comptime instances. Tests remain semantically checked, discovered,
  and emitted by `mach test` (#2320).
- repository: the root `dep` checkout is ignored whether it is a directory or
  symlink, without hiding nested `dep` paths (#2422).

### Fixed
- verify: `-g --verify-ir` accepts aggregate locals that SROA made unavailable
  to debug metadata, while retaining the runtime aggregate-address check
  (#2419).
- link: manifest requirements retain their `local`, `system`, and `framework`
  source semantics through direct and cascading links. Darwin resolves
  version-independent framework paths and `.dylib` install names for native and
  cross-target plans, retaining resolved `@rpath/` search directories in Mach-O
  executables, and the optional `[link.X].library` identity makes
  `#[library]` attribution portable across platform loader names without
  order-dependent identity collisions (#2424).
- linker: final executable links discard proven losing weak function bodies and
  their dead relocations across ELF, COFF, and Mach-O; ELF shared links do
  likewise. Relocatable output and target-specific relocation semantics remain
  unchanged (#2386).

## [4.3.4] - 2026-07-30

The release that actually closes #2327. `v4.3.3` was tagged at `4d482ca0` but
never published: its `x86_64-darwin` PIE change exhausted memory during the
native self-host, so CD produced no release. The merge was reverted and the tag
deleted. This release supersedes it with the two root-cause fixes while keeping
`x86_64-darwin` on its fixed-layout executable path.

### Fixed
- darwin: **`mach init` resolves the working directory on macOS.** Advances
  mach-std to 0.20.2, whose Darwin `current_dir` path uses `F_GETPATH` rather
  than the unsupported raw `__getcwd` syscall.
- macho: **debug executables page-align their `__DWARF` segment.** XNU checks
  every segment file offset before skipping a zero-`vmsize` segment, so the old
  8-byte alignment made some small debug executables malformed. The writer now
  uses the target's Mach-O page size: 4 KiB on x86_64 and 16 KiB on arm64.

### Changed
- dep: mach-std 0.20.1 → 0.20.2.

## [4.3.2] - 2026-07-27

A patch release fixing macOS execution and project scaffolding issues (#2327). Advances standard library dependency to **mach-std 0.20.1**.

### Fixed
- darwin: **`getcwd` path length on success.** Fixes `mach init` on macOS where raw Darwin `__getcwd` syscall returning 0 caused working directory resolution to error out.
- macho: **`__DWARF` section layout formatting.** Fixes malformed Mach-O executable headers when compiling with debug profile enabled on macOS.

## [4.3.1] - 2026-07-26

A dependency move and one flat-image fix. The standard library advances to
**mach-std 0.20.0**, which carries the BareMetal arm — `std.system.bmos`'s kernel
call table, `std.runtime.bmos`'s entrypoint, and a `std.system.panic` arm that
terminates. Together with 4.3.0's `bmos` target and indirect `call`, a BareMetal
program can now be written in Mach against the standard library.

**The pin move adds nothing to a hosted compiler.** mach-std's new modules gate
their declarations on `$mach.build.os == $mach.os.bmos`, so a linux, darwin or
windows build links none of them: the compiler binary is **byte-identical at both
pins** over the same source. That is the gating working, stated as a measurement
rather than an expectation.

### Fixed
- raw: **a flat image stores its zero-fill.** The writer sized the image by the
  last *file* byte and its header said bare-metal startup would zero `.bss`
  itself - but the linker exports no `__bss_start` / `__bss_end`, or any symbol
  naming a section boundary, so no startup written in Mach could find the region.
  A 64-byte zero-initialized global landed at the first address *past the end* of
  a 48-byte image, and the loader, which copies the file and nothing else, left
  whatever the memory held. The image is now sized by its last *memory* byte, so
  the zeros are part of it.

  This affected **every `of=raw` target**, `freestanding` included, and went
  unnoticed because no fixture declared a zero-initialized global - which is also
  why the image-size delta on all four existing raw fixtures is exactly zero. The
  cost is the bss size and nothing else: a 4 KiB zero-initialized array grows its
  image by 4096 bytes. Non-raw formats are untouched (#2402).
- vectorize: the float reduction identity is spelled as the `-0.0` literal rather
  than a bit pattern. A bootstrap workaround, load-bearing until a released seed
  carried #2274's fix - 4.3.0 is that seed, and `int/lib/seed-tripwire.sh` failed
  the build the day it became removable, which is what the tripwire exists for.
  The tripwire's last entry left with it, taking the script and its CI step
  (#2284).

### Changed
- dep: mach-std `0.19.0` → `0.20.0`.

## [4.3.0] - 2026-07-26

124 merged pull requests. **Three of its fixes are wrong-answer defects present in
released 4.2.2** — narrow integer arithmetic that skipped its truncation, every
signed *secret* operation emitted in its unsigned form, and a field-wise `$each`
compare that read every field at the last field's type. All three are silent: no
diagnostic, no crash, wrong values. If you are on 4.2.2 read
[Affects 4.2.2](#affects-422) below and check whether your code has the shape.

Around them: **`bmos` joins linux / darwin / windows / freestanding** as a target
operating system — ReturnInfinity's BareMetal x86-64 exokernel — the middle end
gains loop-invariant code motion, scalar replacement of aggregates and three more
vectorization forms, SPIR-V grows structured control flow and calls, mos6502 grows
wide scalars and legalized shifts, and inline assembly becomes one parser across
all three ISAs with `#[naked]`, `#[noinline]`, aarch64 `msr`/`mrs`, and the
x86-64 indirect `call` forms. The standard library moves to **mach-std 0.19.0**.
Built with mach 4.2.2.

(**The constant-time support in this release remains an experimental preview and
its guarantee is not complete.** Several of the disclosures 4.2.2 carried are
closed here — the generic reflection-projection leak (#2168), the deferred
`$each` re-validation gap (#2177, #2174), the secret address gate and literal
shift count (#2195, #2196), and secret field/index resolution (#2297) — and the
signed-opcode defect below was itself a constant-time correctness hole. The `^` /
`#[oblivious]` surface still has not been audited end to end. **Do not build
production cryptography on this version.** Epic #1643 stays open.)

### Affects 4.2.2

All three were verified by execution against the shipped 4.2.2 compiler, not by
reading the diff — each is a program whose output carries the answer, run on both
profiles.

- **Narrow (`u8` / `u16`) arithmetic kept its full 32-bit register content
  instead of truncating to the declared width.** Any later operation that reads
  the high bits then computed on bits that are not part of the value — `>>` and
  `<<` are the ones that do.

  ```
  (0 - a) >> 7   at u8,  a = 1   want 1   4.2.2 gives 255
  (0 - a) >> 15  at u16, a = 1   want 1   4.2.2 gives 65535
  (a << 1) >> 1  at u8,  a = 255 want 127 4.2.2 gives 255
  ```

  Wrong on **both profiles**. An explicit `::u8` cast did not save it; an
  explicit `& 0xFF` mask saved it at `opt=0` but not at `opt=2`. The value was
  truncated only when it crossed a store, a call argument, a return into a narrow
  slot, or a widening cast — which is why code that merely stores narrow results
  never saw it, and why it surfaced from byte-width comparison work in
  `crypto.ct` rather than from the test corpus (#2357).

- **Every signed *secret* operation was emitted in its unsigned form.** The three
  classifiers that answer a type's width, signedness and float-ness read the raw
  type without stripping the `^` qualifier, so `^i32` reported *0 bits, unsigned*
  — and `is_signed_type` is what picks the opcode for shifts and comparisons.

  ```
  ^i32 >> 4        on -64      want -4  4.2.2 gives 268435452   (shr_u for shr_s)
  ^i8  >> 2        on -64      want -16 4.2.2 gives 48
  ^i32 < ^i32      on (-64, 1) want 1   4.2.2 gives 0           (cmp_lt_u for cmp_lt_s)
  ^i32 <= ^i32     on (-64, 1) want 1   4.2.2 gives 0
  ```

  **No dirty-operand precondition — wrong on every input, on both profiles.**
  The same omission made every secret-to-secret `::` cast a *width-changing*
  bitcast, which is malformed IR: `^i8 -1` widened to 255, and a widened `^u8`
  read uninitialized register residue, so that face was non-deterministic across
  builds. `--verify-ir` did not catch it, because the verifier constrains a
  conversion's arity but never relates its result width to its operand width
  (recorded on #2288).

  **Shipped `crypto.ct` was not corrupted by this** — it contains the malformed
  cast in four places, but has no signed secret types at all, and an `& 1`
  immediately before each cast is emitted at register width with an immediate
  that clears every high bit. That is a property of the current lowering, not a
  guarantee the source expresses (#2373).

- **A `$each f in $fields(T)` body read every field at the LAST field's type**, so
  a field-wise compare reported two **identical** records as unequal. The typing
  arrays hold one stamp per expression node and the body is walked once per
  field, so whatever the last field left behind is what every emitted copy read.

  Reading identical bytes at the wrong type still compares equal for almost every
  type, which is why this survived so long. **It becomes visible exactly when the
  wrong type turns the bit pattern into a NaN**, since `NaN != NaN`:

  ```
  rec M4 { i: i32; u: u16; f: f64; g: f32; }
  ```

  `M4`'s first field holding `i32 -2` (`0xFFFFFFFE`) read as `f32` is a NaN, so a
  record compared against **itself** reported field 1 unequal, and every differing
  pair reported field 1 whichever field actually differed. The same record ending
  in `f64` instead reports nothing — `0xFFFFFFFE` inside an `f64` is a denormal,
  not a NaN.

  In released 4.2.2 this affects the **concrete** unroll — a `$each` over a named
  record — on both profiles. The **generic** unroll (`$each` over a type
  parameter) answered correctly in 4.2.2; it regressed later on `dev` via #2286
  and is fixed here by the same change, so it never reached a release. Both
  unrolls are pinned by `int/regression/2376-fields-each-per-element` (#2376).

### Added
- **`bmos`, a new target operating system**: ReturnInfinity's
  [BareMetal](https://github.com/ReturnInfinity/BareMetal) x86-64 exokernel. A
  real OS with its own load contract rather than a spelling of `freestanding` —
  a container-free flat image, loaded at a fixed `0xFFFF800000000000`, entered at
  its first byte with a `call`, and exited by returning. x86-64 only; any other
  instruction set is refused at composition. The stack is not 16-byte aligned at
  entry and `.bss` is not zeroed — both belong to a startup shim, and both are
  documented in `doc/manifest.md` (#2396).
- **A joint (os, isa) capability on the target vtable.** Each operating system
  declares the architectures it runs on, alongside the object formats it can
  load. The object format could not stand in for this: an isa-agnostic flat image
  covers every architecture, so an OS defaulting to `raw` would otherwise be
  advertised on every machine with an encoder (#2396).
- **x86-64 indirect `call`**: `call rax`, `call [0x100018]`, `call [rax + 8]`.
  The absolute form (`ff 14 25 <disp32>`) reaches a fixed-address ABI, whose
  entry points are addresses rather than symbols. `.byte` also gains its own
  bound — one directive now carries a whole sequence rather than four values,
  and a value that does not fit in a byte is refused instead of truncated
  (#2398).
- **`#[naked]`** — a function with no prologue or epilogue, whose body may hold
  only inline asm — and **`#[noinline]`**, the inverse of `#[inline]` (#2198,
  #2200).
- **One inline-asm parser across all three ISAs.** x86-64, aarch64 and riscv64
  now share the statement grammar, the effect model and the numeric-local-label
  scope; each supplies only its mnemonic table and encoder. aarch64 gains
  `msr`/`mrs`, so `PSTATE.DIT` is settable from Mach source (#2243, #2253,
  #2258, #2352).
- **Middle end**: loop-invariant code motion, scalar replacement of aggregates,
  conservative copy coalescing, and leaf frame elision (#2204, #1940).
- **Vectorization**: module-scope arrays and loop-invariant scalars, affine loop
  indices, and fast-math-gated float reduction (#2312).
- **SPIR-V v2**: structured control flow and function calls, and
  `freestanding-spirv` builds a `.spv` end to end (#2120).
- **mos6502**: wide scalars built on a narrow-register target, and a constant-count
  wide shift plus a runtime public-count shift legalized as a masked barrel
  (#2217).
- **`--emit-asm` renders aarch64 and riscv64 from the encoder's instruction
  stream**, as x86-64 already did, so the `.s` is what was emitted rather than a
  second printer's account of it.

### Changed
- **The standard library moves to mach-std 0.19.0** (`eff1e8e` → `fad0355`),
  which carries the string / io / filesystem overhaul and the `crypto.ct`
  constant-time primitives.
- `x86_64-darwin` is a released target again, on native Intel runners rather than
  Rosetta (#2104, #2327).
- Internal structure, no behaviour change: `IsaVTable` split by target family
  (#2213), the relocation applier became a contract the ISA declares, both type
  universes fold through one layout policy (#2289), and every `MirInstr` and
  machine operand is built through a constructor rather than field by field
  (#2215, #2358) — the change that makes a dropped field a compile error instead
  of a silent miscompile.

### Fixed
- **Secrecy and constant-time**: a generic instantiated inside a variadic-pack
  `$each` body is re-validated (#2177, #2174); reflection projection inside a
  generic no longer erases a secret field's secrecy (#2168); the secret address
  gate, the literal shift count, and an unsound placement comparison are
  corrected (#2195, #2196); `^` is stripped before resolving a field or index of
  a secret container (#2297) and before classifying a type's machine shape
  (#2373); `#[oblivious]` is refused on a whole-module-emitter target (#2189).
- **Generics and comptime**: a pack instance is keyed on its generic type-args
  (#2251) and its whole body re-typed (#2254); a generic union's variants are re-checked
  at the instance and a union instance lays out as a union (#2225, #2239);
  comptime type gates and module-scope vals fold against what they actually name
  (#2257, #2206); instantiation depth and count are bounded (#2163); a generic
  template no longer emits a bare body (#2302); a `rec`/`uni` that contains
  itself by value is rejected instead of segfaulting the compiler (#2355, #2356);
  a generic type named without its type arguments, and the address of an
  uninstantiated generic, are both rejected (#2311, #2305).
- **Codegen**: an indirect scalar is returned by value (#2195 was a real
  miscompile, not a validator over-taint); multi-block and memory-tested loops
  rotate; x86-64 scalar float ops take the two-address form; vector lane access
  has a register-resident form; `-0.0` is spellable; an 8-byte scalar reports its
  width as 8 rather than as the machine word (#2346); same-register copies the
  machine says write nothing are deleted (#2275).
- **Diagnostics**: a type node resolves once per pass, so a diagnostic fires once
  instead of two or three times (#2334); a layout depth bound is given to the
  caller and names the real failure cause rather than reporting the wrong one
  (#2368); a comptime intrinsic's type operand is read with the type grammar
  (#2178); an unbound identifier reports the invariant breach instead of falling
  through (#2144).
- **Windows**: `std.system.panic` on Windows no longer compiles darwin syscalls
  (mach-std#397); COFF gains `/bigobj` support.

## [4.2.2] - 2026-07-24

The correctness release. Two of its fixes carry it: on mos6502 a secret integer
`==` did not merely leak through a timing branch, it answered **wrong for every
input** — 65280 of the 65536 ordered byte pairs — and three build phases
returned success while an error already sat on the diagnostic sink, so a program
the compiler had rejected still produced an artifact. Around them, a Windows
image stops carrying two `.rdata` sections, `--emit-asm` renders what the
encoder actually emitted rather than a second printer's account of it, and CI
gates the `dev` → `main` release merge on darwin. Built with mach 4.2.1.

(**The constant-time support in this release is an experimental preview and its
guarantee is not complete.** The flow typing, the codegen taint contract, the
translation validator, and the timing harness are all in, and #2158 and #2159
close below — but proven secret-disclosure paths remain open. A generic
instantiated inside a variadic-pack `$each` body is never constant-time
re-validated, and the program prints the secret with zero diagnostics (#2177).
`$fields` reflection projection inside a generic erases a secret field's secrecy
(#2168). A secret pointer dereference is gated only by the validator, which runs
inside `#[oblivious]` functions alone, so anywhere else it compiles silently
(#2191). Deep secrecy placement still over-rejects differing-shape aggregates
that lack field offsets (#2167). Two new false positives join them, both failing
safe — they reject a correct program rather than accept a leaking one: the
validator over-taints a wide secret on a narrow-ALU target and rejects a
public-count shift as a secret memory address (#2195), and a literal shift count
coerces to `^T` and inherits secrecy, tripping the constant-time shift gate
(#2196). The `^` / `#[oblivious]` surface has not been audited and is not sound
today. **Do not build production cryptography on this version.** Epic #1643
stays open.)

### Fixed
- mos6502: **a secret integer `==` / `!=` compiles branchlessly, and answers
  correctly.** The emitted sequence read the compare's zero flag after
  `LDA #$00` — and `LDA` sets `Z` from the byte it loads, so `Z` was always 1,
  the branch was a constant, and `==` returned 1 while `!=` returned 0 for
  **every** input: 65280 of 65536 ordered byte pairs wrong on both relations.
  A leak and a miscompile in one sequence. Every relation now lands in the carry
  and is read out through fixed-cycle immediate / zero-page / accumulator forms,
  with no branch opcode anywhere in the image. Both enforcement layers had
  passed the old form — the compile-time constant-time gate and the translation
  validator each read pre-selection MIR and trust the encoders to be
  timing-preserving — so it surfaced only by executing the emitted bytes, not by
  reading the lowering. The end-to-end shift-gate compile-reject test #2149 asked
  for lands with it. Every other target is byte-identical (#2158, #2149).
- build: **`codegen`, `emit`, and `link` no longer return success with an error
  on the diagnostic sink**, so a program the compiler has already rejected can no
  longer produce an artifact. The check moved to `run_phase` — the single
  dispatch point every phase flows through — where it covers all eight phases
  uniformly and a phase added later inherits it, rather than being restated in
  each; `sema_phase`'s own copy folded into it. A warning-severity diagnostic
  still does not fail the build (#2173).
- coff: **a Windows image carries one `.rdata` section, not two.** The PE exec
  writer named each linker load segment from its permission bits alone, so a
  plain rodata segment and a RELRO segment — both read-only, neither writable
  nor executable — collapsed onto the same name, and every image built since
  #2126 shipped the duplicate. Sections are now named by kind: RELRO-ness is
  derived from whether the base-relocation stream touches the segment, and that
  segment is named `.data.rel.ro`, matching the COFF object writer's own
  convention so the two writers agree. That name is 12 bytes and does not fit
  COFF's inline 8-byte name field, so exec-writer segment names now take the
  same `/<offset>` string-table indirection the debug names already used —
  closing a latent overrun into the next header field that the permission-only
  naming could never reach. The loader keys sections by table entry rather than
  name, so this is cosmetic to it; it misrepresented the image to anything that
  groups sections by name. ELF and Mach-O output are byte-identical (#2176).
- asm: **`--emit-asm` renders the encoder's own instruction stream.** The `.s`
  came from a second, independent MIR-level printer walking the post-regalloc
  MIR beside the encoder, and the two disagreed at scale: on x86_64 the old
  artifact accounted for 58,798 of the object's 69,976 instructions, with all 26
  modules of the cross-check corpus diverging, and 767 printed prologues carried
  0 epilogues. Worst on vector code — a module whose object holds **858 SIMD
  instructions** rendered **zero** of them, its vectorized loops appearing as
  scalar `mov` / `add` / `cmp.eq`, so the artifact read as if auto-vectorization
  had fired nowhere. The text now falls out of the encoder itself through a
  notifying sink, under a totality guard that fails the build naming any opcode
  whose bytes went unrendered: a printer that silently skips an instruction is
  no longer expressible. The guard earned its keep immediately, finding three
  encoder paths that emitted two instructions under one notification and five
  that named an opcode rather than the form emitted — including a dropped `LOCK`
  prefix that made an atomic read-modify-write read as a plain one. Emitted
  objects are byte-identical, with and without the flag; this is artifact-only
  (#2187).
- ci: **the darwin lane gates the `dev` → `main` release merge.** It ran only
  from a tag push or a manual dispatch before, so nothing in the merge path
  invoked it and #2172 reached a pushed `v4.2.0` tag through a 17/17-green
  release PR. The lane is now a reusable workflow called by both CD and a
  `ci.yml` job conditioned on a `main` base, and CD's release job asserts its
  archive set against the build matrices themselves, so an incomplete publish
  cannot go out green either. Merges into `dev` schedule no macOS runner
  (#2179).

### Changed
- ct: **`#[oblivious]` is refused when the target's back half emits a whole
  module** — SPIR-V today — rather than accepted where nothing enforced it. That
  path forks to the emitter right after MIR lowering and returned before the
  translation validator ran, so the compiler reported success on a contract it
  had not checked. Running the validator there would have certified an artifact
  nobody executes: a vendor driver recompiles the module under no constant-time
  contract, onto hardware whose timing channels this leakage model does not
  describe. Refusal is the rule already applied to inline assembly — reject the
  unverifiable construct rather than trust it. A secrecy-transparent function
  still compiles for SPIR-V, and secret-free code is untouched (#2159).
- asm: **`--emit-asm` now fails with a diagnostic on riscv64 and aarch64**
  instead of writing a misleading file and reporting success. The riscv64
  artifact accounted for 49,380 of 102,503 instructions — 48% complete — and
  aarch64 wrote a 0-byte file. The refusal names the issue that restores each:
  #2193 for riscv64, #2194 for aarch64. x86_64 is unaffected. Anything scripted
  against the flag on those two targets now stops rather than reads a wrong
  answer (#2187).

## [4.2.1] - 2026-07-24

The release that delivers 4.2.0. Its entire payload — auto-vectorization, loop
rotation, fallthrough elision, bounded recursion peeling, loop-carried phi
coalescing, in-memory linking, real Mach-O DWARF, parallel `-g` codegen, and the
constant-time preview — reaches users for the first time here, so the
`## [4.2.0]` **Added**, **Fixed**, and **Changed** sections below apply in full
to this release. On top of them sits one fix: a mach-built aarch64-darwin
executable execs again. Built with mach 4.1.0.

(v4.2.0 was tagged but never published: its CD run caught the cross-built
aarch64-darwin seed being SIGKILLed at exec, so `publish release` skipped and no
artifact and no release object ever left the workflow — the full ledger is
#2172. This release supersedes the tag; the payload is otherwise identical.
Upgrading from 4.1.0 lands the whole 4.2.0 feature set at once.)

(**The constant-time support in this release is an experimental preview and its
guarantee is not complete.** The flow typing, the codegen taint contract, the
translation validator, and the timing harness are all in — but proven
secret-disclosure paths remain open. A generic instantiated inside a
variadic-pack `$each` body is never constant-time re-validated, and the program
prints the secret with zero diagnostics (#2177). `$fields` reflection projection
inside a generic erases a secret field's secrecy (#2168). Both are joined by
#2158, #2159, and #2167. The `^` / `#[oblivious]` surface has not been audited
and is not sound today. **Do not build production cryptography on this
version.** Epic #1643 stays open; #2177 extends the holes enumerated under
4.2.0's Added below.)

### Fixed
- of: **a mach-built aarch64-darwin executable execs again.** The Mach-O writer
  emitted one `LC_SEGMENT_64` per linker load segment, so two identically-mapped
  segments wrote the same 16-byte name twice, and every predicate keyed on load
  segments while the emitter keyed on commands. Introduced by #2126 — the
  `SK_RELRO` round-trip listed under 4.2.0 — which deleted `coalesce_kind` so an
  object round-trips RELRO separately from rodata: the link then produced two
  read-only load segments, and the writer, deriving `SG_READ_ONLY` from
  permissions alone, flagged **every** read-only segment under PIE. The darwin
  kernel refuses to exec such an image and SIGKILLs it before dyld runs, which is
  what killed the 4.2.0 seed. The writers now emit one command per run of
  identically-mapped load segments, each carrying its own `section_64`, and set
  `SG_READ_ONLY` on exactly the read-only segment the rebase stream writes into;
  un-rebased read-only content maps as `__RODATA`, leaving `__DATA_CONST` to mean
  to the image what it means to dyld. Two rebased read-only segments that no
  single command can span are now a loud link error rather than a file that dies
  at exec with no diagnostic. ELF and COFF output are byte-identical (#2172).

### Changed
- of: **a Mach-O read-only segment holding no relocated pointer now maps with
  `maxprot` `r--`**, where every read-only segment in a PIE image previously
  carried `rw-`. The segment holds nothing the loader slides, so capping it is
  the point rather than a side effect, and `__LINKEDIT` has always shipped
  `r--`. The visible consequence: an `mprotect` / `vm_protect` requesting write
  over a page holding a `val` constant now fails on darwin where it previously
  succeeded — relevant to self-patching code and to warming a constant cache in
  place (#2172).

## [4.2.0] - 2026-07-24

The auto-vectorization release. Counted element-wise and integer-reduction loops
compile to 128-bit SIMD at `-O2` on capable targets — element-wise f64 **2.07x**,
f32 **4.90x**, i64 sum reduction **1.53x** — behind a runtime alias guard that
leaves any loop it cannot prove safe scalar. Around it the optimizer gains loop
rotation, fallthrough elision, bounded recursion peeling, and loop-carried phi
coalescing; the backend links executables straight from in-memory images, emits
real Mach-O DWARF, parallelizes `-g` codegen, and splits COFF per function.
Built with mach 4.1.0.

(**The constant-time support in this release is an experimental preview and its
guarantee is not complete.** The flow typing, the codegen taint contract, the
translation validator, and the timing harness are all in — but a proven
secret-disclosure path remains open (#2168), along with #2158, #2159, and
#2167. The `^` / `#[oblivious]` surface has not been audited and is not sound
today. **Do not build production cryptography on this version.** Epic #1643
stays open; the holes are enumerated under Added below.)

### Added
- codegen: **loop auto-vectorization** — a counted, unit-stride, single-block
  loop whose dependence analysis proves independence is rewritten to 128-bit
  vector operations with a scalar remainder for the trip-count tail. Two shapes
  land: **element-wise maps** (`dst[i] = f(src0[i], ...)` over add/sub, float
  mul/div, and integer bitwise ops) guarded by a runtime alias check that routes
  overlapping arrays to a scalar fallback, and **integer reductions** (`add`,
  `xor`, `or`, `and`) via lane-count partial sums and a horizontal combine,
  **bit-identical** to scalar. Measured against a `#[scalar]` twin at N=1024,
  cache-resident: element-wise f64 2.07x, f32 4.90x, i64 sum reduction 1.53x.

  **Gates:** the release pipeline only (`opt = 1` or `2`, which `-O1` / `-O2`
  also select; the stock `release` profile is `opt = 2`), and only targets
  reporting `has_v128` (SSE2 on x86-64, NEON on aarch64). riscv64 has no 128-bit
  vectors, never enters the pass, and is byte-identical to 4.1.0. Debug builds
  are entirely unaffected.

  **Opt-outs:** the optional `[profile.X] vectorize` manifest key (absent
  defaults to on; `false` skips the pass at release), and the `#[scalar]`
  function decorator, which also declines inlining so the opt-out survives being
  inlined into an unflagged caller.

  **Float reductions are deliberately not vectorized.** Reassociating an f32/f64
  accumulator changes IEEE rounding, so they stay scalar pending a fast-math
  profile key (#2160). Integer dot/multiply-reduce and non-associative
  subtraction likewise decline — anything unproven stays scalar (#1942, #2139,
  #2140, #2141, #2142).
- language: **constant-time support — `^` secret types and `#[oblivious]` —
  reaches end-to-end enforcement, as an experimental preview.** The `^` flow
  typing shipped earlier; this release adds the layers that make it mean
  something at the machine level:
  - `#[oblivious]`, a closed-set functions-only decorator marking a constant-time
    boundary, with a secret-taint bit threaded from sema's flow typing through IR
    and MIR to the emitted instruction stream, monotonically preserved across
    every RAUW, inline clone, isel piece-emission, and regalloc copy. Secret-free
    code is byte-identical (#1646).
  - an op→CT-capability table (`mach.lang.ct`) shared by the compile-time gates
    and the validator: integer multiply is gated on the target's `ct_trust_mul`
    (conservatively false on every ISA, absent a trusted DIT/DOITM mode),
    variable shift counts on the barrel-shifter fact, and divide/remainder plus
    all floating point are always gated.
  - a **`MIR_DECLASSIFY` barrier** marking the one intentional secret-to-public
    crossing, so taint propagation stops exactly there and nowhere else.
  - a **translation validator** (`ctvalidate`) that re-derives taint over the
    lowered, target-independent MIR as a monotone dataflow fixpoint — handling
    phi joins, inlined-return copy chains, rotated-loop back edges, and
    precolored physical registers (x86-64's RAX dividend, RCX shift count) by
    construction — and rejects a secret reaching a branch condition, a memory
    address, or a forbidden variable-latency op. It is the independent
    relational backstop behind the compile-time gates (#1648).
  - an `#[oblivious]`-required check per monomorphized instance: an instance that
    *computes* on a secret must carry the decorator, while a transparent instance
    that only moves, stores, or declassifies stays annotation-free (#2136).
  - a **dudect-style timing harness at `int/ct/`** measuring a branchless
    `#[oblivious]` reference against a deliberately-leaky control with Welch's
    t-test — the leaky control lands at |t| ≈ 989 against the reference's |t| < 1.5,
    a discrimination ratio in the thousands, and the driver self-tests that the
    assertion genuinely gates. Run it with `bash int/ct/ct.sh` (#1647).

  **Known open holes — the guarantee is incomplete:** `$fields` reflection
  projection inside a generic erases a secret field's secrecy and discloses the
  secret (#2168, proven, security-blocking); secret integer `==`/`!=` compiles a
  timing branch on no-flag targets (#2158); `#[oblivious]` functions compiled to
  SPIR-V bypass the validator entirely (#2159); deep secrecy placement
  over-rejects differing-shape aggregates that lack field offsets (#2167). The
  validator covers the lowered MIR and trusts isel, legalization, regalloc, and
  encode to be timing-preserving; validation of emitted machine code is future
  work. A proof is always relative to a leakage model, and this one has not been
  audited.
- codegen: **MIR-level loop rotation** — a top-tested loop becomes a guarded
  bottom-tested one, so the steady-state body carries a single taken branch (the
  back edge) instead of two. On a branch-throughput-bound counting loop this
  roughly doubles throughput: 1.774s → 0.888s best-of-5 on x86-64 release
  (#1937).
- codegen: **branches to the fallthrough block are elided** — across the
  compiler's own self-build corpus, jump-to-next-instruction sequences fall from
  66,975 to ~10 (the residual are jumps over degenerate zero-byte blocks), and
  `.text` shrinks by exactly the eliminated x64 `rel32` bytes (#1936).
- inline: **bounded self-recursion peeling** — a directly self-recursive function
  is peeled K levels from a pristine id-stable snapshot, so the peel stays a
  uniform K deep with the residual tail calling back into the real function. On
  `fib`: retired instructions 2.72B → 1.87B (−31%), wall time 305ms → 201ms
  (1.51x) (#1941).
- regalloc: **loop-carried phi copies coalesce** — admitted only when the source
  dies at the copy, both sit in one block, and the destination is unread in the
  window. The xorshift loop tail drops 11 → 8 instructions; across the self-host
  corpus (196 modules, ~1.98M instructions) 7,386 instructions disappear, 7,378
  of them `mov`s (#1938).
- build: **executables link from in-memory codegen images** on ELF and Mach-O
  (and, since the COFF fix below, on COFF) instead of re-parsing the `.o` files
  the compiler wrote moments earlier. Gated on a declared per-format
  `OfVTable.links_from_image` capability; only genuinely-on-disk inputs (libc,
  `-l`/`-L`, archives, shared objects) are still parsed. Linked output is
  byte-identical on every target (#1828).
- of: **Mach-O `-g` emits real DWARF** — `SK_DEBUG` sections no longer collapse
  into one `__DWARF,__debug` blob but become individual `section_64`s spelled in
  Mach-O form (`.debug_info` → `__debug_info`), with the parser reversing the
  spelling so the linker's name-keyed debug merge and `.debug_str` dedup see
  canonical names. The in-binary `__DWARF` segment is framed below the code
  signature so the ad-hoc signature's `code_limit` covers it.
  `llvm-dwarfdump --verify` reports no errors on both darwin executables
  (#1701, #1702).
- build: **`-g` codegen runs in parallel** — the DWARF producer builds debug
  types into a private per-worker `IrTypeTable` used purely as a layout oracle,
  removing the shared-session-allocator race that forced `-g` builds serial.
  Output is byte-identical at `--jobs 1` vs `--jobs 8` (all 196 release objects,
  `.debug_*` included), `.text` stays byte-identical with and without `-g`, and
  the `-g` self-build goes 21.4s → 7.5s (~2.9x) at 8 jobs (#2101).

### Fixed
- of: **`SK_RELRO` survives the Mach-O and COFF object round-trip.** Both writers
  collapsed RELRO into `SK_RODATA` and never recovered it on parse, so a module's
  in-memory image was not link-equivalent to its own `.o`: the reparse merged one
  read-only section where the image had two, shifting every subsequent vaddr and
  cascading into all address-bearing bytes. Mach-O now emits RELRO to
  `__DATA_CONST,__const` and recovers it from the segment name; COFF recovers it
  from a read-only `.data.rel.ro`. Relocation addends were never the cause — they
  already round-tripped exactly. ELF untouched (#1865).
- coff: **per-function section split drops weak-body duplication.** The
  defined-weak COMDAT carrier kept the weak body in the original `.text` as well,
  so every `.o` shipped every weak body twice. Emit now tiles each source section
  with non-weak spans plus one carrier per weak body and no retained original,
  remapping every symbol and relocation. Cross-building the compiler to
  `windows-x86_64`, `.text` VirtualSize drops 7,629,330 → 6,224,082 bytes
  (−1.34 MB), and the `.o` becomes link-equivalent to the in-memory image
  (#2125).
- resolve: **the `:^` secret-strip cast binds its operand in a full build** — it
  resolved in isolation but not through the whole-project path, so declassifying
  a secret failed to compile end-to-end (#2138).
- sema: **four secret-disclosure paths closed.** A secret passed to a variadic
  pack is rejected, including a deep (aggregate-wrapped) secret and one reached
  through a lazily-materialized generic-instance field (#2162); reinterpret
  placement fails closed by default and the function-type secrecy launder is shut
  over the whole kind space (#2165); and generic secrecy is re-validated per
  instantiation, so `cmp_branch[^u32]` is rejected with the same diagnostic as
  its concrete twin despite monomorphization collapsing it onto a public sibling
  — a proven false-negative that shipped with the taint foundation (#2157).
- codegen: **an unencodable inline-asm mnemonic renders a located diagnostic**
  at the statement's `path:line:col` instead of a blank crash, and worker error
  messages are re-homed before pool teardown so they survive to be printed
  (#2153).
- codegen: **inline asm is rejected inside an `#[oblivious]` function** — a type
  system cannot check an `asm` block, so it cannot be trusted inside a
  constant-time boundary (#1648).

### Changed
- sema: **aggregate-value `==` / `!=` is rejected** with a teaching diagnostic
  rather than silently comparing representations. Scalar and address comparisons
  are unaffected; the rejection extends through generic instances (#2127).
- abi: the SysV vector-count register (AL) is staged **only for variadic calls**,
  not on every call through a function pointer (#1939).

## [3.6.1] - 2026-07-12

The build-speed and interop release. Parallel codegen takes the compiler
self-build from 25.2s to 11.7s on 16 cores with byte-identical output, win64
C interop for vectors conforms at `ext` boundaries, the inliner finally sees
generic-instance bodies, and macOS support consolidates on Apple Silicon.
Built with mach 3.5.1.

(v3.6.0 was tagged but never published: its CD run caught the parallel
compiler's worker threads crashing under Rosetta 2 on the x86_64-darwin lane,
which led to the platform ruling below — the full ledger is #2104. This
release supersedes the tag; the payload is otherwise identical.)

### Removed
- **the x86_64-darwin release artifact.** Intel Mac hardware is EOL and its CI
  substrate is gone: Rosetta 2 cannot host mach's raw `bsdthread_create`
  worker threads (the kernel entry bypasses Rosetta's per-thread
  translation-context init — proven by core backtrace), and native Intel
  runners no longer allocate. The `x86_64-darwin` target triple remains a
  buildable, unvalidated cross-target; `aarch64-darwin` is the supported macOS
  platform, now validated on macos-15 (#2104, #2105). The darwin thread entry
  additionally gained the x86_64 stack-alignment trampoline in mach-std
  (briar-systems/mach-std#377), a standalone ABI hardening found during the
  investigation.

### Added
- driver: **parallel per-module codegen** — codegen runs across a worker pool
  (`--jobs <n>`, default host CPUs), with output byte-identical to the serial
  build at every core count (proven through the self-host fixpoint): codegen
  17.7s → 3.3s, whole release self-build 2.15x on 16 cores. `-g` builds keep
  the serial codegen path for now (#2101); parallel lowering is the next phase
  (#2100) (#1826, #2099).
- abi: **win64 vector arguments marshal to the Microsoft x64 convention at
  `ext` boundaries** — a call to a declared `ext` function passes each 128-bit
  vector by reference (a 16-byte-aligned caller temp), varargs included;
  returns already conformed (XMM0). Internal calls keep mach's XMM convention
  everywhere, byte-identical on every target. A call through a function
  pointer carries no `ext` fact yet and does not marshal (#2058, #2087).
- manifest: **step template variables `{target.isa}` / `{target.os}` /
  `{target.abi}`** join the closed expansion set, and every step process
  receives `MACH_TARGET_ISA` / `MACH_TARGET_OS` / `MACH_TARGET_ABI` in its
  environment — closes RFC #1964 (#2098).

### Fixed
- sema: **an imported `pub val` constant folds in type positions** —
  `var buf: [a.CAP]u8;` with a cross-module constant compiles exactly like its
  local equivalent; an imported `var` is still rejected (#2081, #2097).
- me: **generic-instance and forward-referenced function bodies are visible to
  the inliner** — materialising a definition reuses its forward extern entry
  in place instead of orphaning every captured call against a bodiless twin,
  so eligible instance calls inline (#2064, #2096).

## [3.5.1] - 2026-07-11

The emergency inliner-correctness patch: one silent miscompile, one fix,
nothing else. Built with mach 3.5.0.

### Fixed
- codegen: **the value-substitution primitive preserves the use-site operand
  type stamp.** When the inliner wired a call result to its return value,
  `replace_uses` substituted the value wholesale, clobbering the use-site
  stamp — so a deref-copy of an inlined callee's returned pointer
  (`var x: Rec = @small_same_module_fn();`) degraded from a record copy to an
  8-byte pointer-bits store: silent wrong values at `opt >= 1`, present in
  every release of the #2035 vintage through 3.5.0. The primitive now retypes
  per use slot, matching the batched-rewrite invariant, with every other
  wholesale substitution site audited clean; in-vitro tests pin both inliner
  return arms and a release-profile end-to-end regression case pins the
  observable defect (#2092, #2093).

## [3.5.0] - 2026-07-11

The data-imports and correctness release. `ext val` / `ext var` land as the
data analogue of `ext fun` — imported data resolves through the GOT on dynamic
targets — and the defect trail exposed by the vector library build-out is
closed: two aarch64 SIMD criticals, the riscv64 scalarized compare, and the
generic-instance signature gap behind the 1.0.0-era inliner miscompile's ABI
fragility. Built with mach 3.4.4.

### Added
- language: **`ext val` / `ext var` foreign data imports** — storage-less
  declarations mirroring `ext fun` (no initializer; the `symbol` and `library`
  decorators work as for functions). On a dynamic target the reference is
  GOT-indirect (ELF `R_*_GLOB_DAT`, eager-bound); a same-artifact cross-module
  reference keeps direct addressing. Data imports in a shared object are
  exec-only for now (loud error); the executed-`dlopen` bind is tracked at
  #1885. Seed note: `ext var` parses under the 3.4.4 seed, in-tree `ext val`
  needs this release as seed (#2026, #2079).
- codegen: **the always-on call-argument typing verifier** — every direct
  call's fixed arguments are checked against the callee's declared signature
  at build time, making the #2035 mis-typing class structurally unshippable;
  vector parameters accept the scalarized by-address form (#2063, #2080,
  #2086, #2088).
- diag: the emitted-IR printer renders extern-decl signatures and per-operand
  types (#2065, #2078).
- test: the riscv64 vectors int case — the first end-to-end rv64 vector
  build + runtime coverage (qemu leg); it caught #2077 and #2086 before it
  merged (#2075, #2076).

### Fixed
- codegen: **generic, comptime-value, and pack instance callee references
  carry their true signature** instead of a bare pointer, so a direct call
  classifies its ABI from the declared parameter types rather than per-operand
  stamps — the structural fix behind the #2035 miscompile class (#2063, #2080).
- codegen: **aarch64 same-bank vector bit-reinterpret (`:~`) materializes the
  register copy** — it previously selected a GP move that never wrote the
  vector destination: garbage lanes or SIGSEGV on every float/signed
  select-via-mask since v3.4.0 (#2082, #2083).
- codegen: **an aarch64 128-bit vector live across a call keeps its upper
  lanes** — AAPCS64 callee-saves only the low 64 bits of V8-V15, so the
  allocator now spills a vector around a call instead of parking it there;
  modeled as a per-ABI fact, win64's full-width XMM6-15 preservation untouched
  (#2085, #2089).
- codegen: **riscv64 scalarized signed i8/i16 vector ordering compares
  sign-extend their lanes** before the register-width compare — `-1 < 0` no
  longer evaluates false under scalarization (#2077, #2084).

## [3.4.4] - 2026-07-11

The vector compare/merge patch — two more shipped miscompiles caught by the
new runtime suite's first CI runs, plus the suite itself landing as permanent
coverage. Built with mach 3.4.3.

### Added
- test: the colocated runtime vector per-op suite — 36 self-checking blocks
  (every table operator on every shape with discriminating lane values, ABI
  round-trips, spill pressure) executing natively on the x86_64 and aarch64
  legs (#2038).

### Fixed
- codegen: **aarch64 float vector ordering compares** (`< <= > >=`) selected
  the unsigned integer byte compare instead of the float ordered compare —
  silent wrong masks on every float ordering since v3.4.0 (#2069).
- codegen: **a by-value vector returned through a control-flow merge carries
  all 16 bytes** — the phi-elimination copy was hard-coded to GP register
  width, truncating vector merges to the low 64 bits (#2070).

## [3.4.3] - 2026-07-11

The inliner correctness patch, fixing a long-lived silent miscompile the repo
owner hit in the field (mach-mqtt's `brokerd`). Built with mach 3.4.2.

### Fixed
- codegen: **the inliner preserves an operand's use-site type when substituting
  a callee parameter with the caller's actual argument.** A by-value aggregate
  argument is an address the frontend retypes to the aggregate; clobbering that
  stamp made the surviving call classify its ABI from a bare pointer, so an
  inlined call site passed the aggregate as a pointer while the callee read a
  by-value stack parameter — a wrong-address read that could crash or, worse,
  silently return foreign memory. Affected every release since 1.0.0 at
  `opt >= 1` for generic calls passing by-value aggregates through an inlined
  clone (#2035). A `--verify-ir` structural check and an opt-independent
  inliner unit test now guard the invariant. Follow-ups: #2063 (instance
  callees carry real signatures), #2064, #2065.

## [3.4.2] - 2026-07-11

The win64 vector patch: closes the known limitation documented in 3.4.1. Built
with mach 3.4.1.

### Fixed
- codegen: **win64 classifies 128-bit vectors** — arguments ride XMM registers
  (stack by value on exhaustion) and returns ride XMM0, instead of being
  mis-passed in a single 8-byte GP register. This is mach's internal convention,
  consistent across all four ABIs; it deliberately deviates from the Microsoft
  x64 `__m128` by-reference argument convention, so C interop with vector-typed
  `ext` functions on windows awaits the conformance ruling (#2058). The by-value
  round-trip regression test now runs on every target (#2055).

## [3.4.1] - 2026-07-11

The vector correctness patch. The `#2038` runtime suite's first run caught a
shipped v3.4.0 miscompile: a by-value 128-bit vector argument or return whose
value was not already register-resident was captured with a machine-word move,
silently truncating lanes 2-3. Fixed at the shared capture path (a 16-byte
`CLASS_FP` value now moves full-width on both SysV and AAPCS64); scalar codegen
is byte-identical. Debug info for vectors also lands. Built with mach 3.4.0.

**Known limitation:** win64 never classified vector arguments/returns (a
distinct, pre-existing gap first exercised by this patch's regression test) —
vector-by-value calls on x86_64-windows are mis-passed until #2055 lands; the
MS x64 convention (args by reference, returns in XMM0) is specified there.

### Added
- debuginfo: vector types emit `DW_TAG_array_type` + `DW_AT_GNU_vector` DIEs —
  gdb prints vector locals lane-by-lane on `-g` builds (#2018).

### Fixed
- codegen: **by-value vector argument/return capture is full-width** — the
  caller's return capture and the callee's parameter capture no longer truncate
  a non-coalesced vector register copy to 64 bits (#2053).
- debuginfo: a struct's vector member gets its true 16-byte layout in DWARF
  member offsets (the DWARF type bridge modeled vectors at pointer width;
  runtime layout was always correct) (#2051).

## [3.4.0] - 2026-07-11

The SIMD release. Ten 128-bit vector types (`f32x4 f64x2 i8x16 i16x8 i32x4
i64x2 u8x16 u16x8 u32x4 u64x2`) land as first-class primitives on the
portable-vector model: semantic types legal on **every** target, with lane-wise
operators, full-arity literals, comptime-bounds-checked lane access, and
comparisons that produce hardware-shaped unsigned mask vectors. x86_64 lowers
one instruction per operator on SSE2 and aarch64 on NEON; riscv64 builds the
same programs through a defined unrolled scalar expansion of each operator,
reported with a build-time note. What an incapable target does is the new
`[profile.X] simd` lever — `"scalarize"` (build with the expansion) or
`"require"` (hard error naming the offending operator). Built with mach 3.3.1.

**Manifest schema change:** `simd` is a **required** key on every declared
`[profile.X]` (`"scalarize" | "require"`), per the schema-evolution rule —
additions enter as required-everywhere fields with a coordinated sweep, never
optional-with-default. Every briar-systems repo was swept ahead of this release;
a third-party manifest declaring a profile must add the key (the 3.3.1 seed
already accepts it).

### Added
- language: **the ten seeded 128-bit vector types** — spelling
  `<u|i|f><width>x<count>`, single-`x` only; 16-byte size/align;
  arrays-of-vectors and pointers-to-vectors ordinary; full-arity literals;
  comptime-constant bounds-checked lane read/write; uninitialized locals
  default to all-zero lanes; no scalar↔vector casts; the honest lane-wise
  operator table (float `+ - * /`; integer `+ -`, `*` on 16-bit lanes;
  bitwise `& | ^ ~`; all six comparisons → same-shape unsigned mask; no
  vector `%`, integer `/`, or shifts) (#1965, #2013, #2030, #2043).
- codegen: **SSE2 (x86_64) and NEON (aarch64) vector backends** — one
  instruction per table operator, fixed defined sequences where the baseline
  lacks one; SysV SSE-class and AAPCS64 short-vector ABIs; 16-byte-aligned
  vector spills (#2014, #2015).
- codegen: **riscv64 defined unrolled scalarization** — lane-exact-identical
  results with no vector unit, memory-class ABI, and the one-shot build-time
  scalarization note (#2016).
- driver: **the `[profile.X] simd` lever** — `"scalarize"` | `"require"`,
  enforced at a single middle-end gate off the shared detection; the lever is
  always the consumer's (a dependency's value is inert — no ecosystem fork)
  (#2017).
- doc: language and manifest documentation for all of the above
  (types/operators/policy/manifest) (#2020).

### Changed
- test infra: the standalone `dbg/` debug-info harness folded into the int
  framework as the `debuginfo` binary-inspection case kind (dwarfdump
  `--verify` + `-g` byte-additivity, multi-TU, all three ELF ISAs); the
  whole-compiler `-g` additivity capstone now runs inline at release cut
  (#2039).

### Fixed
- codegen: the x86_64 encoder's memory-to-memory staging register is chosen
  bank-correctly for 16-byte moves (a hardwired GP scratch aliased a live XMM
  register under vector spill pressure) (#2034).

## [3.3.1] - 2026-07-10

The seed-gate patch for the SIMD program. The manifest parser now accepts and
validates the `simd` profile key (`"scalarize"` | `"require"`) without requiring
it — the staging step that lets the next compiler parse a swept manifest tree
before the required-everywhere flip lands with the SIMD gate. Alongside it,
`.debug_str` is string-merge deduplicated across modules, and the aarch64
shared-object path is verified end to end and carries its GOT relocation
foundation. Built with mach 3.3.0.

### Added
- manifest: **the `simd` profile key parses** — accepted and value-validated
  (`"scalarize"` | `"require"`) on a declared `[profile.X]`, not yet required;
  the required-everywhere flip ships with the SIMD gate (#1965, #2013, #2027).
- link: **aarch64 GOT relocation foundation** — `RK_GOT_PAGE21`/`RK_GOT_LO12`
  mapped to `R_AARCH64_ADR_GOT_PAGE`/`R_AARCH64_LD64_GOT_LO12_NC`, with a
  unit-tested GOT-indirect encode primitive, dormant pending the imported-data
  ruling (RFC #2026); aarch64 `kind = "shared"` output verified end to end —
  PIC-clean internal references, `R_AARCH64_RELATIVE` dynamic relocations, and
  the release/`-g` byte rules (#1980, #2022, #2023).

### Fixed
- debuginfo: **`.debug_str` is string-merge deduplicated across modules** —
  406,117 → 166,072 bytes on the compiler itself, with a per-site
  content-equality guard that turns a wrong remap into a loud link error
  (#1708, #2025).

## [3.3.0] - 2026-07-10

The shared-objects and debugging-experience release. `kind = "shared"` artifacts
now link into real position-independent ELF shared objects — exporting
`.dynsym`/`.hash`, with a `DT_SONAME` taken from the output basename — `dlopen`-able
and consumable by another project through a `local` `[link.X]` entry. A release
image is program-headers-only; a `-g` image carries a full descriptive section
table, and `-g` stays byte-additive over the release image. And debugging under
optimization is materially better: local variables survive phi merges,
register-passed by-value aggregate parameters get honest frame locations, a
breakpoint on a function lands after its parameters are homed, anonymous and
generic-instance aggregates no longer emit empty type names, and `.debug_abbrev` is
deduplicated across modules — 44,968 bytes down to 345 on the compiler itself. Built
with mach 3.2.0.

### Added
- backend: **`kind = "shared"` artifacts link real ELF shared objects** —
  position-independent, exporting `.dynsym`/`.hash` with a `DT_SONAME` from the
  output basename, `dlopen`-able and consumable through a `local` `[link.X]` entry.
  A release image is program-headers-only; a `-g` image carries a full descriptive
  section table, and `-g` remains byte-additive over the release image (#1980,
  #2004).

### Fixed
- debuginfo: **local variables survive phi merges** in optimized `-g` builds,
  instead of losing their locations where control flow joins (#1904, #2005).
- debuginfo: **register-passed by-value aggregate parameters** get honest frame
  locations rather than register locations left stale after homing (#1954, #2006).
- debuginfo: **`break <fn>` lands after parameter homing** — a `prologue_end` row
  plus a `low_pc` anchor row put the breakpoint past the prologue (#2007, #2008).
- debuginfo: **anonymous and generic-instance aggregates omit `DW_AT_name`**
  instead of emitting an empty string (#1955, #2003).
- debuginfo: **`.debug_abbrev` is deduplicated across modules** — 44,968 → 345
  bytes on the compiler itself (#1708, #2009).

## [3.2.0] - 2026-07-10

The strictness release. A declared manifest table is now **total** — every field
is spelled or it is a parse error — so there are no silent defaults to memorize:
`[project]` is exactly `id`/`version`/`src`/`out`, a filter axis takes a canonical
`os`/`isa`/`abi` value or `"*"` (a typo like `"windoze"` is rejected rather than
silently never matching), `[]` says "none" out loud, and the path template set
closes to `{project.out}`/`{target.name}`/`{profile.name}`. Totality is enforced on
the manifest being **built**; a **dependency's** manifest parses permissively, read
only for its export surface, so historical commit pins keep resolving and a project
never waits on its dependencies to migrate. `static` artifacts now emit a real `ar`
archive with a symbol index at their declared `out`. The manifest and CLI
documentation are rewritten against the landed schema, and the pre-flag-day CLI
leftovers — `--release`, `--no-emit-ir`/`--no-emit-asm`, and the `[project].dep`
read — are gone. The thirteen first-party repositories were swept to the strict
shape in lockstep, so no in-house consumer breaks. Built with mach 3.1.0.

> **Breaking:** a root manifest that relied on lenient parsing must now be total —
> every field of every declared table spelled, canonical filter values, and only
> the closed template set. Dependency manifests are unaffected (they parse
> permissively for their export surface). Every first-party repository was
> converted by the ecosystem sweep (#1971, #1979).

### Added
- manifest: **`static` artifacts emit a real `ar` archive** with a symbol index at
  the declared `out`, the deliverable a consumer links as a `.a` (`shared` remains
  phase 2) (#1980, #1997).

### Changed
- manifest: **no-defaults totality on the root manifest** (the #1964 flag-day) — a
  declared table spells every field or it is a parse error; `[project]` is trimmed
  to `id`/`version`/`src`/`out`; filter axes take a canonical value or `"*"`; the
  template set closes to `{project.out}`/`{target.name}`/`{profile.name}`; and
  `emit_ir`/`emit_asm` become CLI-only (#1971, #1996).
- manifest: a **dependency's manifest parses permissively** — read only for its
  export surface (project id, `export = true` link entries, and the steps they
  demand) — so a dependency's own migration state never gates a consumer and
  historical commit pins keep resolving. Unknown keys are still rejected on both
  paths (#1971, #1996).
- doc: **`doc/manifest.md` and `doc/cli.md` rewritten** against the landed strict
  schema, and the `mach help` text corrected (#1977, #1998).
- ecosystem: the **thirteen first-party repositories** were migrated to the strict
  manifest shape in lockstep with the flag-day, so no in-house consumer breaks
  (#1979).

### Removed
- cli: **`--release`** (rejected with a `--profile release` hint), **`--no-emit-ir`
  / `--no-emit-asm`** (emission is CLI-only via `--emit-ir`/`--emit-asm`), and the
  **`[project].dep` read** (the store is the hardcoded `dep/` convention) — the
  pre-flag-day leftovers. `-O0`/`-O1`/`-O2` remain as per-invocation opt overrides
  (#1999, #2000).

## [3.1.0] - 2026-07-09

The release that makes the V2 build system work as designed. The `[step.X]`
engine is now demand-driven: a step runs only when a build needs it — a
selected, target-matching `local` link entry whose path matches the step's
`out`, an artifact's `need`, or another step's `need` — never automatically,
and a dependency's export steps run through a consumer so vendored-C libraries
finally build and link. Each step is cached by the content of its inputs and
its expanded command, so warm rebuilds skip unchanged work. `mach test` links
the union of every artifact's entries; link filters accept string and array
forms with `[]` meaning none and `""` a parse error; a duplicate dependency id
is a hard error that names the requirer chain. Project paths resolve by four
explicit rules with the path argument now **required** — a directory or a
config file, with no current-directory walk. The manifest parser matches the
RFC (optional `name`/`description`, `{project.out}`), and a pre-V2 `mach.lock`
is read transparently with its pin preserved. Built with mach 3.0.2.

### Added
- steps: **Demand-driven `[step.X]` engine** — steps run only when a link
  entry, artifact, or another step demands them (never automatically; cycles
  are an error), cached by a per-step content fingerprint (sorted inputs +
  content hashes + expanded `cmd`) so warm rebuilds skip unchanged steps.
  Dependency export steps execute from the dep checkout and home
  `{project.out}` into the consumer out tree. `in` accepts `*`/`**` globs
  (sorted, empty match errors); paths/`cmd` use the closed template set
  `{project.out}`/`{target.name}`/`{profile.name}` (#1970).
- manifest: `mach test` links the **union** of every artifact's referenced
  entries plus exported dependency entries, filtered to the native target
  (#1969).
- linking: **string-form link filters** — `os`/`isa`/`abi` accept a string or
  an array of strings — with up-front validation of every `local` link path
  (#1969, #1983).
- driver: a **duplicate dependency id** anywhere in the closure is a hard error
  naming the requirer chain (#1968, #1986).

### Changed
- driver: **project path resolution is four explicit rules and the path
  argument is required** — a directory or a config file, with no
  current-directory walk (behavior change from 3.0.x; `mach clean`'s path is
  likewise required) (#1974, #1985, #1992, #1993).
- manifest: link **filter presence semantics** — an explicit `[]` matches
  nothing and an empty `""` is a parse error — with cell-aware `local`-link
  validation (#1988, #1990).
- manifest: `[project].name` and `[project].description` are **optional**, and
  `{project.out}` resolves per the RFC (#1983).
- deps: a pre-V2 `mach.lock` `[deps.X]` section is read transparently as
  `[dep.X]` with its pin preserved; the repo lock re-pinned to a
  V2-compatible mach-std (#1975).

### Fixed
- driver: a dependency's `[step.X]` outputs are produced in the consumer out
  tree before the link, instead of failing with "cannot find link input"
  (#1970).
- doc: `mach doc` creates its output directories recursively (#1987, #1991).
- ci: the integration and debug-info fixtures were migrated to the V2 manifest
  schema, restoring a green matrix (#1976).

## [3.0.2] - 2026-07-07

Fixes transitive dependency resolution to resolve flat relative to the current root directory instead of nesting them.

### Fixed
- driver: Flat transitive dependency folder lookup.

## [3.0.1] - 2026-07-06

Updates the compiler project's self manifest (`mach.toml`) to the new V2 manifest format (`[artifact.mach]`).

### Changed
- manifest: Migrated self-manifest layout to comply with the V2 manifest spec.

## [3.0.0] - 2026-07-06

A major paradigm break and structural overhaul to v2 manifests. Overhauls parser, driver, and CLI commands to comply with the v2 spec: replaces `[bin.X]` and `[lib.X]` with `[artifact.X]`, adds `[link.X]` with target filtering, adds custom `[step.X]` support, removes `[project].module` and `[os.X]`, and replaces release/debug flags with the profile-selection parameter. This release retains the old-format `mach.toml` for bootstrapping.

### Added
- manifest: **V2 manifest layout spec parser** and target-cascading linker resolver.
- steps: Custom shell step topologies executed relative to package root.
- linking: Transitive cascading of local and system library link entries.
- CLI: `--profile <name>` parameter replacing `--release`/`--debug` switches.

## [2.15.0] - 2026-07-04

The debug-info release. `-g` produces full DWARF 5 on every ELF target
(x86_64, aarch64, riscv64): breakpoints by file:line, stepping, named and
typed frames, live parameter/local values with PC-ranged locations, inlined
frames with call sites, and composite types - structs, unions, arrays, and
typed pointers print their members in gdb. Debug info is strictly additive:
`-g` adds only `.debug_*` sections and never changes machine code, enforced
byte-for-byte in CI at both debug and release profiles. Also fixes a critical
comptime field-gate defect and the dep resolver's misleading unresolved-ref
error. Built with mach 2.14.1.

### Added

- debuginfo: **full DWARF 5 for ELF targets** under `-g` (or per-profile
  `debug = true`), format-agnostic producer behind the `DebugInfo` vtable
  seam. Source locations ride IR and MIR instructions from lowering through
  encoding; the encoder emits a PC/line row table with branch-relaxation
  re-homing (#1689, #1691, #1692, #1693, #1697).
- debuginfo: `.debug_line` line tables and compile-unit scaffolding;
  `DW_TAG_subprogram` and base-type DIEs with `.debug_str` interning
  (#1699, #1703).
- debuginfo: variable and parameter locations - `dbg.value`-style bindings
  survive the optimizer (RAUW, DCE, salvage; debug-only uses never keep a
  value alive), render as single-location expressions under the
  agree-or-omit stationary-home rule, PC-ranged `.debug_loclists` for
  re-bound variables, and computed constants (`DW_OP_stack_value`) for
  folded locals. A variable never shows a home it does not hold; unknown
  renders as absent, never garbage (#1695, #1696, #1704, #1705, #1706).
- debuginfo: inlined frames - `DW_TAG_inlined_subroutine` with abstract
  instances, `call_file`/`call_line`, exact multi-extent `.debug_rnglists`,
  nested instances under their parents, and inlined locals scoped to their
  instance. Backed by an inline-site identity channel threaded IR→MIR→encoder
  (#1707, #1924).
- debuginfo: composite types - struct/union/array/member/pointer DIEs with
  member offsets taken from the same IR layout codegen used; generic
  instances materialize concrete field tables; aggregate variables locate
  by reference (frame-homed print members; register-homed conservatively
  omit) (#1919).
- debuginfo: a dedicated CI lane (`dbg/`) verifying every PR on all three
  ELF ISAs at debug **and** release profiles: `llvm-dwarfdump --verify`,
  addr2line spot checks, byte-additivity of loadable segments, and
  falsifiable per-feature assertions (#1698).
- link: debug sections carry through all three object writers (ELF, Mach-O
  `__DWARF`, COFF `DISCARDABLE`) and merge into executables (#1694).
- link: unattributed dynamic imports are a hard error on two-level-namespace
  formats instead of a silent mis-link (#1800).
- driver: `mach init` scaffolds the target's native ABI via the OS vtable
  (#1837).

### Fixed

- codegen: `-g` no longer changes machine code - the compiler's own build
  is byte-identical with and without `-g` at both debug and release. Four
  independent causes fixed: the inliner's size gate counted debug-value
  instructions, mem2reg treated a debug-value alloca reference as an
  address escape, param homing counted a debug value as a real parameter
  use, and DWARF metadata perturbed layout via stream-resident markers
  (replaced by attached per-instruction records). Enforced by falsifiable
  CI byte-identity assertions at release (#1944, #1956, #1932).
- codegen: a zeroed source location could alias the entry module's first
  byte, misattributing a `.debug_line` row to an unrelated module -
  `FILE_NIL` is now 0 so zeroed memory is invalid by construction, and the
  x64 NEG/NOT expander stamps loc/inline-site on its expansion pieces
  (#1902).
- codegen: subprogram DIEs with no children use `DW_CHILDREN_no` leaf
  abbrevs - 60 dwarfdump warnings to zero (#1949).
- sema: a comptime `$if` gate reading a `$each` field descriptor
  (`f.name`/`f.type`/`f.offset`) defers to the unroll where the loop
  variable is bound, and sema installs the field resolvers, so only the
  live arm is type-checked - fixes bogus "no such field" errors and
  rejected `f.name` string comparisons in `$fields` loops (#1923).
- driver: an unresolvable git dependency ref now reports
  `fatal: invalid reference` instead of git's misleading pathspec error;
  slashed branch refs were already handled (#1890).
- ir: dbg-value salvage in batch erasure gates on debug-value presence
  instead of variable metadata, so a metadata-free debug value can never
  skip salvage and dangle past its dropped definition (#1958).

### Changed

- ir: `Function` construction is a single `function_new` constructor - new
  fields initialize in exactly one place (three `-g`-only segfaults this
  release traced to the old three-site pattern) (#1906).
- ir: batch instruction erasure (`erase_marked`) is the single free path
  with dbg-value salvage built in (#1690, #1895).

## [2.14.1] - 2026-07-04

Hotfix for two defects in 2.14.0.

### Fixed

- codegen: **critical** - a module-global aggregate passed by value lowered to
  its bare pointer-typed storage address, so the call ABI classified it as a
  scalar and passed the address instead of copying the record's bytes - garbage
  values in the callee, debug and release. Global aggregate rvalues now retype
  to the aggregate IR type, identical to locals (#1925).
- link/elf: `PT_GNU_RELRO` declares the actual `.data.rel.ro` extent instead of
  the image max-page-rounded size, so the header matches what the runtime maps
  and re-protects (#1885 follow-through; the startup-crash half shipped via
  mach-std).

## [2.14.0] - 2026-07-03

The incremental compilation back half and a hardening sweep. The full pipeline
now runs through the query engine (lowering, codegen, and link cache per
module), riscv64 becomes a self-hosting target with a byte-identical fixpoint
after a critical phi-width miscompile fix, and the RELRO program completes:
`.data.rel.ro` splits from read-only data, aarch64 images align to 64 KiB
max-page-size, and the mach-std runtime treats re-protection failure as fatal.
`mach check` is removed and `mach clean` added. Contains breaking CLI and
test-collection changes - see Breaking. Built with mach 2.13.0.

### Breaking

- cli: the `mach check` command is removed, including its `--format json`
  surface added in v2.13.0 — a parse-only check reports success on code that
  cannot build; use `mach build` (#1860).
- test: `mach test` collects tests from the whole `[project].src` tree instead
  of the entrypoint's import closure, so a `pub` module with no in-tree
  consumer keeps its tests; projects with previously-orphaned modules may
  collect more tests than before. Target-gated modules (a top-level comptime
  `$error` guard, or orphan modules depending on one) are excluded with a
  visible `skipped N target-gated modules` note (#1863, #1873).

### Added

- driver: **the incremental back half** - `Q_LOWER`, `Q_CODEGEN`, and `Q_LINK`
  are bound into the query engine. Lowering and codegen cache per module keyed
  on stable module identity; the link records a complete fingerprint (per-module
  images, content-hashed external inputs, output path, link-affecting flags,
  target/profile) and reports whether a re-link is needed. Cold builds are
  unchanged; warm sessions reuse every phase (#1618).
- driver: a reused cached phase replays the diagnostics it produced when
  computed, so warm-session rebuilds report the same errors and warnings as a
  cold build (#1586).
- driver: session source-overlay API - live (unsaved) buffer text shadows
  on-disk content as the query engine's source input, keyed by path; the
  byte-equality cutoff re-parses exactly the overlaid module (#1588).
- driver: a lowered-surface fingerprint firewall for `Q_LOWER` - an
  implementation-only edit to a dependency no longer re-lowers its importers;
  only material that can monomorphize into an importer (generic and
  comptime-template bodies, comptime values, type layouts, signatures)
  invalidates (#1859).
- link/elf: `.data.rel.ro` is a first-class section kind - reloc-bearing
  read-only globals split from `.rodata`, which is now mapped read-only from
  load under `--pie` instead of writable-then-reprotected; `PT_GNU_RELRO`
  covers exactly the relocated constants (#1844).
- link/elf: target-parameterized max page size - the writer's p_align, header
  reservation, and file-offset congruence come from the OS vtable's per-arch
  `page_size_for` (64 KiB on linux-aarch64, matching lld's max-page-size), so
  aarch64 images load on 16K/64K-page kernels; 4K-page targets are
  byte-identical (#1845).
- cli: `mach clean` - removes the output directory trees declared by the
  manifest's `out`/`obj`/`ir`/`asm` templates; idempotent, manifest-driven,
  no flags (#1830).
- infra: a riscv64 self-host smoke runs in CI - the cross-built riscv64
  compiler executes under qemu to compile a multi-block case, locking in
  self-host support (#1852; `self-host: true` int-case key).
- cli: `mach init` derives each scaffolded target's abi from the OS's
  self-declared native calling convention (`native_abi` on the OS vtable) and
  skips OSes with no composable tuple on the host - a riscv64 host scaffolds
  riscv64, not x86_64 (#1837).

### Fixed

- codegen: **critical** - out-of-SSA phi merge moves materialized immediate
  sources at full register width, defeating riscv64's width-4 sign-extension
  re-canonicalization; a negative i32 phi constant read positive in 64-bit
  signed compares, which miscompiled the compiler's own register allocator on
  riscv64. With the fix the riscv64-hosted compiler self-hosts with a
  byte-identical fixpoint (#1851).
- driver: test-mode `main`-neutralization no longer mutates query-owned IR in
  place; the test variant is cached under its own query key, so cached IR is
  immutable by construction (#1858).
- cli: `mach info` reports `riscv64` instead of `unknown` for the host
  architecture on riscv64 builds (#1853).

### Removed

- cli: the dead `pub fun build` wrapper in the build command (#1840).

## [2.13.0] - 2026-07-02

A follow-up hardening, cleanup, and tooling sweep over the 2.12.0 overhaul.
`--pie` images regain read-only hardening for their relocated constants
(`PT_GNU_RELRO`), the register allocator sheds redundant copies for a smaller
binary, `mach test --format json`, `mach check --format json`, and `mach info
targets` add machine-readable surfaces, diagnostics gain `= help:` lines and
secondary spans, and out-of-range integer literals now report their bounds.
Contains breaking CLI, manifest, and source-acceptance changes - see Breaking.
Built with mach 2.12.0.

### Breaking

- sema: an integer literal that overflows a signed destination is a compile
  error; it previously compiled and silently wrapped (#1804).
- driver: unknown flags are hard errors on every command; `-h` / `--help` are
  not flags (use `mach help <command>`); the `--` separator is honored only by
  `mach run` (#1810).
- cli: the `--color` and `--artifacts` flags are removed (#1784, #1829).
- target: incoherent tuples are rejected at composition - an object format that
  does not cover the ISA, an ABI that does not target it, or an OS that cannot
  load the format (`windows`+`elf`, or `raw` on any real OS - flat images are
  `os = "freestanding"`) (#1806).
- build: `-o` cannot be combined with `--all-targets` (#1831).

### Added

- link/elf: **`PT_GNU_RELRO` under `--pie`** - relocated constant pointers
  (vtables, `val` pointer globals) that live in read-only data are writable while
  the static-PIE image self-relocates at startup, then `mprotect`'d read-only
  before `main`; a write through a relocated constant now faults. The linker
  emits the page-rounded header over the single read-only reloc-bearing segment,
  and the mach-std runtime re-protects it after applying its `RELATIVE`
  relocations (#1778).
- test: **`mach test --format json`** - a versioned, machine-readable NDJSON
  event stream (`run_start` / `test` / `summary`, plus `case` under `--list`;
  `schema: 1`) for editors and CI, documented in `doc/tooling/test-json.md`. JSON
  goes to stdout and build diagnostics to stderr; strings are `ensure_ascii`
  escaped so the stream is byte-identical across platforms; labels are emitted
  verbatim; `test` events arrive in **completion order** (sort by `index` for
  declaration order) (#1792).
- check: **`mach check --format json`** - a versioned, machine-readable NDJSON
  diagnostic stream (a `diagnostic` object per diagnostic carrying severity,
  message, primary location, note, help, and the LSP-shaped related list, then a
  closing `summary`; `schema: 1`) for editors and CI, documented in
  `doc/tooling/check-json.md`. JSON goes to stdout with no human frames
  interleaved; positions are 1-based and spans half-open; it reuses the
  `mach.cli.json` emitter, which grew nested-object and array support to carry
  the model (#1815).
- diag: diagnostics gained a distinct **`= help:` line** and an optional
  **secondary span** - a duplicate definition now points at the prior binding in
  its own `--> file:line:col` frame labelled `previous definition here`, and
  did-you-mean suggestions moved from `= note:` to `= help:`. Both are structured
  fields on the shared location model, ready for the coming
  `mach check --format json` consumer (#1783).
- driver: **`mach info targets`** prints the supported `<os>-<isa>` target
  matrix, derived from per-vtable capability declarations (each object format's
  ISA relocation coverage and each ABI's ISA) rather than a curated list, so a
  new target appears by declaring its capability (#1806).

### Changed

- codegen: **regalloc copy hygiene** - a dead-def sweep and copy-source
  allocation hints in the linear-scan allocator, backed by tighter live-range
  extension, eliminate redundant register moves. On mach's own release build the
  executable shrinks ~-4.0% and redundant register-to-register self-moves drop
  -88% (#1801).
- target: **incoherent target tuples now fail at composition** - `select_of`
  enforces the joint object-format/ABI capability at selection, so a tuple whose
  object format does not cover the ISA's relocations (e.g. `windows`+`aarch64`,
  COFF being x86_64-only) or whose ABI does not match the ISA is rejected with a
  message naming the missing capability, instead of composing and failing deep in
  codegen or link (#1806).
- driver: **`mach init` scaffold target names** follow the `<os>-<isa>`
  convention (`linux-x86_64`, `windows-x86_64`, `darwin-x86_64` on the host isa),
  matching the root manifest's normalized naming. A fresh project now writes
  `out/linux-x86_64/…` rather than `out/linux/…` (#1832).
- cli: **JSON emission moved to `std.data.json`** - the streaming NDJSON emitter
  that backed `mach test --format json` and `mach check --format json` (the
  `mach.cli.json` module) now lives in mach-std, unified with the tree emitter
  behind one escape core. `src/cli/json.mach` is deleted and both consumers
  (`testing.mach`, `diagnostic.mach`) import `std.data.json`; the mach.lock
  mach-std bump carries the moved code. Both JSON streams are byte-identical
  before and after (mach-std#338).

### Removed

- cli: the orphaned **`--color` flag** and its `ColorMode` surface, dead since
  the ASCII-only diagnostic renderer (#1777) dropped the color argument -
  `--color` had parsed but no-opped (#1784).
- build/run/test: the inert **`--artifacts <dir>` flag** and its `Config`
  field - it parsed but no code ever read it, so it silently no-opped. The
  object-tree location is expressed by the manifest `obj` template
  (`out/{target}/{profile}/obj`), which expands per target/profile/artifact; a
  flat CLI override cannot and would collide every target's objects into one
  directory (#1829).

### Fixed

- driver: **`--emit-ir` dumps the final post-pipeline IR** - the dump moved from
  the lower loop to the codegen loop, beside `--emit-asm`, so the `.ir` reflects
  the optimized module the objects are built from - it now varies with `-O` and
  picks up test-mode `main` neutralization, instead of the naive pre-pipeline
  lowering (#1802).
- sema: **out-of-range integer literals report their bounds** - a literal that
  does not fit its destination now reports
  `literal <v> is out of range for <T> (<min>..<max>)` instead of a generic type
  mismatch whose cast note advised the truncating `value::Type`. A literal that
  overflowed a signed slot (e.g. `val mask: i64 = 0xFFFFFFFFFFFFFFFF;`) used to
  compile and silently wrap at runtime; it is now rejected, while `u64` slots
  keep their legitimate maximum (#1804).
- link/elf: **the ELF exec writers refuse a program-header table that overflows
  its reserved header page** - the PIE and dynamic writers extend the first
  `PT_LOAD` down exactly one page to cover the ELF header + program headers, which
  only maps segment 0 at its vaddr while the header block fits that page
  (`phdr_count <= 72`). Past that the image was silently unloadable; the writers now
  return a link error instead. Latent (real builds emit ~9 headers), owning the
  invariant before segment counts grow (#1814).
- build: **`mach build --all-targets -o <path>` is now rejected** - `-o` names a
  single artifact path, so combined with `--all-targets` every target linked to
  that one path and overwrote the previous, leaving only the last target's binary
  with no warning. The combination now errors (`-o cannot be combined with
  --all-targets`) at parse; single-target `-o` is unchanged (#1831).
- driver: **unknown flags are rejected instead of silently misparsing** - an
  unrecognized flag was never reported and hijacked positional resolution
  (`mach build --color always .` resolved `always` as the project path). Each
  command now marks the flags it consumes and rejects the first unmarked
  `-`-prefixed token before resolving positionals - `error: unknown flag '<flag>'
  for '<command>'`, exit `1`. `-h` / `--help` are not flags; use `mach help
  <command>`. The `--` end-of-flags separator is honored only by `mach run`, which
  forwards every post-`--` token to the executed program as its `argv`; on every
  other command `--` is itself rejected as an unknown flag (#1810).

## [2.12.0] - 2026-07-01

The terminal output & test-harness overhaul: framed source-snippet diagnostics,
a per-phase build readout, and `mach test` rebuilt around a single dispatcher
binary with live, parallel, deterministic reporting (epic #1788 - on mach's own
438-test suite, `mach test .` drops 44.9s -> 7.2s wall and 9.4 GB -> one 7.3 MB
artifact). Static-PIE self-relocation is now active under `--pie`. Contains
breaking CLI changes - see Breaking. Built with mach 2.11.0.

### Breaking

- build/test: the `--verbose` flag is gone; use `-v` / `-vv` (#1775).
- test: `--runner <cmd>` now launches `<cmd> <exe> <idx>` - the runner receives
  the dispatcher path and a test index instead of a per-test executable (#1789).
- test: the `tests` manifest template's `{name}` resolves to the product name
  (one dispatcher binary) rather than a per-test name (#1789).

### Added

- diag: a framed source-snippet renderer for driver diagnostics - each
  reported error/warning shows its source line in a frame with a caret span,
  file:line:col header, and severity-tagged message, replacing the one-line
  flush (#1777).
- test: a per-module roll-up readout for `mach test` - all-passing modules
  collapse to one line, failures expand with the child's captured stdout,
  `file:line`, and exit code or signal, and the run ends with a summary that
  re-lists the failures; a crashing test reports its signal and the run
  continues (#1776). Extended to a live, parallel readout later in this
  cycle (see the `Changed` entries).
- link: static-PIE self-relocation is active - under `--pie` the mach-std
  runtime relocates the image's absolute pointers at startup, covered by an
  int exec guard (#1727).
- build: `-v` prints a per-phase readout (load / resolve / sema / lower /
  optimize / codegen / link) with item counts and timing, closed by a
  `built <path>  N modules  <size>  in <time>` summary; `-vv` adds a
  per-module/file line under each phase with its own duration and a `(slow)`
  marker on the slowest item. Fixed-width ASCII on stderr, identical across
  platforms - timing via `chrono.monotonic`, durations via
  `chrono.format_duration`, columns via the `{:<N}`/`{:N}` format spec (#1775).

### Changed

- test: `mach test` runs tests **in parallel** - a sliding window of `--jobs`
  child processes (default: the CPUs available to the process; `--jobs 1`
  serializes), reaped with a blocking wait-any. Each child's stdout *and
  stderr* are captured to a per-test file under `log/` beside the dispatcher;
  a passing test's file is removed on reap, a failing test's stays (the
  expanded failure shows the first 64KB, a `full output:` pointer when
  truncated, and the exact `rerun: <exe> <idx>` command). Results render in
  collection order regardless of completion order, so the readout is
  deterministic (#1791).
- test: the `mach test` readout is **live** - each module's roll-up prints the
  moment its last test completes, and failures expand as they happen. Column
  widths are computed from the collected tests (clamped) instead of hard-coded,
  test labels print verbatim as declared (the old `<module>.`-prefix stripping
  is gone), durations right-align, and the closing summary reports the run's
  wall time. `-v` prints each test's line as it completes; `-vv` now also
  prints passing tests' captured output (it was a silent alias of `-v`);
  `mach test --help` documents both (#1790).
- test: `mach test` builds **one dispatcher executable** covering every
  collected test instead of one standalone executable per test - one link
  instead of N (on mach itself: 44.9s → 7.2s wall, 9.4 GB → 7.3 MB on disk).
  Each test still runs as its own process, spawned as `<exe> <idx>`. `--runner`
  now receives the executable path and the test index as its two arguments;
  `--filter` selects at run time, so the built executable is identical
  regardless of filter; the `tests` template's `{name}` resolves to the product
  name (falling back to the project id) rather than a per-test name (#1789).

### Removed

- build: the `--verbose` flag, replaced by `-v`/`-vv` (#1775).

### Fixed

- ci(int): the darwin-x86_64 integration leg never ran - it queued forever on
  starved `macos-13` runners and died at GitHub's 24h cap; routed to `macos-14`
  under Rosetta 2, mirroring CD (#1787).

## [2.11.0] - 2026-06-30

Position independence and multi-arch ELF dynamic linking: opt-in static-PIE
executable emission for linux, PLT/GOT writers for aarch64 and riscv64, plus
editor groundwork and a loud-error sweep over the backend's silent fallbacks.
Built with mach 2.10.0.

### Added

- link/elf: opt-in **static-PIE** (`ET_DYN`) linux executables via `--pie` /
  `$mach.build.pie` - `PT_PHDR` load-bias recovery, a synthesized `.rela.dyn`
  of `R_*_RELATIVE` base relocations, and `PT_DYNAMIC`; runtime self-relocation
  activates in the next release (#1727).
- of/elf: aarch64 and riscv64 **PLT/GOT dynamic-link writers** with byte-level
  encoding guards, completing dynamic linking across the shipped linux ISAs
  (#1741).
- editor: sema retains per-expression types on `SemaResult` for editor/LSP
  consumption (#1501).
- ci: an x86_64-darwin release lane via Rosetta 2 on `macos-14` - Intel
  runners are queue-starved (#1728); darwin integration legs run on merge to
  main rather than a schedule (#1765).
- int: structural (field) and freestanding (flat-loader) producers widen what
  the integration harness can assert (#1760).

### Fixed

- be: silent backend fallbacks now fail loudly, with the AAPCS64 edge rules
  documented where they were being papered over (#1745).

## [2.10.0] - 2026-06-29

Native arm64 macOS. mach now compiles, ad-hoc code-signs, and self-hosts
position-independent arm64 Darwin executables that run on Apple Silicon - the
first published Darwin release binary. Also a format-neutral base-relocation
foundation for position independence, project-scoped `mach test`, `mach run`
without a rebuild, a riscv64 ELF build-attributes section, and a parser
correction. No breaking changes.

### Added

- target: native **arm64 Darwin (Apple Silicon)**. mach emits position-independent
  Mach-O executables (`MH_PIE`, `LC_MAIN`, an `LC_DYLD_INFO` rebase stream, and an
  ad-hoc `CS_LINKER_SIGNED` code signature) that exec and self-host on Apple
  Silicon; CD publishes an `aarch64-darwin` archive (#1679, #1717, #1722). x86_64
  Darwin stays cross-compile-only (#1728).
- link: a format-neutral image base-relocation set - the linker collects every
  in-image absolute pointer once and each object format encodes it, the foundation
  for PIE/ASLR across targets (#1722).
- arm64: `cset` in the inline-asm assembler (#1714).
- target: a riscv64 `.riscv.attributes` ISA-string ELF section (#1673).
- run: `mach run` executes the already-built artifact without recompiling (#1482).
- test: `mach test` collects only the current project's tests by default; pass
  `--include-deps` to widen (#1556).

### Fixed

- macho: coalesce object sections by kind so modules with more than 255 sections
  link (Mach-O's `n_sect` is a single byte) (#1682).
- macho: map the mach header into `__TEXT` so the Apple Silicon kernel admits the
  signed image (#1717).
- parser: require a block body for `fin`; a bare `fin stmt;` was never intended to
  parse (#1548).

### Changed

- deps: mach-std v0.16.2 - the arm64 Darwin runtime (`LC_MAIN` entry, syscall layer).

## [2.9.0] - 2026-06-27

Darwin executables, the constant-time secret qualifier in the type checker, and
the riscv64 backend hardened against real code. macOS now has working dynamic
executables, completing both Darwin triples, and a sweep driven by compiling and
running real std under qemu closed every riscv64 codegen gap real programs hit.
No breaking changes.

### Added

- target: a macOS / Darwin OS substrate plus Mach-O dynamic executables (an
  `emit_dyn_exec` that writes `LC_LOAD_DYLINKER`, `LC_LOAD_DYLIB`, an
  `LC_DYLD_INFO_ONLY` bind stream, `LC_SYMTAB`/`LC_DYSYMTAB`, `LC_UNIXTHREAD`,
  and per-arch import stubs), completing the `x86_64-darwin` and `aarch64-darwin`
  cross-compile triples. Byte-verified static and dynamic for both (#1178).
- target: riscv64 RV64A atomic inline-asm mnemonics, `lr`/`sc`, the `amo*`
  family, the `.aq`/`.rl`/`.aqrl` ordering suffixes, and `pause`, so atomic
  read-modify-write can be expressed for the riscv64 std atomics and runtime
  (#1668).
- sema: constant-time secret-qualifier flow typing. The `^` qualifier carries a
  public-to-secret lattice (public coerces up, any secret operand taints the
  result), the type checker gates what a leakage model can observe (no secret
  branch condition, memory index, or variable-latency operand), `:^` is the only
  downgrade, and secret pointers are welded and non-launderable. Type-checking
  only, with codegen taint a later step (#1645, epic #1643).

### Fixed

- codegen(riscv64): long-branch relaxation. An out-of-range B-type conditional
  becomes an inverted guard plus a `jal`, and an out-of-range `jal` becomes an
  `auipc`+`jalr` trampoline, resolved by a per-function relaxation fixpoint.
  Large functions no longer fail to encode (#1666).
- codegen(riscv64): local frame slots no longer overlap the saved ra/s0 record,
  fixing a silent SIGSEGV for any function with an address-taken or spilled local
  (#1670).
- codegen(riscv64): 32-bit `and`/`or`/`xor` now encode full-register ops instead
  of nonexistent word-group instructions, fixing a SIGILL (#1672).

## [2.8.0] - 2026-06-26

The first working bare-metal build, plus a riscv64 codegen fix surfaced by the
new backend. The freestanding `raw` object format now has a real flat-image
build path, so an `os=freestanding, of=raw` target builds end to end.

### Added

- build: a flat-image build path for image-producing object formats. An object
  format declares through a `produces_image` predicate whether it round-trips
  through relocatable `.o` files, and an image format (the freestanding `raw`
  writer) now links straight from the in-memory codegen output, bypassing the
  per-module `.o` emit/parse round-trip. This is the last gap to a real
  `os=freestanding, of=raw` build (#1616).

### Fixed

- codegen: a riscv64 variable-amount shift with a constant value operand
  (`1 << node`) used as a call argument now materializes the constant into a
  register before the shift instead of failing to encode. The shift was the lone
  reg-reg ALU encoder not materializing an immediate operand (#1657).
- diag: the unknown-os diagnostic now lists `freestanding` among the expected
  values (#1617).

## [2.7.0] - 2026-06-26

First targets on the retargeting foundation. riscv64 lands end to end as the
register-machine validator (substrate authoring plus vtable hooks, no
shared-backend edits), Mach-O joins ELF and COFF as an object format, and the
constant-time work begins with the secret type qualifier in the front end.
Releases now ship optimized (opt=2) binaries. No breaking changes, and existing
x86_64 and aarch64 builds are unaffected.

### Added

- target: a full riscv64 (RV64) isa backend (machine model, instruction
  selection, encoder, relocations) and an lp64/lp64d ABI, composing the
  `riscv64-linux` cross-compile target. Byte-verified against llvm-mc and run to
  its exit code under qemu (#1172).
- target: a riscv64 inline-asm assembler so `asm riscv64 { ... }` blocks encode
  to RV64 bytes, including `ecall`. The cross lane now runs a qemu exit-code e2e
  (#1642).
- target: a Mach-O object format (writer, reader, static executable) for x86_64
  and arm64, keyed on the isa with no new shared backend hook. Cross-compile
  byte-verified for the darwin triples (#1176).
- frontend: the secret type qualifier `^` (`^u32`, `*^u8`, `[N]^u8`, `^MyRec`)
  and the `:^` strip-cast token. Lexer, parser, and grammar only, the
  de-risking first slice of the constant-time guarantees epic (#1643); no
  type-checking behavior yet (#1644).
- build: `[profile.debug]` and `[profile.release]` profiles with
  profile-segmented output paths, so debug and release builds no longer clobber
  each other. Releases build with `--profile release` (opt=2) gated by a
  self-host fixpoint, and a release-profile CI lane catches -O2 regressions on
  PRs (#1591, #1592).

### Changed

- link: the relocation and ELF-class seam is widened onto the substrate, so a
  new isa owns its reloc packing and object-format mapping rather than editing
  shared linker and ELF code (#1625, #1635).

### Fixed

- test: `mach test` bounds per-test link memory with a per-test scratch arena
  reset after every test. Memory was O(test count) through the session arena and
  tripped the windows runner ceiling at `coff: unwind table alloc failed` once
  the suite grew (#1653).
- codegen: riscv64 sub-word loads read the source width rather than the clamped
  width, fixing a sub-word load miscompile (#1639).
- codegen: `fp_class_index` finds the float bank by RegClass kind instead of
  assuming a >=128-bit float bank (#1624).
- docs: `doc/language/files.md` no longer misframes `main()` as compiler-known
  (#1631).

## [2.6.0] - 2026-06-26

Retargeting foundation. A compilation target is now a composition of named
substrates (isa, abi, os, object-format) carrying a by-value machine model, so a
new register-machine target plugs in as substrate modules plus vtable hooks with
no shared-backend edits. Adds the first bare-metal capability: a freestanding os
and a raw flat-image object format. No syntax changes, and existing x86_64 and
aarch64 builds are unaffected.

### Added

- target: a `freestanding` os substrate (no syscalls, no OS runtime, custom
  `_start`, image base 0) and a `raw` flat-image object-format writer that lays
  each segment at its virtual address and emits the bytes with no container,
  entered at the image base (#1613).
- target: object-format selection by name. An optional `of` key on a
  `[target.<name>]` table picks the object format explicitly (e.g. `of = "raw"`);
  omitting it derives the format from the os default, as before (#1615).
- target: a `MachineModel` record carrying the machine description (widths,
  register file and classes, addressing modes, frame model) as data, read by the
  shared backend stages (#1606).

### Changed

- target: targets compose by name through name-keyed substrate registries. The
  legacy os/arch/abi/of ids are derived from the resolved substrates rather than
  authored, and the central `canonical_*` switches are gone (#1609).
- codegen: lowering, register allocation, and frame layout read the widths, the
  register file, and the index/address width from the machine model instead of
  shared constants (#1603, #1607, #1608). Behavior-preserving for the existing
  targets.
- link: each isa owns its relocation packing through an `apply_reloc` vtable hook
  and declares its own ELF `e_machine`, replacing the `arch_id` switches in the
  linker (#1610, #1612).
- target: removed the dead `syscall_layer` os field and consolidated
  primitive-type classification behind a `prim_desc` table (#1604, #1601).

## [2.5.9] - 2026-06-24

Fixes a latent miscompile: a runtime array/pointer index narrower than the
machine word (e.g. a `u8`) was passed to the GEP at its source width, so the
back end scaled an index register carrying undefined high bits and computed a
wild address.

### Fixed

- lower: `lower_index_lvalue` widens a sub-word runtime GEP index to the
  machine-word index type (zext unsigned / sext signed) before `emit_gep`, so
  the back end scales a clean register. In-tree index sites cast (`::u32` /
  `::usize`) and masked it; an uncast sub-word index miscompiled (#1596). The
  64-bit widen lives in the target-agnostic lowering for now; #1598 tracks
  moving index normalization into the target-aware codegen.

## [2.5.8] - 2026-06-24

Incremental type-checking (#1164), completing the incremental front-end: parse,
name resolution, and now sema all run as memoized queries, so an edit re-checks
only the changed module plus dependents whose typed public surface moved.

### Added

- sema: `Q_SEMA` (owned-handle query keyed by StableModuleId) with a
  `Q_TYPED_EXPORTS` fingerprint firewall — an impl-only edit firewalls type
  dependents while a public-type change re-checks them. `Q_MODULE_NUMBER` gates
  re-check on a graph reshape that renumbers a module's nominal TypeIds.

### Fixed

- type: field tables (keyed by TypeId) are rebuilt per build via a field-table
  epoch, so a record's field-type change on a long-lived session no longer
  leaves a stale layout (latent; fresh-session builds were unaffected).

## [2.5.7] - 2026-06-23

Incremental name resolution (#1164). The front-end is now query-engine-driven
through resolve: an edit re-resolves only the changed module plus importers
whose public surface actually moved, instead of the whole closure.

### Added

- query: parsing and name resolution run as memoized queries (`Q_PARSE`,
  `Q_RESOLVE`) with owned pointer-graph handles; a `Q_EXPORTS` fingerprint of
  each module's resolved public surface is the early-cutoff firewall, so a
  private-body edit does not re-resolve importers while a public-signature or
  public comptime-const-value change does. Build-stable `StableModuleId`s key
  the cached results across rebuilds.

### Fixed

- parser: a function's `DeclId` is reserved before its body is parsed, so a body
  edit no longer shifts the function's id (which silently staled importers
  indexing it).
- driver: each module's `Q_EXPORTS` is refreshed in topological order during the
  resolve pass, so an importer is never validated against a stale dependency
  fingerprint.

## [2.5.6] - 2026-06-23

Incremental parse caching (first increment of #1164): unchanged modules are no
longer re-parsed across builds, so a one-file edit's rebuild re-lexes/re-parses
only the changed file instead of the whole reachable closure.

### Changed

- driver: parsed ASTs are cached in a session-owned `AstCache` keyed by
  `(FileId, source revision)` and reused across builds; `parse_module` skips
  tokenize+parse on a cache hit. `ModuleEntry` now borrows its AST from the
  cache (the cache is the sole owner; `dnit_project` no longer frees it), so the
  cache survives a project teardown and rebuild.
- source: `update` no longer bumps a file's revision when the new text is
  byte-identical to the old, so an unchanged file keeps its revision (and stays
  a cache hit) across rebuilds.

## [2.5.5] - 2026-06-23

`mach doc` now reads first-class documentation, so the compiler, the docstring
lint, and editor hover all share one doc source.

### Changed

- doc: `mach doc` sources documentation from each decl's `Decl.doc` span via
  `mach.lang.fe.doc` (walking the parsed AST, recursing into comptime branches)
  instead of re-scanning raw source text. `#[attr]` decorator lines no longer
  leak into rendered docs, and component whitespace is normalized. Content after
  `# ---` that is not a valid `name: desc` component is dropped, matching the
  lint and hover.

## [2.5.4] - 2026-06-23

First-class documentation. Doc-comment blocks are now captured on declarations
and validated by a docstring lint, laying the groundwork for editor hover and
`mach doc` to share one source of truth.

### Added

- fe: capture each declaration's doc-comment block as a span on `Decl`
  (attribute-aware — `#[...]` lines between the docstring and the decl are
  skipped), plus `fe/doc.mach`, an allocation-free doc-block parser exposing the
  summary and component lines with their name/description spans.
- fe: a `pub`-scoped docstring lint (`fe/doclint.mach`) that warns when a
  documented component names no real parameter/field/generic/`ret`
  (misspelled), is out of declaration order (judged over the documented subset,
  so partial docs are fine), or has an empty description. It does NOT require
  completeness — undocumented items are never flagged.

### Fixed

- fe: the doc-block parser no longer mistakes a wrapped prose continuation line
  beginning `word:` for a component head (continuation lines are indented past
  the `# name` column).

## [2.5.3] - 2026-06-23

Front-end performance and visibility. Bumps mach-std to 0.14.1, whose
linear-time `str_region_equals` removes the quadratic-parse stall that froze the
front-end of stdlib-heavy builds.

### Added

- build: `--verbose` now streams per-module `lex`/`parse`/`resolve` lines during
  the front-end, alongside the existing `sema`/`lower`/`codegen` stages (#1567).

### Changed

- resolve: hash-index the module scope for O(1) name lookups instead of a linear
  scan (#1565).
- driver: hoist the resolve dep-closure scratch out of the per-module loop,
  removing O(modules²) allocation during the resolve pass (#1565).
- deps: bump mach-std to 0.14.1 (linear `str_region_equals`).

## [2.5.2] - 2026-06-22

Patch — const-string global references now fold correctly.

### Fixed

- lower: a `str`/pointer-typed global initialized to a reference to a const-string
  `val` (`pub val B: str = A;`) emitted the string as raw inline bytes in the
  pointer slot instead of a pointer-to-rodata relocation. The global-init folder
  now routes any initializer that comptime-folds to a string through the rodata +
  relocation path, generalizing the v2.5.1 comptime-path fix (#1559).

## [2.5.1] - 2026-06-22

Patch — global initializers now fold comptime intrinsic paths (#1557).

### Fixed

- lower: a module-level `val`/`var` initialized to a comptime intrinsic path
  (`$project.version`, `$mach.*`) that folds to a string is now lowered to a
  pointer-to-rodata relocation instead of being mis-emitted as raw inline bytes,
  so a global like `pub val X: str = $project.version;` folds correctly. The
  global-init aggregate folder routes string-valued comptime paths through
  `comptime.eval`, mirroring expression-position folding (#1557).

## [2.5.0] - 2026-06-20

Minor — a breaking CLI change to project-root resolution (#1545) and a codegen
fix for field access on struct-typed `$each` pack elements (#1549). The project
commands now resolve the project root one way only: `build`, `run`, `test`, and
`doc` each take the project root as a required positional (`mach build .`); a
bare invocation with no path is a user error, collapsing the three redundant
resolution paths (bare-cwd default, positional, and `--cwd`) that had drifted
in.

### Changed

- cli: `build`, `run`, `test`, and `doc` now **require** an explicit project-path
  positional (`mach build <path>`). A bare invocation prints
  `error: missing project path; pass the project root (e.g. '.')` and exits `1`.
  `doc` previously took no positional; it now requires one like the others
  (#1545).

### Removed

- cli: the `--cwd <path>` flag. Pass the project root as the positional instead
  (`mach build .`) (#1545).

### Fixed

- lower: field access (`a.x`) or address-of (`?a`) on a struct-typed `$each` pack
  element fabricated an extern global named after the loop variable, failing at
  link with `undefined symbol`. `lower_ident_lvalue` now resolves a pack element
  to its expanded-parameter storage slot, mirroring the rvalue path (#1549).

## [2.4.1] - 2026-06-20

Patch — windows git dependency resolution (#1538) and a multi-target union-build
crash (#1540). The windows git path failed in two distinct ways, both now covered
by the `Windows (native)` CI lane, which resolves the vendored std with
`mach dep pull` instead of a manual clone.

### Fixed

- dep: `resolve_cmd` searched `PATH` with POSIX separators (`:` list, `/` path),
  so it never resolved an executable on windows — `PATH` is `;`-separated there
  and drive-letter prefixes (`C:\…`) embed a `:` that shattered every entry. it
  now selects the list/path separators by target os, so `git.exe` is found on
  windows as it is on linux. also fixes runner resolution in `mach run`/`mach test`
  (#1538).
- dep: git was spawned on windows with a reconstructed allowlist environment that
  omitted `SystemRoot`, so its winsock initialization failed with
  `getaddrinfo() thread failed to start` once git was found. the allowlist exists
  only for posix `execve` (which does not inherit and exposes no `environ`
  handle); on windows `CreateProcess` inherits the full parent environment
  natively, so git is now spawned with a nil child env there (#1538).
- driver: `walk_comptime_if_union` cached a `*ModuleEntry` (and AST-arena pointers
  into it) across a recursive load that can `reallocate` the `p.modules` array,
  so multi-target union builds spanning ≥3 OS/arch tuples dereferenced freed
  memory and crashed (SIGSEGV in tooling/LSP). the taken branches are now
  snapshotted before recursing, mirroring `walk_use_for_load` (#1540).

## [2.4.0] - 2026-06-19

Minor — Phase 2 (collapse) of the `#[attr]` decorator migration (#1526): `#[attr]` is now
the **only** decorator syntax; the backtick form is removed. Treated as pre-stable churn
rather than a breaking major — the backtick form shipped days ago (2.0.0) with ~0 external
adoption, and the change is purely surface-level (same Decorator AST, same codegen).
Byte-reproducible from the v2.3.0 seed; the vendored-std advance to mach-std 0.14.0 is
inert.

### Removed

- syntax: backtick decorators (`` `symbol(...)` ``, `` `library(...)` ``, `` `inline` ``,
  `` `align(N)` ``, `` `section(...)` ``). Use the `#[attr]` form (`#[symbol("...")]`,
  `#[inline]`, …) added in v2.3.0. A backtick at decorator position now reports a
  migration diagnostic — `backtick decorators were removed in v2.4.0; use #[name(...)]` —
  and recovers at the next declaration (#1535).

### Changed

- deps: the vendored mach-std advances to **v0.14.0** — the `#[attr]`-migrated standard
  library.

## [2.3.0] - 2026-06-19

Minor — Phase 1 of the `#[attr]` decorator migration (#1526): the parser now accepts
Rust-style `#[attr]` decorators **alongside** the existing backtick decorators. Purely
additive and backward-compatible — both surfaces produce the same declaration AST, and
the compiler's own source is unchanged (still backticks), so it stays byte-reproducible
from the v2.2.0 seed. The v2.4.0 collapse migrates all source to `#[attr]` and removes
the backtick form.

### Added

- syntax: `#[symbol("...")]`, `#[library("...")]`, `#[align(N)]`, `#[section("...")]`,
  `#[inline]` decorator forms. The lexer opens an attribute when `#` is *immediately*
  followed by `[` (otherwise `#` stays a line comment — a literal comment beginning
  `#[` must insert a space). `#[...]` and the backtick form attach identically; the
  decorator AST and sema/resolve/validate are unchanged (#1532).

## [2.2.0] - 2026-06-19

Minor — correctness and cross-arch coverage, hardening the compiler ahead of a manual
audit. This release changes how the compiler emits float comparisons (#1446), so it
**re-seeds** the self-host baseline: it is intentionally *not* byte-reproducible from the
2.1.0 seed (stage1≠stage2 by design) but converges to a byte-identical fixpoint
(stage2==stage3) on both x86_64 and aarch64.

### Added

- target/aarch64: AAPCS64 **HFA/HVA** classification — a homogeneous floating-point
  aggregate (1–4 members of the same FP type, counted recursively, including >16 bytes)
  is passed and returned in consecutive SIMD/FP registers (V0–V7), with all-or-memory
  spill when the run doesn't fit. Completes the aarch64 by-value float-aggregate ABI;
  x86_64 SysV and win64 emission are unchanged (#1174).

### Fixed

- codegen/x86_64: floating-point comparisons now follow **IEEE-754** for NaN, matching
  aarch64 — an unordered (NaN) operand yields false for `<`, `<=`, `>`, `>=`, `==` and
  true for `!=` (`<`/`<=` via operand-reversed `SETA`/`SETAE`; `==` as `SETE ∧ SETNP`;
  `!=` as `SETNE ∨ SETP`). Cross-arch NaN comparisons now agree (#1446).
- comptime: `$each f in $fields(T)` over a **generic** type parameter no longer errors at
  template sema — it defers to monomorphization (mirroring variadic packs), so reusable
  generic derive helpers (`debug[T]`, `equals[T]`, …) compile. A non-record instantiation
  is diagnosed at instantiation (#1523).
- ci/aarch64: the `Test corpus under qemu-aarch64` step is un-gated — `ut_manifest`
  gained the `[target.linux-arm64]` stanza so `target = "native"` resolves to the aarch64
  host under qemu (#1391) — and the Integration lane installs `qemu-user-static`, so the
  aarch64 integration suites (HFA register placement, `aarch64run`) **execute** under
  emulation in CI instead of skipping (#1464).

## [2.1.0] - 2026-06-19

Minor — comptime type-directed-dispatch ergonomics and multi-artifact tooling
graphs, surfaced while building the mach-std `{}` formatter and loading
multi-binary projects in mach-lsp.

### Added

- driver: the long-lived tooling union (`build_project_union`) now unions the
  import closure over **every declared artifact** (the full target × artifact
  matrix), not just one — a multi-artifact project (`[bin.*]` + `[lib.*]`) loads
  its whole module graph in tooling/LSP instead of erroring on artifact
  ambiguity. Single-artifact builds and the `mach build`/`mach run` ambiguity
  guard are unchanged (#1505).
- comptime: `$error("msg")` is now a real compile-time directive — it fails the
  build with its message when reached on a live path (an unconditional position
  or a selected `$if`/`$or` arm; a dead arm's `$error` never fires) and is valid
  in both declaration and statement scope. It was previously parsed as a silent
  no-op (#1511).

### Changed

- comptime/sema: a `$type_of`-comparison `$if`/`$or` chain now type-checks only
  the **selected** arm, pruning provably-dead arms at monomorphization.
  Type-directed dispatch over a concrete type no longer needs per-arm identity
  casts and is statically total (#1511).

## [2.0.1] - 2026-06-19

Patch — parser error-recovery and a grammar-doc fix surfaced while migrating the
mach ecosystem (blit, mach-glfw, mach-sieve, …) to 2.0.0.

### Fixed

- parser: a removed-syntax error at declaration scope — a comptime attribute
  setter (`$sym.attr = value;`) or a C-style `...` variadic parameter — now
  recovers at the **next** declaration instead of skipping it and reparsing its
  body at module scope, which sprayed a spurious "expected a declaration" for
  every non-`val` body statement. `sync_to_decl` no longer advances past a token
  that already begins a declaration; a regression suite (`tests/recovery`)
  guards both cases.

### Documentation

- grammar.md: removed the stale C-style `...` variadic **parameter** production
  (rejected since 2.0.0) — the comptime variadic pack `name: ...` is the only
  declaration form; function **pointer types** still carry `...` for FFI (#1518).

## [2.0.0] - 2026-06-19

**BREAKING.** The comptime collapse completes the v1.7 metaprogramming arc and is
the first new-only, post-migration release — hence the major version bump from
the 1.7.0 transition, which kept the legacy surfaces resolving for seed
compatibility. Code that still uses `$mach.target.*`, the top-level `$target.*`
root, `$<sym>.*` attribute setters, or C-style varargs must migrate (see Removed).
The self-host fixpoint holds — stage1==stage2==stage3 byte-identical on x86_64 and
aarch64 (the compiler binary shrinks as the legacy paths are deleted, but it
reproduces itself exactly).

### Removed

- comptime: the legacy `$mach.target.*` and top-level `$target.*` namespace
  spellings — build facts read through `$mach.build.*` and the declared target
  tuple through `$project.target.*` (#1480).
- comptime: the C-style varargs feature — the trailing `...` parameter marker,
  the `variadic` signature flag, `va_arg`/`va_start`/`va_end`, the `va_list`
  type, the OP_VA_* IR opcodes, and the per-ABI register-save callee prologue
  (superseded by comptime variadic packs in v1.7.0) (#1478).
- comptime: the `$<sym>.symbol` / `$<sym>.library` / `$main.symbol` attribute
  setters — superseded by `` `symbol(...)` `` / `` `library(...)` `` backtick
  decorators (#1476); a stray `=` after a comptime directive now reports a
  migration diagnostic (#1478).
- ci: the content-based seed-safety guard (#1486) — obsolete now that the seed is
  v1.7.0 and the vendored std legitimately uses `va:` / `$each` / `$mach.build.*`.
- abi: the vestigial VaModel register-save geometry left behind by the varargs
  removal — the 12 save-area fields, the per-ABI `va_save` helpers, and the
  never-emitted `MIR_VA_FP_SAVE` pseudo. The functional call-ABI facts (the SysV
  vector-count register and the win64 float-duplication) are retained (#1478).

### Changed

- deps: the vendored mach-std pin advances to v0.12.0 — the migrated, new-only
  std (comptime packs + `$mach.build.*`) (#1480, #1478).
- comptime: float-literal folding imports `std.math.bignum` from the vendored std
  instead of the temporary in-tree bignum port added for v1.7.0 seeding (#1483).

## [1.7.0] - 2026-06-19

Comptime rework and first-class variadics — the last big breaking change before
stability. The C-style `va_list` surface is gone, replaced by comptime variadic
packs that monomorphize per call; the `$` comptime channel gains first-class type
values; and per-declaration attribute directives move onto backtick decorators.
The compiler source uses no new syntax, so the self-host fixpoint converges
byte-identical on x86_64 and aarch64 — except that float-literal folding is now
correctly rounded, which intentionally changes the compiler's own float constants
relative to the v1.6.0 seed (this release re-seeds).

### Added

- comptime: first-class type values — `$type_of`, `$fields(T)`, field projection
  `v.[f]`, bounded `$each` expansion, and type `==` in `$if` (#1472, #1473).
- variadics: comptime variadic packs — a `va: ...` pack parameter consumed by
  `$each arg in va`, monomorphized per call-site type-list (no `any`, no runtime
  `va_list`); `va...` forward, `va.len` (#1474, #1475). aarch64 variadics work.
- decorators: per-declaration backtick decorators `` `symbol` ``/`` `library` ``/
  `` `inline` ``/`` `align` ``/`` `section` `` (codegen-only; `align`/`section`
  emit, including per-function section placement) (#1476).
- comptime: provenance-rooted namespaces — resolved `$mach.build.*`, fixed
  `$mach.{os,arch,abi,mode}.*` tag tables, and `$project.*` from the manifest
  (#1471). The legacy `$mach.target.*` spellings still resolve this release.
- comptime: correctly-rounded float-literal folding via exact bignum — large
  exponents no longer lose precision (e.g. `1.0e100`) (#1483).
- ci: a self-host fixpoint lane that byte-diffs seed→stage1 vs stage1→stage2 on
  PRs, catching uniform codegen changes the release `cmp` can't see (#1488).

### Changed

- deps: the vendored mach-std seed freeze is now single-source — `mach.lock` +
  `mach dep pull` with an immutable `commit/` pin, the redundant submodule
  removed, and a content-based seed-safety guard (#1486).

### Fixed

- dep: `mach dep pull` now finds `git.exe` on Windows (the lookup missed the
  `.exe` extension) (#1506).

## [1.6.0] - 2026-06-14

The aarch64-linux debut: mach now cross-compiles and self-hosts on 64-bit ARM
linux (AAPCS64) alongside x86_64 linux and windows. The compiler itself makes no
variadic calls, so the self-host fixpoint converges byte-identical on aarch64
under qemu exactly as it does natively on x86_64.

### Added

- target/aarch64: a complete aarch64-linux back end (#1431). The A64 fixed-width
  encoder emits 32-bit instruction words directly; instruction selection covers
  the scalar integer and floating-point paths; integer division and remainder
  lower to `sdiv`/`udiv` + `msub` with the defined divide-by-zero and
  signed-overflow trap semantics; and variable (runtime-count) shifts lower to
  the register-operand shift forms.
- target/aarch64: the AAPCS64 calling convention — argument and result
  classification across the general-purpose (x0–x7) and SIMD/FP (v0–v7) register
  banks, the x8 indirect-result register for large/`sret` returns, and
  natural-alignment of stack-passed arguments.
- target/aarch64: calls, relocations, and frames — `bl` calls and the
  `adrp`+`add`/`ldr` symbol-address idiom emitting the R_AARCH64_CALL26,
  ADR_PREL_PG_HI21, ADD_ABS_LO12_NC, and LDST\*_ABS_LO12_NC relocation kinds,
  with the leaf and non-leaf frame prologue/epilogue (`stp`/`ldp` of x29/x30).
- target/aarch64: inline-asm mnemonic support for the A64 instruction set, so the
  mach-std aarch64 runtime entry (`_start`) and OS layer assemble through the same
  per-architecture asm path as the x86_64 runtime.
- ci/release: the aarch64-linux release asset is enabled (`RELEASE_AARCH64`), with
  a qemu-aarch64 smoke-test that proves the cross-built aarch64 `mach` can both
  build and run a real project under emulation before it ships — mirroring the
  windows/wine compiler smoke. CI's aarch64 lane cross-builds mach to aarch64 and
  byte-verifies the emitted encodings; the runtime is exercised by that qemu smoke,
  the aarch64 self-host fixpoint, and the in-source test corpus run under qemu-aarch64
  (#1464).

### Fixed

- target/aarch64: f64 and f32 memory loads and stores selected the wrong register
  class — addressing a general-purpose register where a SIMD/FP register was
  required — so a float loaded from or stored to memory (a struct field, array
  element, or pointer dereference) now uses the SIMD `ldr`/`str` forms (#1459).
- parser: the bare statement keywords `cnt` / `brk` are disambiguated from
  identifiers via lookahead — they are keywords only in the bare `cnt;` / `brk;`
  statement form, so `cnt = expr;` now parses as an assignment instead of failing
  with the misleading "expected ';' after 'cnt'" (#1458). This was a prerequisite
  for aarch64: the aarch64 std runtime's inline asm uses the `brk` mnemonic
  (`asm aarch64 { brk 0 }`), which the pre-fix parser mis-parsed as the keyword.

### Known limitations

- aarch64-linux v1.6.0 ships without variadic formatting (`printf`/`format`/
  `vformat`): mach-std gates the variadic surface out of the aarch64 build, with
  the redesign deferred to v1.6.x as a cross-platform varargs effort. The
  compiler makes no variadic calls, so self-host is unaffected; only aarch64
  programs that call the variadic formatting helpers are impacted.

## [1.5.5] - 2026-06-14

Tooling-prep patch. Adds reload-friendly source handling so a long-lived session
(e.g. the language server) can rebuild its project graph on every save without
growing without bound, and completes the target-layer interner-elimination by
dropping the now-dead interner parameter from `register_all` and every target
registrar — the target vtables are now immutable singletons.

### Added

- driver/source: reload-friendly source handling for long-lived sessions. The
  session `SourceMap` now dedups by path (`source.load`): re-loading a path returns
  its existing `FileId` and swaps the text in place rather than appending, so a
  session that reloads its project graph on every save no longer grows without
  bound. `dnit_project` now also resets the session's per-build module registries
  (AST/sema/resolve/comptime/fqn and export/import maps), dropping the borrowed
  references the freed Project leaves behind so one Session is reusable across
  rebuilds. This is path-dedup + reclamation only; reusing untouched ASTs/resolve
  results across a rebuild (true incremental rebuild) is tracked separately in
  #1164 (#1389).

### Changed

- target: `register_all` and the target registrars no longer take an interner (or
  the vestigial allocator) parameter. The registrars set immutable `str` vtable
  fields and intern nothing, so the parameter had been dead since the OS-vtable
  interner-elimination — each registrar is now trimmed to exactly the registry it
  installs into, and `mach info` no longer builds a throwaway interner to call them.
  Behavior-preserving, verified by the byte-identical self-host fixpoint; completes
  the interner-elimination begun in #1402 (#1418).

## [1.5.4] - 2026-06-14

Stabilization + multi-target-prep release. Adds the multi-target union Project for
long-lived tooling (the language server now sees modules reachable only on a
non-default target), lands the post-windows compiler-stability audit fixes
(object-format parse-leak reclamation + truthful ELF symbol counts, the COFF REL32
addend convention, a distinct unknown-target-name diagnostic, and an arm64
register-id correction), and completes the OS-vtable interner-elimination — readying
the target layer for the v1.6 architectures.

### Added

- driver: `build_project_union` builds the union of every manifest target's import
  closure into one deduplicated Project, so long-lived multi-target tooling (e.g. the
  language server) sees modules reachable only on a non-default target. Each `$if`
  chain follows the first active branch of every declared target; the Project resolves
  under the default (native-resolved) target's tuple — the documented v1 default, "the
  default target's branches win" — and a module that does not fully resolve there
  records diagnostics without aborting the build (#1391).

### Changed

- target: the os/arch name↔id mapping is consolidated to one canonical table per
  dimension — `os.os_id_for`/`os.os_name_for` and `isa.arch_id_for`/`isa.arch_name_for`
  — replacing the copies that lived in `driver.mach` and `manifest.mach`. An
  unrecognized manifest `os`/`isa` name now reports a distinct "unknown target os/isa
  name '<name>' (expected: ...)" diagnostic instead of folding to `*_UNKNOWN` and being
  mis-reported as an unsupported pair (#1412).
- The `OsVTable` `entry_symbol`, `syscall_layer`, `libdir`, and `dynamic_linker`
  fields are immutable `str` constants set directly by the OS registrars, no longer
  `StrId` fields re-interned per session; the linker now interns these at the point
  of use (the entry-symbol lookup and the dynamic interpreter path), completing the
  interner-elimination from the OS vtable started in #1377. Behavior-preserving,
  verified by the byte-identical self-host fixpoint (#1402).
- target: the dead `IsaVTable.endianness` field is removed. It was set by the ISA
  registrars but read by nobody — the object-format writers hardcode little-endian —
  so the field documented a behavior that did not exist. The `ENDIAN_LITTLE`/
  `ENDIAN_BIG` enum is retained for the eventual big-endian abstraction, and the
  comments that claimed endianness was honored now state the little-endian
  assumption plainly (#1411).
- objfmt (COFF): the writer/reader resolve every relocation's target symbol through a
  name→index map built once per pass instead of a linear symbol-table scan per
  relocation, turning the two reloc passes from O(reloc × symbol) into O(reloc +
  symbol). Behavior-preserving (same indices resolved, same unresolved-symbol error),
  verified by the byte-identical self-host fixpoint (#1413).

### Fixed

- target (aarch64): `IsaVTable.fp_scratch_reg` for the (stub) arm64 backend is now
  the composite vector register id `regid_make(REG_CLASS_ID_XMM, 31)` instead of the
  raw bank index `31`, which would have read as a GP register. Dead today (the arm64
  backend has no encoder), corrected before it seeds the future backend (#1414).
- objfmt: the COFF and ELF object-file parsers allocate the section/symbol/relocation
  arrays up front but left each `ObjectImage` count at `0` until its populate loop
  finished, so an error return before or within those loops (a truncated or hostile
  object) leaked the arrays — `obj.dnit` frees nothing when the counts are `0`. Each
  count is now set to its populated size immediately after the array is allocated (the
  loops use local write cursors), so teardown reclaims the full arrays on any later
  parse error; the ELF symbol array is sized and counted to the populated count
  (excluding the reserved index-0 entry) so allocation, count, and entries all agree.
  Emitted output is unchanged (#1410).
- objfmt (COFF): REL32 relocations are next-byte-relative (`S + A − (P+4)`), but the
  abstract addend uses ELF's field-relative convention (`S + A − P`), so the writer's
  on-wire field and the reader's recovered addend were off by 4 — a foreign
  (MSVC/clang/GAS) COFF read by mach landed calls 4 bytes past target, and mach's
  emitted `.obj` was off by −4 under link.exe/lld. The writer now folds `A_coff =
  A_elf + 4` and the reader recovers `A_elf = A_coff − 4` for REL32 only; ABS64
  (ADDR64) and ADDR32NB are unaffected. A mach-emitted `.obj`'s REL32 wire field
  changes (that is the fix — a `call`'s field is now 0, the COFF convention), but a
  mach→mach round-trip recovers the same abstract addend and links to the same final
  binary; only foreign-COFF interop behavior changes (#1409).

## [1.5.3] - 2026-06-13

Correctness patch for two silent defects in shipped v1.5.2: a relocation
patch-site miscompute that corrupted out-of-`imm32` constant stores to globals,
and an extreme float-literal exponent that hung the compiler.

### Fixed

- codegen (x86-64): an 8-byte store of an immediate outside signed-`imm32` range to
  a global is legalized into `MOVABS r11, imm64` + a register store, but the PC32
  relocation was patched at the pre-legalization offset — landing 4 bytes early,
  corrupting the encoding and leaving the store pointed at `rip+0`. The patch site
  now tracks the legalized `disp32` (the same fix covers the ALU memory-destination
  and inline-asm `mov [sym], imm64` paths). No diagnostic was emitted; ordinary code
  storing a large constant to a global silently miscompiled (#1407).
- comptime: a float literal with an extreme exponent (e.g. `1.0e2000000000`) hung the
  compiler in the unbounded decimal-scale loop and could silently fold to its mantissa
  on i64 exponent overflow. The exponent accumulator is now clamped past the point
  f64 saturates, so such literals fold to `inf`/`0.0` instead (#1408).

## [1.5.2] - 2026-06-13

Maintenance patch: path dependencies materialize through the standard library
instead of host `ln`/`rm`, the target vtables become immutable `str`-named
singletons, and the windows CI gains a trailing-import-descriptor regression
guard.

### Fixed

- Path dependencies materialize via the std filesystem primitives (`fs.symlink`,
  `fs.remove_all`) instead of shelling to `ln -s` / `rm -rf`, so they no longer
  require host `ln`/`rm` — fixing path-dependency materialization on native
  Windows, where `ln` is not on `PATH`. The `git` transport is unchanged (#1392).

### Changed

- The OF/ISA/OS/ABI vtable `name` and register-class names are immutable `str`
  constants set directly by the registrars, no longer `StrId` fields re-interned
  per session; the dead `OfVTable.file_extension` is removed. Behavior-preserving,
  verified by the byte-identical self-host fixpoint (#1377; the remaining
  interner-elimination is tracked in #1402).
- CI: a `threadsync` wine integration test guards the trailing PE
  import-descriptor call-thunk against regression (#1388), and the win64 wine
  tests are bounded with a `timeout` so a faulting binary fails fast instead of
  hanging the lane (#1399, #1404).

## [1.5.1] - 2026-06-13

Native Windows lane: CI now builds `mach.exe` and runs the in-source test suite
on real Windows, not just the wine cross-compile path. Two codegen fixes complete
the windows backend end to end — per-page stack probing for frames over a page,
and per-descriptor PE import call-thunks — and the vendored standard library is
updated to its windows-complete release. The native lane passes 468/468.

### Fixed

- Windows function prologues now probe the stack one page at a time for frames
  larger than a page, instead of a bare `sub rsp, N`. Windows commits the stack
  one guard page at a time, so a single large subtraction skipped the guard page
  and the first write near the bottom of the frame faulted on reserved memory
  (`STATUS_ACCESS_VIOLATION`); Linux and wine auto-grow the stack on any in-range
  fault and so never surfaced it. The encoder now emits the inline `__chkstk`
  page-walk (mach links no runtime) when the target OS commits incrementally — a
  new `OsVTable.stack_probe` flag (true on Windows, false on Linux/Darwin) gated
  by the OS `page_size`. This was the root cause of the native-Windows exec
  failures in briar-systems/mach-std#262 (a 32 KiB `spawn_redirected` cmdline frame)
  (#1395).
- PE import call-thunks for the **last** import descriptor jumped through the
  previous descriptor's null IAT slot (a `jmp 0` access violation on the first
  call). `pe_iat_slot_rva` never advanced its dependency index, so it re-scanned
  only the first descriptor when mapping an import ordinal to its IAT slot — the
  trailing descriptor's stubs landed short of its `FirstThunk`. Reordering the
  `libs` list moved the breakage to whichever DLL was last. Now every import's
  thunk targets its own descriptor's slot, so the trailing descriptor's calls
  (e.g. advapi32's `SystemFunction036`) dispatch correctly (#1388).

## [1.5.0] - 2026-06-12

Inline-asm & foundations: carry-flag mnemonics and numeric local labels in x64
inline assembly, per-symbol DLL attribution for windows imports, the first PE
output the native Windows loader accepts, float `%` correctness, `nil`
coercion to function types, materialized `path` dependencies, declared
foreign-target runners, and session-owned target registries under the hood.

### Added

- `mach test` and `mach run` accept `--runner <cmd>`: every child exec becomes
  `<cmd> <binary> <args...>`, the declared host-side launcher for
  foreign-target artifacts (e.g. `--target windows --runner wine`). The value
  is a single command name or path (no shell-style word splitting), resolved
  on `PATH`. Absent the flag, binaries are exec'd directly and a launch
  failure is reported as a failure — no auto-detection (#1345).
- One-line install scripts: `install.sh` (Linux) and `install.ps1` (Windows),
  shipped in the repo and as release assets. They resolve the latest tag from
  the `releases/latest` redirect, download the versioned archive for the host,
  verify it against `SHA256SUMS`, and install to `~/.local/bin`
  (`%LOCALAPPDATA%\mach\bin` on Windows); `MACH_VERSION` and
  `MACH_INSTALL_DIR` override the release and destination (#1352).
- Releases now ship versioned archives — `mach-<version>-x86_64-linux.tar.gz`
  and `mach-<version>-x86_64-windows.zip`, each containing the binary and
  LICENSE — alongside the existing assets, with `SHA256SUMS` covering the
  full set (#1352).
- x64 inline assembly accepts the carry-flag mnemonics `jc` / `jnc` (and the
  `jb` / `jae` / `jnb` aliases) and `setc` (and the `setb` / `setae` / `setnb`
  aliases), reusing the existing conditional-branch and SETcc encoders. Previously
  only `je` / `jz` / `jne` / `jnz` were recognized, forcing carry-flag handling
  through `.byte` escape hatches (#1359).
- x64 inline assembly accepts NASM-style numeric local labels: a `<digits>:`
  statement defines a block-local label and `<digits>f` / `<digits>b` branch
  targets resolve to a rel32 within the function (no relocation). Every branch
  mnemonic takes a symbol or a local-label target; a backward reference binds to
  the nearest preceding definition and a forward reference to the nearest
  following one, redefinition of a number is allowed, and an unresolved or
  malformed reference is a hard compile error. This unblocks block-local forward
  branches such as the `jc 1f` / `1:` shape in std's darwin syscall wrappers
  (#1365).
- `$<sym>.library = "<dll>"` pins an `ext` import to a specific dependency DLL,
  giving the PE (Windows) import directory per-symbol attribution. Imports were
  previously all forced onto the first dependency (kernel32.dll), so extra DLLs
  in `[target.*].libs` emitted only empty descriptors; an attributed import now
  lands under its named library, an unattributed one still binds to the first,
  and pinning to a library absent from the link's dependencies is a hard link
  error rather than a silent fallback. Composes with `.symbol` — the rename sets
  the imported name, `.library` the DLL it is imported from (#1382).

### Fixed

- Float `%` now evaluates to the truncated (C `fmod`) remainder
  `a - trunc(a / b) * b`, whose result takes the dividend's sign
  (`5.5 % 3.0 == 2.5`, `-5.5 % 3.0 == -2.5`). The operator had no float lowering:
  the runtime path fell through to the integer IDIV/DIV opcodes, running an
  integer divide over the raw IEEE-754 bit patterns (a passthrough-below-divisor,
  near-zero-above shape), and the comptime fold rejected it as non-constant. Both
  now synthesize the remainder from the existing float divide / truncating
  conversion / multiply / subtract primitives, exact for `|a / b| < 2^63` (#1378).
- `nil` coerces to function types, so a fun-typed binding can be explicitly
  nil-initialised, not only default-initialised. Previously `var q: fun(u32) =
  nil` was rejected with `type mismatch: expected fun(u32), found *u8` and the
  cast spelling `var r: F = nil::F` failed lowering with `global initialiser
  must be a constant expression`, even though a fun-typed value already compares
  `== nil` and `nil::F` was accepted in argument position. nil now coerces to
  any pointer-like target — `ptr`, `*T`, or `fun(...)` — uniformly across
  globals, locals, record fields, array elements, arguments, and return slots,
  and a nil global initialiser (bare or written through pointer casts) folds to
  the null constant. nil into a non-pointer slot remains a type error (#1369).
- `mach dep pull` now materialises a `path` dependency at `<dep>/<alias>/` as a
  relative symlink to the resolved source instead of silently doing nothing —
  previously it printed "mach.lock up to date", exited 0, and never created the
  dep directory, so any later build failed to resolve the dep's modules. The
  `path` is resolved relative to the requiring manifest's directory; a stale link
  is replaced and an already-correct one left in place (idempotent), while a
  missing directory, a directory without a `mach.toml`, or a vendor location
  occupied by a real directory is a hard error. A path dep carries no lock entry —
  its manifest `path` is the record (#1370).
- Sema reports a teaching diagnostic for every symbol kind that can never be a
  value reaching value position — a record, union, or `def` type name (local
  or imported, bare or `alias.member`), a generic type parameter, and a member
  access on an expression with no value (a call with no return type) — instead
  of silently poisoning and surfacing link `undefined symbol` or span-less
  lowering errors; completes the #1343 silent-poison audit (#1348).
- The PE emitter no longer produces executables the native Windows loader
  rejects with `ERROR_BAD_EXE_FORMAT`. The image base reserved a full 64 KiB
  below the first segment, placing the first section at RVA `0x10000` while the
  headers spanned one page — a 15-page unmapped gap the loader refuses (wine
  tolerated it). ImageBase now sits exactly one header span below the first
  segment, so the first section maps immediately after the headers with no gap,
  matching the layout MSVC emits. Every `mach`-built Windows binary, including
  the published `mach.exe`, now launches natively (#1374).
- A `$<sym>.symbol` rename on an `ext fun` is no longer clobbered. The bare `ext`
  identifier was re-registered over the rename after `scan_export_directives`
  recorded it, so renames on foreign imports silently did nothing and bound under
  the mach identifier; the bare name is now only a default that an explicit
  `.symbol` override wins, order-independently (#1382).
- `mach init` validates the project id before scaffolding: a name the manifest
  grammar would reject (`.`, path separators, spaces) is refused with nothing
  written, instead of silently scaffolding an ungrammatical `[bin..]` manifest.
  The positional name is taken verbatim — no basename derivation (#1355).
- A type mismatch against a call with no return type reads `expected i64, found
  no value` (with a clarifying note) instead of rendering the misleading
  `<error>` placeholder, and diagnostics consistently say "returns nothing" /
  "no value" — mach has no `void` (#1360).
- `infer_generic_call` reports internal generic-substitution and type-argument
  allocation failures instead of silently poisoning the expression (#1361).

## [1.4.1] - 2026-06-12

Patch release clearing the open bug board: environment forwarding for spawned
user programs, the `-o` absolute-path override, `fwd` module re-export
consumption, and inline-asm comment handling.

### Changed

- Bumped the vendored mach-std to v0.6.0 (adds `std.process.env.environ()`;
  fixes the thread spawn/join deadlock and json key lookup).

### Fixed

- `mach test` and `mach run` now forward the parent environment to spawned
  user programs instead of execing them with an empty `envp`; `getenv` in a
  test or run child sees the inherited variables (mach-std#197).
- An absolute `-o` path is honored verbatim; previously its leading slash was
  swallowed by an unconditional join with the project root and the output
  landed project-relative (#1340).
- A consumer can chain through `fwd` module re-exports in expression position
  (`lib.alpha.answer()`), at any depth including a `fwd` of another library's
  `fwd`; a module alias referenced in value position now reports
  `a module alias is not a value` instead of silently poisoning and surfacing
  internal lowering errors (#1343).
- Inline-asm comments are now opaque to the instruction parser regardless of
  their bytes. A comment containing `;` was split into a phantom instruction
  and one containing `{...}` was misread as a local binding; comments are now
  stripped to end-of-line when the asm body is materialized, before any
  substitution or statement tokenization (#1297).

### Removed

- The unused test-runner write-primitive machinery (`RunnerWrite`,
  `OsVTable.runner_write`): since 1.4.0's per-test executables, test binaries
  perform no OS output — the host process reports — so the vtable hook had no
  consumers on any OS (#1292).

## [1.4.0] - 2026-06-12

The clean-break release: one manifest format, the project module, and the
test infrastructure the language was designed around.

### Added

- **The project module**: `[project] module = "lib.mach"` — a bare project-id
  `use glfw;` / `fwd glfw;` resolves to the project's declared module. Never
  inferred; module-less bare imports and dangling declarations error loudly.
- **OS link overlays**: `[os.<name>] libs = [...]` — link requirements scoped
  to one tuple component, cascading to consumers across every ISA/ABI of that
  OS (`[isa.*]`/`[abi.*]` reserved).
- **Per-test executables**: every `test` block builds to its own standalone
  program under the `tests` path template; `mach test` runs each in its own
  process — a crashing test reports `FAIL(signal n)` and the run continues —
  with `--list` and `--filter`. Test artifacts never touch the project binary
  path.
- The compiler versions itself from its manifest (`$project.version`):
  release bumps are now a one-file change.

### Changed

- **One manifest format.** The pre-1.3 manifest system is removed entirely —
  `[targets.*]`, `dir_*` keys, string opt levels, and `type/path/version`
  dep stanzas no longer parse. Projects update their manifests by hand;
  doc/manifest.md documents the format.
- `[profile.*] opt` is an integer (`0 | 1 | 2`).
- `mach dep pull` clones into an empty dependency placeholder directory
  (plain-clone installs work without `--recurse-submodules`).
- Inline-asm comments are fully opaque to the instruction parser; every
  audited diagnostic now names its subject and carries a span.

## [1.3.1] - 2026-06-11

Transitional self-seeding release. Carries the v1.4.0 feature line developed
so far and exists so the next release can drop the old manifest format
entirely: this binary reads both manifest formats; the next reads only the
current one.

### Added

- The new `mach.toml` manifest format: explicit `[target.*]`/`[bin.*]`/
  `[lib.*]`/`[profile.*]`/`[deps.*]` stanzas, path templates, `native` target
  resolution, multi-artifact matrix builds, tuple-matched cascading dependency
  libs, per-target comptime `defines`.
- The `mach dep` model: `pull`/`update` with a manifest-is-intent lockfile
  law, `git`/`path` source forms, transitive resolution.
- Comptime namespace roots `$project.*`, `$target.*`, `$bin.*`; bare `$ident`
  is now rejected with a teaching diagnostic.
- `mach info` (and `mach info --version`): compiler version, build host, and
  the registered target capability surface.
- Mixed-numeric comparisons: legal and value-correct across signedness and
  widths (comptime agrees with runtime); int↔float still requires a cast.
- A diagnostics overhaul: ~70 audited messages now carry spans, name the
  offending symbol, and say what to do.

### Changed

- Release-mode builds are ~5x faster (quadratic pass costs removed); the
  optimizer gained phi simplification, post-inline promotion, and call-graph
  aware inlining.
- The IR verifier is real (dominance, reachability, type agreement) and CI
  enforces `--release --verify-ir`.
- Relocation kinds are a closed enum; the object-format layer no longer
  captures per-session interners.
- The inline corpus grew to ~390 tests; comment content inside `asm` blocks
  is now fully opaque to the instruction parser.

## [1.3.0] - 2026-06-11

Correctness and foundations release. A full-compiler audit (125 findings,
45 confirmed bugs) was executed end to end: every confirmed miscompile is
fixed, the ABI abstraction boundary is complete ahead of new targets, and
mixed-numeric comparisons joined the language with value-correct semantics.

### Added

- **Mixed-numeric comparisons**: integer comparisons across any signedness
  and width are now legal and compare mathematical values, with results
  identical in both operand orders (`i64`/`u64` lowers to a sign-test plus
  unsigned compare). Float widths mix exactly; int↔float still requires an
  explicit cast. Comptime evaluation agrees with runtime semantics on the
  same boundary cases.
- Variable-index function-pointer dispatch: `table[i]()` now parses correctly
  (the bracket payload is resolved against the callee — generic call vs
  index-then-call — instead of guessed in the parser).
- C interop, win64 variadic, float-argument, conversion-boundary, comptime/
  runtime-agreement, and release-verifier integration suites run in CI.

### Fixed

- **Miscompiles**: FP-register interference tracking (swapped float arguments
  collapsing); win64 callee-saved XMM6–13 never preserved (with full
  `UWOP_SAVE_XMM128` unwind coverage); inline-asm clobber inference
  implemented as documented; `u32`→float converting as signed; register
  `i32`→`i64` sign-extension reading only 16 bits; SysV float-bearing
  aggregates never classified to SSE registers (C FFI divergence); comptime
  `u64`-range constants evaluating as negative.
- The program entrypoint entered every callee with an 8-byte misaligned
  stack (mach-std v0.4.2) — fatal for C callees using aligned SSE accesses.
- The IR verifier now verifies: real dominance (near-linear), reachability,
  operand type agreement, dangling-definition detection; `--release
  --verify-ir` passes on the full compiler and is enforced in CI.
- Optimization passes: constant folding no longer crashes the compiler on
  `INT64_MIN / -1`; dead phis are eliminated; phi simplification unblocks
  constant propagation across inlining; the inliner refuses call-graph
  cycles.
- The ELF/COFF writers and linker fail loudly on unresolved relocation
  symbols, unknown relocation kinds, and malformed objects; weak/strong
  symbol resolution is order-independent; section/relocation counts are
  validated before narrowing.
- IR teardown frees operand arrays and aggregate blobs by true capacity —
  correct under any allocator.
- CLI: `mach run --` argument passthrough, `mach init --name`,
  `mach build <path>`, a lockfile-writer heap overflow, `--quiet`/`--color`
  now functional, unified exit/signal handling.
- Frontend: the grammar holes vs the locked spec (multi-line strings,
  `val`/`var` forms, integer-literal overflow) are rejected with diagnostics;
  parser OOM can no longer yield a silently corrupt AST.
- Generics: cross-module arity checking, deeply nested parameter
  substitution, `fwd` module re-export, duplicate diagnostics.

### Changed

- The ABI layer is complete and arch-keyed: selection consults (isa, os),
  classifiers carry an explicit by-reference class, the variadic model is
  vtable-driven end to end, and the test runner's output primitive comes
  from the target OS — groundwork for the aarch64 and darwin targets.
- `mir` is split into per-concern modules (data model, lowering context,
  IR→MIR core, calling-convention lowering, variadic expansion) with
  byte-identical output.
- `mach init` scaffolds mach-std pinned to `branch/main` (v0.4.x); the
  vendored std is v0.4.2.
- Object-format writers share a common binary-IO layer.

## [1.2.0] - 2026-06-10

Native Windows release. `mach.exe` now builds Mach itself on the win64 target
to a byte-identical fixpoint (verified under wine), and releases ship
per-target artifacts.

### Added

- **Per-target release artifacts**: `mach-x86_64-linux`, `mach-x86_64-windows.zip`
  and `SHA256SUMS` alongside the bare `mach` seed binary; the windows artifact is
  gated on a wine smoke test in which `mach.exe` builds and runs a real project.
- CI now runs the integration suites (dynlink, extlink, opt, win64byref,
  win64fnptr) with wine on every pull request, plus a windows cross-build of the
  compiler.
- Per-function `.pdata`/`.xdata` unwind metadata on win64 executables, with
  spec-correct `UNWIND_INFO` encoding.

### Fixed

- Function-to-pointer casts (`fn::*u8`) lowered as a 32-bit truncating move,
  corrupting every type-erased function pointer above 4 GiB — the fault that
  kept native `mach.exe` from running on win64 image bases.
- win64 by-reference aggregates passed as a fifth-or-later argument: caller and
  callee now agree on the spilled hidden pointer via an explicit ABI class
  (`CLASS_STACK_BYREF`), covering sub-pointer (3/5/6/7-byte) aggregates.
- win64 unwind metadata: removed the incorrect frame-register declaration,
  fixed `UWOP_SAVE_NONVOL_FAR` to record unscaled offsets, and stopped
  misreading `[r13+disp]` stores as frame saves.
- The ELF and COFF writers now fail loudly, naming the symbol, when a
  relocation targets an unresolved symbol instead of silently emitting a
  corrupt object.
- COFF extern-function inference is scoped to foreign objects, indexed O(n),
  and propagates allocation failure.
- `mach dep`: unified dependency-root resolution across sync/add/remove,
  proxy environment variables (`ALL_PROXY`, `all_proxy`, `no_proxy`) forwarded
  to git, idempotent lockfile writes, and `mach init` no longer pre-creates
  the dependency directory.
- Release tags are verified against the manifest version before any artifact
  is built.

## [1.1.1] - 2026-06-09

Patch release for project scaffolding correctness.

### Fixed

- `mach init` now scaffolds fully buildable projects with all required manifest
  entries and `mach-std` dependency wiring.

## [1.1.0] - 2026-06-08

Tooling and cross-compilation release. Mach can now emit Windows executables,
link dynamically, manage dependencies, and answer editor queries — while the
Linux self-host continues to build to a byte-identical fixpoint.

### Added

- **Windows cross-compilation** for `x86_64-windows`: the Microsoft x64 calling
  convention (win64 ABI), a COFF/PE object and executable writer, and kernel32
  import linking. Mach builds runnable Windows `.exe`s. (Running the compiler
  itself natively on Windows is in progress for a later release.)
- **ELF dynamic linking**: link against shared libraries via `-l`/`-L` and
  `[targets.*].libs`, with a real PLT/GOT and `DT_NEEDED`/`PT_INTERP`.
- **External linking and static archives**: link prebuilt `.o`/`.a` inputs; a
  Unix `ar` archive reader.
- **`mach dep`**: git-based dependency management (`add`/`remove`/`sync`/`vendor`)
  with a `mach.lock`.
- **`mach check`**: single-file diagnostics with no project or link step.
- **Per-target optimization levels** via the manifest, overridable on the CLI.
- **Editor query surface** (`mach.lang.editor`): single-file/unsaved-buffer
  open, parse, resolve, and diagnostics for tooling and language servers.

### Fixed

- `fwd` re-exports now resolve against the dependency set correctly.
- x86-64 `imul` by a constant outside signed-imm32 range no longer truncates to
  the low 32 bits (silent miscompile of large-constant multiplies).
- A global `val` initialized from a constant cast no longer silently lowers to
  zero; a non-foldable global initializer is now a hard error.
- Several win64 codegen fixes (shadow space, variadic definitions, callee-saved
  register preservation) and a COFF weak-symbol round-trip.

## [1.0.0] - 2026-06-06

First stable release of Mach: a self-hosting, dependency-free native compiler
for the Mach systems programming language. The compiler builds its own source
to a byte-identical fixpoint and emits statically-linked x86-64 ELF directly,
with no external backend, assembler, or linker.

### Added

#### Compiler

- Self-hosting compiler that builds its own source to a byte-identical fixpoint.
- Direct x86-64 (Linux, SysV ABI) native code generation: lexer, parser,
  resolver, semantic analysis, an SSA mid-end, instruction selection,
  linear-scan register allocation, and ELF object/executable emission — with no
  LLVM and no external assembler or linker.
- Optimization pipeline: `mem2reg` (stack-to-SSA promotion), constant folding,
  dead-code elimination, function inlining, algebraic simplification, and local
  common-subexpression elimination. `-O0` runs the always-on subset
  (`mem2reg` / constant folding / DCE); `-O1` and `-O2` run the full pipeline.

#### Language

- Records (`rec`) and overlapping-layout unions (`uni`).
- Generics with bracket syntax (`T[U]`) and monomorphization.
- Compile-time evaluation: `$if` / `$or` branch selection, `$mach.*` target
  parameters, comptime value-parameter monomorphization, and value/layout
  intrinsics (`$size_of`, `$align_of`, `$offset_of`, …).
- Two cast operators: `::` (value conversion) and `:~` (same-size bit
  reinterpret).
- Pointers (including `nil`), slices, and fixed-size arrays.
- Error handling with `Result` and `Option`.
- Modules with `use`, module aliases, and `pub` visibility.
- Inline assembly (`asm`) and variadic functions.

#### Standard library

- `mach-std`: runtime, allocators, strings, collections, I/O, filesystem,
  formatting, OS/syscall bindings, and the core `Option` / `Result` types.

#### Tooling

- `mach` CLI: `build`, `test`, and `init`.
- Differential test harness (optimization-level and cross-compiler miscompile
  detection), a crash fuzzer, and a compiler compile-time benchmark harness.
