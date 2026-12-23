# Mach inline assembly

An `asm` block holds the real instructions of one instruction set, in its own syntax, with locals named `{name}`. One line is one machine instruction or one of that assembler's own pseudo-instructions. For an architecture's syntax, registers, system instructions and long programs, see the `x86-64`, `aarch64` or `riscv64` reference.

## Where other habits go wrong

- **No operand or clobber lists.** GCC's `"=r"(x)` and Rust's `in(reg) y, out("rax") _` have no Mach form. Write the local inside the instruction, as `{name}`. The compiler reads each instruction, infers what is read and written, and keeps live values out of the registers and flags the block writes.
- **The head is mandatory and selects an instruction set**, not an architecture name: `x86-64`, `armv8-a`, `rv64i`.
- **A block that survives comptime must be for the build's architecture.** Put each architecture's block in its own `$if ($mach.build.arch == ...)` arm. An arm not taken is only lexed.
- **Width comes from the register**, not the local. A register narrower than a value held in a register is refused. A wider one leaves bits the local's type does not define. In memory form (`ldr`, `sd`, or any instruction on a name that had to stay in memory) a narrower access touches only the low bytes.
- **A `{name}` is never dereferenced** and takes no size keyword.
- **No `ret` in an ordinary function**, since it skips the epilogue. Fall out of the block.
- **Labels are numbers only**, `1:`, reached by `1b` (behind) or `1f` (ahead): a block can be inlined twice.
- **`mach check` does not read instructions.** It reports a bad head, an unresolved `{name}`, a module `var` and a naked block's binding. `asm.syntax`, `asm.extension`, `asm.unsupported` and a float constant's `asm.local` appear only at `mach build`, so build every target a block is written for (`mach build . -t linux-aarch64` cross-builds). An `asm.syntax` error points at the block's `asm` line: the parenthesised reason is the only locator.

```mach
use std.runtime;

#[symbol("app_hits")]
var hits: i64 = 0;

val SCALE: f64 = 2.0;

fun take(p: *i64) i64 {
    var r: i64 = 0;
    asm x86-64 {
    # wrong: asm { -> asm.isa_missing
    # wrong: asm x86_64 { -> asm.head
        inc qword [rip + app_hits]      # a module var is reached by symbol
        # wrong: mov rax, {hits} -> asm.local
        # wrong: mov rax, {SCALE} -> asm.local
        mov rcx, {p}                    # load the pointer, then dereference
        mov rax, [rcx]
        # wrong: mov rax, [{p}] -> asm.syntax
        # wrong: top: -> asm.syntax
        # wrong: ret -> asm.unsupported
        # wrong: popcnt rax, rcx -> asm.extension
        mov {r}, rax
        # wrong: mov {r}, eax -> asm.operand
    }
    ret r;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var n: i64 = 41;
    ret take(?n) - 40 - hits;
}
```

## The block

```text
asm <head> {
    <statements in the head's dialect>
}
```

| Set | Heads, for example | Line comment | Memory operand |
|---|---|---|---|
| x86-64 | `x86-64`, `x86-64,popcnt`, `x86-64-v2` | `#` | `[base + index*scale + disp]` |
| aarch64 | `armv8-a`, `armv8-a+sb`, `armv8.2-a+sha2` | `//` (`#` starts an immediate) | `[xN]`, `[xN, 8]`, `[xN], 8` |
| riscv64 | `rv64i`, `rv64gc_zba` | `#` | `offset(reg)` |
| WebAssembly | `mvp`, `wasm1,simd128` | `;;` | stack machine |

- A statement is an instruction, a numbered label or a data directive. `;` separates statements on a line. Mnemonics and register names ignore case. All but WebAssembly also take `/* ... */`.
- Braces inside the dialect's comments, strings and character constants (`'}'`) are text. All others balance.
- **A head only widens**: the block reads under the function's admitted extensions plus the head's. It never sets execution state (`rv32i` on riscv64, a width, a timing mode) and admits nothing to the rest of the function.
- A head no set reads (`x86-65`) is `asm.head` on every target, even in an arm not taken.
- `#[noreturn]` before `asm` marks a block that never falls through, the only attribute a statement takes.
- Where std wraps the operation, call std: `std.sync.atomic` (`load`, `store`, `cas`, `fetch_add`, `exchange`, `fence`, `spin_hint`) and `std.system.cpu.features()`.

## Operands

`{name}` is a local, parameter, module `val` or comptime parameter in scope. Braced identifiers in comments and strings are not names, and `{v0.16b}` is the set's own syntax.

| What it names | Placed as |
|---|---|
| integer constant (`val`, `$n`, a local whose value is known there) | an immediate where the instruction takes one, else a register, else memory |
| integer, pointer, float or vector local whose every use takes a register of its class | a general register (integer, pointer) or vector register |
| the same, when any use takes memory only (`ldr`, `ld`, `sd`, `lea`) | its stack slot |
| integer wider than the machine word | memory |
| `rec`, `uni`, `tag`, array | always its slot: `lea rax, {p}`, or pass a pointer |
| float constant, module `var`, function, anything else | `asm.local` |

