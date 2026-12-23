# Inline assembly on aarch64

Arm's own syntax. Heads: `armv8-a`, `armv8-a+sb`, `armv8.2-a+sha2`, `armv8.4-a`. Comments are `//` or `/* */`, since `#` begins an immediate and is optional (`add x0, x0, #1` or `1`).

## Loads, stores and registers

- Memory is reached only by loads and stores: `ldr`/`str` (`w` registers 4 bytes, `x` 8), `ldrb`/`ldrh`/`strb`/`strh`, `ldp`/`stp` pairs. `mov` takes a register or immediate.
- Addressing: `[x9]`, `[x9, 16]`, pre-index `[sp, -16]!`, post-index `[x9], 8`.
- A `{name}` in a load or store is the whole address (`ldr x1, {m}` becomes `ldr x1, [sp, 16]`). Load and store a name, or use it as a register, never both in one block.
- Registers are `x0`-`x30`, `w0`-`w30`, `sp`, `xzr`, `v0`-`v31`.

## Vectors

- Arrangements `vN.16b`, `.8h`, `.4s`, `.2d` and halves `.8b`, `.4h`, `.2s`, shared by every operand of an instruction. `and`, `orr`, `eor`, `mov`, `mvn` exist only at `.16b` and `.8b`, `mul` not at `.2d`, float forms at `.4s`, `.2d` (`.8h` needs FEAT_FP16).
- Lists are braced: `ld1 {v0.16b}, [x9]`, `ld1 {v0.16b, v1.16b}, [x0]`, post-indexed `, 16` or `, x9`.
- Lanes are `vN.b[i]`, `.h[i]`, `.s[i]`, `.d[i]`: `ins v0.d[1], x9`, `dup v1.4s, w9`. `ext v0.16b, v1.16b, v2.16b, 8`.

## System registers, barriers and exceptions

- `mrs`/`msr` take a name in either case (`cntvct_el0`, `CNTFRQ_EL0`, `vbar_el1`) or any register's encoding `s<op0>_<op1>_c<n>_c<m>_<op2>` with `op0` 2 or 3 (`s3_3_c14_c0_2` is `cntvct_el0`). Access level is not checked: a wrong one traps at run time.
- PSTATE fields, by name only: `msr daifset, 0xf`, `daifclr`, `spsel`, `pan`, `uao`, `ssbs`, `dit`, `tco`. `msr dit, 1` needs FEAT_DIT (`armv8-a+dit` or `armv8.4-a`).
- `dmb` and `dsb` take `sy st ld ish ishst ishld nsh nshst nshld osh oshst oshld`. `isb` takes nothing or `sy`. `sb` needs `armv8-a+sb`.
- `svc 0` (kernel), `hvc 0` (hypervisor), `smc 0` (secure monitor). The last two clobber x0-x17 per SMCCC. Waits: `wfi` (idle loops), `wfe`, `yield`.
- A data directive emits whole 4-byte words: `.word 0xd503201f` is `nop`.

## Program

Build with `mach build . -t linux-aarch64`.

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
        dmb ish
    }
}

# sum n words with a post-indexed load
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

fun freq() u64 {
    var f: u64 = 0;
    asm armv8-a {
        mrs {f}, CNTFRQ_EL0
    }
    ret f;
}

# the linux write system call
fun write(fd: i64, buf: *u8, len: u64) i64 {
    var r: i64 = 0;
    asm armv8-a {
        ldr x0, {fd}
        ldr x1, {buf}
        ldr x2, {len}
        mov x8, 64
        svc 0
        str x0, {r}
    }
    ret r;
}

fun habits() { asm armv8-a { nop } }
# wrong: fun habits() { asm armv8-a { mov x10, [x9] } } -> asm.syntax
# wrong: fun habits() { asm armv8-a { nop  # note } } -> asm.syntax

fun twice(a: u64) u64 { var r: u64 = 0; asm armv8-a { add {r}, {a}, {a} } ret r; }
# wrong: fun twice(a: u64) u64 { var r: u64 = 0; asm armv8-a { ldr x9, {a}; add {r}, x9, {a} } ret r; } -> asm.syntax

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    habits();
    var a: [16]u8;
    var b: [16]u8;
    xor16(?a[0], ?b[0]);
    var xs: [3]u64 = [3]u64{1, 2, 3};
    print.printlnf("{} {} {}", sum(?xs[0], 3), freq(), twice(4));
    ret write(1, ?a[0], 0);
}
```
