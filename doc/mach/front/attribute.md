[mach](../README.md) / [front](README.md) / **attribute**

# mach.front.attribute

the attribute registry: one row per attribute the language knows, which every
phase reads by id

the parser decodes each `#[name(...)]` once into the id its name spells, and no
later phase reads the name again. type checking holds each attribute to its row:
the count and kind of its arguments, the declarations it stands on, whether it
may repeat, and whether it is a shader interface role; a rule no row expresses
is the attribute's own check, keyed by its id. a new attribute is a row here and
its consumer

a name is lowercase, `snake_case` where it is several words, and dotted only in
the `gpu.` set, whose generic words apply only to shader stages. every argument
is a constant expression: a number is an integer, and every name, mode or path
is a string, so no attribute takes a bare word. a mode is a string argument of
one attribute, never a sibling attribute, and its row lists the modes it takes

a string argument is a constant expression evaluated in its module's comptime
context: a literal, a `val`, a gated `val`, or an imported constant. the load
evaluates each once, after its walk has bound every constant, and records the
string in its own bindings; every later stage reads it there, so resolution,
type checking, lowering and the link all read one value

Source: [`src/front/attribute.mach`](../../../src/front/attribute.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.base.textbuild`](../base/textbuild.md), [`mach.front.ast`](ast.md), [`mach.front.ast.decl`](ast/decl.md), [`mach.front.comptime.capability`](comptime/capability.md), [`mach.front.comptime.scope`](comptime/scope.md).

| Type | | |
| :--- | :--- | :--- |
| [`Id`](#id) | `def` |  |
| [`Places`](#places) | `def` | where an attribute may stand: one bit per declaration kind, one for an `ext` import, one for a tag case, and one for every declaration no attribute names |
| [`Flags`](#flags) | `def` | what a row asks of its attribute beyond its arguments and places |
| [`Row`](#row) | `rec` | one attribute |
| [`Facts`](#facts) | `def` | the facts a `#[result]` promises of the pointer its function's result holds, one bit each |
| [`ParamFact`](#paramfact) | `def` | the fact a `#[param]` promises of a pointer parameter, PARAM_NONE where it promises none |

| Functions | |
| :--- | :--- |
| [`param_fact_named`](#param_fact_named) | the fact a `#[param]` argument names, PARAM_NONE for any other |
| [`row`](#row-1) | the row of `id`; nil for NONE and any id no row declares |
| [`id_of`](#id_of) | the attribute the name at `name` in `source` spells, NONE when it spells none |
| [`refusal_of`](#refusal_of) | the refusal of the previous spelling at `name` in `source` with `args` arguments, nil when it is none |
| [`constant_time_mode`](#constant_time_mode) | the constant-time mode `d` declares, "soft" or "hard", none when it declares none |
| [`convention_mode`](#convention_mode) | the calling convention `d`'s `#[convention]` names, "mach" or "platform", none when it names none |
| [`result_facts`](#result_facts) | the facts `d`'s `#[result]` promises, none when it has none |
| [`param_fact`](#param_fact) | the fact a `#[param]` of `d` promises of its parameter `ord`, PARAM_NONE where none does |
| [`relaxations_of`](#relaxations_of) | the relaxations `d`'s `#[relax]` attributes permit its own body, one each, exact where it states none |
| [`vectorize_mode`](#vectorize_mode) | the mode `d`'s `#[vectorize]` names, "never" or "require", or none |
| [`inline_mode`](#inline_mode) | the mode `d`'s `#[inline]` names, "always" or "never", or none |
| [`name_of`](#name_of) | the name of `id`; nil for NONE |
| [`places_of`](#places_of) | where the declaration `d` stands, for a row's `places` |
| [`admits`](#admits) | whether `id` may stand on the declaration `d` |
| [`flagged`](#flagged) | whether `id`'s row carries every one of `flags` |
| [`mode_admits`](#mode_admits) | whether `value` is one of the `\|`-separated `modes` |
| [`list_get`](#list_get) | the first attribute `id` among the `len` attributes from `start` |
| [`list_has`](#list_has) | whether the attribute `id` is among the `len` attributes from `start` |
| [`get`](#get) | the declaration's attribute `id`, the first when it repeats |
| [`has`](#has) | whether the declaration carries the attribute `id` |
| [`named_outside`](#named_outside) | whether code mach does not compile may name the declaration `d`: its name is fixed for a foreign object (`#[symbol]`, `#[export]`), a definition elsewhere may replace it (`#[weak]`), a link places it by its section or offset (`#[section]`, `#[at]`), or a shader's consumer enters it (`#[gpu.stage]`) |
| [`count_flagged`](#count_flagged) | how many distinct attributes the declaration carries that carry every one of `flags`; a repeat is refused as a duplicate, so it is not counted again |
| [`names_append`](#names_append) | appends the names of the rows that carry every one of `flags` and stand somewhere in `places`, `, `-separated in row order |
| [`takes_string`](#takes_string) | whether argument `ord` of `attr` is a string, which the load records where it can |
| [`string_id`](#string_id) | the string argument `ord` of `attr` evaluated to in the scope `c`, as the load or type checking recorded it; STR_NIL when it is not a constant string |
| [`string_of`](#string_of) | the text of `string_id` |
| [`strings_record`](#strings_record) | records into `into` the string every string argument of a module's attributes evaluates to, with the phase's own evaluator over the scope `c` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NONE` | `Id` | `0` |  |
| `DEPRECATED` | `Id` | `1` |  |
| `SYMBOL` | `Id` | `2` |  |
| `SECTION` | `Id` | `3` |  |
| `INLINE` | `Id` | `4` |  |
| `EXPORT` | `Id` | `5` |  |
| `ALIGN` | `Id` | `6` |  |
| `PACKED` | `Id` | `7` |  |
| `VOLATILE` | `Id` | `8` |  |
| `LIBRARY` | `Id` | `9` |  |
| `CONSTANT_TIME` | `Id` | `10` |  |
| `VECTORIZE` | `Id` | `11` |  |
| `NAKED` | `Id` | `12` |  |
| `EXTENSION` | `Id` | `13` |  |
| `EMBED` | `Id` | `14` |  |
| `GPU_STAGE` | `Id` | `15` |  |
| `GPU_WORKGROUP` | `Id` | `16` |  |
| `GPU_INPUT` | `Id` | `17` |  |
| `GPU_OUTPUT` | `Id` | `18` |  |
| `GPU_BUILTIN` | `Id` | `19` |  |
| `GPU_UNIFORM` | `Id` | `20` |  |
| `GPU_STORAGE` | `Id` | `21` |  |
| `GPU_SAMPLER` | `Id` | `22` |  |
| `GPU_PUSH` | `Id` | `23` |  |
| `GPU_SPEC` | `Id` | `24` |  |
| `GPU_SHARED` | `Id` | `25` |  |
| `INTRINSIC` | `Id` | `26` |  |
| `HANDLE` | `Id` | `27` |  |
| `ABI_TYPE` | `Id` | `28` |  |
| `TESTING` | `Id` | `29` |  |
| `EXPECT` | `Id` | `30` |  |
| `THREAD` | `Id` | `31` |  |
| `AT` | `Id` | `32` |  |
| `WEAK` | `Id` | `33` |  |
| `GPU_ATTACHMENT` | `Id` | `34` |  |
| `NORETURN` | `Id` | `35` |  |
| `GPU_DEPTH` | `Id` | `36` |  |
| `GPU_COHERENT` | `Id` | `37` |  |
| `CONVENTION` | `Id` | `38` |  |
| `RESULT` | `Id` | `39` |  |
| `IFCONVERT` | `Id` | `40` |  |
| `COLD` | `Id` | `41` |  |
| `PARAM` | `Id` | `42` |  |
| `PURE` | `Id` | `43` |  |
| `RELAX` | `Id` | `44` |  |
| `PLACE_CASE` | `Places` | `0x800` |  |
| `PLACES_ANY` | `Places` | `0x17FF` |  |
| `FLAG_ROLE` | `Flags` | `0x2` |  |
| `FLAG_TESTING_EXCLUSIVE` | `Flags` | `0x4` |  |
| `FLAG_STRINGS_CHECKED` | `Flags` | `0x10` |  |
| `FLAG_PLACE_CHECKED` | `Flags` | `0x20` |  |
| `FLAG_DEFINES` | `Flags` | `0x40` |  |
| `FLAG_LOAD_STRINGS` | `Flags` | `0x80` |  |
| `FLAG_REPEATS` | `Flags` | `0x100` |  |
| `FACT_FRESH` | `Facts` | `1` |  |
| `PARAM_NONE` | `ParamFact` | `0` |  |
| `PARAM_APART` | `ParamFact` | `1` |  |
| `PARAM_MUT` | `ParamFact` | `2` |  |
| `PARAM_REF` | `ParamFact` | `3` |  |

## Types

### Id

```mach
pub def Id: u8
```

### Places

```mach
pub def Places: u32
```

where an attribute may stand: one bit per declaration kind, one for an `ext`
import, one for a tag case, and one for every declaration no attribute names.
PLACES_ANY is every declaration; a tag case admits only a row that names it

### Flags

```mach
pub def Flags: u32
```

what a row asks of its attribute beyond its arguments and places

| Field | Type | |
| :--- | :--- | :--- |
| `FLAG_ROLE` |  | it gives a module binding a shader interface role, and a binding has one |
| `FLAG_TESTING_EXCLUSIVE` |  | it names a consumer outside Mach source, which `#[testing]` cannot confine |
| `FLAG_STRINGS_CHECKED` |  | its string arguments are checked by the row, not by the attribute's own rule |
| `FLAG_PLACE_CHECKED` |  | the attribute refuses a misplacement itself, in a diagnostic of its own kind |
| `FLAG_DEFINES` |  | it supplies the type of a `def` that states none |
| `FLAG_LOAD_STRINGS` |  | its strings are read before type checking, or by another module's, so each must be one the load evaluates; any other may be one only type checking evaluates |
| `FLAG_REPEATS` |  | it may stand more than once, each naming its own subject, which the row's own rule holds apart |

### Row

```mach
pub rec Row {
    id:            Id;
    name:          str;
    places:        Places;
    args_min:      u32;
    args_max:      u32;
    strings_first: u32;
    strings_count: u32;
    integers:      u32;
    words:         u32;
    modes:         str;
    flags:         Flags;
    arity:         str;
    argument:      str;
    misplaced:     str;
    duplicate:     str;
}
```

one attribute

| Field | Type | |
| :--- | :--- | :--- |
| `places` | `Places` | where it stands, `misplaced` the refusal of anywhere else args_min, args_max:           the argument count it takes, `arity` the refusal of any other strings_first, strings_count: the arguments that are strings the load records, none when the count is 0 |
| `integers` | `u32` | one bit per argument the row checks as an integer constant, `argument` the refusal of a string or integer argument of the wrong kind |
| `words` | `u32` | one bit per integer argument the row holds to an unsigned 32-bit value, the one literal word its target states it in |
| `modes` | `str` | the values its first argument may take, `\|`-separated, nil when any string is its own; `argument` is the refusal of any other value too |
| `duplicate` | `str` | the refusal of a second one, since every attribute stands at most once, or of one naming a subject another names where it repeats |

### Facts

```mach
pub def Facts: u8
```

the facts a `#[result]` promises of the pointer its function's result holds, one bit each. no fact is checked: the
compiler trusts the author, as it trusts every fact an `ext` declaration states

| Field | Type | |
| :--- | :--- | :--- |
| `FACT_FRESH` |  | the pointer is nil or addresses an object no pointer existing when the call returns reaches |

### ParamFact

```mach
pub def ParamFact: u8
```

the fact a `#[param]` promises of a pointer parameter, PARAM_NONE where it promises none. nothing checks a fact
where the build does not check

| Field | Type | |
| :--- | :--- | :--- |
| `PARAM_APART` |  | for each call, the bytes from the lowest to the highest accessed through the parameter, or through an address computed from it by member, element or offset, are written through no other pointer during the call, and no byte another pointer accesses is written through it. a pointer loaded from memory is another pointer |
| `PARAM_MUT` |  | apart, never nil, and every byte of what it points at may be read and written for the whole call, whether or not the body reaches it |
| `PARAM_REF` |  | apart, never nil, every byte of what it points at may be read for the whole call, and no byte of it is written during the call, through it or any other pointer |

## Functions

### param_fact_named

```mach
pub fun param_fact_named(name: str) ParamFact
```

the fact a `#[param]` argument names, PARAM_NONE for any other

### row

```mach
pub fun row(id: Id) *Row
```

the row of `id`; nil for NONE and any id no row declares

### id_of

```mach
pub fun id_of(source: str, name: mach.base.source.Span) Id
```

the attribute the name at `name` in `source` spells, NONE when it spells none

### refusal_of

```mach
pub fun refusal_of(source: str, name: mach.base.source.Span, args: u32) str
```

the refusal of the previous spelling at `name` in `source` with `args` arguments, nil when
it is none

### constant_time_mode

```mach
pub fun constant_time_mode(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) opt[str]
```

the constant-time mode `d` declares, "soft" or "hard", none when it declares none. every
reader of the mode asks here, so none disagree

### convention_mode

```mach
pub fun convention_mode(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) opt[str]
```

the calling convention `d`'s `#[convention]` names, "mach" or "platform", none when it names none. every reader
of the convention asks here, so none disagree

### result_facts

```mach
pub fun result_facts(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) Facts
```

the facts `d`'s `#[result]` promises, none when it has none. every reader of the facts asks here, so none disagree

### param_fact

```mach
pub fun param_fact(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, source: str, d: *mach.front.ast.decl.Decl, ord: u32) ParamFact
```

the fact a `#[param]` of `d` promises of its parameter `ord`, PARAM_NONE where none does. every reader of the promise
asks here, so none disagree. `source` is the text of the module `a` reads

### relaxations_of

```mach
pub fun relaxations_of(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) mirl.ir.relaxation.Relaxations
```

the relaxations `d`'s `#[relax]` attributes permit its own body, one each, exact where it states none. every reader
of the set asks here, so none disagree. a name no relaxation spells permits nothing, which validation refuses

### vectorize_mode

```mach
pub fun vectorize_mode(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) opt[str]
```

the mode `d`'s `#[vectorize]` names, "never" or "require", or none

### inline_mode

```mach
pub fun inline_mode(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) opt[str]
```

the mode `d`'s `#[inline]` names, "always" or "never", or none

### name_of

```mach
pub fun name_of(id: Id) str
```

the name of `id`; nil for NONE

### places_of

```mach
pub fun places_of(d: *mach.front.ast.decl.Decl) Places
```

where the declaration `d` stands, for a row's `places`

### admits

```mach
pub fun admits(id: Id, d: *mach.front.ast.decl.Decl) bool
```

whether `id` may stand on the declaration `d`

### flagged

```mach
pub fun flagged(id: Id, flags: Flags) bool
```

whether `id`'s row carries every one of `flags`

### mode_admits

```mach
pub fun mode_admits(modes: str, value: str) bool
```

whether `value` is one of the `|`-separated `modes`

### list_get

```mach
pub fun list_get(a: *mach.front.ast.Ast, start: u32, len: u32, id: Id) opt[*mach.front.ast.decl.Attribute]
```

the first attribute `id` among the `len` attributes from `start`

### list_has

```mach
pub fun list_has(a: *mach.front.ast.Ast, start: u32, len: u32, id: Id) bool
```

whether the attribute `id` is among the `len` attributes from `start`

### get

```mach
pub fun get(a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl, id: Id) opt[*mach.front.ast.decl.Attribute]
```

the declaration's attribute `id`, the first when it repeats

### has

```mach
pub fun has(a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl, id: Id) bool
```

whether the declaration carries the attribute `id`

### named_outside

```mach
pub fun named_outside(a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) bool
```

whether code mach does not compile may name the declaration `d`: its name is fixed for a foreign object
(`#[symbol]`, `#[export]`), a definition elsewhere may replace it (`#[weak]`), a link places it by its section or
offset (`#[section]`, `#[at]`), or a shader's consumer enters it (`#[gpu.stage]`). an `ext` declaration is
foreign too, which its flag states

### count_flagged

```mach
pub fun count_flagged(a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl, flags: Flags) u32
```

how many distinct attributes the declaration carries that carry every one of `flags`;
a repeat is refused as a duplicate, so it is not counted again

### names_append

```mach
pub fun names_append(b: *mach.base.textbuild.TextBuilder, flags: Flags, places: Places, conjunction: str) err[mach.base.textbuild.Error]
```

appends the names of the rows that carry every one of `flags` and stand somewhere
in `places`, `, `-separated in row order. with a `conjunction` each name is quoted
in backticks and the conjunction precedes the last, as in "`a`, `b`, and `c`"

### takes_string

```mach
pub fun takes_string(attr: *mach.front.ast.decl.Attribute, ord: u32) bool
```

whether argument `ord` of `attr` is a string, which the load records where it can

### string_id

```mach
pub fun string_id(c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, attr: *mach.front.ast.decl.Attribute, ord: u32) mach.base.intern.StrId
```

the string argument `ord` of `attr` evaluated to in the scope `c`, as the load or type checking
recorded it; STR_NIL when it is not a constant string

### string_of

```mach
pub fun string_of(itn: *mach.base.intern.Interner, c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, attr: *mach.front.ast.decl.Attribute, ord: u32) opt[str]
```

the text of `string_id`

### strings_record

```mach
pub fun strings_record[T](itn: *mach.base.intern.Interner, into: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, source: str,
    c: *mach.front.comptime.scope.ComptimeCtx, cap_ctx: *T, caps: mach.front.comptime.capability.PhaseCapabilities[T], reached: *bool) err[mach.base.fail.Fail]
```

records into `into` the string every string argument of a module's attributes evaluates to, with
the phase's own evaluator over the scope `c`. an argument that is not a constant string is left
out, and so is a declaration `reached` does not mark, where it marks any