- A block may read and write every local it names: each is loaded before and written back after (a `#[noreturn]` block writes nothing back).
- A name never lands in a register the block writes anywhere, nor in another name's register, so `{n}` is safe beside fixed registers. A block that writes many registers pushes later names to memory.
- **On aarch64 and riscv64 use a name one way per block**: load and store it (`ldr x9, {a}`, `ld a0, {a}`) or use it as a register (`add x0, x0, {a}`). A load makes it memory, where the register form is `asm.syntax`.

## What the compiler infers

- Direction from each operand's position, and every register and flag an instruction writes, implicit ones included (`cpuid`, `rdtsc`, a `call`'s caller-saved set).
- Memory: every block is assumed to read and write any of it.
- Symbols: `call sym`, `bl sym`, `[rip + sym]`, `adr x9, sym`, `lla a0, sym` relocate and keep the target linked. `asm` names the object symbol, so it spells darwin's prefix (`call _main`). Quote a symbol with odd characters: `[rip + "odd}{name"]`.
- A call from a block meets the callee's convention by hand, unchecked. `ext`, `#[symbol]`, `#[export]`, `#[weak]` and `#[naked]` functions use the platform's. Others use Mach's own, so give a callee `#[symbol]`.
- A jump out of the block or a fault (`hlt`, `ud2`) never comes back, and code after a block that always leaves is unreachable.

## One block per architecture

A bare `$or` holds a portable fallback or a `$error`.

```mach
use std.runtime;

# the high 64 bits of a 64 by 64 bit product
fun mul_high(a: u64, b: u64) u64 {
    var hi: u64 = 0;
    $if ($mach.build.arch == $mach.arch.x86_64) {
        asm x86-64 {
            mov rax, {a}
            mul {b}                  # rdx:rax = rax * b
            mov {hi}, rdx
        }
    }
    $or ($mach.build.arch == $mach.arch.aarch64) {
        asm armv8-a {
            umulh {hi}, {a}, {b}
        }
    }
    $or ($mach.build.arch == $mach.arch.riscv64) {
        asm rv64i {
            mulhu {hi}, {a}, {b}
        }
    }
    $or {
        hi = ((a::u128 * b::u128) >> 64)::u64;
    }
    ret hi;
}

# arguments arrive in the ABI's registers and the block returns by hand
#[naked]
fun add_naked(a: i64, b: i64) i64 {
    $if ($mach.build.arch == $mach.arch.x86_64) {
        asm x86-64 {
            lea rax, [rdi + rsi]
            ret
        }
    }
    $or ($mach.build.arch == $mach.arch.aarch64) {
        asm armv8-a {
            add x0, x0, x1
            ret
        }
    }
    $or ($mach.build.arch == $mach.arch.riscv64) {
        asm rv64i {
            add a0, a0, a1
            ret
        }
    }
}

# the linux exit system call
#[noreturn]
fun leave(code: i64) {
    $if ($mach.build.arch == $mach.arch.x86_64) {
        #[noreturn]
        asm x86-64 {
            mov rdi, {code}
            mov eax, 60
            syscall
        }
    }
    $or ($mach.build.arch == $mach.arch.aarch64) {
        #[noreturn]
        asm armv8-a {
            ldr x0, {code}
            mov x8, 93
            svc 0
        }
    }
    $or ($mach.build.arch == $mach.arch.riscv64) {
        #[noreturn]
        asm rv64i {
            ld a0, {code}
            li a7, 93
            ecall
        }
    }
    $or {
        $error("no exit for this architecture");
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    leave(add_naked(40, 2) - 42 + mul_high(1, 1)::i64);
}
```

## Naked functions and `#[noreturn]`

`#[naked]` emits the blocks and nothing else: no frame, argument moves or return. It is the form for `_start`, interrupt handlers, context switches and x86 code-width switches.

- The body is only `asm` blocks and the `$if` choosing among them (`naked.body`).
- Its blocks bind no `{name}` (`asm.operand`): use ABI registers (rdi, rsi on sysv64, x0, x1, a0, a1).
- Falling off the end traps. Parameters and result are still checked at call sites.
- Not with `#[inline("always")]` or `#[constant_time]`. Refused on wasm and SPIR-V.
- A `#[noreturn]` function ends in a `#[noreturn]` block, a `noreturn` call or `$error`, else `noreturn.returns`.

## Stack and frame pointer

- A block may move the stack pointer (`push`, `sub sp, sp, 16`, `addi sp, sp, -16`) and still bind names: the function then keeps a frame pointer (rbp, x29, s0) and addresses locals off it.
- No block of a function that keeps its frame pointer may write it (`asm.unsupported`). Naked blocks bind nothing and may do anything.

## Extensions

An instruction beyond the baseline is admitted by any of the following, else `asm.extension`:

| Where | Covers | Spelling |
|---|---|---|
| target `ext` or `isa` in mach.toml | the program, and promises every host has it | `ext = ["popcnt"]`, `ext = ["x86-64-v2"]` |
| `#[extension("...")]` | one function | `#[extension("popcnt")]`, `("sb")`, `("zba")` |
| block head | one block | `asm x86-64,popcnt`, `asm armv8-a+sb`, `asm rv64gc_zba` |

- Names close over what they imply (`sse41` brings `ssse3`, `avx2` brings `avx`). `x86-64-v2`, `-v3` and `-v4` are bundles.
- **The program owns the run-time check.** A head or attribute permits emission, not that the CPU has it. Check `std.system.cpu.features()` or `cpuid` first. An `#[extension]` function is never inlined into a caller that admits less.
- `$mach.build.ext.<name>` is 1 when the target selects it. Ask only under an arch guard, since a name unknown to the arch is an error (`&&` short-circuits).

## Raw encodings

For an instruction with no mnemonic, emit bytes, in the target's byte order. A value too wide for its directive is refused, and one directive holds up to 256 bytes.

| Directive | x86-64 | aarch64, riscv64 |
|---|---|---|
| `.byte` | 1 | 1 |
| `.word` | **2** | **4** |
| `.long` | 4 | 4 |
| `.quad` | 8 | 8 |

- aarch64 emits whole 4-byte words and riscv64 whole 2-byte parcels, else `asm.syntax`.
- By default a directive clobbers every register, forcing spills. `:: writes(...)` states what it does write, and `writes()` nothing. Under-declaring is a miscompile the compiler cannot detect.
- Names are the target's (`rax`, `xmm0`, `x0`, `v0`, `a0`, `fa0`). `ebx` or `w0` means the whole register, and `v2.4s` is refused. `writes` is the only such clause, after data directives only.

```mach
use std.runtime;

fun popcount(x: u64) u64 {
    var n: u64 = 0;
    $if ($mach.build.arch == $mach.arch.x86_64 && $mach.build.ext.popcnt == 1) {
        asm x86-64 {
            popcnt {n}, {x}
        }
    }
    $or {
        var v: u64 = x;
        for (v != 0) {
            n = n + (v & 1);
            v = v >> 1;
        }
    }
    ret n;
}

# raw bytes stating what they write
fun tick() {
    asm x86-64 {
        .byte 0x0f, 0x31 :: writes(rax, rdx)    # rdtsc
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    tick();
    ret popcount(0xF0)::i64 - 4;
}
```

## Constant-time functions

In a `#[constant_time]` function the generated code of every block is checked at build (`secret.unverifiable`). See the `secrecy` topic.

- Every named local is its stack slot, never a register, so register-only forms cannot name one. Constants stay immediates.
- No branch, address or variable-time instruction on a secret, and no secret into a public local, result or argument.
- A secret may be stored only to a stack slot, a global whose type holds a secret, or through a pointer loaded straight from a `{name}` whose pointee is secret in every byte (`*^u64`, not `*u64`).
- No jump out to a symbol, no data directive (`asm.operand`), no `msr dit, 0` or `msr dit, xN`.

## WebAssembly and shaders

- On wasm32 the block is wasm text that starts and ends on an empty stack. Every `{name}` of a local is a pointer to it: `local.get {x}` then `i32.load`.
- SPIR-V has no assembler: any `asm` is `asm.unavailable`. Guard shared code with `$if ($mach.build.arch != $mach.arch.spirv)`. See the `gpu` topic.

## Refusals

| Key | Cause |
|---|---|
| `asm.isa_missing` | no head |
| `asm.head` | an architecture name (`x86_64`, `aarch64`), a head no set reads, another architecture's head outside an untaken arm, or a head that sets execution state |
| `asm.unterminated` | an unclosed comment or string hides the closing brace |
| `asm.syntax` | the parenthesised reason says which: unknown mnemonic or register (also a misplaced size keyword, or `[x9]` as an aarch64 `mov` source), "an operand is expected" (`[{p}]`), "the text is not expected here" (wrong comment marker, `::` after an instruction, an aarch64 name both loaded and used as a register), "the name stands for an address" (the riscv64 form of that), no size or two sizes for an operand, register of the wrong class, a named label, a directive short of a whole instruction unit |
| `asm.extension` | instruction not admitted |
| `asm.local` | `{name}` is not a local, parameter or integer constant |
| `asm.operand` | a naked block binds a name, a register is narrower than its value or of another class, or a constant-time function holds a data directive |
| `asm.unsupported` | `ret` or `iretq` in a framed function, writing the kept frame pointer, `.code16`/`.code32` outside a naked function |
| `asm.unavailable` | `asm` compiled for SPIR-V |
| `naked.body` | a non-`asm` statement in a naked body |
| `attribute.misplaced` | a statement attribute other than `#[noreturn]`, or `#[noreturn]` on a non-`asm` statement |
