# Mach inline assembly

An `asm` block holds the real instructions of one instruction set, in that set's own syntax, with the function's locals named as `{name}`. It is an honest assembler: one line is one machine instruction (or that assembler's own pseudo-instruction), there are no portable pseudo-ops, and each architecture gets its own block chosen by `$if`. The compiler reads every instruction, so a block declares no inputs, outputs or clobbers.

## Rules where other habits go wrong

1. **No operand lists, no clobber list.** GCC's `asm("..." : "=r"(x) : "r"(y) : "rax")` and Rust's `asm!(... in(reg) y, out("rax") _)` have no Mach form. Write the local inside the instruction as `{name}`. The compiler infers what is read and written from each opcode, and keeps live values out of every register and flag the block writes.

2. **The head is mandatory and is an instruction-set selection, not an architecture name.** `x86-64`, `armv8-a`, `rv64i`, optionally with extensions (`x86-64,popcnt`, `armv8-a+sb`, `rv64gc_zba`).
   ```text
   # wrong: asm { -> asm.isa_missing
   # wrong: asm x86_64 { -> asm.head
   ```

3. **A block that survives comptime must be for the build's architecture.** The line below is refused in an x86-64 build when no `$if` discards it. Put each architecture's block in its own `$if ($mach.build.arch == ...)` arm. A block in an arm not taken is only lexed, never checked against the target.
   ```text
   # wrong: asm armv8-a { -> asm.head
   ```

4. **Each architecture's real syntax.** x86-64 is Intel order (destination first, no `%`, no `$`). On aarch64 memory goes through `ldr`/`str`, never `mov`. On RISC-V an address is `offset(reg)`, never `[reg]`.
   ```text
   # wrong: mov x10, [x9] -> asm.syntax
   # wrong: ld t1, [t0] -> asm.syntax
   ```

5. **Never dereference a `{name}`.** A name may be placed in memory, so `[{p}]` has no meaning. Load the pointer into a scratch register first, then dereference that.
   ```text
   # wrong: mov rax, [{p}] -> asm.syntax
   ```

6. **Width comes from the register, not from the local.** `mov eax, {a}` reads the low 32 bits of an `i64`, and `mov {r}, eax` into an `i64` writes only its low 4 bytes and leaves the rest. Match the register to the local's type (`rax`/`x9` for 64-bit, `eax`/`w9` for 32-bit). A size keyword never goes before a `{name}`.
   ```text
   # wrong: movzx eax, byte {b} -> asm.syntax
   # wrong: mov qword {a}, 1 -> asm.syntax
   ```

7. **On aarch64 and RISC-V use a name one way per block.** Either load/store it (`ldr x9, {a}`, `ld a0, {a}`) or use it as a register operand (`add x9, x9, {a}`), not both. The load makes it memory, where the register form fails.
   ```text
   # wrong: ldr x9, {a}; add x9, x9, {a} -> asm.syntax
   ```

8. **Comments are the dialect's, not Mach's.** x86 and RISC-V use `#`. aarch64 uses `//`, and `#` begins an immediate there (`add x0, x0, #1`, or bare `1`). All three take `/* ... */`.
   ```text
   # wrong: nop  # note -> asm.syntax
   ```

9. **Numbered labels only.** Define `1:`, branch to `1b` (nearest behind) or `1f` (nearest ahead). A block can be inlined twice, so a named label would be defined twice.
   ```text
   # wrong: top: -> asm.syntax
   ```

10. **No `ret` in an ordinary function.** It would skip the epilogue. Fall out of the block and `ret` from Mach. Only a `#[naked]` function's block returns by hand.
    ```text
    # wrong: ret -> asm.unsupported
    ```

11. **Extension instructions must be admitted** by the target, the function's `#[extension(...)]`, or the block's head. See [Extensions](#extensions).
    ```text
    # wrong: asm x86-64 { popcnt rax, rcx } -> asm.extension
    ```

12. **Only locals, parameters and integer constants are names.** A module `var` `G` is refused, and so is a float constant `K`.
    ```text
    # wrong: mov rax, {G} -> asm.local
    # wrong: mov rax, {K} -> asm.local
    ```

13. **`mach check` does not read instructions.** It reports a bad head, an unresolved `{name}` or module `var`, and a naked block's binding, but `asm.syntax`, `asm.extension`, `asm.unsupported` and a float constant's `asm.local` appear only at `mach build`. Build every target a block is written for: `mach build .`, `mach build . -t linux-aarch64`, `mach build . -t linux-riscv64` (a cross build does not run anything). An `asm.syntax` error points at the block's `asm` line, so the parenthesised reason is the only locator.

## The block

```text
asm <head> {
    <statements in the head's dialect>
}
```

| Instruction set | Heads | Line comment | Memory operand |
|---|---|---|---|
| x86-64 | `x86-64`, `x86-64,avx2`, `x86-64-v2` | `#` | `[base + index*scale + disp]` |
| aarch64 | `armv8-a`, `armv8-a+sb`, `armv8.2-a+sha2`, `armv8.4-a` | `//` | `[xN]`, `[xN, 8]`, `[xN], 8` (post-index) |
| riscv64 | `rv64i`, `rv64gc_zba`, `rv64i_zicntr` | `#` | `offset(reg)` |
| WebAssembly | `mvp`, `wasm1,simd128` | `;;` | stack machine, see below |

- A statement is an instruction, a numbered label, or a data directive. `;` separates statements on one line. Mnemonics and register names ignore case.
- The body is found by the dialect's lexer, so a `{` or `}` inside a comment, string or character constant (`'}'`) is text. Every other brace balances, as `{name}` and aarch64's `{v0.16b}` do.
- **A head only widens.** The block reads under the function's admitted set plus what the head adds. `asm rv64i { mulhu ... }` builds on linux-riscv64 because the target already selects `m`, and `asm armv8-a { ld1 ... }` builds because the target selects SIMD. The head never narrows and never sets execution state: `asm rv32i` on riscv64 is refused with `asm.head` ("the head sets execution state").
- A head no instruction set reads (`x86-65`) is refused with `asm.head` on every target, even inside an arm not taken, because the body's end cannot be found.
- `#[noreturn]` written before an `asm` statement marks a block that never falls through. It is the only decorator a statement takes.
- Where std already wraps the operation, call std: `std.sync.atomic` (`load`, `store`, `cas`, `fetch_add`, `exchange`, `fence`, `spin_hint`), `std.system.cpu.features()` for run-time extension detection. See `mach skill std`.

## Operands: `{name}`

`{name}` names a local, a parameter, a module `val` or comptime parameter, in scope. Only an identifier in braces outside comments and strings is a name.

| What it names | Placed as |
|---|---|
| integer constant (module `val`, `$n` comptime parameter, a local whose value is known there) | an immediate where the instruction takes one, else a register, else memory |
| integer, pointer, float or vector local, when every instruction naming it takes a register of its class | a register (general for integers and pointers, float/vector for floats and vectors) |
| the same, when any instruction naming it takes memory only (`ldr`, `ld`, `sd`) | memory (its slot) |
| integer wider than the word (an `i64` on a 32-bit target) | memory |
| `rec`, `uni`, `tag` or array | always its slot, so take its address with `lea rax, {p}` or pass a pointer |
| float constant, module `var`, anything else | refused, `asm.local` |

- **Read before, written back after.** A block may read and change any local it names, whatever it was placed in. A `#[noreturn]` block writes nothing back.
- **Placement avoids the block's own registers.** A name never lands in a register the block writes, before or after reading the name, nor in another name's register. When a block writes so many registers that names do not fit, the later names go to memory. So a register operand `{n}` is always safe to mix with fixed registers the block uses.
- **A module global** is reached by symbol, not by name. Give it a `#[symbol]` and address it in the dialect's own way. This program is x86-64 only (`mach build .`):

```mach
use std.runtime;

#[symbol("app_counter")]
var counter: i64 = 0;

fun bump() {
    asm x86-64 {
        inc qword [rip + app_counter]
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    bump();
    bump();
    ret counter;
}
```

## What the compiler infers

- **Direction.** An operand's position in its instruction says whether it is read, written or both.
- **Clobbers.** Every register and flag each instruction writes, including implicit ones (`cpuid` writes eax, ebx, ecx, edx, `rdtsc` writes edx:eax, a `call` writes every caller-saved register). Live values are kept out of them.
- **Memory.** Every block is assumed to read and write any memory. There is no `"memory"` clobber to add.
- **Symbols.** `call sym`, `bl sym`, `call sym` (riscv), `[rip + sym]`, `adr x9, sym`, `lla a0, sym` become relocations, and the link keeps the target. A symbol with characters outside a bare name is written in quotes: `lea rax, [rip + "odd}{name"]`.
- **Control that leaves.** A jump out of the block or a fault (`hlt`, `ud2`) never comes back, and the compiler owes that path nothing. Code after a block that always leaves is unreachable.

## One block per architecture

`$if` on `$mach.build.arch` picks the block, and a bare `$or` holds a portable fallback or a `$error` (see `mach skill comptime`). This program builds for linux-x86_64, linux-aarch64 and linux-riscv64:

```mach
use std.print;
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
            umulh {hi}, {a}, {b}     // aarch64 comments start with //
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

# write(2) on linux, one block per architecture
fun write(fd: i64, buf: *u8, len: u64) i64 {
    var r: i64 = 0;
    $if ($mach.build.arch == $mach.arch.x86_64) {
        asm x86-64 {
            mov rdi, {fd}
            mov rsi, {buf}
            mov rdx, {len}
            mov eax, 1
            syscall
            mov {r}, rax
        }
    }
    $or ($mach.build.arch == $mach.arch.aarch64) {
        asm armv8-a {
            ldr x0, {fd}
            ldr x1, {buf}
            ldr x2, {len}
            mov x8, 64
            svc 0
            str x0, {r}
        }
    }
    $or ($mach.build.arch == $mach.arch.riscv64) {
        asm rv64i {
            ld a0, {fd}
            ld a1, {buf}
            ld a2, {len}
            li a7, 64
            ecall
            sd a0, {r}
        }
    }
    $or {
        $error("no write for this architecture");
    }
    ret r;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{:x}", mul_high(0xFFFF_FFFF_FFFF_FFFF, 0x10));
    var msg: [3]u8 = [3]u8{104, 105, 10};
    write(1, ?msg[0], 3);
    ret 0;
}
```

On aarch64 and RISC-V the system-call blocks load each name with `ldr`/`ld`, so each is its memory slot. `mov x0, {fd}` and `mv a0, {fd}` are also valid, placing the name in a register the block does not write. A block that writes every argument register leaves few registers for names, so many of them go to memory anyway.

## x86-64

- Blocks are masc, mach's own assembly, not nasm or GNU as: Intel operand order (`mov dst, src`), registers bare, immediates bare, hex as `0x..`, and one spelling per form. Text ported from another assembler may need respelling.
- **Operand sizes.** A register states its width. A memory operand states none, so where the instruction does not settle it write `byte`, `word`, `dword` or `qword` (with or without `ptr`) before the bracket: `movzx eax, word [rcx]`, `movsxd rax, dword [rcx]`, `mov dword [rcx], 1`, `neg qword [rcx]`. A size on a register, a size that contradicts a register operand, two register widths in one instruction (`add rax, ecx`) and an unsized `movzx` source are all `asm.syntax`. A four-byte sign-extending load is `movsxd`, not `movsx`.
- `[rip + sym]` is RIP-relative. A bare `[sym]` is the absolute address. `fs:[0x28]` and `gs:[rbx + 8]` are segment-relative (only on a bracketed operand, not on a `{name}`, not on `lea`).
- `call`/`jmp` take a symbol, a 64-bit register, or memory. `jmp eax` is refused.
- Far transfers: `jmp sel:off` and `call sel:off` (16- and 32-bit code only, refused under `.code64`; `jmp dword sel:off` in 16-bit code is the 32-bit offset form), `jmp far word|dword|qword [mem]` and `call far ...` for an m16:16, m16:32 or m16:64 pointer (the size word is required, and m16:64 is Intel only, so portable 64-bit code writes `dword`), `retf` and `retfq`. There is no `ljmp` or `lcall`.
- String instructions take a width suffix and no operands: `rep movsb`, `rep stosq`, `repne scasb`. They read and write rsi, rdi, rcx as the manual says. The direction flag is assumed clear, so a block that sets it clears it with `cld` before it ends.
- Privileged and system instructions are available: `cli`, `sti`, `hlt`, `in`/`out`, `rdmsr`/`wrmsr`, `lidt`, `swapgs`, `mov cr3, rax`, `mov eax, cs`. `iretq` is refused in a framed function like `ret`. Access rights are not checked.
- `.code16`/`.code32`/`.code64` switch the width only inside a `#[naked]` function, and the block must end at the width it started. Elsewhere `asm.unsupported`. `lgdt`, `lidt`, `sgdt` and `sidt` are spelled the same at every width.
- Vector registers `xmm0`-`xmm15` (and `ymm`/`zmm` under their extensions). A float or vector local is placed in an xmm register when every instruction naming it takes one: `addsd {o}, {x}` with `o, x: f64`, `mulps {o}, {x}` with `f32x4`.

x86-64 only (`mach build .`):

```mach
use std.print;
use std.runtime;

# x86: does the processor have popcnt (cpuid leaf 1, ecx bit 23)
fun has_popcnt() u32 {
    var c: u32 = 0;
    asm x86-64 {
        mov eax, 1
        xor ecx, ecx
        cpuid
        mov {c}, ecx
    }
    ret (c >> 23) & 1;
}

# admits popcnt for this function's blocks. the caller checks the processor first
#[extension("popcnt")]
fun count_hw(x: u64) u64 {
    var n: u64 = 0;
    asm x86-64 {
        popcnt {n}, {x}
    }
    ret n;
}

fun count(x: u64) u64 {
    if (has_popcnt() == 1) { ret count_hw(x); }
    var n: u64 = 0;
    var v: u64 = x;
    for (v != 0) {
        n = n + (v & 1);
        v = v >> 1;
    }
    ret n;
}

# sized memory operands and a string store
fun fill(dst: *u8, n: u64, b: u8) {
    asm x86-64 {
        mov rdi, {dst}
        mov rcx, {n}
        mov al, {b}
        rep stosb
    }
}

fun first_word(p: *u16) u32 {
    var r: u32 = 0;
    asm x86-64 {
        mov rcx, {p}
        movzx eax, word [rcx]
        mov {r}, eax
    }
    ret r;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var buf: [8]u8 = [8]u8{0, 0, 0, 0, 0, 0, 0, 0};
    fill(?buf[0], 8, 0x41);
    var w: u16 = 0x1234;
    print.printlnf("{} {} {:x}", count(0xFF), buf[7], first_word(?w));
    ret 0;
}
```

### Code width

A naked function's block reads each statement after `.code16`, `.code32` or `.code64` as code of that width, which is how a boot path from real mode to long mode is written. The rows are those of that width, under one spelling at every width:

- `lgdt`, `lidt`, `sgdt` and `sidt` take a 16-bit address under `.code16` and a 32-bit one under `.code32`, with no suffix.
- A register or instruction that exists only in 64-bit code (`rax`, `r8`) is refused below `.code64` the same way.
- A direct far jump is `jmp sel:off` and a direct far call `call sel:off`, both below `.code64` only, since 64-bit code has no direct far transfer. Through memory they are `jmp far` and `call far` with a size word, and `retf` and `retfq` return far (see Far transfers above).
- A block in a `#[noreturn]` function needs its own `#[noreturn]`, or the body can reach its end (`noreturn.returns`). A block that switches modes never comes back, so it is the usual case.
- A 16-bit far jump or call stores its target as a 16-bit offset, which fits only when the code is linked below 64 KiB. Set the target's `base` (`base = "0x7c00"` in its table, or `--set base=0x7c00`) so the boot code lands there.

`--target freestanding-x86_64 --isa x86-64 --set base=0x7c00`:

```mach
# real mode to protected mode to long mode, entered at 0x7c00. 0x7e00 holds the
# gdt's pseudo-descriptor and 0x1000 the page tables, set up before this runs
#[naked]
#[noreturn]
#[symbol("_start")]
fun boot() {
    #[noreturn]
    asm x86-64 {
    .code16
        cli
        lgdt [0x7e00]
        mov eax, cr0
        or eax, 1                   # PE
        mov cr0, eax
        jmp 0x08:1f                 # cs: the 32-bit code selector
    .code32
    1:
        mov ax, 0x10
        mov ds, ax
        mov ss, ax
        mov eax, cr4
        or eax, 0x20                # PAE
        mov cr4, eax
        mov eax, 0x1000
        mov cr3, eax
        mov ecx, 0xc0000080         # EFER
        rdmsr
        or eax, 0x100               # LME
        wrmsr
        mov eax, cr0
        or eax, 0x80000000          # PG
        mov cr0, eax
        jmp 0x18:2f                 # cs: the 64-bit code selector
    .code64
    2:
        mov rsp, 0x7c00
        jmp kmain
    }
}

#[symbol("kmain")]
#[noreturn]
fun kmain() {
    for { }
}
```

## aarch64

- Arm's own syntax. Memory only through loads and stores: `ldr`/`str` (`w` registers for 4 bytes, `x` for 8, `ldrb`/`ldrh`/`strb`/`strh` for narrower), `ldp`/`stp` for pairs. `mov` is register or immediate only.
- Addressing: `[x9]`, `[x9, 16]`, pre-index `[sp, -16]!`, post-index `[x9], 8`. Immediates take an optional `#`.
- A `{name}` in a load or store stands for the whole address, as `ldr x1, {m}` becomes `ldr x1, [sp, 16]` or `[x29, -16]`.
- Registers are their own names: `x29`, `x30`, `sp`, `xzr`, `w0`.
- Vectors: `vN.16b`, `vN.8h`, `vN.4s`, `vN.2d` (and 64-bit halves `.8b`, `.4h`, `.2s`). Lists are braced: `ld1 {v0.16b}, [x9]`, `ld1 {v0.16b, v1.16b}, [x0]`. Lanes: `vN.s[1]`, `ins vD.d[1], x9`, `dup vD.4s, w9`.
- System registers by name or encoding: `mrs x0, cntvct_el0`, `mrs x1, CNTFRQ_EL0`, `msr vbar_el1, x2`, `mrs x0, s3_3_c14_c0_2`. PSTATE fields: `msr daifset, 0xf`. Access level is not checked.
- Barriers: `dmb ish`, `dsb nsh`, `isb`. `sb` needs FEAT_SB (`armv8-a+sb`). `msr dit, 1` needs FEAT_DIT (`armv8-a+dit` or `armv8.4-a`).
- Exceptions and waits: `svc 0`, `hvc 0`, `smc 0` (the last two clobber x0-x17 per SMCCC), `wfi`, `wfe`, `yield`.
- `.word` is 4 bytes here, and a data directive must emit whole 4-byte words.

aarch64 only (`mach build . -t linux-aarch64`):

```mach
use std.print;
use std.runtime;

# xor 16 bytes of b into a
fun xor16(a: *u8, b: *u8) {
    asm armv8-a {
        ldr x9, {a}
        ldr x10, {b}
        ld1 {v0.16b}, [x9]
        ld1 {v1.16b}, [x10]
        eor v0.16b, v0.16b, v1.16b
        st1 {v0.16b}, [x9]
    }
}

# sum n u64 words with a post-indexed load
fun sum(xs: *u64, n: u64) u64 {
    var total: u64 = 0;
    asm armv8-a {
        ldr x9, {xs}
        ldr x10, {n}
        mov x11, 0
    1:
        cbz x10, 2f
        ldr x12, [x9], 8          // load, then x9 += 8
        add x11, x11, x12
        sub x10, x10, 1
        b 1b
    2:
        str x11, {total}
    }
    ret total;
}

fun fence() {
    asm armv8-a {
        dmb ish
    }
}

fun freq() u64 {
    var f: u64 = 0;
    asm armv8-a {
        mrs {f}, CNTFRQ_EL0
    }
    ret f;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var a: [16]u8 = [16]u8{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16};
    var b: [16]u8 = [16]u8{1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1};
    xor16(?a[0], ?b[0]);
    var xs: [3]u64 = [3]u64{1, 2, 3};
    fence();
    print.printlnf("{} {} {}", a[0], sum(?xs[0], 3), freq());
    ret 0;
}
```

## riscv64

- Registers by ABI name (`a0`, `t0`, `s0`, `sp`, `ra`, `fa0`) or `x`/`f` number. Addresses are `offset(reg)`: `ld t3, 0(t0)`, `sw a0, 8(sp)`.
- A `{name}` in a load or store stands for the whole address (`ld a0, {m}` becomes `ld a0, 16(sp)`). In a register position it gets a general register.
- The assembler's pseudo-instructions are the real assembler's and are allowed: `li`, `mv`, `j`, `call`, `tail`, `la`, `lla`, `beqz`, `ret` (in a naked function), `nop`. `li` picks the shortest sequence.
- Jumps: `j`/`jal sym` reach plus or minus 1 MiB, `call`/`tail sym` reach plus or minus 2 GiB and may go through a PLT stub. Branches to numbered labels resolve in place.
- CSRs by name or 12-bit number: `csrr a0, mstatus`, `csrw stvec, a1`, `csrr a0, 0xc01`. `rdtime`, `rdcycle`, `rdinstret` need `zicntr` (`asm rv64i_zicntr`).
- When the target selects `c`, instructions are compressed where a compressed form exists. `.word` is 4 bytes, and a data directive must emit whole 2-byte parcels.
- The default linux-riscv64 selection is rv64gc (`$mach.build.ext` answers 1 for `m a f d c zicsr zifencei`). Anything else, such as `zba`, `zbb` or `zicond`, comes from the head, `#[extension]` or the target.

riscv64 only (`mach build . -t linux-riscv64`):

```mach
use std.print;
use std.runtime;

# sum n u64 words: addresses are offset(register)
fun sum(xs: *u64, n: u64) u64 {
    var total: u64 = 0;
    asm rv64i {
        ld t0, {xs}
        ld t1, {n}
        li t2, 0
    1:
        beqz t1, 2f
        ld t3, 0(t0)
        add t2, t2, t3
        addi t0, t0, 8
        addi t1, t1, -1
        j 1b
    2:
        sd t2, {total}
    }
    ret total;
}

# zba is not in the default linux-riscv64 selection, so the head adds it
fun index(base: u64, i: u64) u64 {
    var r: u64 = 0;
    asm rv64gc_zba {
        sh3add {r}, {i}, {base}    # base + i * 8
    }
    ret r;
}

fun hart_time() u64 {
    var t: u64 = 0;
    asm rv64i_zicntr {
        rdtime {t}
    }
    ret t;
}

fun time_csr() u64 {
    var t: u64 = 0;
    asm rv64i {
        csrr {t}, 0xc01      # the time csr by number
    }
    ret t;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var xs: [3]u64 = [3]u64{1, 2, 3};
    print.printlnf("{} {} {}", sum(?xs[0], 3), index(100, 2), hart_time() <= time_csr());
    ret 0;
}
```

## WebAssembly and shaders

- On wasm32 the head is `mvp` or `wasm1,...` and the body is masc's wasm text. The block starts and ends on an empty stack, and every `{name}` is a pointer to the local's storage, read with `local.get {x}` then `i32.load`.
- A shader target (SPIR-V) has no assembler. Any `asm` block compiled for it is refused with `asm.unavailable`, so guard shared code with `$if ($mach.build.arch != $mach.arch.spirv)`. See `mach skill gpu`.

## Extensions

An instruction that needs an extension beyond the baseline is admitted by any of:

| Where | Scope | Spelling |
|---|---|---|
| target `ext` (or `isa`) in mach.toml | whole program, and a promise every host has it | `ext = ["popcnt"]`, `ext = ["x86-64-v2"]` |
| `#[extension("...")]` on a function | that function's blocks and code | `#[extension("popcnt")]`, `#[extension("sb")]`, `#[extension("zba")]` |
| the block's head | that block alone | `asm x86-64,popcnt`, `asm x86-64-v2`, `asm armv8-a+sb`, `asm rv64gc_zba`, `asm rv64i_zicntr` |

- Names are closed over what they imply (`sse41` brings `ssse3`, `avx2` brings `avx`). x86 levels `x86-64-v2`/`-v3`/`-v4` are bundles of members.
- **The program owns the run-time check.** The head and `#[extension]` say the instruction may be emitted, never that the processor has it. Call an outlier only after checking (`cpuid`, or `std.system.cpu.features()` for the extensions std reports, such as `.aes` and `.sha` on x86_64). An `#[extension]` function is never inlined into a caller that admits less.
- `$mach.build.ext.<name>` is 1 when the target selects the extension. Ask it only under an architecture guard, since an unknown name for the build's architecture is an error (`&&` short-circuits at comptime).
- **Diagnostic quirk.** An unadmitted extension instruction written with literal registers (`popcnt rax, rcx`) gives `asm.extension` naming the extension. The same instruction with a `{name}` operand (`popcnt {n}, {x}`, `rdtime {t}`, `sh3add {r}, {i}, {b}`) gives `asm.syntax` with "the name stands for an address where the operand is no address". The cure is the same: admit the extension.

```mach
use std.print;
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

fun lvl(x: u64) u64 {
    var n: u64 = 0;
    $if ($mach.build.arch == $mach.arch.x86_64) {
        asm x86-64-v2 {
            popcnt {n}, {x}
        }
    }
    $or ($mach.build.arch == $mach.arch.aarch64) {
        asm armv8.4-a {
            msr dit, 1
        }
    }
    ret n;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {}", popcount(0xF0), lvl(7));
    ret 0;
}
```

## Naked functions and `#[noreturn]` blocks

`#[naked]` emits the function's blocks and nothing else: no frame, no argument moves, no return.

- The body holds only `asm` blocks and the `$if` choosing among them. Any other statement is `naked.body`.
- Its blocks bind no `{name}` (`asm.operand`). Arguments are in the ABI's registers (rdi, rsi on sysv64, x0, x1 on aarch64, a0, a1 on riscv64), and the block writes the result register and returns by hand.
- Falling off the end reaches a trap. Parameters and result are still checked at call sites.
- Not with `#[inline("always")]` or `#[constant_time]`. Refused on wasm and SPIR-V.
- It is the form for `_start`, interrupt handlers (`iretq`), context switches and code-width switches.

A `#[noreturn]` function must end in a `#[noreturn]` block, a call to a `noreturn` function or `$error`:

```mach
use std.runtime;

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
    leave(add_naked(40, 2) - 42);
}
```

## Stack pointer and frame pointer

- A block may move the stack pointer (`push`/`pop`, `sub sp, sp, 16`, `addi sp, sp, -16`) and still bind names: the function then keeps its frame pointer (rbp, x29, s0) and addresses locals off it.
- A block in a function that keeps its frame pointer may never write that register, bound names or not: `asm.unsupported` ("writes the frame pointer"). A block that moves sp and writes rbp, x29 or s0 hits this.
- A naked function's block binds nothing, so it may do anything with sp.

```mach fragment
var x: i64 = 0;
asm armv8-a {
    stp x1, x2, [sp, -16]!
    ldr x9, {x}               // addressed off x29, not sp
    ldp x1, x2, [sp], 16
}
```

## Raw encodings

For an instruction with no mnemonic, emit its bytes. Values are in the target's byte order.

| Directive | x86-64 | aarch64, riscv64 |
|---|---|---|
| `.byte` | 1 | 1 |
| `.word` | 2 | 4 |
| `.long` | 4 | 4 |
| `.quad` | 8 | 8 |

- By default a raw encoding clobbers every register in every bank, which forces spills. Declare what it writes with `:: writes(...)`, in the target's register names. `writes()` declares nothing written. A wrong declaration is a miscompile the compiler cannot detect.
- `writes` is the only attribute, and the clause goes only after a data directive. Lane arrangements are not register names (`writes(v2.4s)` is refused). A width spelling names the whole register (`writes(ebx)` is all of rbx).
- aarch64 emits whole 4-byte words and riscv64 whole 2-byte parcels, else `asm.syntax`.
- A `#[constant_time]` function refuses data directives entirely. See `mach skill secrecy`.

```mach
use std.runtime;

fun across(a: i64) i64 {
    $if ($mach.build.arch == $mach.arch.x86_64) {
        asm x86-64 {
            .byte 0x0f, 0x31 :: writes(rax, rdx)    # rdtsc
        }
    }
    $or ($mach.build.arch == $mach.arch.aarch64) {
        asm armv8-a {
            .word 0xd503201f :: writes()            // nop
        }
    }
    $or ($mach.build.arch == $mach.arch.riscv64) {
        asm rv64i {
            .word 0xc0102573 :: writes(a0)          # csrr a0, time
        }
    }
    $or {
        $error("no assembly block for this architecture");
    }
    ret a + 1;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    if (across(argc + 40) != 42) { ret 1; }
    ret 0;
}
```

## Refusals

| Key | Seen when | What to do |
|---|---|---|
| `asm.isa_missing` | `asm { ... }` or `asm` with no head | write a head: `asm x86-64 {` |
| `asm.head` | head is an architecture name (`x86_64`, `aarch64`), no set reads it (`x86-65`), it names another architecture than the build's outside an untaken `$if` arm ("unknown extension", "unknown architecture"), or it sets execution state (`rv32i` on riscv64) | use a selection (`x86-64`, `armv8-a`, `rv64i`), guard per arch with `$if` |
| `asm.unterminated` | the dialect never closes the body, as after an unclosed `/*` | close the comment or string |
| `asm.syntax` | the block cannot be read. The parenthesised reason says why: "no instruction has this mnemonic", "no register has this name" (also a size keyword in the wrong place, or `[x9]` as a `mov` source on aarch64), "an operand is expected here" (`[{p}]`), "the text is not expected here" (wrong comment marker, `::` after an instruction, an aarch64 name used both in `ldr` and as a register), "the operand states no size, and more than one size reads it", "the register is of the wrong class", "the label is defined by name", "the name stands for an address where the operand is no address" (a riscv64 name used both in `ld` and as a register, or an unadmitted extension instruction with `{name}` operands), "the directive's bytes are not a whole number of the set's instruction unit" | fix the instruction to the real assembler's syntax |
| `asm.extension` | an instruction's extension is not admitted | add it to the head, `#[extension]` or the target's `ext`, and check the processor at run time |
| `asm.local` | `{name}` is not a local, parameter or integer constant in scope | copy the value to a local, or reach a global by `#[symbol]` |
| `asm.operand` | a `#[naked]` block binds a `{name}`, or a data directive in a constant-time function | read arguments from ABI registers |
| `asm.unsupported` | `ret` or `iretq` in a framed function, writing the kept frame pointer, `.code32` outside a naked function | return from Mach, leave the frame register alone, use `#[naked]` |
| `asm.unavailable` | any `asm` on SPIR-V | guard with `$if` |
| `naked.body` | a non-`asm` statement in a `#[naked]` body | keep only `asm` and `$if` |
| `decorator.misplaced` | a decorator other than `#[noreturn]` on a statement, or `#[noreturn]` on a non-`asm` statement | |
