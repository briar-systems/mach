# Inline assembly

Mach has one inline-assembly form: a block of raw instructions headed by a
selection of masc's, with local-variable substitution. The compiler parses the
instruction stream and infers operand direction and clobbers from the opcode
semantics: no `in` / `out` declarations, no clobber list.

The body is masc, mach's own assembly language. It is not nasm, GNU as or any
other assembler's dialect, so text ported from one may need respelling. On x86
masc keeps Intel's operand order, destination first, with registers and
immediates written bare, and it has one spelling for each form, such as plain
`lgdt` at every code width and `jmp sel:off` for a direct far jump. Notes below
that an instruction assembles "as GNU as encodes it" are about the bytes, not
the text.

## Grammar

```mach fragment
asm <selection> {
    # raw instructions in the selection's own dialect, here x86's, whose comments start with #
    mov rcx, {ptr}
    mov rax, [rcx]
    mov {result}, rax
}
```

- The head is mandatory. Bare `asm { ... }` does not exist.
- **The head is a selection of masc's**, written in masc's own syntax for the
  instruction set and handed to masc unchanged: `x86-64` or `x86-64,avx2` on x86,
  `armv8-a` or `armv8.2-a+sha2` on aarch64, `rv64i` or `rv64gc_zba` on RISC-V,
  `mvp` or `wasm1,simd128` on WebAssembly. mach holds no table of these names, so a
  selection masc gains is a head with no change here.
