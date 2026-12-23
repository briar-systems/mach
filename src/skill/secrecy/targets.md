# Constant time by target

What each architecture and extension offers `#[constant_time]` code, and what is refused where. Build every target you ship (`mach build -t <target>`): `mach check` reports none of this.

## What builds

| Target | `soft` | `hard` | Secret multiply under constant time | Secret float move |
|---|---|---|---|---|
| x86-64, any OS | builds | builds | always constant time | admitted |
| linux aarch64 | builds, DIT switched where the processor has it | needs `ext = ["dit"]` | needs DIT (`soft` builds either way) | admitted under DIT |
| darwin aarch64 | builds | builds (DIT in baseline) | constant time | admitted |
| windows aarch64 | builds, runs without DIT | needs `dit` | needs DIT (`soft` builds either way) | admitted under DIT |
| freestanding aarch64 | builds, DIT only as described below | needs `dit` | needs DIT | admitted under DIT |
| riscv64, riscv32 | builds | needs `zkt` | needs `m` and `zkt` (`soft` admits it without `zkt`) | refused (`secret.unverifiable`) |
| wasm | builds, warning `secret.target_unenforceable` (the runtime picks the instructions) | `secret.target_unguaranteed` | | |
| SPIR-V | `secret.target_unverifiable` | refused | | |

Covered (a working feature): linux x86-64 and linux aarch64. All others are experimental, darwin, windows, uefi, freestanding and riscv included: the same checks run without the same cross-checking. The independent analyzers (BINSEC checkct, valgrind ctgrind) have run on linux x86-64, and only checkct on linux aarch64. Neither covers instruction latency. Compile for SPIR-V only with public data.

## Selecting a timing extension

Per target in `mach.toml`:

```toml
[target.linux-aarch64-dit]
arch = "aarch64"
sys  = "linux"
abi  = "aapcs64"
ext  = ["dit"]

[target.linux-riscv64-zkt]
arch = "riscv64"
sys  = "linux"
abi  = "lp64d"
ext  = ["zkt"]
```

Selecting an extension asserts that every machine the binary runs on has it. `zkt` changes no instruction and there is no mode to turn on. `dit` is a per-thread mode that each constant-time function still switches itself.

## `hard`

Decided at compile time only. aarch64 needs `dit` in the baseline, `isa` or `ext`. riscv needs `zkt`. x86-64 passes. The mode is required whatever the function holds: a `hard` function with no multiply is refused too, and a `ct_mul` test inside it cannot avoid the refusal.

## `soft` and the DIT bit on aarch64

A `soft` function entered with DIT off sets it (`msr dit, 1`, `dsb nsh`, `isb sy`) and restores it on return. One entered with it on switches nothing, so calls among constant-time functions do not toggle. `hard` does the same. Where the target does not guarantee DIT, the set is guarded by a per-image availability byte:

| Image | How the byte gets set |
|---|---|
| linux executable | std's start, from `HWCAP_DIT` (kernel 4.17 on) |
| linux shared library | a load-time probe. A kernel older than 4.11 kills the load with SIGILL |
| darwin | std's start, from `hw.optional.arm.FEAT_DIT` |
| freestanding with std's start at EL1 | `ID_AA64PFR0_EL1` |
| freestanding with its own entry | stays 0 unless it calls `#[symbol("__mach_timing_probe")] ext fun probe();` at EL1 before any `soft` function |
| windows | stays 0 |

With the byte 0 a `soft` function runs without the mode: the code rules hold and instruction timing is left to the processor. For holding the mode by hand see `std.system.dit` and `std.crypto.ct.begin`.

## Multiply and shifts

A secret `*` (vector lanes included) and a secret variable shift are accepted in any function. Inside a constant-time function the target's timing list decides. A secret multiply it does not clear is a compile error: the compiler never substitutes a shift-add loop or a helper call. A secret 128-bit `/` or `%` is refused like every secret division.

| Architecture | Multiply constant time |
|---|---|
| x86-64 | always |
| aarch64 | while DIT is on |
| riscv64, riscv32 | with `m` and `zkt` |

`$mach.build.ct_mul(op, width)` folds to 1 when that multiply is constant time under modes the build guarantees, the bar `hard` is held to. `op` is `low`, `high_u`, `high_s`, `high_su`, `wide_u` or `wide_s`, and `width` is 8, 16, 32, 64 or 128. It is 1 in every cell on x86-64, darwin aarch64 and with `dit` or `zkt` selected, and 0 in every cell on other aarch64 and riscv builds. Use it to pick a fallback in a `soft` function:

```mach
use std.runtime;

#[constant_time("soft")]
fun product(a: ^u64, b: ^u64) ^u64 {
    $if ($mach.build.ct_mul(low, 64) == 1) {
        ret a * b;
    }
    $or {
        # shift and add, every step taken whatever the bits are
        var acc: ^u64 = 0;
        var i:   u64  = 0;
        for (i < 64) {
            val bit: ^u64 = (b >> i) & 1;
            acc = acc + ((a << i) & (0 - bit));
            i   = i + 1;
        }
        ret acc;
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    ret (product(argc::u64, 6):>u64 - 6)::i64;
}
```

## Vectors and floats

- riscv without `zvkt`: a constant-time function keeps vector lanes in scalar registers and computes them one by one.
- A secret float operation is refused everywhere. Moving and declassifying a secret float is judged per target, as in the table above.

## What the timing promise rests on

- x86-64: Intel's "Data Operand Independent Timing Instructions" list, which holds under its DOITM mode. DOITM is a kernel-owned register: mach cannot set it and has no manifest key for it. A processor that does not enumerate DOITM behaves as if it is on. On one that has it off, the code runs and the timing is not promised. AMD publishes no list and no mode, so AMD rests on Intel's.
- aarch64: Arm's DIT list. riscv: the Zkt list, and Zvkt for the vector unit.
- The proof is relative to that model. Its fidelity to real silicon is empirical.
