<p align="center">
  <a href="https://machlang.org">
    <img src=".github/assets/mach-banner.png" alt="mach, systems programming language" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://github.com/briar-systems/mach/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://github.com/briar-systems/mach/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/briar-systems/mach/releases/latest"><img src="https://img.shields.io/github/v/release/briar-systems/mach?color=FF00FF&labelColor=000000" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/briar-systems/mach?color=FF00FF&labelColor=000000" alt="License"></a>
  <a href="https://discord.com/invite/dfWG9NhGj7"><img src="https://img.shields.io/badge/discord-join-FF00FF?labelColor=000000&logo=discord&logoColor=white" alt="Discord"></a>
</p>

<p align="center">
  <b>A small, explicit systems language for compilers, kernels, runtimes and games:<br>
  anywhere performance is a requirement and hidden behavior is a liability.</b>
</p>

<p align="center">
  <a href="https://machlang.org">machlang.org</a> ·
  <a href="doc/guide/index.md">guide</a> ·
  <a href="doc/language/README.md">reference</a> ·
  <a href="https://github.com/briar-systems/mach/releases">releases</a> ·
  <a href="CHANGELOG.md">changelog</a> ·
  <a href="https://discord.com/invite/dfWG9NhGj7">discord</a> ·
  <a href="https://machlang.org/ecosystem/">ecosystem</a> ·
  <a href="https://github.com/briar-systems/awesome-mach">awesome-mach</a>
</p>

## What is mach?

- **No hidden control flow:** No exceptions, no destructors, no overloaded operators. Execution goes where the code says and nowhere else.
- **No hidden allocation:** No garbage collector and no runtime quietly reaching for the heap. Memory moves when you move it.
- **No hidden inference:** Nothing is inferred. Every binding states its type, so a reader never has to reconstruct context and the compiler never has to guess.
- **Simplicity and verbosity:** Mach's syntax is built from a small set of keywords, rules, and patterns that focus on composition, consistency, legibility, and predictability over saving space. Mach's syntax takes minutes to learn and will never be expanded.
- **Capability:** Mach's capabilities are limited only by the developer that uses it, and the targets the compiler supports (and mach compiles to a LOT of targets).
- **Transparency:** Any dependency used in a mach project is vendored into the project directly, making it a browseable, editable, auditable part of your project's source. This includes the stdlib, which is fully opt-in.
- **Performance:** Mach is fast. _Really_ fast. We're able to maintain parity with or beat C on most benchmarks. [See for yourself.](https://machlang.org/performance)
- **Ecosystem:** Briar Systems maintains mach's entire toolchain and a wide range of first-class projects. These (and third party projects) are browseable [here](https://machlang.org/ecosystem). You _can_ reinvent the wheel, but you usually don't have to.
- **Tooling:** The compiler provides all the tools needed for dependency management, cross-platform building, highly customized build targets, and more. There should never have to be 3rd-party build systems for mach projects.
- **AI:** Because of mach's syntax simplicity and symmetry, as well as the detail it provides with its compile errors, AI is _really good_ at writing mach code, even without explicit training. A skill is more than enough. Each compiler ships with embedded, version-relevant skills (`mach skill`) for an agent to read directly.

## Install

