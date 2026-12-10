[mach](README.md) / **skill**

# mach.skill

the agent skills the compiler carries: what an agent reads to use the language and the
compiler, each a Markdown file beside this module embedded into the executable, so an agent
reads the skills of the compiler it runs. `mach skill` serves them

a skill is its file and its row here: the core, and the topics an agent loads when its work
calls for one

Source: [`src/skill.mach`](../../src/skill.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Skill`](#skill) | `rec` | one skill |

| Functions | |
| :--- | :--- |
| [`topic`](#topic) | the topic named `name`, nil when there is none |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `CORE` | `Skill` | `Skill{ name: "mach", when: "Using the Mach language: load before writing, reviewing or fixing any .mach source or mach.toml. Leads with the rules where C, Rust, Zig and Go habits produce wrong Mach, then the core reference, and lists the topics to load for deeper work.", text: ?CORE_TEXT[0], len: $length_of(CORE_TEXT), }` | the core skill, which every agent working in Mach loads first |
| `TOPICS_N` | `usize` | `7` | length of TOPICS |
| `TOPICS` | `[TOPICS_N]Skill` | `[TOPICS_N]Skill{ Skill{ name: "cli", when: "Running the mach compiler from a shell: build, check, run, test, fmt, migrate, clean, dep, project, init, doc and info, selecting targets, profiles and artifacts, editing mach.toml tables, dependencies and their pins, parsing --report json or lines records, exit codes, diagnostic keys, and migrating from mach 6.", text: ?CLI_TEXT[0], len: $length_of(CLI_TEXT), }, Skill{ name: "std", when: "Writing Mach that imports or calls std: allocators and init and dnit ownership, str and View strings, Vector, Map and Slice, sorting, printing and format holes, readers and writers, filesystem and paths, std.args, env and processes, time, threads, mutexes, atomics and channels, logging, and the res, err and opt outcomes std returns.", text: ?STD_TEXT[0], len: $length_of(STD_TEXT), }, Skill{ name: "comptime", when: "Writing or reading generics and compile-time code: type parameters such as fun f[T] and rec R[T], explicit type arguments, comptime value parameters, variadic packs with $each, $if and $or, $error, the $mach, $project and $bin build facts, intrinsics such as $size_of, $length_of, $type_of dispatch, $fields and $cases, #[embed], or generic., comptime., gate., pack., each. and embed. diagnostics.", text: ?COMPTIME_TEXT[0], len: $length_of(COMPTIME_TEXT), }, Skill{ name: "asm", when: "Inline assembly: asm blocks with an x86-64, armv8-a or rv64i head, {name} operands, one block per architecture under $if, #[naked] functions, #[noreturn] blocks, #[extension] and extension heads, raw .byte and .word encodings, syscalls, cpuid, system registers and CSRs, or asm. diagnostics.", text: ?ASM_TEXT[0], len: $length_of(ASM_TEXT), }, Skill{ name: "ffi", when: "Calling or being called by C and other foreign code: ext fun, ext val and ext var, C variadics, abi_type, callbacks and function pointers, #[symbol], #[library], #[export] and #[weak], shared and static libraries, [link.X] tables in mach.toml, -l, -L and -F, libc, frameworks and DLL imports, wasm import modules, or link. diagnostics.", text: ?FFI_TEXT[0], len: $length_of(FFI_TEXT), }, Skill{ name: "secrecy", when: "Code with secret types such as ^u64 or *^u8, the :> declassify cast, #[constant_time] soft or hard, $is_secret, $holds_secret, $zeroize, std.crypto.ct or std.memory.secret, cryptographic or constant-time code, or secret. diagnostics.", text: ?SECRECY_TEXT[0], len: $length_of(SECRECY_TEXT), }, Skill{ name: "gpu", when: "GPU shader code or a shader project: #[gpu.stage] and the other gpu. decorators, #[handle] textures and samplers, #[intrinsic] SPIR-V instructions, a spirv or vulkan target, kind = module, [family.] shader globs, .spv output, embedding a shader with #[embed], compute, vertex and fragment stages, or spirv., op. and handle. diagnostics.", text: ?GPU_TEXT[0], len: $length_of(GPU_TEXT), }, }` | the topics, in the order the index lists them |

## Types

### Skill

```mach
pub rec Skill {
    name: str;
    when: str;
    text: *u8;
    len:  usize;
}
```

one skill

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | what it is asked for by, and the name an exported skill takes after `mach-` |
| `when` | `str` | one line saying when an agent loads it, the description an exported skill carries, double-quoted there, so it holds no `"` or `\` |
| `text` | `*u8` | its Markdown, embedded |
| `len` | `usize` | bytes of text |

## Functions

### topic

```mach
pub fun topic(name: str) *Skill
```

the topic named `name`, nil when there is none

