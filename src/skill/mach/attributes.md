# Attributes

`#[name]` or `#[name(args)]` stands before the declaration it marks, one per line or several on a line. The set is closed. Every argument is a constant expression: a number is an integer, and every name, mode or path is a string (a `val` works, so one an `$if` arm selects can vary it per target).

| Refusal | Cause |
|---|---|
| `attribute.unknown` | not an attribute (`noinline`), and the message lists them all |
| `attribute.misplaced` | it does not stand on that declaration |
| `attribute.duplicate` | the same attribute twice (only `param` and `relax` repeat, with different subjects) |
| `attribute.argument` | wrong type or unknown mode |
| `attribute.not_constant` | a `var` or call as an argument, or a string that names, links or is read by other modules computed from a type |
| `attribute.conflict` | two that exclude each other |

```mach
#[inline("always")]
fun twice(x: i64) i64 {
    ret x * 2;
}
# wrong: #[inline("always")] #[inline("never")] fun twice(x: i64) i64 { ret x * 2; }   -> attribute.duplicate

#[align(64)]
pub var line: u8 = 0;
# wrong: #[noinline] pub var line: u8 = 0;   -> attribute.unknown
# wrong: #[packed] pub var line: u8 = 0;   -> attribute.misplaced
```

## Names and linking