Mach does not have any dependencies. You can install it by grabbing the latest [release](https://github.com/briar-systems/mach/releases) binary, or by using the commands below:

Linux and macOS:

```sh
curl -fsSL https://machlang.org/install.sh | sh
```

Windows, in PowerShell:

```powershell
irm https://machlang.org/install.ps1 | iex
```

## Getting started

```sh
curl -fsSL https://machlang.org/install.sh | sh   # install
mach init hello && cd hello                       # create a project and step into it
mach build .                                      # build it
mach run .                                        # run it
```

`mach init` leaves a working program in `src/bin/main.mach`:

```mach
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.println("Hello, World!");
    ret 0;
}
```

> [!NOTE]
> `mach run .` does not build first. Run `mach build .` after every change.

A new project's `linux-x86_64` and `windows-x86_64` targets state `isa = "x86-64-v3"`, which leaves out processors without AVX2, most from before 2013. A program started on one says what it lacks. To run on every x86-64 processor the system supports, [delete the line](doc/language/manifest.md#what-mach-init-selects).

## Documentation

The documentation is best viewed at [machlang.org/docs](https://machlang.org/docs/).

In this repo:

[`doc/guide/`](doc/guide/README.md) is the guide, one short page per topic. The website renders these directly.

[`doc/language/`](doc/language/README.md) is the detailed language reference.

[`doc/mach/`](doc/mach/README.md) is the API reference for the compiler itself, generated by `mach doc .`.

[`doc/project.md`](doc/project.md) describes how the source is laid out. Useful for contributors.

## It's _all_ mach

The compiler, code generators and linker are mach all the way through, with no external dependencies.
The standard library uses platform libraries only where it must, such as libSystem on Darwin and the system DLLs on Windows.

## If you can't see it, it doesn't exist

The mach compiler never injects code into userspace. If there is a symbol in your module, it came from an import.
The compiler does not even automatically provide a runtime, and does not know that the stdlib exists.
The compiler is entirely untethered from user code.

Variable declarations, calls, type casts, and anything using generics state the types they work with when they use them.
Nothing is assumed, inferred, or unwritten, ever.

```mach
use std.runtime;                  # the runtime is a std module you import
use std.types.error.err;
use std.types.result.res;
use std.types.size.usize;

use A:    std.allocator;
use page: std.allocator.page;

#[symbol("main")]                 # exported by name, for the runtime's _start to call
fun main(argc: i64, argv: **u8) i64 {
    val count: usize = 1024;      # every binding states its type

    var a: A.Allocator;           # the allocator is a value you hold
    page.make(?a);

    # each allocation names its allocator and its type
    val r: res[*u8, A.Error] = A.allocate[u8](?a, count);
    if (sel r.err) {              # failure is a value you check, never thrown
        ret 1;
    }
    val buf: *u8 = r.ok;          # reachable because the error branch returned

    # freed by the same allocator, on the page
    val released: err[A.Error] = A.deallocate[u8](?a, buf, count);
    if (sel released.err) {
        ret 1;
    }

    ret 0;
}
```

## What is mach for?

**Operating systems, firmware and bootloaders.** Write the kernel, the bootloader and the build tools in one language. Freestanding targets and [inline assembly](doc/language/asm.md) live in the same source as everything else:

```mach
pub fun halt() {
    asm x86-64 {
        cli
        hlt
    }
}
```

**Constant-time cryptography.** Mark a value [secret](doc/language/secrecy.md) and the compiler refuses to let it steer a branch, an index or a timing. The compiler refuses secret-dependent branches, indexes and variable-time instructions.

```mach
use std.types.bool.bool;
use std.types.bool.false;
use std.types.bool.true;

#[constant_time("hard")]
fun check(mac: ^u64, want: ^u64) bool {
    if (mac == want) {
        ret true;
    }
    ret false;
}
```

```
error[secret.branch] secret value used as a branch condition
  @ src/mac.mach:7:5
```

**GPU compute and shaders.** Mach speaks SPIR-V without a translator. Vertex, fragment and compute stages are mach functions. A `spirv` target compiles them straight to a finished module a Vulkan driver loads, with no shading language on the side and no second toolchain. See [shaders](https://machlang.org/docs/shaders.html).

```mach
#[gpu.storage(0, 0)]
var particles: Particles;

#[gpu.builtin("global_invocation")]
var global_id: u32x3;

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun step() {
    val i: u32 = global_id[0];
    particles.position[i] = particles.position[i] + particles.velocity[i];
}
```

## Targets and cross compilation

Mach supports a very wide range of targets. Run `mach info targets` to see which targets you are able to compile to. Cross compilation is a native feature everywhere.

A target is a fully spelled tuple of architecture, system and ABI, plus the extensions every host it runs on is promised to have. Declare them once in [`mach.toml`](doc/language/manifest.md) and one command builds every one of them, from a desktop binary to a bare-metal image to a GPU module.

```toml
[target.linux]
arch = "x86_64"
sys = "linux"
abi = "sysv64"
ext = ["x86-64-v3", "sha"]

[target.board]
arch = "riscv32"
isa = "rv32imc"
sys = "freestanding"
abi = "ilp32"

[target.gpu]
arch = "spirv"
sys = "vulkan"
abi = "shader"
env = "vulkan1.3"
```

```sh
mach build . -t '*'
```

A target's extensions are comptime facts, so one module can carry a hardware path and a portable fallback. The branch a target does not select is dropped before it is type-checked.

```mach
$if ($mach.build.ext.sha) {
    use impl: app.sha.hw;
}
$or {
    use impl: app.sha.portable;
}
```

A target names an `arch`, a `sys` and an `abi`, and optionally an instruction set `isa`, extensions `ext`, an object format `of` and an environment `env`. The values each axis accepts are listed in [the manifest reference](doc/language/manifest.md#accepted-tuple-values).

## Contributing

Contributions are welcome. Read the [contributing guidelines](CONTRIBUTING.md) first.

## Credit

Mach draws on more languages than can be counted, but a few shaped the language and its compiler most directly:

- [C](https://www.c-language.org/)
- [Go](https://go.dev/)
- [Zig](https://ziglang.org/)
- [Rust](https://www.rust-lang.org/)
- [V](https://vlang.io/)

Mach stands on the shoulders of countless giants who contributed to these languages, directly or by proxy. It is out of respect for their work that Mach will always be fully open source. Thank you all.

Mach is licensed under the [MIT License](LICENSE).
