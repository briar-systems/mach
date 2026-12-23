# Inline assembly on riscv64

Heads: `rv64i`, `rv64gc_zba`, `rv64i_zicntr`. Comments are `#` or `/* */`. Build with `mach build . -t linux-riscv64`.

## Registers, addresses and extensions

- ABI names (`a0`, `t0`, `s0`, `sp`, `ra`, `fa0`) or `x`/`f` numbers. An address is `offset(reg)`, never `[reg]`: `ld t3, 0(t0)`, `sw a0, 8(sp)`.
- A `{name}` in a load or store is the whole address (`ld a0, {m}` becomes `ld a0, 16(sp)`), elsewhere a register. Do not use one name both ways in a block.
- The default linux selection is rv64gc (`m a f d c zicsr zifencei`). `zba`, `zbb`, `zicond`, `zicntr` and the rest come from the head, `#[extension]` or the target.
- With `c` selected, instructions compress where a form exists. A data directive emits whole 2-byte parcels, and `.word` is 4 bytes.

## Pseudo-instructions and jumps

- The assembler's pseudos work: `li` (shortest sequence), `mv`, `la`, `lla`, `beqz`, `nop`, `ret` (naked only), `j`, `call`, `tail`.
- `j` and `jal sym` reach 1 MiB either way, so use `call` or `tail` (2 GiB, may use a PLT stub) for another module or a shared object. `jal t0, sym` names the link register. A branch to a symbol is relaxed to an inverted branch over a `j`.

## CSRs and system instructions

- `csrr`, `csrw`, `csrs`, `csrc`, `csrrw`, `csrrs`, `csrrc` take a name (`mstatus`, `mtvec`, `stvec`) or any 12-bit number (`csrr a0, 0xc01` is `time`). The immediate forms (`csrwi`, `csrsi`, `csrci`, `csrrwi`...) take 0 to 31.
- `rdtime`, `rdcycle`, `rdinstret` need `zicntr`.
- `ecall` enters the kernel: number in `a7`, arguments from `a0`, result in `a0`. Privilege is not checked: a CSR out of reach traps at run time.

## Program

```mach
use std.print;
use std.runtime;

# sum n words
fun sum(xs: *u64, n: u64) u64 {
    var total: u64 = 0;
    asm rv64i {
        ld t0, {xs}
        ld t1, {n}
        li t2, 0
    1:
        beqz t1, 2f
        ld t3, 0(t0)
        # wrong: ld t3, [t0] -> asm.syntax
        add t2, t2, t3
        addi t0, t0, 8
        addi t1, t1, -1
        j 1b
    2:
        sd t2, {total}
    }
    ret total;
}

# zba is not in the default selection, so the head adds it
fun index(base: u64, i: u64) u64 {
    var r: u64 = 0;
    asm rv64gc_zba {
    # wrong: asm rv64i { -> asm.extension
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

# the linux write system call
fun write(fd: i64, buf: *u8, len: u64) i64 {
    var r: i64 = 0;
    asm rv64i {
        ld a0, {fd}
        ld a1, {buf}
        ld a2, {len}
        li a7, 64
        ecall
        sd a0, {r}
    }
    ret r;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var xs: [3]u64 = [3]u64{1, 2, 3};
    print.printlnf("{} {} {}", sum(?xs[0], 3), index(100, 2), hart_time());
    ret write(1, ?argv[0][0], 0);
}
```
