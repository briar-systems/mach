# Intrinsics

| Intrinsic | Takes | Gives | Refuses |
|---|---|---|---|
| `$size_of(T)` | type or binding | bytes, untyped integer | |
| `$align_of(T)` | type or binding | bytes, untyped integer | |
| `$length_of(T)` | fixed array or vector, type or binding | elements or lanes, untyped integer | `comptime.length_of`: anything else, `str` and pointers included |
| `$offset_of(T, name)` | record, union or tag, and a bare field or payload case name | byte offset, untyped integer | `comptime.offset_of`: such as a payloadless case |
| `$type_of(x)` | expression | a type, only for `==` / `!=` in a gate | `comptime.type_constructor`: written as a type |
| `$type_name(T)` | type | `*u8` spelling as diagnostics print it (`"*Point"`, `"^Key"`) | |
| `$type_id(T)` | type | `u64` identity | `type.mismatch`: bound to a narrower type |
| `$pointee_of(T)` | `*U` | type `U`, written where a type is | `comptime.pointee_of`: `ptr`, `^*U`, a non-pointer |
| `$discriminant_of(T)` | tag | its case integer type, written where a type is | `comptime.discriminant_of` |
| `$is_record`, `$is_union`, `$is_tag` | type | gate only: a `rec`, `uni`, `tag` or instance of one | |
| `$is_pointer` | type | gate only: `ptr` or `*U` | |
| `$is_integer`, `$is_float` | type | gate only: any width, through a `def` | |
| `$is_secret`, `$holds_secret` | type | gate only: outermost `^`, or any secret byte | |
| `$fields(T)` | record | field sequence for `$each` | `comptime.fields_not_record`: union, tag, `^`, scalar |
| `$cases(T)` | tag | case sequence for `$each` | `comptime.cases_not_tag` |
| `$zeroize(p, count)` | `*T` (public, secret or mixed) and a public integer | statement: zeroes `count` values at run time, never optimized away | `type.mismatch`, `secret.variable_latency` (secret count) |
| `$error("msg")` | string literal or `val` | fails the build | `comptime.user_error` |

A predicate used as a value is `comptime.gate_only`. A wrong argument count is `comptime.intrinsic_arity`.

## Operands

- A type operand takes any type spelling: `*Point`, `[4]u8`, `Box[i64]`, `mod.Rec`, a generic's `T`, a descriptor's `f.type`, `$pointee_of(...)`.
- A binding (`val`, `var`, parameter, `$each` element) stands for its type, so `$length_of(BLOB)` is an embed's length. A field path (`r.t`, `module.alias_expected`) or an expression is refused. A `$fields` or `$cases` variable is a descriptor, not a binding (`name.not_type`): use `f.type`.
- Untyped results adopt the binding's type like a literal, and a value that does not fit is refused, never truncated (`const.out_of_range`).
- In a generic every intrinsic is answered per instance.

## `^`

| Intrinsic | `^T` is seen as |
|---|---|
| `$size_of`, `$align_of`, `$length_of`, `$offset_of`, `$discriminant_of`, `$cases` | `T` (stripped) |
| predicates, `$type_name`, `$type_id`, `$pointee_of`, `$fields`, type comparisons | a secret, not a `T` |

So `$is_record(^P)` is false and `$fields(^P)` refused. `$is_secret` is outermost only: true for `^*u8`, false for `*^u8`, `[4]^u8` and a record with a secret field. `$holds_secret` is true for all of those (see the `secrecy` topic).

## Where layout intrinsics fold

`$size_of`, `$align_of`, `$length_of`, `$offset_of` and `$type_id` fold in every type position: `val` initializers, array lengths (in field types too), `#[align(...)]`, and gates, except a module-scope chain that declares (`gate.type_question`).

A length measuring a type parameter works in bodies, signatures and generic fields (`rec Raw[T] { bytes: [$size_of(T)]u8; }`), per instance. An instance with no length from 0 to 4294967295 is `array.length_value`. Measuring the type that holds the array, or two alignments depending on each other, is `layout.cycle`.

`$type_id` is equal for one type everywhere in a program (a `def` is transparent) and changes on rename or move. It is a hash, stable only within one compiler version.

## Record and tag reflection

| Descriptor | Meaning |
|---|---|
| `f.name`, `f.type`, `f.offset` | name (`*u8`), type (operand, type argument, `==`), byte offset |
| `v.[f]` | the field of `v` (value or pointer): readable, assignable, addressable |
| `c.name`, `c.code` | case name, stored discriminator |
| `c.has_payload` | gate only. Gate on it before `c.type` or `c.offset` (`comptime.case_no_payload`) |
| `c.type`, `c.offset` | payload type and offset |
| `sel v.[c]`, `v.[c]` | case test and payload, guarded like `sel v.case` |
| `T.[c]{payload}`, `T.[c]{}` | a value of that case |

Passing `f.type` as a type argument recurses into nested records and always ends, since a record cannot hold itself by value. Following pointers has no such bound (nor any depth limit), which is why `std.derive` (`eq`, `hash`, `clone`, `fmt`, `check`) refuses reference fields.

```mach
use std.runtime;

rec Inner {
    x: i64;
    y: u8;
}

rec Outer {
    i: Inner;
    n: u32;
}

tag Reply: u8 {
    empty;
    code: i32;
}

fun total[T](v: *T) i64 {
    var sum: i64 = 0;
    $each f in $fields(T) {
        $if ($is_record(f.type)) {
            sum = sum + total[f.type](?v.[f]);
        }
        $or ($is_integer(f.type)) {
            sum = sum + v.[f]::i64;
        }
    }
    ret sum;
}

fun case_name[T](v: *T) *u8 {
    $each c in $cases(T) {
        if (sel v.[c]) { ret c.name; }
    }
    ret "?";
}

fun with_payload[T](n: i32) T {
    var out: T;
    $each c in $cases(T) {
        $if (c.has_payload && c.type == i32) { out = T.[c]{n}; }
    }
    ret out;
}

# ends because each step's gate sees one pointer less
fun depth[T](x: T) i64 {
    $if ($is_pointer(T)) { ret 1 + depth[$pointee_of(T)](@x); }
    $or                  { ret 0; }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var o:   Outer = Outer{i: Inner{x: 3, y: 4}, n: 5};
    var r:   Reply = with_payload[Reply](5);
    var key: u64   = 1;
    var d:   $discriminant_of(Reply);
    $zeroize(?key, 1);
    val name: *u8 = case_name[Reply](?r);
    if (total[Outer](?o) != 12 || depth[*i64](?o.i.x) != 1 || key != 0) { ret 1; }
    ret $size_of(d)::i64 + $offset_of(Outer, n)::i64 - 17;
}
```