- **Every block that survives comptime has its head read by masc for the compile
  target**, and one masc refuses, or that names another architecture's selection,
  is refused at the head with `asm.head` and masc's message. A block in a discarded
  `$if` arm is never checked against the target, so a routine writes one block per
  target and `$if` chooses among them (see [Multi-arch dispatch](#multi-arch-dispatch)).
  Every block is still lexed, its head naming the set whose dialect its body is read
  in (see [How a block is read](#how-a-block-is-read)).
- **A head widens its block.** The block is read under its function's set with what
  the head adds, closed over its implications, so what the function admits stays
  admitted and a row past both is refused. The widening is the block's alone. It
  admits no row to the function around it, and it never loosens a constant-time
  verdict: a row's timing is read under the function's set, so a head lifts no row,
  and an extension it adds that gates timing can only refuse more.
- **A head may add instruction extensions only.** It never sets execution state: an
  x86 width, AArch64 streaming mode, the DIT or DOITM timing mode, a RISC-V `xlen`
  other than the target's. Those stay the function's, with `#[constant_time]` and the
  target, so a head that sets one is refused with `asm.head`, as `rv32i` is on a
  riscv64 target. `armv8-a+dit` sets no mode: it adds FEAT_DIT, the extension that
  holds the `msr dit` instruction, which a block then writes itself (see
  [System registers](#system-registers-aarch64)). An x86 width is
  switched inside a naked function's block instead (see [Code width](#code-width-x86)). A head that repeats
  the state the target enters at, as `rv64i` does on riscv64, sets nothing.
- **WebAssembly reads a block as masc's wasm text.** The block starts and ends on an
  empty stack, and a `{name}` of a local is a pointer to the local's storage, reached with
  `local.get`: `asm mvp { local.get {old}  local.get {pages}  i32.load  memory.grow  i32.store }`.
  mirl reads the body, so a body it refuses is refused at the build, not at the head.
- There is no `asm ... or ...` chain. `$if` chooses the block per target.
- **A target with no assembler takes no `asm` block.** SPIR-V declares no assembly capability, so any `asm` block compiled for it, whatever its head, is refused where it is written with `asm.unavailable` and `inline assembly is not allowed on instruction set 'spirv', which declares no assembly capability`. Guard a routine shared with a shader behind `$if ($mach.build.arch != $mach.arch.spirv)`.
- Each line is an instruction in masc's assembly for the instruction set.

### How a block is read

A block is found while the file is lexed, before anything is parsed, so every tool that
reads source (a build, `mach check`, `mach fmt`, `mach doc`, `mach migrate` and the
editor) reads it the same way.

- **`asm` beginning a statement is always a block.** A statement begins at the start of
  the file or a body, after a `;`, `{` or `}`, and after the `]` of an attribute, as
  `#[noreturn]` before a block. There, `asm` followed on its line by a
  word opens a block: the head is the text after `asm` up to the `{` on that line, and a
  head the line ends before any `{` is refused with `syntax.expected_token`. A statement
  that begins with `asm` and no head, as `asm { ... }` or `asm = 1;`, is refused with
  `asm.isa_missing`. A name `asm` anywhere else, as `$each asm in xs` or a field named
  `asm`, is an ordinary identifier.
- **The body is the instruction set's text, read in its dialect.** It is one raw piece
  from the `{` to the `}` that closes it, and the lexer finds that `}` with the dialect of
  the one instruction set of masc's whose catalog reads the head as a selection, whatever
  the compile target and whether or not `$if` keeps the block. A brace inside one of the
  dialect's comments, strings or character constants is text and neither opens nor
  closes the body. Every other `{` and `}` of the body balances, as a `{name}`, x86's
  `{disp32}` or aarch64's `{v0.16b}` does.
- **A head no set reads, or that more than one reads, is refused** with `asm.head`, since
  nothing then says where the body ends. A body its dialect never closes is refused with
  `asm.unterminated` at its `asm`. Either refusal is lexical, so the file goes no further.

| Instruction set | Heads, for example | Comment to the line's end | Also |
| --- | --- | --- | --- |
| x86 | `x86-64`, `x86-64,avx2` | `#` | |
| aarch64 | `armv8-a`, `armv8.2-a+sha2` | `//` | `#` begins an immediate, as `add x0, x0, #1` |
| RISC-V | `rv64i`, `rv32i_zicsr` | `#` | |
| WebAssembly | `mvp`, `wasm1,simd128` | `;;` | `(; ... ;)` block comments, which nest, and no character constants: `'` is an ordinary character |

On x86, aarch64 and RISC-V a `/* ... */` comment may span lines, `;` ends a statement within
a line, a string is `"` to `"` on one line with `\` escaping the byte after it, and a
character constant is `'c'` or `'c`, as `mov eax, '}'` or aarch64's `add x9, x9, #'{'`.
On WebAssembly a string is `"` to `"`. Everything from a comment's start to its end is
inert, whatever it holds (`;`, `{}`, `'`, `%` and so on).

## Operand substitution

`{name}` names a local, a parameter or a compile-time constant in scope, and resolves
by what it names:

- **A compile-time constant becomes an immediate** where the instruction takes one
  there. A constant is a module `val` or a comptime parameter whose value is an
  integer, and a local whose value is known at that point is placed the same way.
  Where the instruction takes no immediate, as the destination of `mov`, the constant
  goes to a register, and failing that to memory. A float or any other constant is
  refused with `asm.local`.
- **A run-time value goes to a register** where every instruction that names it takes
  a register of the class the value is held in: a general register for an integer or
  a pointer, a vector or float register for a float or a vector. An integer or float
  wider than the target's word, as an `i64` on a 32-bit target, or a vector of such
  lanes, is always memory.
- **Otherwise it is memory**: the local's own slot, or a slot the compiler puts the
  value in for the block. A record, union, tag or array local is always its slot.

A local is read before the block and written back after it, so a block may read and
change any local it names, whatever it was placed in. The compiler settles each name
for the whole block: it starts at the first place above that applies, and a statement
that does not take it there moves it to the next. So `mov rax, {n}` with `n` a constant
writes `mov rax, 12`, `mov rdi, {fd}` with `fd` a local writes a register to register
move, and `ldr x1, {m}`, which takes only memory, writes the address of a slot.

A register a name is placed in is never one the block itself writes, whether the block
writes it before or after it reads the name, and never one another name is placed in.
So a block that writes many registers leaves few for its names: when the names placed
in registers of one class outnumber the registers the function may take that the block
does not write, the last of them, in the order they first appear, goes to memory
instead, until the rest fit. A block that sets every argument register of a system call
reads most of its names from memory.

A pointer local's pointee is reached by staging the pointer through a scratch register
first (`mov rcx, {ptr}` then `mov rax, [rcx]`), never by a direct `[{ptr}]` indirection,
since `{ptr}` may be memory. In a function that requires constant time every local a
block names is its own slot, never a register, so the check reads each access at the
secrecy the local's type states and what a pointer reaches off the load of it (see
below). A compile-time constant there is still an immediate.

WebAssembly names no register, so on it every `{name}` of a local is a pointer to the
local's storage, as described above.

Only an identifier inside braces names a local, and only outside the dialect's comments,
strings and character constants. Any other braced text belongs to
the ISA's own syntax, such as aarch64's `{v0.16b}` register list, and reaches its
grammar untouched.

```mach fragment
pub fun add_via_asm(a: i64, b: i64) i64 {
    var result: i64 = 0;
    asm x86-64 {
        mov rax, {a}
        add rax, {b}
        mov {result}, rax
    }
    ret result;
}
```

### A body that binds `{name}` and moves the stack pointer

A `{name}` placed in memory becomes a fixed displacement off a base register, measured once when the
function's frame is laid out. A displacement too large for an instruction that names it is
added before the block, in a register the block leaves alone. A function that keeps no frame pointer addresses its
locals off the **stack pointer**, so a statement that moved the stack pointer would move
every `{name}` in the block out from under its own address. The compiler therefore
reads each block for writes of the stack pointer first, and a function holding a block
that moves it keeps its frame pointer (rbp on x86-64, x29 on aarch64, s0 on riscv) and
addresses its locals off that instead. Such a block may bind a `{name}` and still move
the stack pointer:

```mach fragment
var x: i64 = 0;
asm armv8-a {
    ldr x9, {x}              // [x29, -16]: the frame pointer, not sp
    stp x1, x2, [sp, -16]!
}
```

No block of a function that keeps its frame pointer may write that register, bound
name or not, whether the function keeps it for a block that moves the stack pointer, a
dynamic allocation, realignment or because the target always keeps one. Such a block is
refused with `asm.unsupported`.

A block in a function with no frame pointer that moved the stack pointer and bound a
`{name}` off it would be refused with `asm.unsupported`, naming the move, and the cure is
to push and pop around the block or to stage the address into a register before it.

A body that binds no `{name}` may do whatever it likes with the stack pointer, which is
what a `#[naked]` function's hand-written prologue does. Moving the stack pointer still
makes the function keep its frame pointer, which no block of it may then write. In a function
holding a local whose type is aligned past the stack's alignment (see `align` in
[attributes](attributes.md)) that also moves the stack pointer, the locals are addressed
off a base register instead (rbx on x86-64, x19 on aarch64, s1 on riscv), so a block there
may move the stack pointer and still bind a `{name}`. A block in such a function that
writes the base register is followed by the compiler deriving it again, and may not bind
a `{name}`, which would be addressed off the register it writes. That block is refused
with `asm.unsupported`.

## Calls and jumps (x86-64)

`call` and `jmp` take the same three shapes, and which one a statement means is
read off the operand:

```mach fragment
asm x86-64 {
    call some_symbol     # direct: E8 rel32, relocated against the symbol
    call rax             # indirect through a register: FF /2, mod=11
    call [0x100018]      # indirect through an absolute address: ff 14 25 <disp32>
    call [rax + 8]       # indirect through a computed address

    jmp  some_symbol     # direct: E9 rel32
    jmp  rax             # indirect through a register: FF /4
    jmp  [rax + 8]       # ... and the same memory forms
}
```

The absolute form exists for a fixed-address ABI — one whose entry points are
addresses rather than symbols, like BareMetal's kernel call table at
`0x100010..0x100040`. Its displacement is sign-extended to 64 bits, so an address
outside signed 32-bit range is refused rather than silently truncated. `call
[symbol]` and `jmp [symbol]` are the memory form with the symbol's address as that
displacement (`ff 14 25` under `R_X86_64_32S`), so they transfer to the pointer
*stored* at the symbol, not to the symbol, and the address must fit the signed 32-bit
field when the image is linked.

Both indirect operands are fixed 64-bit in long mode, so a narrower register
(`jmp eax`) is refused rather than widened.

An indirect call clobbers exactly as a direct one does — the callee's caller-saved
registers, which the surrounding block's barrier already covers. The register or
memory holding the target is **read**, not written.

A block that calls a function meets that function's convention, and the compiler
checks none of it. A function is called by the convention its `#[convention]` states,
else the platform's for a symbol boundary (`ext fun`, `#[symbol]`, `#[export]`,
`#[weak]`, `#[naked]`, or one taking C variadic arguments), as C calls it, and mach's
own for any other: its arguments where mach places them, and on x86-64 under AVX the
stack 32-byte aligned at the call, which mach's convention keeps where the platform's
keeps 16. Code mach compiles never enters a function of mach's convention at the
platform's alignment: a platform function that calls one realigns its own frame, and a
mach function handed to the platform is reached through its `<symbol>$platform` entry,
which does the same. A block is the one caller that must do it by hand.

A block may leave for good, by a jump out of it, taken or conditional, or by a
fault such as `hlt` or `ud2`. Control that leaves never comes back to the
function, so the compiler owes that path nothing: the block is compiled as
coming back the way its calls and traps do, and code after a block that always
leaves is unreachable. A thread's first jump off a fresh stack is the case it
exists for: after `clone` the child runs on a stack the function's frame is not
on, and must leave inside the block. A `ret` is refused, since it would skip the
epilogue that restores the caller's frame. A body that returns by hand is a
[`#[naked]`](attributes.md#naked--no-prologue-no-epilogue-body-as-written)
function's.

A block of a `#[constant_time]` function may not jump out of it to a symbol. Nothing
checks the code the jump goes to, and any register the caller left may hold a secret,
so the jump is refused with `secret.unverifiable`. A jump to a label of the block's own
is admitted.

## Operand sizes (x86-64)

A register operand states its own width, so `mov eax, [rcx]` is a four-byte load
and needs nothing else. A memory operand states none, and where the instruction
does not settle it either the width must be written out as a size word:

```mach fragment
asm x86-64 {
    movzx eax, word [rcx]     # a two-byte load, zero-extended into eax
    movsxd rax, dword [rcx]   # a four-byte load, sign-extended
    mov dword [rcx], 1        # a four-byte store, not the machine word
    neg qword [rcx]           # an eight-byte read-modify-write
}
```

`byte`, `word`, `dword` and `qword` are accepted before a memory operand and
nowhere else — on a register they would be redundant or contradictory, so
`mov qword rax, rcx` is refused rather than ignored. A size word followed by
`ptr` (`mov dword ptr [rcx], 1`) means the same, and it is how the x86-64
`--emit asm` listing writes every sized memory operand, so a listed
instruction pastes back into a block unchanged.

**A prefix that contradicts the instruction is a build error, not a dropped
token.** What counts as a contradiction is per mnemonic:

| shape | rule |
|---|---|
| most instructions | every operand shares one width, so a prefix must agree with any register operand, and two register operands of different widths (`add rax, ecx`) name no form; with no register operand the prefix *sets* the width |
| `shl` / `shr` / `sar`, `shld` / `shrd` | the count is `cl` or an immediate whatever the width of the operand shifted |
| `movzx` / `movsx` | the source is narrower by design, so a memory source **must** be sized, and the size must be strictly narrower than the destination. A four-byte source is `movsxd`, and `movsx rax, dword [rcx]` is refused |
| `push` / `pop`, indirect `call` / `jmp` | fixed 64-bit in long mode, so any narrower prefix names no instruction |
| `lidt` | its pseudo-descriptor is ten bytes, which no keyword names |

So `mov eax, word [rcx]` is refused (two widths for one access), and
`movzx eax, [rcx]` is refused too — an unsized source names no width at all, and
reading it as a same-width move would silently assemble a plain `mov` where a
zero-extending load was written.

## Bit scans, byte swap, multiply and double shifts (x86-64)

```mach fragment
asm x86-64,bmi1,lzcnt,popcnt {
    bsf rax, rcx              # index of the lowest set bit; zf set and rax undefined when rcx is 0
    bsr rdx, qword [rdi]      # index of the highest set bit
    tzcnt r8, r9              # trailing zeros, 64 for a zero source (bmi1)
    lzcnt eax, dword [rsi]    # leading zeros, 32 for a zero source (lzcnt)
    popcnt rax, rcx           # set bits (popcnt)
    bswap rax                 # reverse the bytes of a 32- or 64-bit register
    imul rax, rcx             # rax = rax * rcx, low half
    imul rax, rcx, 5          # rax = rcx * 5, low half, with a 32-bit signed immediate
    imul eax, dword [rdi], 7  # the source may be memory in either form
    shld rax, rcx, 5          # shift rax left, bits from rcx fill from the right
    shrd qword [rdi], rax, cl # the memory operand is shifted, rax feeds bits, cl counts
}
```

The scans and counts take a 16-, 32- or 64-bit register destination and a
register or memory source of the same width. `bsf` and `bsr` set ZF on a zero
source and leave the destination and CF undefined, which the effect model reports
as writing the flags. `popcnt`, `lzcnt` and `tzcnt` define ZF and CF, and need
their extension, listed under
[Extension instructions](#extension-instructions), which the head above adds to
the block. `bswap` takes one 32- or 64-bit register. `bswap ax` assembles as GNU as
encodes it (`66 0f c8`), and the architecture leaves its result undefined. `imul` in
two or three operands is the signed multiply with the low half kept, and the
one-operand form (`imul rcx`) is the widening multiply into RDX:RAX, as `mul` is
for unsigned. `shld` and `shrd` take the register or memory shifted, a register of the
same width feeding bits, and a count of 0 to 255 or `cl`. A secret in `cl` is a
variable-latency count for the constant-time check, as it is for `shl`; an
immediate count is not.

## String instructions (x86-64)

```mach fragment
asm x86-64 {
    mov rdi, {dst}
    mov rsi, {src}
    mov rcx, {n}
    rep movsb                 # copy rcx bytes from [rsi] to [rdi]
    xor eax, eax
    mov rcx, 8
    rep stosq                 # store rax into 8 quadwords at [rdi]
    repne scasb               # step rdi until [rdi] equals al, or rcx runs out
}
```

`movs`, `stos`, `lods`, `cmps` and `scas` take a width suffix, `b`, `w`, `d` or
`q`, and no operands: a bare `movsd` is the string move, and `movsd xmm0, xmm1`
with operands is the scalar-double move. Each reaches memory through its implicit
registers:

| mnemonic | reads | writes | memory |
|---|---|---|---|
| `movs` | `rsi`, `rdi` | `rsi`, `rdi` | loads `[rsi]`, stores `[rdi]` |
| `stos` | `rax`, `rdi` | `rdi` | stores `[rdi]` |
| `lods` | `rsi` | `rax`, `rsi` | loads `[rsi]` |
| `cmps` | `rsi`, `rdi` | `rsi`, `rdi`, flags | loads both |
| `scas` | `rax`, `rdi` | `rdi`, flags | loads `[rdi]` |

A prefix repeats the instruction `rcx` times and counts `rcx` down, so it adds
`rcx` to what the instruction reads and writes. `rep` repeats a move, store or
load. A compare repeats under a condition instead, `repe` (or `repz`) while its
elements are equal and `repne` (or `repnz`) while they differ, and stops early
when the condition fails. `rep` is the same `f3` byte as `repe`, so `rep cmpsb`
assembles as `repe cmpsb`. `repe movsb` is refused, since it
names a condition nothing sets. The written registers are the block's clobbers like any other, so a value
the allocator keeps live across the block never sits in one of them.

Every step moves `rsi` and `rdi` forward when the direction flag is clear and
backward when it is set. The compiler does not track DF. It assumes the ABI's
guarantee that DF is clear at every call and return, so a block that sets it
with a raw encoding must clear it with `cld` before the block ends.

The constant-time check treats `rsi` and `rdi` as addresses, so a secret in
either is refused as one. A single step is a load or store and passes data
through as `mov` does. A repeated one runs once per element and a compare also
stops on its data, so its timing is its count and its contents. In an
`#[constant_time]` function it is refused whenever it reads a secret: a secret
count, a secret value to store, or memory a pointer to a secret addresses. A
public count storing public data is admitted even into secret memory, which is
how a key buffer is cleared with `rep stosb`.

## Segment-relative memory (x86-64)

A memory operand may lead with `fs:` or `gs:`, after any width keyword. The
address is then relative to that segment's base, and the instruction carries the
`0x64` or `0x65` prefix. The override belongs to the operand, so every
instruction that takes a memory operand accepts it, the vector forms included:

```mach fragment
asm x86-64 {
    mov rax, fs:[0x28]            # an absolute offset from the fs base
    mov rax, qword gs:[rbx + 8]   # a register-relative one
    movdqu xmm0, gs:[16]
    jmp qword fs:[rcx]
}
```

The override is refused where it has no address to relocate:

| operand | why it is refused |
|---|---|
| a register, an immediate or a `{name}` binding | only a bracketed memory operand has an address to relocate |
| `lea rax, fs:[rbx]` | `lea` never accesses its address, so the result is not segment-relative |

`es:`, `cs:`, `ss:` and `ds:` are accepted and write their prefix (`0x26`, `0x2e`,
`0x36`, `0x3e`), although long mode ignores those bases, so the prefix relocates
nothing. `fs:[symbol]` is accepted as the symbol's address taken as an absolute
displacement from the fs base (`R_X86_64_32S`), not as a RIP-relative operand.

A segment override does not change which registers an instruction reads or
writes, and the constant-time check treats `fs:[rbx]` exactly as `[rbx]`. The
language itself has no thread-local storage. These forms only let a block reach
a base that something else set up.

In an `#[constant_time]` function the constant-time check reads two facts off each
`{name}` binding: a pointer to a secret (`*^u32`) is a public address and a
secret load, so `mov rax, {p}` then `mov ecx, [rax]` is admitted and `ecx` is a
secret from then on, while a secret pointer (`^*u32`) is a secret address and is
refused as one.

The binding also states what the pointer reaches, and that is what lets a block
store a secret at all. A store of a secret is admitted only where something
states the destination may hold one: a frame slot the check places exactly, a
global whose type holds a secret, or memory reached through a pointer the block
loaded straight from a `{name}` binding whose pointee type is secret in every
byte (`*^u64`, `*[16]^u8`). A pointer binding whose pointee holds no secret
(`*u64`) states that memory public, and a secret stored through it is refused.
Every other destination, an address the block formed itself, a pointer it loaded
from anywhere else, or one to a record that mixes secret and public members, is
memory nothing states the secrecy of, and a secret stored there is refused.

```mach fragment
#[constant_time("soft")]
fun copy(src: *^u64, dst: *^u64, count: *u64) {
    asm x86-64 {
        mov rax, {src}
        mov rcx, [rax]            # a secret
        mov rdx, {dst}
        mov [rdx], rcx            # admitted: dst's pointee is secret
        mov rdx, {count}
        mov qword [rdx], 1        # admitted: a public value
    }
}
```

The statement follows the value the block loads from the binding, from that load
until the register holding it is written with something else. A copy of it to
another register (`mov r8, rdx`) and an offset of it with `add` carry the
statement, as does indexing from it in the address (`[rdx + 8]`, `[rdx + rcx*8]`
with a public `rcx`). A pointer spilled and reloaded, or loaded through the
binding's pointee (`mov rdx, [rdx]`), is no longer the loaded one, so a store
through it states nothing.

A block may not turn the processor's timing mode off inside a constant-time
function: aarch64's `msr dit, xN` and `msr dit, 0` are refused. `msr dit, 1` is
admitted when written as the mnemonic, as it sets what the function's own switch
already set, and a constant-time function's block needs no head to name it. The read, set and restore the
frame code places around the body are the only other writes admitted. x86-64's
DOITM is a model-specific register only the system writes, and RISC-V's Zkt is a
promise with no mode to change, so neither has an instruction a block can use.

## Vector registers

Both grammars take vector registers as operands. A vector register belongs to the
floating-point and vector bank, so writing one adds it to the block's vector
clobber set, and a live vector value crossing the block is kept the same way a
general-purpose one is. A memory base or index is always a general-purpose
register, and a vector register in a general-purpose form is refused by name.

The tables below list the baseline forms this page describes. They are not the whole
surface: the rows are masc's, whose catalog holds each instruction set entire, so the
scalar floating-point forms (`addsd`, `movsd xmm0, xmm1`), aarch64's 64-bit
arrangements (`add v0.2s, v1.2s, v2.2s`, `and v0.8b, ...`) and multi-register lists
(`ld1 {v0.16b, v1.16b}, [x0]`) assemble too, and an extension's forms assemble under
it (see [Extension instructions](#extension-instructions)).

**x86-64** spells them `xmm0` to `xmm15` in the baseline. A memory operand of a vector
instruction is a whole 128-bit vector, written bare or as `xmmword [...]`, and a
narrower width prefix is refused. `[rip + symbol]` addresses RIP-relative data
(`R_X86_64_PC32`), and the relocation is correct after a trailing immediate. A bare
`[symbol]` is the symbol's absolute address (`R_X86_64_32S`), as it is for every
instruction.

| form | mnemonics |
|---|---|
| move, in either direction between a register and memory | `movdqa`, `movdqu`, `movaps`, `movups` |
| `xmm, xmm/m128` | `paddb` `paddw` `paddd` `paddq`, `psubb` `psubw` `psubd` `psubq` `psubusb` `psubusw`, `pmullw` `pmulhw` `pmulhuw` `pmuludq`, `psadbw`, `pand` `por` `pxor`, `pcmpeqb` `pcmpeqw` `pcmpeqd` `pcmpgtb` `pcmpgtw` `pcmpgtd`, `punpcklbw` `punpcklwd` `punpckldq` `punpckhbw` `punpckhwd` `punpckhdq`, `packsswb` `packssdw`, `addps` `subps` `mulps` `divps` `addpd` `subpd` `mulpd` `divpd`, `cvtdq2ps` `cvttps2dq` `cvtdq2pd` `cvttpd2dq` `cvtps2pd` `cvtpd2ps` |
| `xmm, xmm/m128, imm8` | `pshufd`, `cmpps`, `cmppd` |
| `xmm, r64` and `r64, xmm` | `movq` |
| `xmm, imm8` | `pslldq` `psrldq`, `psllq` `psrlq` |
| `xmm, xmm/m128` (the count is the source's low quadword) | `psllq` `psrlq` |

`movq xmm, r64` writes the low quadword and zeroes the high one, and `movq r64,
xmm` reads the low quadword. The 32-bit general register form is `movd` (`movd xmm0,
eax`), and `movq` with a 32-bit register is refused.
`pslldq` and `psrldq` shift the whole register by bytes, and `psllq` and `psrlq`
shift each quadword by bits. A count past the width empties the register or the
lane, as GNU as encodes it, so any immediate from 0 to 255 is accepted. All of
them are baseline SSE2 and run in fixed time whatever the count, so the
constant-time check lets a secret through them as data.

**aarch64** spells them `vN.16b`, `vN.8h`, `vN.4s` or `vN.2d`. The suffix is the
lane arrangement, and every operand of one instruction shares it. `add`, `sub`,
`and`, `orr`, `eor` and `mov` select their vector form when their operands are
vector registers. Of the four arrangements above, `and`, `orr`, `eor`, `mov` and
`mvn` exist only at `.16b` (and at `.8b` in the 64-bit half), the float members only
at `.4s` and `.2d` (`.8h` needs `FEAT_FP16`), and `mul` everywhere except `.2d`.

| form | mnemonics |
|---|---|
| three registers | `add` `sub` `mul`, `and` `orr` `eor`, `cmeq` `cmgt` `cmge` `cmhi` `cmhs`, `fadd` `fsub` `fmul` `fdiv`, `fcmeq` `fcmgt` `fcmge` |
| two registers | `mov`, `mvn`, `rev64` (not `.2d`) |
| one element structure | `ld1 {vT.<lanes>}, [Xn]`, `st1 {vT.<lanes>}, [Xn]` |
| three `.16b` registers and the first byte | `ext vD.16b, vN.16b, vM.16b, 8` |
| a register from one lane, or from a general register | `dup vD.2d, vN.d[1]`, `dup vD.4s, wN` |
| one lane from a lane of its width, or from a general register | `ins vD.d[1], xN`, `ins vD.s[0], vN.s[3]` |

A lane is written `vN.b[i]`, `vN.h[i]`, `vN.s[i]` or `vN.d[i]`, with the index
below the lane count. A lane taken from or put into a general register uses `x`
for a `.d` lane and `w` for the narrower ones. `mov vD.d[1], xN` is the same
instruction as `ins`, and the listing spells it that way, as objdump does.
`ins` writes one lane and keeps the rest, so the register is read as well as
written. `ext`'s byte index is bare like every other immediate, from 0 to 15.
`rev x0, x1` and `rev w0, w1` reverse the bytes of a general register. All of
them are baseline ASIMD and data-independent, so the constant-time check lets
a secret through them.

`ld1` and `st1` post-index their base by the structure size, `, 16`, or by an X
register, `, x9`. Either form writes the base register:

```mach fragment
asm armv8-a {
    ld1 {v0.16b}, [x1], 16      // load 16 bytes, then x1 += 16
    ld1 {v1.16b}, [x1], 16
    eor v0.16b, v0.16b, v1.16b
    st1 {v0.16b}, [x2], x9      // store, then x2 += x9
}
```

The multiply and float members are variable-latency operations, so the
constant-time check treats them as it treats their scalar counterparts. It
tracks secrets in vector registers separately from general-purpose ones.

## Extension instructions

Some instructions exist only on processors that implement an extension beyond
the instruction set's baseline. Each such row names its extension, and the
encoder refuses it unless the target selects that extension (the manifest's
[`ext`](manifest.md#instruction-set-extensions) key), the enclosing
function admits it with [`#[extension(...)]`](attributes.md#extensionnames--an-outlier-function),
or the block's head adds it.
The refusal is `asm.extension`, and names the instruction, the extension, and the
target's `isa` or `ext`, the function's `#[extension]` and the block's head (as
`asm x86-64,popcnt { }`) as the ways to admit it.
The table lists the rows this page describes, not every one: masc's catalog for
the instruction set holds the whole of each extension, so `vaddps` on `ymm`
registers assembles under `avx` and `fmul` at `.8h` under `FEAT_FP16`.

The one invariant behind every check: **an instruction that requires extension E
is emitted only into a function whose admitted set holds E, or into a block whose
head adds E**, where a function's admitted set is the target's selection plus what
its `#[extension(...)]` names, each closed over what it implies. The encoder applies
it to every row of an `asm` block, and the inliner moves one body into another only
where the caller's `#[extension(...)]` names every extension the callee's does, so an
inlined body never carries an instruction its new home does not admit. A block reads under its function's set with its head added, so a
head admits an extension to that block and `#[extension(...)]` admits it to the whole
function.

| isa | extension | mnemonics |
|---|---|---|
| x86_64 | `ssse3` | `pshufb xmm, xmm/m128`, `palignr xmm, xmm/m128, imm8` |
| x86_64 | `sse41` | `pblendw xmm, xmm/m128, imm8`, `ptest xmm, xmm/m128`, `pinsrd xmm, r32/m32, imm8`, `pextrd r32/m32, xmm, imm8`, `pmulld xmm, xmm/m128`, `pmovsxbw` `pmovsxwd` `pmovsxdq` `pmovzxbw` `pmovzxwd` `pmovzxdq` `xmm, xmm/m64`, `pmovsxbd` `pmovsxwq` `pmovzxbd` `pmovzxwq` `xmm, xmm/m32`, `pmovsxbq` `pmovzxbq` `xmm, xmm/m16` |
| x86_64 | `sha` | `sha256rnds2 xmm, xmm/m128`, `sha256msg1 xmm, xmm/m128`, `sha256msg2 xmm, xmm/m128` |
| x86_64 | `fsgsbase` | `rdfsbase r32/r64`, `rdgsbase r32/r64`, `wrfsbase r32/r64`, `wrgsbase r32/r64` |
| x86_64 | `popcnt` | `popcnt r16/32/64, r/m` (CPUID leaf 1, ECX bit 23) |
| x86_64 | `lzcnt` | `lzcnt r16/32/64, r/m` (CPUID leaf 0x80000001, ECX bit 5) |
| x86_64 | `bmi1` | `tzcnt r16/32/64, r/m` (CPUID leaf 7, EBX bit 3) |
| x86_64 | `aes` | `aesenc` `aesenclast` `aesdec` `aesdeclast` `xmm, xmm/m128`, `aesimc xmm, xmm/m128`, `aeskeygenassist xmm, xmm/m128, imm8` (CPUID leaf 1, ECX bit 25) |
| x86_64 | `pclmul` | `pclmulqdq xmm, xmm/m128, imm8` (CPUID leaf 1, ECX bit 1) |
| x86_64 | `avx2` | `vpsllvd` `vpsrlvd` `vpsravd` `vpsllvq` `vpsrlvq` `xmm, xmm, xmm/m128` (VEX.128, CPUID leaf 7, EBX bit 5) |
| x86_64 | `avx512dq` and `avx512vl` | `vpmullq xmm, xmm, xmm/m128` (EVEX.128, CPUID leaf 7, EBX bits 17 and 31) |
| aarch64 | `sha2` | `sha256h qN, qN, vN.4s`, `sha256h2 qN, qN, vN.4s`, `sha256su0 vN.4s, vN.4s`, `sha256su1 vN.4s, vN.4s, vN.4s` |
| aarch64 | `sb` | `sb` (the FEAT_SB speculation barrier) |
| aarch64 | `aes` | `aese vN.16b, vN.16b`, `aesd vN.16b, vN.16b`, `aesmc vN.16b, vN.16b`, `aesimc vN.16b, vN.16b` (FEAT_AES) |
| aarch64 | `pmull` | `pmull vN.1q, vN.1d, vN.1d`, `pmull2 vN.1q, vN.2d, vN.2d` (FEAT_PMULL; brings `aes`) |

A manifest [level](manifest.md#levels) (`ext = ["x86-64-v2"]`) selects every
member name, so it admits the rows of each: `pmulld` assembles under `x86-64-v2`, and
`tzcnt`, `lzcnt` and `vpsllvd` under `x86-64-v3`, and `vpmullq` under `x86-64-v4`. A
level spelled as the target's `isa` (`isa = "x86-64-v3"`) admits the same rows.

The `avx2` rows are VEX-encoded three-operand instructions: the destination, then the
shifted vector, then the per-lane counts. Each shifts every lane
by the count in the same lane of the last operand, and a count at or above the lane
width empties the lane (or, for `vpsravd`, fills it with the sign). The 256-bit form on
`ymm` registers assembles under the same extension.

`vpmullq` is EVEX-encoded and takes its operands the same way: the destination, then
the two factors, and it keeps the low 64 bits of each lane's product. Its 128-bit form
needs `avx512vl` beside `avx512dq`: with only `avx512vl` it is refused naming
`avx512dq`, and with only `avx512dq` its `xmm` operands are refused as the wrong
register class. A memory source's displacement is scaled by 16 when that fits a
byte, as GNU as does. `xmm16` to `xmm31` and the `zmm` form assemble under the same
extensions. An opmask written in braces, as `{k1}`, is read as a `{name}` binding (see
[Operand substitution](#operand-substitution)), so a masked form cannot be spelled.

`sha256rnds2` also reads `xmm0`, the round keys, without naming it, and the
constant-time check follows a secret through it. `ptest` defines ZF and CF, so a
branch after a `ptest` of public data no longer counts a secret an earlier
instruction left in the flags.

The aes rounds and the carry-less multiplies are data-independent: Intel lists
`aesenc`, `aesenclast`, `aesdec`, `aesdeclast`, `aesimc`, `aeskeygenassist` and
`pclmulqdq` among the instructions whose latency does not depend on their data
operands, and Arm lists `aese`, `aesd`, `aesmc`, `aesimc`, `pmull` and `pmull2`
among those whose timing is independent of their data under DIT. The
constant-time check admits them in an `#[constant_time]` function the way it admits
the sha rows, and follows a secret through them, so what they compute from a
secret is still a secret. On aarch64 `pmull` names its product `.1q` and its
operands `.1d`, and `pmull2` reads the high halves at `.2d`. The `pmull` row
brings `aes`, because the architecture reports both in one field
(ID_AA64ISAR0_EL1.AES is 1 for the aes rounds and 2 for those and the 64-bit
`pmull`).

`cpuid` is baseline on x86_64 and is how a program finds out which extensions the
processor has. It reads the leaf from `eax` and the subleaf from `ecx`, and writes
all of `eax`, `ebx`, `ecx` and `edx`:

```mach fragment
var b: u32 = 0;
var c: u32 = 0;
var d: u32 = 0;
asm x86-64 {
    mov eax, 7
    xor ecx, ecx
    cpuid
    mov {b}, ebx
    mov {c}, ecx
    mov {d}, edx
}
val has_sha: bool = ((b >> 29) & 1) == 1;
```

## Privileged and systems instructions (x86-64)

Beyond the ordinary surface, an OS-level block reaches:

```mach fragment
asm x86-64 {
    cli / sti                 # the interrupt flag
    cld                       # clear DF before entering a program
    hlt                       # park the core
    in al, dx / out dx, al    # port i/o, by immediate port or through dx
    rdtsc / rdmsr / wrmsr     # the counter and the model-specific registers
    cpuid                     # the processor's identity and extensions
    lidt [rax]                # install an interrupt descriptor table
    pushfq / popfq            # save and restore RFLAGS
    swapgs                    # per-CPU state on a syscall entry
    rdfsbase rax / wrgsbase r9d   # the fs or gs base, with the fsgsbase extension
    iretq                     # return from an interrupt handler
    mov rax, cr2              # the faulting address in a page-fault handler
    mov cr3, rax              # switch page tables
    mov eax, cs               # the live selector, for programming STAR
}
```

Control registers are `cr0`, `cr2`, `cr3`, `cr4` and `cr8` — CR1 and CR5–CR7 are
reserved and have no spelling. A control-register move takes a 64-bit
general-purpose register on its other side, since there is no narrower form.
Segment registers (`es`, `cs`, `ss`, `ds`, `fs`, `gs`) can be **read** into a
general-purpose register, and every one but `cs` can be **written** from one, as
`mov ds, ax` loads a data selector after a mode switch. No `mov` writes `cs`, which
changes only by a far transfer such as `retf`.

None of these writes a register the allocator tracks: the interrupt and direction
flags, RFLAGS, the stack pointer and a segment base are all outside the allocated
file, and `mov cr3, rax` writes a control register rather than any general-purpose
one. `rdtsc` and `rdmsr` are the exceptions — both land their result in EDX:EAX,
which the effect model reports — and so is `cpuid`, which writes EAX, EBX, ECX
and EDX.

`rdfsbase`, `rdgsbase`, `wrfsbase` and `wrgsbase` take one 32- or 64-bit
general-purpose register. They need the `fsgsbase` extension (CPUID leaf 7, EBX
bit 0), selected by the target or admitted by the function as in
[Extension instructions](#extension-instructions). A read writes that register,
and a write changes only the segment base. They also need the kernel to have
enabled FSGSBASE, and they trap elsewhere. A base write is an address for the constant-time check, because
every later `fs:` or `gs:` access goes through it. Writing a secret into a base
is therefore refused, just as addressing memory with a secret is.

In a function with a compiler-built frame `iretq` is refused like `ret`, with
`asm.unsupported`, since it leaves the function without its epilogue, so a handler
that ends in it is a `#[naked]` function. `iretq` does not fall through, and the
effect model has no way to say so: a
`Mnemonic` names registers written and nothing else. That is sound — nothing can
survive an instruction control never returns from — but it means statements after
an `iretq` are unreachable without the compiler saying so.

## Code width (x86)

A block on x86 may switch the width its code is read at with `.code16`, `.code32`
and `.code64`, as the standalone assembler does. The statements after a directive
are read, checked and encoded as code of that width, so the few dozen lines every
x86 system runs below 64-bit mode (a boot sector, the switch into protected and long
mode, the trampoline that starts another core) are written as instructions:

```mach fragment
#[naked]
#[section(".boot")]
fun boot() {
    asm x86-64 {
    .code32
        mov eax, cr4
        or eax, 0x20                # PAE
        mov cr4, eax
        lgdt [0x4018]
        call 1f
    1:
        pop eax
        add eax, 8                  # the 64-bit tail
        push 8                      # its code selector
        push eax
        retf
    .code64
        mov ax, 0x10
        mov ds, ax
        jmp _start
    }
}
```

The rows are masc's for that width, under one spelling at every width: `lgdt`,
`lidt`, `sgdt` and `sidt` take a 16-bit address under `.code16` and a 32-bit one
under `.code32`, either width's address encoding with `67` before it. A register that
exists only in 64-bit code, such as `rax`, is refused under `.code32` as not
available under the selection. An instruction that has no form at the width is refused
naming the widths it has a form at: `jmp 0x08:0x1000` under `.code64` is refused as
having a form only at width=16 or width=32. A numbered label and its
references may sit at different widths. [Inline assembly](../guide/asm.md#code-width-and-boot-code)
in the guide has a whole boot path from real mode to long mode, and where to link it.

The rules:

- **Only a `#[naked]` function may switch.** The compiler builds a frame for any
  other function, and its prologue, its epilogue and the code it writes around the
  block run at the target's width, so a block that switches in one is refused
  with `asm.unsupported`. A naked function's body is its blocks alone, so nothing
  the compiler writes runs between them, and a naked function binds no `{name}`,
  so no operand's address is formed at a width it was not measured for.
- **A block ends at the width it starts at.** On x86_64 a block that switches ends
  under `.code64`, so whatever follows it, the compiler's trap after a naked body
  or the next block, is read as the code it was made as. A block that ends at
  another width is refused with `asm.syntax`. A width the target's code is
  already at sets nothing, and a directive that is followed by anything on its
  line is refused.
- **A constant-time function never holds one.** The constant-time check decodes the
  function's machine code at the width the function is made for, so code at
  another width is not code it can judge. `#[naked]` and `#[constant_time]` exclude
  each other, so no mach function reaches this, and mirl refuses the block itself
  in a function that requires constant time, as it refuses a data directive there.
- **The listing states the widths.** `--emit asm` writes each run of the block under
  the directive that selects its width, as the block wrote it, so the listing
  assembles back to the same bytes.
- **Debug information is the block's as for any block.** The line table attributes
  the block's bytes to its statement, and a naked function states no frame rules.
  Nothing in DWARF or CodeView records a code width, so a debugger disassembles the
  bytes at the width it assumes for the image.

### Far transfers

A far jump, call or return changes `cs`, which is how code moves between widths.
Each form has one spelling:

```mach fragment
asm x86-64 {
.code32
    jmp 0x08:0x1000           # direct far: ea, ptr16:32
    call far dword [ebx]      # through memory: ff /3, m16:32
    retf                      # cb, at the width's operand size
.code64
    jmp far qword [rax]       # rex.w ff /5, m16:64, Intel only
    retfq                     # rex.w cb
}
```

- **`jmp sel:off` and `call sel:off` are the direct forms**, the selector before the
  colon and the offset after it, at the width's offset size. They exist only in
  16-bit and 32-bit code, and under `.code64` they are refused as having no form at
  that width. `word` or `dword` before the selector names the other offset size, so
  `jmp dword 0x08:pm_entry` under `.code16`, the jump into protected mode, assembles
  with `66` and a 32-bit offset, relocated as one for a label. With no word, an
  offset that is a number too wide for the width's size also takes the other size's
  form, as `jmp 0x08:0x100000` under `.code16` does.
- **`jmp far` and `call far` go through memory**, and the size word, which is never
  left out, names the width of the pointer's offset: `word` for m16:16, `dword` for
  m16:32 and `qword` for m16:64. `jmp far [rax]` is refused, naming the three words.
  Only Intel processors read the m16:64 form. AMD processors read `rex.w ff /5` as
  m16:32, so code that must run on both writes `dword` in 64-bit code.
- **`retf` returns at the width's operand size and `retfq` at 64 bits** (`48 cb`),
  each with an optional count of bytes to release (`retfq 8`).

## Raw encodings

Four data directives emit their values verbatim, for an encoding the ISA's mnemonic
table does not name. They work on every target:

```mach fragment
asm x86-64 {
    .byte 0x0f, 0x01, 0xd0    # xgetbv
}

asm armv8-a {
    .word 0xd53be040          // mrs x0, cntvct_el0
}

asm rv64i {
    .word 0xc0102573          # csrr a0, time
}
```

The widths are GNU as's, per target — `.word` is the one that differs:

| directive | x86-64 | aarch64 / riscv64 |
|---|---|---|
| `.byte` | 1 byte | 1 byte |
| `.word` | **2 bytes** | **4 bytes** |
| `.long` | 4 bytes | 4 bytes |
| `.quad` | 8 bytes | 8 bytes |

Values are written in the target's byte order, so `.word 0xd503201f` is the aarch64
`nop` as its manual prints it. A non-negative value is read unsigned (`.quad
0xFFFFFFFFFFFFFFFF` is a legal address); a negative one is its two's complement at the
directive's width. A value the width cannot hold is refused rather than truncated, and
one directive carries a whole sequence — up to 256 payload bytes — not four.

On aarch64 a statement must emit a whole number of 4-byte instruction words, and on
riscv64 a whole number of 2-byte parcels, since compressed encodings are 2 bytes:
`.byte 0x1f, 0x20, 0x03` is refused, because three bytes would misalign every
instruction after it. x86-64 has no such constraint.

A raw encoding is an instruction stream the parser cannot read, so by default the
block's clobber set becomes **every register in every bank**, and an `#[constant_time]`
function may not contain one at all — which is why a real mnemonic is always preferable
where one exists. Data directives are not allowed in a constant-time function's `asm`:
the check of the function's code tells a block's instructions apart from the compiler's
by counting the instructions the block wrote, and a directive's bytes are no count of
instructions, so a `.word` that encodes `msr dit, 1` is refused like any other, with
`asm.operand`.

## Declaring a raw encoding's effects

That default is correct and expensive: with nothing held live across the statement, the
allocator spills every value in a callee-saved register and the prologue saves every
callee-saved register the function could reach. A raw encoding may instead state what it
writes, with a `::` clause on the directive:

```mach fragment
asm x86-64 {
    mov dx, {port}
    .byte 0xee :: writes()                 # out dx, al - reads dx and al, writes nothing
    .byte 0x0f, 0x31 :: writes(rax, rdx)   # rdtsc - lands its result in EDX:EAX
}

asm armv8-a {
    .word 0xd4000002 :: writes(x0, x1, x2, x3)   // hvc #0, returning per SMCCC
}

asm rv64i {
    .word 0xc0102573 :: writes(a0)               # csrr a0, time
}
```

This is the same move the system-register surface above already makes. The named set is
deliberately not exhaustive because any register is *also* nameable by its encoding;
declared clobbers do for instructions what `s3_3_c14_c0_2` does for registers. The
curated mnemonic table stays the ergonomic path, and the escape hatch stops being a
cliff — an unmodeled instruction can be used at full codegen quality on the day it is
needed.

`writes()` with an empty list is a **declaration**, not an omission: it says the
encoding writes no register. Leaving the clause off entirely is what keeps today's
conservative default, so nothing written before this existed changes behaviour.

Registers are named in the target's own vocabulary, in either bank:

| target | general-purpose | float / vector |
|---|---|---|
| x86-64 | `rax`–`r15` | `xmm0`–`xmm15` |
| aarch64 | `x0`–`x30`, `sp`, `xzr` | `v0`–`v31` |
| riscv64 | `x0`–`x31`, psABI aliases (`a0`, `t0`, `sp`, …) | `f0`–`f31`, psABI aliases (`fa0`, `ft0`, …) |

A width spelling of a general-purpose register names the whole register: `writes(ebx)`
clobbers all of `rbx`, as `writes(w0)` does `x0`, because the allocator tracks a
register's bits as a unit. A lane arrangement is not a register name, so `v2.4s` is
refused.

### What the compiler still guarantees, and what it does not

A declaration moves part of the correctness burden from the compiler to you, and it is
worth being precise about which part.

**Still checked.** The clause is accounted for like every other byte of the statement,
so a malformed one fails the build rather than being silently dropped — a mistyped
`writes(` is an error, not a declaration that quietly said nothing. Every register named
must resolve in this target's own name table, so a typo fails rather than declaring a
smaller set than you wrote. An attribute that does not exist, such as `reads(rax)`, is
refused as a malformed declaration, and a clause after an instruction rather than a
directive is refused as text not expected there.

**Structurally bounded.** A clause may only follow a **data directive**. A modeled
instruction's effects come from its mnemonic and cannot be overridden, so a declaration
can only ever narrow the maximally conservative default, at exactly the statements where
the compiler had no information at all. It can never contradict something the compiler
derived, and a wrong one affects only the single statement carrying it.

**Not checked, and it cannot be.** Whether the bytes write what the clause says. The
compiler does not decode the payload — decoding it is what the mnemonic table *is*.
**If you under-declare, you get a miscompile**: the allocator will keep a value in a
register your encoding overwrites. This is the one place in the inline-asm surface where
correctness rests on the author. Declare what the instruction's manual says it writes,
including any implicit destination, and prefer a real mnemonic whenever one exists.

**A declaration buys allocation quality, not verification.** An `#[constant_time]` function
still refuses a data directive whether or not it is declared. A write set says which
registers change; it says nothing about whether the encoding branches on a secret or
divides in variable time, which is what that check exists to catch.

`writes(...)` is the only attribute today. The clause is a space-separated list so more
can be added, but an attribute is only added once it changes what the compiler does. That
control never comes back from a block is a fact of the block, not of a directive, so it is
the block's `#[noreturn]` (see [attributes](attributes.md#noreturn--control-never-comes-back)),
and a `barrier` attribute would be inert, since every `asm` block is already assumed to
modify arbitrary memory.

## System registers (aarch64)

`mrs` and `msr` name a system register by its architectural name, in either case:

```mach fragment
asm armv8-a {
    mrs x0, cntvct_el0        // the virtual counter
    mrs x1, CNTFRQ_EL0        // ... and its frequency, capitalized as ARM spells it
    msr vbar_el1, x2          // install an exception vector base
    msr daifset, 0xf          // mask every interrupt
}
```

The named set covers what freestanding code reaches for — the generic timer, the
exception vectors and their syndrome registers, the MMU control registers, the thread
pointers, and enough identification registers to detect a CPU. It is deliberately not
exhaustive: **any** system register is also nameable by its encoding, in the
`s<op0>_<op1>_c<n>_c<m>_<op2>` form of the Arm manual, which is what makes the surface complete rather than a list that always
lags the architecture:

```mach fragment
asm armv8-a {
    mrs x0, s3_3_c14_c0_2     // the same register as `mrs x0, cntvct_el0`
}
```

`op0` must be 2 or 3 — the whole of the `mrs` / `msr` register space — and each remaining
field is bounded by its own width. A field the architecture cannot hold is refused rather
than truncated, because a truncated selector would name a *different* register than the
text does.

`msr <field>, imm` writes a PSTATE field (`daifset`, `daifclr`, `spsel`, `pan`, `uao`,
`ssbs`, `dit`, `tco`). The architecture spells these by name only, so there is no numeric
escape for this form. The immediate may be spelled bare or with Arm's `#`, as every
aarch64 immediate may, since a comment starts with `//` there.

```mach fragment
asm armv8-a+dit {
    msr dit, 1                // turn on data-independent timing for this thread
    dsb nsh                   // ... and make the write take effect before what follows
    isb
}
```

`dit` exists only on a processor with FEAT_DIT, so outside a constant-time function
the block needs it from its head (`armv8-a+dit`, or a level that holds it such as
`armv8.4-a`), the target or the function, and is refused with `asm.extension`
otherwise.

Access permission is not checked: whether a register is writable depends on the exception
level the code runs at, which the compiler does not know. Writing a register that is
read-only at the current level traps at run time, as the architecture defines.

## Barriers (aarch64)

The three architectural barriers take the Arm ARM's option vocabulary:

```mach fragment
asm armv8-a+sb {
    dmb ish                   // data memory barrier, inner shareable
    dsb nsh                   // data synchronization barrier, non-shareable
    isb                       // instruction synchronization barrier (`isb sy` spells the same word)
    sb                        // speculation barrier, under the `sb` extension
}
```

`dmb` and `dsb` take one option from `sy`, `st`, `ld`, `ish`, `ishst`, `ishld`, `nsh`,
`nshst`, `nshld`, `osh`, `oshst`, `oshld`. `isb` takes no option or `sy`, the one the
architecture defines. `sb` exists only on a processor with FEAT_SB, so it is an
[extension instruction](#extension-instructions) under `sb`, which the head above
adds. None of the four reads or
writes a register, so an oblivious body may spell them beside a loaded secret, and a
value stays live across them.

## Exception conduits and waits (aarch64)

Three instructions generate an exception at a higher level, and they differ only in
which level answers:

```mach fragment
asm armv8-a {
    svc 0                     // the kernel, at EL1
    hvc 0                     // the hypervisor, at EL2
    smc 0                     // the secure monitor, at EL3
}
```

`hvc` and `smc` are how PSCI is reached, which is the only way to power off or
restart a `virt` board — `SYSTEM_OFF` and `SYSTEM_RESET` go through whichever
conduit the firmware provides.

Both follow the SMC Calling Convention, so the compiler declares them as
destroying **x0–x17**: the result and scratch registers a service may use. x18–x30
and SP survive, which makes a conduit *cheaper* than an ordinary `bl` — a
procedure call destroys x0–x18 and x30. Spelling the same instruction as
`.word 0xd4000002` instead costs every register in every bank, because a raw
payload is a stream the parser cannot read.

The two waiting hints suspend the core until something wakes it:

```mach fragment
asm armv8-a {
    wfi                       // ... until an interrupt: the correct idle loop
    wfe                       // ... until an event
}
```

Neither writes anything, so an idle loop holds every live value across it. `yield`
is the weaker hint of the three — it asks a hypervisor to schedule elsewhere and
may do nothing at all, which is why `wfi` is what an idle loop should say.

## Labels

A block defines numbered labels only, as `1:`, named by its branches as `1b` and
`1f`. A label defined by name is refused: a block can be inlined twice, and two
copies would define one symbol twice.

## Jumps, calls and branches (riscv64)

A jump or call target is a symbol or a numeric local label, and the row decides which
it may be:

```mach fragment
asm rv64i {
    j    some_symbol      # jal x0: one J-type word under R_RISCV_JAL, +-1 MiB
    jal  some_symbol      # jal ra, the same word and relocation
    jal  t0, some_symbol  # ... with a named link register
    call some_symbol      # auipc + jalr under R_RISCV_CALL_PLT, +-2 GiB, may reach a PLT stub
    tail some_symbol      # the same pair through t1, no link
    j    1f               # a numeric local label resolves in place, no relocation
1:
    beq  a0, a1, 1b       # a conditional branch to a numeric local label is one word
}
```

`j` and `jal` name a symbol under the 20-bit `R_RISCV_JAL` field, which the linker
fills from the final placement and refuses when the target is more than 1 MiB away, so
a target that may live in another module or a shared object is spelled `call` or
`tail`, whose `auipc` + `jalr` pair reaches +-2 GiB and, for an imported function, the
PLT stub. A conditional branch (`beq`, `bnez` and the rest) to a numeric local label
resolves in place. To a symbol it is relaxed as GNU as relaxes it, into the inverted
branch over a `j` to the symbol under `R_RISCV_JAL` (`beq a0, a1, sym` becomes
`bne a0, a1, 8` then `j sym`), so it reaches what `j` reaches. On riscv32 the rows
are the same.

## Control-and-status registers (riscv64)

The Zicsr extension's six instructions — read-write, read-set and read-clear, each
taking its source from a register or a five-bit immediate — reach a CSR by name:

```mach fragment
asm rv64i_zicntr {
    csrrw a0, mstatus, a1   # read mstatus into a0, write a1 into it
    csrr  a0, mtvec         # csrrs a0, mtvec, x0 - the read-only pseudo
    csrw  stvec, a1         # csrrw x0, stvec, a1 - install a trap vector
    rdtime a0               # csrrs a0, time, x0  - the unprivileged counters
}
```

The named set covers what freestanding code reaches for — the machine and supervisor
trap vector / exception-PC / cause registers, the interrupt enable / pending pairs, the
address-translation root, the hart id an SMP boot path reads to tell cores apart, and
the three unprivileged counters `rdtime` / `rdcycle` / `rdinstret` name. Those three
pseudos are Zicntr's, so a block that spells them needs `zicntr` from its head, as
above, or from the target or the function, and is refused with `asm.extension`
otherwise. It is
deliberately not exhaustive: the privileged spec defines several hundred addresses
across three privilege levels, so **any** CSR is also reachable by its numeric address,
exactly as a name resolves to one:

```mach fragment
asm rv64i {
    csrr a0, 0xc01   # the same register as `csrr a0, time`
}
```

Unlike aarch64's system registers, RISC-V spells no separate escape syntax for this —
a CSR operand simply parses as the ordinary integer literal it looks like, bounded to
the twelve bits a CSR address occupies. `csrrwi` / `csrrsi` / `csrrci` (and their
`csrwi` / `csrsi` / `csrci` pseudos) take a five-bit unsigned immediate in the same
position a register would occupy in the non-`i` form.

Access permission is not checked: whether a CSR is readable or writable depends on the
privilege level the code runs at, which the compiler does not know. Accessing a CSR the
current level cannot reach traps at run time, as the architecture defines.

## What the compiler infers

- **Operand direction.** Position within an instruction determines whether
  an operand is read or written.
- **Clobber set.** The compiler reads each instruction, knows what
  registers and flags it touches, and adds them to the surrounding
  function's clobber set.
- **Memory clobber.** Every `asm` block is conservatively assumed to
  modify arbitrary memory.
- **Raw encodings.** A data directive is a stream the parser cannot read, so
  it clobbers every register in every bank unless it
  [declares what it writes](#declaring-a-raw-encodings-effects).

## Multi-arch dispatch

Different architectures use different mnemonics, registers, and calling
conventions. There is no nested arch-block construct inside `asm`; instead,
wrap each `asm` block in `$if` on `$mach.build.arch`:

```mach fragment
$if ($mach.build.arch == $mach.arch.x86_64) {
    asm x86-64 { ... }
}
$or ($mach.build.arch == $mach.arch.aarch64) {
    asm armv8-a { ... }
}
```

The discarded branches don't compile (see
[comptime-control.md](comptime-control.md)), so each `asm` block only needs
to be valid for the target its arm selects. Each is still lexed in its own set's
dialect, so its head names a set of masc's and its body closes.

## From a previous major

Mach 7's masc spelled the x86 descriptor-table instructions with a width suffix below
64-bit, as `lgdtw` and `lgdtd`, a direct far transfer as `ljmp sel, off` and `lcall sel, off`,
and a far transfer through memory as `jmp fword [m]`. Each is refused now, and
[`mach migrate`](migrate.md#from-mach-7) writes `lgdt`, `jmp sel:off`, `call sel:off` and
`jmp far dword [m]`, which encode the same bytes at the width the old spelling was read at.

## When to use

- Truly target-specific operations: syscalls, register reads, stack-frame
  surgery.
- Anything that doesn't have a 1:1 stdlib wrapper.

For ops that exist as named stdlib functions (atomics, fences, traps,
SIMD long-tail), use the stdlib API — those wrappers already contain the
arch-dispatched `asm`.

## See also

- [attributes.md](attributes.md#naked--no-prologue-no-epilogue-body-as-written) — `#[naked]`, whose body may hold only `asm`
- [policy.md](policy.md) — compiler vs stdlib boundary
- [comptime-control.md](comptime-control.md) — `$if` over `$mach.build.arch`