| Attribute | On | Meaning and limits |
|---|---|---|
| `symbol("n")` | fun, val, var, `ext` | the C name, to which the target adds its prefix (never write Darwin's `_`). Keeps nothing alive: an unreferenced definition is dropped |
| `export` | fun, val, var | export from a shared library under the symbol name. Needs `pub` (`attribute.requires`). Not generic, comptime or pack functions: export a wrapper |
| `weak("n")` | fun | a link-time default that a strong definition of `n` replaces, from another module (one module defining `n` twice is `name.duplicate`). Signatures are not compared, calls are never inlined, and not with `symbol` or `inline("always")` |
| `library("key")` | `ext` | the `[link.key]` table an import comes from, by key and not loader name (`link.import_library`, at link only, so `mach check` passes it). Needed on PE and Mach-O, ignored on ELF, the import module on wasm |
| `convention("platform")`, `("mach")` | fun, def of a fun type | the convention is part of the function type. `ext`, `symbol`, `export`, `weak`, `naked` and the entry are already the platform's. Mark a callback type C calls `"platform"` (`convention.boundary`) |
| `section(".s")` | fun, val, var | named section, kept or dropped as one unit |
| `at(offset)` | val, var | byte offset in a flat or freestanding image, always kept. Not with `section` or `thread` |

## Layout and storage

| Attribute | On | Meaning and limits |
|---|---|---|
| `align(N)` | fun, rec, uni, tag, val, var | only raises alignment, for locals too. `N` may be `$size_of(T)` or `$align_of(T)` |
| `packed` | rec, uni, tag | no padding, for this type's own fields only (a nested record keeps its own). `?` of a field or anything inside one is refused, as are vector fields and `gpu.uniform`, `gpu.storage`, `gpu.push` blocks. `align(N)` composes |
| `volatile` | rec, uni, tag | every access to the type's storage stays, in order, at its width. There is no volatile variable or pointer: declare a register block and cast its address |
| `thread` | module var | one copy per thread. Its address is no constant |
| `embed("path")` | val `[_]u8` or `[N]u8` | the file's bytes, with no initializer written. Path relative to the source file, inside the project (`embed.escapes_root`). `[N]u8` pins the size. `{artifact.<id>.out}` names a required artifact's output |

## Code generation and promises

The promises (`result`, `param`, and `pure` on `ext`) are trusted: a false one is undefined behaviour.

| Attribute | On | Meaning and limits |
|---|---|---|
| `inline("always")`, `("never")` | fun | a bare `#[inline]` is refused. `always` still does not expand recursive, indirect or `weak` calls, or `naked`, `vectorize` or `ifconvert` functions |
| `vectorize("never")`, `("require")`, `("uneven")` | fun | no auto-vectorization, fail the build on a loop left scalar (`vector.required`, checked only when the build vectorizes), or let the trips of an outer loop run side by side where its inner loops differ in length (slower for short inner loops, and `--passes` says whether it applied). Each stops inlining of the function |
| `ifconvert("never")` | fun | branches never become selects. Stops inlining of the function |
| `cold` | fun, `ext` | rarely called: paths to it laid out apart, not inlined unless `inline("always")` |
| `noreturn` | fun, `ext`, `asm` statement | no result type and no `ret`, and the end must be unreachable (`noreturn.returns`). Function pointers lose it, as they lose `cold` |
| `naked` | fun | the body is only `asm` (in `$if` arms if per-architecture), with no prologue, return or `{name}` operands. Not with `inline("always")` or `constant_time` |
| `result("fresh")` | fun, `ext` | the returned pointer (or the payload of a tag's one pointer case) is `nil` or reaches an object no existing pointer reaches |
| `param("n", "apart")` | fun | during a call, no other pointer writes what is accessed through `n`, and `n` writes nothing another pointer accesses (the span from lowest to highest byte). `"mut"` adds never `nil` and the whole pointee readable and writable, `"ref"` never `nil`, readable and written by no one. Typed pointers only for `mut` and `ref`. Builds with checks trap on breaks they see |
| `pure` | def of a fun type, `ext` | calls touch no memory past their own frame, so they merge and hoist. A function given where the type is expected is checked (`pure.effect`) |
| `relax("float-reassoc")`, `("float-contract")` | fun | permits that float relaxation in this body, one per attribute. Code inlined across keeps only what both allow |
| `constant_time("soft")`, `("hard")` | fun with a body, def of a fun type | constant-time boundary, see the `secrecy` topic |
| `extension("sha", ...)` | fun | its `asm` and vector code may use extensions the target lacks. The caller checks the CPU, and it is not inlined into a caller admitting less |

## Declarations and diagnostics

| Attribute | On | Meaning and limits |
|---|---|---|
| `deprecated`, `deprecated("msg")` | fun, rec, uni, tag, def, val, var, use, fwd, tag case | warns at uses from other modules. The only attribute a tag case takes |
| `testing` | fun, rec, uni, tag, def, val, var, use, fwd | type-checked in every build, emitted only by `mach test`, and named only from `test` or `testing` code (`testing.use`). A `fwd` of one is marked too. Not with `ext`, `export`, `symbol`, `weak`, `section`, `at` or shader bindings |
| `expect("key", ...)` | fun, rec, uni, tag, val, var, test | silences those warnings inside the declaration. Errors cannot be named (`expect.error_key`), and a source-only warning that never fires is `expect.unfulfilled` |

## Target instructions and types

| Attribute | On | Meaning |
|---|---|---|
| `intrinsic("mirl", "ir", "popcnt")` | bodyless fun | a compiler operation on every target: `popcnt`, `clz`, `ctz`, `bswap`, float rounding, `fsqrt`, `fma`, min and max, `atomic.*` and `fence` (orderings follow as more strings) |
| `intrinsic(arch, set, name)` | fun | that architecture's instruction (the `gpu` topic for SPIR-V). On other targets the body, if any, runs |
| `handle(...)` | bodyless def | an opaque type the target declares (textures, samplers) |
| `abi_type("va_list")` | bodyless def | C's `va_list`, only received and passed on |

## Shader interface

See the `gpu` topic.

| Attribute | On |
|---|---|
| `gpu.stage("vertex"\|"fragment"\|"compute")` | the entry function of a stage |
| `gpu.workgroup(x, y, z)` | a compute stage |
| `gpu.depth("greater"\|"less"\|"unchanged")` | a fragment stage |
| `gpu.input(loc)`, `gpu.output(loc)`, `gpu.builtin("name")` | module bindings |
| `gpu.uniform(set, binding)`, `gpu.sampler(set, binding)` | module bindings |
| `gpu.storage(set, binding, ...)` | a module binding, with `"readonly"`, `"writeonly"` or `"coherent"` |
| `gpu.attachment(index)` | a subpass input, beside its `gpu.storage` |
| `gpu.push`, `gpu.spec(id)`, `gpu.shared` | push constants, a specialization constant, workgroup memory |
| `gpu.coherent` | a rec whose every access is coherent across invocations |
