# Hello world

Welcome to mach! Getting started is extremely easy.

Make sure you have an installed `mach` binary, then follow the instructions below to build your first project!

## Creating your first project

The mach compiler ships with a subcommand called `init` that gives you a new project with the standard library pinned by default.

Run these commands to create a project named `hello`:

```sh
mach init hello
cd hello
```

You should see something like this:

```text
created hello
  files  2
  path   hello/
realized std
  range    ^11.0.0
  release  10.7.0
  pin      195d5a43ff38
  time     6.6s
  path     hello/dep/std
```

If you would like to create a git repository with the project, add `--git` to the arg list.

## The program

This is `src/bin/main.mach` as `mach init` writes it:

```mach
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.println("Hello, World!");
    ret 0;
}
```

- `use std.print;` binds the module as `print`, so its functions are called as `print.println`.
- `use std.runtime;` links the code that starts the process and calls your entry function. The program does not link without it.
- The entry takes the argument count and the argument strings, and its result is the process exit code.

### `#[symbol("main")]`

> **TL;DR:** To build an executable with an entrypoint using the stdlib's provided runtime, import `std.runtime` and tag an appropriately shaped function with `#[symbol("main")]`.

The mach compiler is not aware of your entrypoint, unlike most other languages. It does not care, and will not look for one.

A program's entrypoint is determined by the environment it runs in (usually the OS). The *linker* is aware of these symbols (usually `_start`), and `std.runtime` provides them IF you import that runtime module.

`std.runtime` is entirely optional (your executable program will not link properly if you do not provide an alternative).

Because of this structure, `std.runtime` looks for a symbol called `main`, and calls it after setting up what it needs to for each target.

Because mach "mangles" its internal symbols, you have to provide a function with the symbol `main` exactly. That is what that attribute is for.

## Building and running

Every command takes the project directory. `.` just means "this location".
In your project, rebuilding and running your project looks like this:

```sh
mach build .
mach run .
```

```text
built hello
  target  linux-x86_64 debug
  time    365ms
  output  out/linux-x86_64/debug/bin/hello
Hello, World!
```

`mach build` is where the magic really happens. `mach run` is a convenience subcommand that executes a built binary that is able to run on your system.
If you don't have one of those in your project configuration, or if you haven't built your project yet, `mach run` will let you know.

`mach run` does *NOT* rebuild a project. Arguments for your program follow `--`, as in `mach run . -- a b`.

## Printing

```mach fragment
# use std.print;

# ...

print.println("Hello, World!");
print.printf("{} arguments\n", argc);
print.printlnf("{} + {} = {}", 2, 3, 2 + 3);
```

| Function             | Writes                                            |
| -------------------- | ------------------------------------------------- |
| `println(s)`         | The string and a newline                          |
| `printf(fmt, ...)`   | The format, each `{}` filled by the next argument |
| `printlnf(fmt, ...)` | The same, and a newline                           |

`eprintln`, `eprintf` and `eprintlnf` write to standard error.

Next is [Project layout](project-layout.md). The full rules for an entry are in the reference for [files](../language/files.md).
