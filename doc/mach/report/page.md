[mach](../README.md) / [report](README.md) / **page**

# mach.report.page

a page: what a command shows of one thing, held once and written either for a person or as
records, so the text and the records cannot say different things

a page is facts, then sections. a fact is one value of the page's own record, and a person
reads it as a `key  value` line when it has a label. a section is a table whose rows are each
one record: its header names the section and its columns, and each field of a row with shown
text is one cell, in order. a field with no shown text is the record's alone. a section may
end in lines a person reads under the table, and says what a person reads in its place when
it has no rows.

the records are written page record first, then each row in its section's order. a page whose
storage ran out keeps the refusal, and is written as nothing: `failed` says so

Source: [`src/report/page.mach`](../../../src/report/page.mach)

Uses types from [`mach.report.record`](record.md).

| Type | | |
| :--- | :--- | :--- |
| [`Kind`](#kind) | `def` | what a field holds |
| [`Field`](#field) | `rec` | one member of a record and what a person reads of it |
| [`Row`](#row) | `rec` | one row of a section, a record of `kind` |
| [`Section`](#section) | `rec` | one table of a page |
| [`Page`](#page) | `rec` | a page and the storage it is built in |

| Functions | |
| :--- | :--- |
| [`init`](#init) | a page whose own record is `kind`, nil for one of sections alone, built in `a` |
| [`failed`](#failed) | whether the page's storage ran out while it was built, and the refusal, which it was |
| [`text`](#text) | a text field, shown as written |
| [`text_or_null`](#text_or_null) | a text field, null when v is nil, shown as written or `-` for none |
| [`int`](#int) | an integer field, the record's alone |
| [`flag`](#flag) | a truth field, the record's alone |
| [`flag_or_null`](#flag_or_null) | a truth field that may be unknown, null for none, the record's alone |
| [`texts`](#texts) | a field of `n` texts, the record's alone |
| [`shows`](#shows) | f shown as `s` |
| [`hidden`](#hidden) | f as the record's alone |
| [`fact`](#fact) | add a field of the page's record, a `label  value` line when it is labelled and shown |
| [`section`](#section-1) | open a section of `kind` records whose columns are titled by the `n` texts at `header`, read as `empty` while it has no rows; nil when storage ran out, which the page keeps |
| [`row`](#row-1) | open a row of the section's own kind; nil when storage ran out or the section is nil |
| [`row_of`](#row_of) | open a row of `kind` records in the section, which a person reads among its rows |
| [`loose`](#loose) | leave a row's cells out of the measure of its columns, as a remark under a row is |
| [`put`](#put) | add a field to a row, a cell when it is shown |
| [`after`](#after) | add a line a person reads under the section's table |
| [`write_text`](#write_text) | write the page for a person on w: its labelled facts, then each section after a blank line when anything precedes it |
| [`write_records`](#write_records) | write the page as records on w in `enc`: the page's own record when it has one, then a record for each row of each section |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TEXT` | `Kind` | `0` |  |
| `NULL` | `Kind` | `1` |  |
| `INT` | `Kind` | `2` |  |
| `FLAG` | `Kind` | `3` |  |
| `TEXTS` | `Kind` | `4` |  |

## Types

### Kind

```mach
pub def Kind: u8
```

what a field holds

### Field

```mach
pub rec Field {
    key:   str;
    kind:  Kind;
    text:  str;
    int:   i64;
    flag:  bool;
    texts: *str;
    count: usize;
    label: str;
    shown: str;
}
```

one member of a record and what a person reads of it

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `str` | the record member |
| `kind` | `Kind` | which of the values it holds |
| `text` | `str` | a TEXT value |
| `int` | `i64` | an INT value |
| `flag` | `bool` | a FLAG value |
| `texts` | `*str` | a TEXTS value, `count` of them |
| `label` | `str` | the key of its `key  value` line, as a fact; nil for none |
| `shown` | `str` | its text on the page, a cell of a row or a fact's value; nil where only the record has it |

### Row

```mach
pub rec Row {
    kind:   str;
    fields: Vector[Field];
    loose:  bool;
}
```

one row of a section, a record of `kind`

| Field | Type | |
| :--- | :--- | :--- |
| `loose` | `bool` | its cells are not measured, so a long remark under a row does not widen the columns |

### Section

```mach
pub rec Section {
    kind:   str;
    header: Vector[str];
    rows:   Vector[*Row];
    after:  Vector[str];
    empty:  str;
}
```

one table of a page

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `str` | the record each row is, unless the row names its own |
| `header` | `Vector[str]` | the title of each column, the first naming the section |
| `rows` | `Vector[*Row]` | its rows |
| `after` | `Vector[str]` | lines a person reads under the table |
| `empty` | `str` | what a person reads in its place when it has no rows, nil for nothing |

### Page

```mach
pub rec Page {
    a:        *std.allocator.Allocator;
    kind:     str;
    facts:    Vector[Field];
    sections: Vector[*Section];
    refusal:  opt[std.allocator.Error];
}
```

a page and the storage it is built in

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `str` | the page's own record, nil for a page that is sections alone |
| `facts` | `Vector[Field]` | the page record's fields |
| `sections` | `Vector[*Section]` | its tables in order |
| `refusal` | `opt[std.allocator.Error]` | the first refusal of storage met while building it |

## Functions

### init

```mach
pub fun init(a: *std.allocator.Allocator, kind: str) Page
```

a page whose own record is `kind`, nil for one of sections alone, built in `a`

### failed

```mach
pub fun failed(p: *Page) opt[std.allocator.Error]
```

whether the page's storage ran out while it was built, and the refusal, which it was

### text

```mach
pub fun text(key: str, v: str) Field
```

a text field, shown as written

### text_or_null

```mach
pub fun text_or_null(key: str, v: str) Field
```

a text field, null when v is nil, shown as written or `-` for none

### int

```mach
pub fun int(key: str, v: i64) Field
```

an integer field, the record's alone

### flag

```mach
pub fun flag(key: str, v: bool) Field
```

a truth field, the record's alone

### flag_or_null

```mach
pub fun flag_or_null(key: str, v: opt[bool]) Field
```

a truth field that may be unknown, null for none, the record's alone

### texts

```mach
pub fun texts(key: str, v: *str, n: usize) Field
```

a field of `n` texts, the record's alone

### shows

```mach
pub fun shows(f: Field, s: str) Field
```

f shown as `s`

### hidden

```mach
pub fun hidden(f: Field) Field
```

f as the record's alone

### fact

```mach
pub fun fact(p: *Page, label: str, f: Field)
```

add a field of the page's record, a `label  value` line when it is labelled and shown

### section

```mach
pub fun section(p: *Page, kind: str, header: *str, n: usize, empty: str) *Section
```

open a section of `kind` records whose columns are titled by the `n` texts at `header`, read
as `empty` while it has no rows; nil when storage ran out, which the page keeps

### row

```mach
pub fun row(p: *Page, s: *Section) *Row
```

open a row of the section's own kind; nil when storage ran out or the section is nil

### row_of

```mach
pub fun row_of(p: *Page, s: *Section, kind: str) *Row
```

open a row of `kind` records in the section, which a person reads among its rows

### loose

```mach
pub fun loose(r: *Row)
```

leave a row's cells out of the measure of its columns, as a remark under a row is

### put

```mach
pub fun put(p: *Page, r: *Row, f: Field)
```

add a field to a row, a cell when it is shown

### after

```mach
pub fun after(p: *Page, s: *Section, line: str)
```

add a line a person reads under the section's table

### write_text

```mach
pub fun write_text(w: *std.io.writer.Writer, p: *Page)
```

write the page for a person on w: its labelled facts, then each section after a blank line
when anything precedes it

### write_records

```mach
pub fun write_records(w: *std.io.writer.Writer, enc: mach.report.record.Encoding, p: *Page)
```

write the page as records on w in `enc`: the page's own record when it has one, then a
record for each row of each section

