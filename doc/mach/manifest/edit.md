[mach](../README.md) / [manifest](README.md) / **edit**

# mach.manifest.edit

editing a manifest's text in place: setting and removing keys, adding, copying, renaming and
removing tables, and adding and removing the elements of arrays, leaving every byte an edit
does not concern as it was written

the engine knows TOML and nothing of the schema. a key is a path of segments as the parsed
tree holds them, unquoted, from the document root. each edit parses the text, finds what it
changes by the spans the parse records, splices the change in and parses the result again,
and refuses what it cannot change in place, so the text it hands back always parses.
comments, blank lines and the order of keys stay as written. a comment directly above a key
or a header leaves with it, a new key takes the indentation and the `=` alignment of the
keys around it, and a new table follows the last table of its section. every text the
engine returns, and all it allocates on the way, is owned by the allocator it is handed,
which is meant to be an arena the caller releases whole

Source: [`src/manifest/edit.mach`](../../../src/manifest/edit.mach)

Uses types from [`mach.base.fail`](../base/fail.md).

| Functions | |
| :--- | :--- |
| [`spelled`](#spelled) | the key `path` names, as a person reads it in a message |
| [`has`](#has) | whether the text writes the key `path` |
| [`set`](#set) | set a key to a value: rewrite its value where the text writes it, else write it after the last key of its table, opening the table under a header of its own where nothing opens it |
| [`unset`](#unset) | remove a key, a table with every table under it, or a member of an inline table, with the comments directly above it |
| [`add_table`](#add_table) | open a table under a header of its own, empty, after the last table of its section |
| [`rename_table`](#rename_table) | rename a table a header opens: rewrite its header and that of every table under it |
| [`copy_table`](#copy_table) | copy a table a header opens under a new name, with every table under it, after the last table of its section |
| [`append`](#append) | add an element after the last of an array, in its style: on the same line in a one-line array, and on a line of its own, indented as the last, in one that spans lines |
| [`drop`](#drop) | remove every element of an array that is the string `value`, each with the separator that joins it to its neighbours, and its line where it stands alone on one |
| [`replace`](#replace) | rewrite every element of an array that is the string `value` as `literal`, in place |
| [`heading`](#heading) | the offset of the table header line above the byte `at` of a manifest's text, the line a diff names beside a hunk that begins there; the text's length where none stands above it, and where the line at `at` is a header, which names its own hunk |

---

## Functions

### spelled

```mach
pub fun spelled(a: *std.allocator.Allocator, path: Slice[str]) res[str, mach.base.fail.Fail]
```

the key `path` names, as a person reads it in a message

### has

```mach
pub fun has(a: *std.allocator.Allocator, text: str, path: Slice[str]) res[bool, mach.base.fail.Fail]
```

whether the text writes the key `path`

### set

```mach
pub fun set(a: *std.allocator.Allocator, text: str, path: Slice[str], literal: str) res[str, mach.base.fail.Fail]
```

set a key to a value: rewrite its value where the text writes it, else write it after the
last key of its table, opening the table under a header of its own where nothing opens it

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `path` | the key's segments, unquoted |
| `literal` | the value as TOML writes it |
| **returns** | the new text; a refusal when the text is not TOML, the key names a table a header or dotted keys open, a key it passes through holds no keys, or the result would not parse |

### unset

```mach
pub fun unset(a: *std.allocator.Allocator, text: str, path: Slice[str]) res[str, mach.base.fail.Fail]
```

remove a key, a table with every table under it, or a member of an inline table, with the
comments directly above it

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `path` | the key's segments, unquoted |
| **returns** | the new text; a refusal when the text is not TOML, does not write the key, writes it as an array of tables, or the result would not parse |

### add_table

```mach
pub fun add_table(a: *std.allocator.Allocator, text: str, path: Slice[str]) res[str, mach.base.fail.Fail]
```

open a table under a header of its own, empty, after the last table of its section

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `path` | the table's segments, unquoted |
| **returns** | the new text; a refusal when the text is not TOML, already writes the table, or the result would not parse |

### rename_table

```mach
pub fun rename_table(a: *std.allocator.Allocator, text: str, from: Slice[str], to: Slice[str]) res[str, mach.base.fail.Fail]
```

rename a table a header opens: rewrite its header and that of every table under it

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `from` | the table's segments, unquoted |
| `to` | the segments it takes |
| **returns** | the new text; a refusal when the text is not TOML, does not write `from` under a header of its own, already writes `to`, or the result would not parse |

### copy_table

```mach
pub fun copy_table(a: *std.allocator.Allocator, text: str, from: Slice[str], to: Slice[str]) res[str, mach.base.fail.Fail]
```

copy a table a header opens under a new name, with every table under it, after the last table
of its section. the comments above the blocks stay with the originals

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `from` | the table's segments, unquoted |
| `to` | the segments the copy takes |
| **returns** | the new text; a refusal as `rename_table` refuses |

### append

```mach
pub fun append(a: *std.allocator.Allocator, text: str, path: Slice[str], literal: str) res[str, mach.base.fail.Fail]
```

add an element after the last of an array, in its style: on the same line in a one-line
array, and on a line of its own, indented as the last, in one that spans lines

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `path` | the array's segments, unquoted |
| `literal` | the element as TOML writes it |
| **returns** | the new text; a refusal when the text is not TOML, does not write the array, writes something else under its key, or the result would not parse |

### drop

```mach
pub fun drop(a: *std.allocator.Allocator, text: str, path: Slice[str], value: str) res[str, mach.base.fail.Fail]
```

remove every element of an array that is the string `value`, each with the separator that
joins it to its neighbours, and its line where it stands alone on one

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `path` | the array's segments, unquoted |
| `value` | the string the elements removed hold |
| **returns** | the new text; a refusal when the text is not TOML, does not write the array or the element, or the result would not parse |

### replace

```mach
pub fun replace(a: *std.allocator.Allocator, text: str, path: Slice[str], value: str, literal: str) res[str, mach.base.fail.Fail]
```

rewrite every element of an array that is the string `value` as `literal`, in place

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and what the edit allocates |
| `text` | the manifest text |
| `path` | the array's segments, unquoted |
| `value` | the string the elements rewritten hold |
| `literal` | what each is rewritten as, as TOML writes it |
| **returns** | the new text, the text itself when no element holds `value`; a refusal when the text is not TOML, does not write the array, or the result would not parse |

### heading

```mach
pub fun heading(text: str, at: usize) usize
```

the offset of the table header line above the byte `at` of a manifest's text, the line a
diff names beside a hunk that begins there; the text's length where none stands above it, and
where the line at `at` is a header, which names its own hunk

