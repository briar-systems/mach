[mach](../README.md) / [manifest](README.md) / **schema**

# mach.manifest.schema

the manifest's schema: every key's row with its shape, rule and rewrite, and the check

the check refuses a key no row names, a value of the wrong shape, a missing required
key and a removed key, where each is written. the rows also say which keys `--set`
writes and what `mach migrate` rewrites. the readers of a checked table, and the rules
for identifiers and project paths, are here too.

Source: [`src/manifest/schema.mach`](../../../src/manifest/schema.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.base.textbuild`](../base/textbuild.md), [`mach.manifest.domain`](domain.md).

| Type | | |
| :--- | :--- | :--- |
| [`Shape`](#shape) | `def` | the TOML shape a manifest key's value must have; a value of any other shape is refused where it is written |
| [`Rule`](#rule) | `def` | whether a manifest must write a key |
| [`KeyRow`](#keyrow) | `rec` | one key of a manifest table |
| [`Rewrite`](#rewrite) | `rec` | the mechanical rewrite of a key as a previous major wrote it |
| [`Rows`](#rows) | `rec` | the rows of one table |
| [`Setting`](#setting) | `rec` | a `--set` key and value, read as the manifest reads the key |
| [`Given`](#given) | `rec` | a value given outside a manifest, read as the manifest reads its key and checked against the key's row |
| [`Fix`](#fix) | `rec` | one replacement of the bytes `at` to `at + len` of a manifest's text by `text` and `pad` spaces after it |
| [`Leftover`](#leftover) | `rec` | a removed key a manifest writes that no rewrite migrates, which the check refuses until its author decides what replaces it |
| [`StrArr`](#strarr) | `rec` | a decoded array of strings, each interned |
| [`Reach`](#reach) | `def` | what a dotted manifest key names |
| [`Key`](#key) | `rec` | a dotted manifest key read against the schema, as `mach project` spells one |
| [`Reference`](#reference) | `rec` | a key whose values name entries of a section, so a rename of an entry rewrites them and a removal of one is refused while any names it |

| Functions | |
| :--- | :--- |
| [`root_rows`](#root_rows) | the rows of the document root |
| [`rows_of`](#rows_of) | the rows of the table a root key names, the empty set for any other key |
| [`row_of`](#row_of) | the row of `key` among `rows`, nil when no row names it |
| [`check`](#check) | check a parsed manifest document against the schema: every key it writes is a row of its table, every value has its row's shape, every required key is written and no removed one is |
| [`setting`](#setting-1) | a `--set` key and value checked against the row of the key: the key is one a row marks `set`, and the value has the row's shape |
| [`given`](#given-1) | a value given outside a manifest for the key `row` names, as `--set` and `mach project set` give one: a string-shaped key, and a member of a table whose keys are the author's, take the value as written, and any other reads it as a TOML value |
| [`toml_key`](#toml_key) | `name` as a TOML key: bare where every byte of it may be, else a basic string |
| [`toml_string`](#toml_string) | `text` as a TOML basic string: a quote and a backslash escaped by a backslash, and a control byte, which a basic string cannot hold, as its `\u00XX` escape |
| [`section_check`](#section_check) | check one section of the document root, as `check` holds it, for a reader that needs only that section |
| [`shape_text`](#shape_text) | what a value of `shape` is, as a refusal names it |
| [`removed_note`](#removed_note) | what replaces the removed key `v` of `tab` as written: its rewrite's word where the value decides it, else the row's note |
| [`rewrites`](#rewrites) | every rewrite the schema's rows call for in a parsed manifest document, as fixes of its text: each removed key's rewrite and each retired value's, in every table the schema holds |
| [`leftovers`](#leftovers) | every removed key a parsed manifest document writes that no rewrite migrates, in every table the schema holds |
| [`key_text`](#key_text) | a string key as the manifest reads it: absent and empty are the same err (`is missing required key`), so both read as the empty string |
| [`flag`](#flag) | a boolean key's value, false when it is not written; the schema check has refused any other shape |
| [`written_value`](#written_value) | the value of a key the schema check has seen written with its row's shape, nil when it is not written |
| [`address_of`](#address_of) | the address a value states: an integer not negative, or a string holding a decimal number or one prefixed 0x, 0o or 0b that fits 64 bits |
| [`written_address`](#written_address) | the address the schema check admitted under `key`, none when it is not written |
| [`key_span`](#key_span) | the key token of a table's entry `i` as written; the zero span when absent |
| [`element_span`](#element_span) | the literal of an array's element `i`; the zero span when absent |
| [`origin`](#origin) | where the table `sub` writes `key`, named for a refusal under `lead`, the table's label in mach.toml such as `[target.x]`, or under `--set` for a nil lead |
| [`value_span`](#value_span) | the literal of the value `key` names in a table; the zero span when absent |
| [`value_text`](#value_text) | a scalar value as a refusal quotes it; a refused allocation is the failure |
| [`is_valid_id`](#is_valid_id) | whether `s` is a portable identifier: non-empty, only ASCII letters, digits, '_' and '-' |
| [`is_project_id`](#is_project_id) | whether `s` can head a `use` path, which is the rule for a project id: an identifier as the grammar spells one, a letter or '_' and then letters, digits and '_' |
| [`project_id_refused`](#project_id_refused) | the refusal of a `[project].id` that is no project id, which the manifest writes where the caller places it |
| [`dep_name_refused`](#dep_name_refused) | the refusal of a dependency name that is no project id: a dependency is named by the project id it declares, which a `use` path spells |
| [`is_project_path`](#is_project_path) | whether `value` is a canonical strict descendant of the project root: non-empty, '/'-separated, no '\\', not absolute, no drive letter, no empty component, no '.' or '..' component |
| [`check_path`](#check_path) | refuse a path that `is_project_path` does not admit, naming it as `field` and pointing at `sp`, the value as written |
| [`ids_of`](#ids_of) | intern every element of an array of strings the schema check has admitted |
| [`holder`](#holder) | how many of a key's leading segments name the table its row's key is written in |
| [`key_of`](#key_of) | `text` read as a dotted manifest key against the schema |
| [`key_path`](#key_path) | the first `count` segments of a key joined by dots |
| [`row_domain`](#row_domain) | the values a row's own value admits at `place`: the row's domain where it names one, a boolean's two for a boolean, anything otherwise |
| [`key_domain`](#key_domain) | the values the key `k` names admits at `place`: its row's for a value, and for a member a boolean's two under a table of booleans or anything under a table whose values are the author's |
| [`reference_at`](#reference_at) | the reference at `i`, for a walk over every one |
| [`shape_name`](#shape_name) | a shape's name, as `string` or `strings` |
| [`rule_name`](#rule_name) | a rule's name, as `required` or `optional` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `SHAPE_STRING` | `Shape` | `0` | a string, never empty |
| `SHAPE_INTEGER` | `Shape` | `1` | an integer |
| `SHAPE_BOOL` | `Shape` | `2` | a boolean |
| `SHAPE_STRINGS` | `Shape` | `3` | an array whose every element is a string |
| `SHAPE_TABLE` | `Shape` | `4` | a table whose keys are the author's own, such as a step's `env` |
| `SHAPE_SECTION` | `Shape` | `5` | a table checked against the rows of its own key, such as `[project]` |
| `SHAPE_ENTRIES` | `Shape` | `6` | a table of named tables, each checked against the rows of the key, such as `[target.*]` |
| `SHAPE_ADDRESS` | `Shape` | `7` | an address: an integer not negative, or a string holding one, which reaches past an integer's range |
| `SHAPE_BOOLS` | `Shape` | `8` | a table whose every value is a boolean, under keys a later check reads, such as a profile's `passes` |
| `RULE_REQUIRED` | `Rule` | `0` | every manifest writes it |
| `RULE_OPTIONAL` | `Rule` | `1` | a manifest may leave it out; the row's note says what its absence means |
| `RULE_DERIVED` | `Rule` | `2` | another value of the same table decides whether it is written; the row's note names that value |
| `RULE_REMOVED` | `Rule` | `3` | no longer read and refused by name; the row's note says what replaces it |
| `SET_PATH` | `str` | `"--set"` | the path a refusal of a `--set` value is placed in |
| `PROJECT_ID_RULE` | `str` | `` "a project id must start with a letter or '_' and hold only letters, digits and '_', so that a `use` path can name it" `` | what a project id may hold, as a refusal of one says it |
| `OUTPUT_CONSTRAINT` | `str` | `"-o must name a canonical path inside the project root, relative, with no . or .. component"` | the rule `-o` keeps wherever it names an output, which the cli prints and build refuses by |
| `REACH_SECTION` | `Reach` | `0` | a table of tables: a section of the document root such as `project` or `target`, or a table of named tables within an entry such as `artifact.<name>.region` |
| `REACH_ENTRY` | `Reach` | `1` | one named table of a section of them, such as `target.linux-x86_64` |
| `REACH_VALUE` | `Reach` | `2` | a key a row names, such as `target.linux-x86_64.abi` or `profile.release.passes` |
| `REACH_MEMBER` | `Reach` | `3` | a key of a table whose keys are the author's, such as `profile.release.passes.licm` |
| `KEY_DEPTH` | `usize` | `6` | the most segments a key spells, as `artifact.<name>.region.<name>.<key>` spells five |

## Types

### Shape

```mach
pub def Shape: u8
```

the TOML shape a manifest key's value must have; a value of any other shape is
refused where it is written

### Rule

```mach
pub def Rule: u8
```

whether a manifest must write a key. a key may be left out only when leaving it
out safely means that it does not apply, and one rule holds in every manifest,
whoever reads it

### KeyRow

```mach
pub rec KeyRow {
    key:         str;
    shape:       Shape;
    rule:        Rule;
    note:        str;
    migrate:     Migrate;
    set:         bool;
    description: str;
    domain:      mach.manifest.domain.Of;
    sole:        bool;
}
```

one key of a manifest table

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `str` | the key as written |
| `shape` | `Shape` | the shape its value must have |
| `rule` | `Rule` | whether a manifest must write it |
| `note` | `str` | for a required key, a hint added to the refusal of its absence, "" for none; for an optional key, what its absence means; for a derived key, the value that decides it; for a removed key, what replaces it |
| `migrate` | `Migrate` | the rewrite of the key as a previous major wrote it, which `mach migrate` applies: for a removed key, the rewrite its refusal carries as a fix; for any other key, a rewrite its value as written calls for, which refuses the key as written; nil for none |
| `set` | `bool` | `--set` writes the key over every table of its section for one invocation |
| `description` | `str` | what the key states, for a person reading or editing it; nil for a removed key |
| `domain` | `mach.manifest.domain.Of` | the values it admits where it is edited, read from what states them; nil for a boolean's two or a free value |
| `sole` | `bool` | at most one entry of the section writes it true, so writing it true on one entry writes it out of every other |

### Rewrite

```mach
pub rec Rewrite {
    label:       str;
    dropped:     bool;
    replacement: str;
    value:       str;
    why:         str;
    listed:      bool;
}
```

the mechanical rewrite of a key as a previous major wrote it

| Field | Type | |
| :--- | :--- | :--- |
| `label` | `str` | what the rewrite does; nil when the value as written has none |
| `dropped` | `bool` | the rewrite removes the key and its value |
| `replacement` | `str` | the key written in place of the key as written, nil to keep it |
| `value` | `str` | the value text written in place of the value as written, nil to keep it |
| `why` | `str` | for a key this major still reads, why the key as written is refused. for a removed key, what replaces the key as written, where that depends on its value; nil where the row's note says it |
| `listed` | `bool` | the value, one string as written, is written as an array of it |

### Rows

```mach
pub rec Rows {
    rows:  *KeyRow;
    count: usize;
    noun:  str;
    ids:   bool;
}
```

the rows of one table

| Field | Type | |
| :--- | :--- | :--- |
| `rows` | `*KeyRow` | the first row |
| `count` | `usize` | how many rows there are |
| `noun` | `str` | what one entry of an `SHAPE_ENTRIES` table is called in a refusal |
| `ids` | `bool` | an entry's name is a project id, as a dependency's is, rather than a portable name |

### Setting

```mach
pub rec Setting {
    section: str;
    doc:     toml.value.Table;
    text:    str;
    file:    mach.base.source.FileId;
}
```

a `--set` key and value, read as the manifest reads the key

| Field | Type | |
| :--- | :--- | :--- |
| `section` | `str` | the root key of the tables the key is written over, such as "target" |
| `doc` | `toml.value.Table` | the document `<key> = <value>`, released with toml_tree.dnit |
| `text` | `str` | the document's text, which a refusal of the value points into |

### Given

```mach
pub rec Given {
    doc:     toml.value.Table;
    text:    str;
    file:    mach.base.source.FileId;
    value:   *toml.value.Value;
    literal: str;
}
```

a value given outside a manifest, read as the manifest reads its key and checked against the
key's row

| Field | Type | |
| :--- | :--- | :--- |
| `doc` | `toml.value.Table` | the document `<key> = <value>` the value was read from, released with toml_tree.dnit |
| `text` | `str` | the document's text, which a refusal of the value points into |
| `file` | `mach.base.source.FileId` | the document's text in the source map |
| `value` | `*toml.value.Value` | the value, in `doc`: the row's own, or the member's |
| `literal` | `str` | the value as TOML text, as a manifest writes it |

### Fix

```mach
pub rec Fix {
    at:   usize;
    len:  usize;
    text: str;
    pad:  usize;
}
```

one replacement of the bytes `at` to `at + len` of a manifest's text by
`text` and `pad` spaces after it

### Leftover

```mach
pub rec Leftover {
    section: str;
    name:    str;
    key:     str;
    note:    str;
    at:      toml.value.Span;
}
```

a removed key a manifest writes that no rewrite migrates, which the check refuses until its
author decides what replaces it

| Field | Type | |
| :--- | :--- | :--- |
| `section` | `str` | the root key of its table, "" for the document root |
| `name` | `str` | its table's name under a section of named tables, "" for a section itself |
| `key` | `str` | the key |
| `note` | `str` | what replaces it, as its refusal says |
| `at` | `toml.value.Span` | the key token as written |

### StrArr

```mach
pub rec StrArr {
    items:   *mach.base.intern.StrId;
    count:   u32;
    present: bool;
}
```

a decoded array of strings, each interned

| Field | Type | |
| :--- | :--- | :--- |
| `items` | `*mach.base.intern.StrId` | the ids, nil when the array is absent or empty |
| `count` | `u32` | how many |
| `present` | `bool` | the key is written |

### Reach

```mach
pub def Reach: u8
```

what a dotted manifest key names

### Key

```mach
pub rec Key {
    segs:    [KEY_DEPTH]str;
    count:   usize;
    reach:   Reach;
    row:     *KeyRow;
    section: str;
    name:    str;
}
```

a dotted manifest key read against the schema, as `mach project` spells one

| Field | Type | |
| :--- | :--- | :--- |
| `segs` | `[KEY_DEPTH]str` | its segments, each its own text |
| `count` | `usize` | how many |
| `reach` | `Reach` | what it names |
| `row` | `*KeyRow` | the row of what it names: a section's, the row of the section an entry is named under, a value's, or the row of the table a member is a key of |
| `section` | `str` | the section of named tables the innermost entry it passes through is under, as `target` or `region`, or the root section it passes through, as `project`; "" where it passes through none |
| `name` | `str` | that entry's name, "" for a root section or none |

### Reference

```mach
pub rec Reference {
    section: str;
    key:     str;
    names:   str;
    prefix:  str;
}
```

a key whose values name entries of a section, so a rename of an entry rewrites them and a
removal of one is refused while any names it

| Field | Type | |
| :--- | :--- | :--- |
| `section` | `str` | the section whose entries write the key |
| `key` | `str` | the key, an array of strings |
| `names` | `str` | the section its values name entries of |
| `prefix` | `str` | what a value spells before the entry's name, as `artifact.` in a `need`, "" for none |

## Functions

### root_rows

```mach
pub fun root_rows() Rows
```

the rows of the document root

### rows_of

```mach
pub fun rows_of(key: str) Rows
```

the rows of the table a root key names, the empty set for any other key

| Parameter | |
| :--- | :--- |
| `key` | a key of the document root |

### row_of

```mach
pub fun row_of(rows: Rows, key: str) *KeyRow
```

the row of `key` among `rows`, nil when no row names it

### check

```mach
pub fun check(alloc: *std.allocator.Allocator, doc: *toml.value.Table) err[mach.base.fail.Fail]
```

check a parsed manifest document against the schema: every key it writes is a
row of its table, every value has its row's shape, every required key is
written and no removed one is. one rule holds for every key whoever reads the
manifest. the first violation is refused, pointing at the key or value it
concerns, or at the table a missing key belongs to

| Parameter | |
| :--- | :--- |
| `alloc` | owns the refusal's text |
| `doc` | the document root |
| **returns** | ok when the document has the schema's shape |

### setting

```mach
pub fun setting(alloc: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, key: str, value: str) res[Setting, mach.base.fail.Fail]
```

a `--set` key and value checked against the row of the key: the key is one a row marks `set`,
and the value has the row's shape. a string-shaped key takes the value as written, any other
reads it as a TOML value

| Parameter | |
| :--- | :--- |
| `alloc` | owns the setting and a refusal's text |
| `sources` | receives the setting's text, a file of its own, which a refusal points into |
| `key` | the key, as a manifest writes it |
| `value` | the value, as written |
| **returns** | the setting; a user failure naming the key when no row names it, when its row is not one `--set` writes, or when the value does not have its row's shape |

### given

```mach
pub fun given(alloc: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, file: str, label: str, row: *KeyRow, member: str, value: str) res[Given, mach.base.fail.Fail]
```

a value given outside a manifest for the key `row` names, as `--set` and `mach project set` give
one: a string-shaped key, and a member of a table whose keys are the author's, take the value
as written, and any other reads it as a TOML value. the value is checked against the row's
shape, a member of a table of booleans against a boolean's

| Parameter | |
| :--- | :--- |
| `alloc` | owns the given value and a refusal's text |
| `sources` | receives the text `<key> = <value>`, a file of its own, which a refusal points into |
| `file` | the name that text is placed under, such as "--set" |
| `label` | how a refusal names the key, such as `--set optimize` |
| `row` | the key's row |
| `member` | the key of the row's table the value is given for, nil for the row's own value |
| `value` | the value, as written |
| **returns** | the value read; a user failure naming `label` when it is not of the shape it must be |

### toml_key

```mach
pub fun toml_key(b: *mach.base.textbuild.TextBuilder, name: str)
```

`name` as a TOML key: bare where every byte of it may be, else a basic string

### toml_string

```mach
pub fun toml_string(b: *mach.base.textbuild.TextBuilder, text: str)
```

`text` as a TOML basic string: a quote and a backslash escaped by a backslash, and a control
byte, which a basic string cannot hold, as its `\u00XX` escape

### section_check

```mach
pub fun section_check(alloc: *std.allocator.Allocator, doc: *toml.value.Table, key: str) err[mach.base.fail.Fail]
```

check one section of the document root, as `check` holds it, for a reader
that needs only that section

| Parameter | |
| :--- | :--- |
| `alloc` | owns the refusal's text |
| `doc` | the document root |
| `key` | a key of the document root, such as "project" |
| **returns** | ok when the section has the schema's shape |

### shape_text

```mach
pub fun shape_text(shape: Shape) str
```

what a value of `shape` is, as a refusal names it

### removed_note

```mach
pub fun removed_note(row: *KeyRow, tab: *toml.value.Table, v: *toml.value.Value) str
```

what replaces the removed key `v` of `tab` as written: its rewrite's word where the value
decides it, else the row's note

### rewrites

```mach
pub fun rewrites(alloc: *std.allocator.Allocator, doc: *toml.value.Table, out: *Vector[Fix]) err[std.allocator.Error]
```

every rewrite the schema's rows call for in a parsed manifest document, as
fixes of its text: each removed key's rewrite and each retired value's, in
every table the schema holds. a key no row names or of the wrong shape adds
none, since the check refuses it as it stands

| Parameter | |
| :--- | :--- |
| `alloc` | owns the fixes' storage |
| `doc` | the document root |
| `out` | receives the fixes, in no order |
| **returns** | ok, or the allocator's refusal |

### leftovers

```mach
pub fun leftovers(doc: *toml.value.Table, out: *Vector[Leftover]) err[std.allocator.Error]
```

every removed key a parsed manifest document writes that no rewrite migrates, in every table
the schema holds

| Parameter | |
| :--- | :--- |
| `doc` | the document root |
| `out` | receives the keys, in document order; its strings are borrowed from `doc` and the rows |
| **returns** | ok, or the allocator's refusal |

### key_text

```mach
pub fun key_text(t: *toml.value.Table, key: str) str
```

a string key as the manifest reads it: absent and empty are the same err
(`is missing required key`), so both read as the empty string

### flag

```mach
pub fun flag(t: *toml.value.Table, key: str) bool
```

a boolean key's value, false when it is not written; the schema check has
refused any other shape

### written_value

```mach
pub fun written_value(t: *toml.value.Table, key: str) *toml.value.Value
```

the value of a key the schema check has seen written with its row's shape, nil
when it is not written

### address_of

```mach
pub fun address_of(v: *toml.value.Value) opt[u64]
```

the address a value states: an integer not negative, or a string holding a decimal number or
one prefixed 0x, 0o or 0b that fits 64 bits. none when it states no address

### written_address

```mach
pub fun written_address(t: *toml.value.Table, key: str) opt[u64]
```

the address the schema check admitted under `key`, none when it is not written

### key_span

```mach
pub fun key_span(tab: *toml.value.Table, i: usize) toml.value.Span
```

the key token of a table's entry `i` as written; the zero span when absent

### element_span

```mach
pub fun element_span(arr: *toml.value.Array, i: usize) toml.value.Span
```

the literal of an array's element `i`; the zero span when absent

### origin

```mach
pub fun origin(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, sub: *toml.value.Table, lead: str, key: str) res[Origin, mach.base.fail.Fail]
```

where the table `sub` writes `key`, named for a refusal under `lead`, the table's label in
mach.toml such as `[target.x]`, or under `--set` for a nil lead. the place stays unresolved
until the manifest or the `--set` text resolves it

| Parameter | |
| :--- | :--- |
| `alloc` | owns the name's text until it is interned |
| `itn` | holds the name for the session |
| `sub` | the table, which writes `key` |
| `lead` | the table's label, nil for a `--set` value |
| `key` | the key |
| **returns** | the origin, or a refused allocation |

### value_span

```mach
pub fun value_span(tab: *toml.value.Table, key: str) toml.value.Span
```

the literal of the value `key` names in a table; the zero span when absent

### value_text

```mach
pub fun value_text(alloc: *std.allocator.Allocator, v: *toml.value.Value) res[str, mach.base.fail.Fail]
```

a scalar value as a refusal quotes it; a refused allocation is the failure

### is_valid_id

```mach
pub fun is_valid_id(s: str) bool
```

whether `s` is a portable identifier: non-empty, only ASCII letters, digits,
'_' and '-'. the rule for target, artifact, profile, link and step names. a
project id, and so a dependency's name, keeps the narrower `is_project_id`

| Parameter | |
| :--- | :--- |
| `s` | the candidate |
| **returns** | true when every byte is allowed |

### is_project_id

```mach
pub fun is_project_id(s: str) bool
```

whether `s` can head a `use` path, which is the rule for a project id: an identifier as the
grammar spells one, a letter or '_' and then letters, digits and '_'

| Parameter | |
| :--- | :--- |
| `s` | the candidate |
| **returns** | true when `s` is one |

### project_id_refused

```mach
pub fun project_id_refused(alloc: *std.allocator.Allocator, id: str) mach.base.fail.Fail
```

the refusal of a `[project].id` that is no project id, which the manifest writes where the
caller places it

### dep_name_refused

```mach
pub fun dep_name_refused(alloc: *std.allocator.Allocator, name: str) mach.base.fail.Fail
```

the refusal of a dependency name that is no project id: a dependency is named by the project
id it declares, which a `use` path spells

### is_project_path

```mach
pub fun is_project_path(value: str) bool
```

whether `value` is a canonical strict descendant of the project root: non-empty,
'/'-separated, no '\\', not absolute, no drive letter, no empty component, no
'.' or '..' component

| Parameter | |
| :--- | :--- |
| `value` | the candidate path |
| **returns** | true when every rule holds |

### check_path

```mach
pub fun check_path(alloc: *std.allocator.Allocator, value: str, field: str, sp: toml.value.Span) err[mach.base.fail.Fail]
```

refuse a path that `is_project_path` does not admit, naming it as `field`
and pointing at `sp`, the value as written

### ids_of

```mach
pub fun ids_of(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, arr: *toml.value.Array, label: str, key: str) res[StrArr, mach.base.fail.Fail]
```

intern every element of an array of strings the schema check has admitted

| Parameter | |
| :--- | :--- |
| `alloc` | owns the id array, freed with `model.free_strarr` |
| `itn` | receives the strings |
| `arr` | the array, nil when the key is absent |
| `label` | the table, as a refusal names it |
| `key` | the key the array is written under |
| **returns** | the ids; err for an array too long to count, or a refused allocation |

### holder

```mach
pub fun holder(k: *Key) usize
```

how many of a key's leading segments name the table its row's key is written in

### key_of

```mach
pub fun key_of(alloc: *std.allocator.Allocator, text: str) res[Key, mach.base.fail.Fail]
```

`text` read as a dotted manifest key against the schema

| Parameter | |
| :--- | :--- |
| `alloc` | owns the key's segments and a refusal's text |
| `text` | the key, its segments joined by dots |
| **returns** | the key; a user failure when a segment names no row of its table, names a removed key, names an entry by a name its section does not admit, or follows a value holding no keys |

### key_path

```mach
pub fun key_path(alloc: *std.allocator.Allocator, k: *Key, count: usize) res[str, mach.base.fail.Fail]
```

the first `count` segments of a key joined by dots

### row_domain

```mach
pub fun row_domain(row: *KeyRow, place: *mach.manifest.domain.Place, out: *mach.manifest.domain.Domain) err[mach.base.fail.Fail]
```

the values a row's own value admits at `place`: the row's domain where it names one, a
boolean's two for a boolean, anything otherwise. the domain of an array of strings is of its
elements, and of a table of booleans of its keys

| Parameter | |
| :--- | :--- |
| `row` | the row |
| `place` | where its key is edited |
| `out` | receives the domain, arriving open and empty as `domain.init` makes it |
| **returns** | ok, or the domain's failure |

### key_domain

```mach
pub fun key_domain(k: *Key, place: *mach.manifest.domain.Place, out: *mach.manifest.domain.Domain) err[mach.base.fail.Fail]
```

the values the key `k` names admits at `place`: its row's for a value, and for a member a
boolean's two under a table of booleans or anything under a table whose values are the author's

### reference_at

```mach
pub fun reference_at(i: usize) *Reference
```

the reference at `i`, for a walk over every one

| Parameter | |
| :--- | :--- |
| `i` | the place, from 0 |
| **returns** | the reference, nil past the last |

### shape_name

```mach
pub fun shape_name(shape: Shape) str
```

a shape's name, as `string` or `strings`

### rule_name

```mach
pub fun rule_name(rule: Rule) str
```

a rule's name, as `required` or `optional`

