# Linking Mach with foreign libraries

`link.` diagnostics come only from `mach build`. A `[link.X]` entry is one link input, listed by an artifact as `link = ["X"]`. Its table key is its identity, the one name `#[library("X")]` answers to.

## `[link.X]` keys

| Key | Use |
|---|---|
| `source` | required: `"system"` (a library by name), `"framework"` (darwin), `"local"` (a file) |
| `name` | for `system` and `framework`, refused on `local`. Bare (`"c"`, `"GL"`) is searched. A file name (`"kernel32.dll"`, `"/usr/lib/libSystem.B.dylib"`, `"@rpath/libMoltenVK.dylib"`) is the loader name as written |
| `path` | for `local`: `.o`, `.a`, `.so`, `.dylib`, `.dll`, `.lib` or a GNU linker script, relative to the declaring project, templates allowed. It exists or is a step's `out` |
| `dir` | for a `framework` outside the system's: the directory holding `<name>.framework` |
| `sys`, `arch`, `abi` | required arrays of canonical values, `"*"`, or `[]` for none. All three match or the entry is skipped. A bare string is `manifest.value_type`, a missing one `manifest.missing_required` |
| `kind` | on a bare-named `system` entry: `"shared"` (default) or `"static"`, with no fallback. `"module"` is a wasm import module |
| `symbols` | symbols it provides that no `ext` declares, as source names without a prefix |
| `export` | `true` carries the entry to every project that depends on this one |
| `include` | `"always"` (default) names the library in the image, `"referenced"` only when something imports from it. A windows link refuses an `"always"` entry nothing imports from |
| `load` | `"eager"` (default) or `"delayed"` (PE, see below) |
| `current_version`, `compatibility_version` | Mach-O load command versions, both or neither |

A `link` name with no table is `link.unknown_table`, and a symbol listed twice in `symbols` is `manifest.duplicate_entry`.

## How inputs link

| Input | Links |
|---|---|
| `.o`, `.a`, `.lib` without import members | statically. An archive gives only the members that resolve something |
| `.so`, `.dylib`, `.dll`, framework | dynamically, by loader name |
| shared `system` entry, or system framework, on PE or Mach-O | from its claim: no file, SDK or import library is read, so windows and macOS cross-link from any host. On darwin a `system` entry's bare `name` is refused: write the install name |
| `system` entry on ELF or wasm, and any `static` one | a file searched for in each `-L`, the working directory, then the system's directories |

- A static definition wins over a same-named dynamic import.
- An executable binding a shared library links `pie` or `dynamic`.
- Linux records no run path for a `local` shared library, only its name, so run it with `LD_LIBRARY_PATH` or the loader's usual search.

## Which library provides an import

The ELF loader searches every library, so there `#[library]` only validates the key. PE and Mach-O bind each import to one library, so every import needs `#[library]` or a `symbols` claim, else `link.input_invalid` (`nothing defines _arc4random, and no claim names a library that provides it`).

A `#[library]` resolves against the artifact's own entries and every `export = true` entry of its dependencies. An absent key is `link.import_library`, never a fallback.

std exports these, so name them without declaring them: `libsystem` (darwin's libSystem), and on windows `kernel32`, `ws2_32`, `bcrypt`, `advapi32`, `shell32`, `ole32` and `synch`. **std has no linux libc entry**: declare `[link.c]`.

Pick the key per target with a constant under `$if`. Attributions in different arms of one chain never conflict.

```mach
use std.types.size.usize;
use std.types.string.str;

$if ($mach.build.sys == $mach.sys.windows) {
    val LIBC: str = "ucrt";
}
$or ($mach.build.sys == $mach.sys.darwin) {
    val LIBC: str = "libsystem";
}
$or {
    val LIBC: str = "c";
}

#[library(LIBC)]
ext fun snprintf(buf: *u8, n: usize, fmt: *u8, ...) i32;
```

```toml
[link.c]
source = "system"
name   = "c"
sys    = ["linux"]
arch   = ["*"]
abi    = ["*"]

[link.ucrt]
source  = "system"
name    = "ucrtbase.dll"
include = "referenced"
sys     = ["windows"]
arch    = ["*"]
abi     = ["*"]
```

A static archive leaves undefined references no Mach source declares, such as the Win32 calls inside `glfw3.a`. The entry providing them claims them. A symbol has one provider per link: two claims, or a claim and a `#[library]` that disagree, are refused.

```toml
[link.kernel32]
source  = "system"
name    = "kernel32.dll"
symbols = ["Sleep", "CreateFileW", "CloseHandle"]
sys     = ["windows"]
arch    = ["*"]
abi     = ["*"]
export  = true
```

## Frameworks and DLL imports

- A system darwin framework is `source = "framework"`, `name = "Cocoa"`, with its functions attributed like any import.
- A C object built with `dllimport` refers to `__imp_X`. Attribute and import plain `X`, and never declare `__imp_X`.
- A vendor DLL with C-object importers links through its import library as a `local` entry.
- `load = "delayed"` loads the DLL on the first call into it. It goes on a shared `system` entry or a `local` import library, windows only and not arm64ec. std ships no binder, so the program links one defining `__delayLoadHelper2` (MSVC's `delayimp.lib`, or your own). Entries naming one DLL agree on `load`.

## Vendored C through a step

A `local` path matching a `[step.X]`'s `out` demands that step, so C compiles only for targets the entry's filters select. `argv` runs with no shell, cached by `in`, the arguments and `env`.

```toml
[link.geom]
source = "local"
path   = "{project.work}/obj/geom.o"
sys    = ["*"]
arch   = ["*"]
abi    = ["*"]

[step.geom]
argv = ["cc", "-c", "-O2", "-fPIC", "-o", "{project.work}/obj/geom.o", "vendor/geom.c"]
in   = ["vendor/geom.c"]
out  = ["{project.work}/obj/geom.o"]

[artifact.app]
kind    = "bin"
entry   = "bin/main.mach"
out     = "{project.work}/bin/app{artifact.suffix}"
targets = ["*"]
link    = ["geom"]
```

A library wrapping vendored C marks the entry `export = true`, and the step then runs in each consumer's output tree.

To link a shared library the same project builds, give the executable `need = ["artifact.<lib>"]` and a `local` entry with `path = "{artifact.<lib>.out}"`. An artifact listing that entry without the `need` is `template.artifact_not_required`.

## Command line

```sh
mach build . path/to/libfoo.a            # an explicit object, archive or shared library
mach build . -L build/libs -l foo        # by name: a shared library, never a static one
mach build . -F vendor/frameworks        # a framework directory
mach build tool.mach --source std=dep/std --env gnu -l c    # an entry build linking libc
```

An operand is a file path, read against the working directory. `-l name` also makes a link entry `name` for `#[library]`. These add to the manifest's inputs.

## Undefined symbols

The link drops what the entry cannot reach before judging undefined symbols. So a binding module may declare functions its provider lacks, and only a program that calls one is refused (`link.input_invalid`, `the link refers to symbols nothing defines`).

```mach
ext fun nothing_defines_this() i32;

# links: nothing reachable calls this
pub fun never_called() i32 {
    ret nothing_defines_this();
}
```

## Building shared and static libraries

```mach
# file: src/lib/mlib.mach
use std.types.string.str_len;

# a c struct of two int32_t
pub rec Pair {
    a: i32;
    b: i32;
}

# sum of a pair, callable from c as mlib_sum
#[export]
#[symbol("mlib_sum")]
pub fun sum(p: Pair) i64 {
    ret p.a::i64 + p.b::i64;
}

# length of a c string, callable from c as mlib_len
#[export]
#[symbol("mlib_len")]
pub fun len(s: *u8) u64 {
    ret str_len(s)::u64;
}
```

```toml
[artifact.shared]
kind    = "shared"
entry   = "lib/mlib.mach"
out     = "{project.work}/lib/libmlib{artifact.suffix}"
targets = ["*"]

[artifact.static]
kind    = "static"
entry   = "lib/mlib.mach"
out     = "{project.work}/lib/libmlib_static{artifact.suffix}"
targets = ["*"]
```

```c
typedef struct { int32_t a, b; } Pair;
int64_t mlib_sum(Pair p);
uint64_t mlib_len(const char *s);
```

`cc use.c -Lout/linux-x86_64/debug/lib -lmlib` or `cc use.c out/linux-x86_64/debug/lib/libmlib_static.a` links it.

- `{artifact.suffix}` is the target's (`.so`, `.dylib`, `.dll`, `.a`, `.lib`). No `lib` prefix is added: write it in `out`.
- A shared library hides every definition that is not `#[export]`.
- A `#[thread]` var in a shared library uses initial-exec TLS.
- A static archive carries its `[link]` claims, so a Mach consumer linking it by path restates none.

## WebAssembly import modules

On `wasm32` each import comes from a host module. An entry of `kind = "module"` is one, named by its key unless `name` says otherwise, and reads no file. On `wasi`, unattributed imports come from `wasi_snapshot_preview1`. Freestanding wasm supplies none, so every import needs an entry. A `kind = "module"` artifact exports its `#[export]` functions and runs nothing by itself.

```mach
#[library("host")]
ext fun report(n: i32);

# the sum of two operands, the first reported to the host
#[export]
#[symbol("add")]
pub fun add(a: i32, b: i32) i32 {
    report(a);
    ret a + b;
}
```

```toml
[link.host]
source = "system"
kind   = "module"
sys    = ["freestanding", "wasi"]
arch   = ["wasm32"]
abi    = ["*"]

[artifact.adder]
kind    = "module"
entry   = "adder.mach"
out     = "{project.work}/bin/adder{artifact.suffix}"
targets = ["*"]
link    = ["host"]
```
