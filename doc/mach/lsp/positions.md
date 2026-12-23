[mach](../README.md) / [lsp](README.md) / **positions**

# mach.lsp.positions

byte-offset \<-> LSP position conversions and span helpers

the LSP addresses text by 0-based (line, character). the compiler addresses
it by byte offset (and reports 1-based line/col via `source.position`). the
language features pivot on byte offset - `ast.offset_to_*` takes an offset
and the resolve side tables index by node id - so every request first maps
the incoming LSP position to an offset, and every response maps a `src.Span`
back to an LSP range. these helpers are the single conversion point.

the compiler core is byte-oriented (parser spans, `source.position`), so the
byte representation stays internal and the conversion to and from the
protocol's `character` column happens only here, at the boundary. lines are
encoding-agnostic (newlines are single-byte), so only the column is converted:
inbound, a column walks the line's UTF-8 to a byte offset. outbound, a byte
offset's line prefix is measured in the client's units.

which units those are is negotiated at `initialize` from what the client
offers (`negotiate`). conversions between a source file and a range read the
encoding the process adopted with `use_encoding`. conversions over raw text
take it as an argument, because the supervisor splices edits without ever
adopting one. UTF-16 is the default and what 1.0 promised: a client that
advertises no `positionEncoding` still gets it. A client that offers UTF-8
gets UTF-8, where the column is the byte offset and no conversion is needed
against the compiler's own offsets. UTF-32 counts codepoints. Every column
measurement runs through `col_units`, so the encoding lives in one place.

Source: [`src/lsp/positions.mach`](../../../src/lsp/positions.mach)

Uses types from [`mach.base.source`](../base/source.md), [`mach.lsp.textdiff`](textdiff.md).

| Type | | |
| :--- | :--- | :--- |
| [`Encoding`](#encoding) | `def` | the LSP position encoding in force: which code units the `character` column counts |
| [`LspRange`](#lsprange) | `rec` | a 0-based LSP range, the form a `Location` / hover range needs |
| [`Text`](#text) | `rec` | a source file paired with the byte length of its text |

| Functions | |
| :--- | :--- |
| [`use_encoding`](#use_encoding) | adopt `e` as what a `character` column means to this process |
| [`encoding`](#encoding-1) | the encoding this process adopted |
| [`negotiate`](#negotiate) | the encoding an `initialize` request settles on |
| [`encoding_name`](#encoding_name) | the protocol's name for an encoding |
| [`text_of`](#text_of) | pair `file` with its text length, which its line index holds |
| [`text_against`](#text_against) | `analyzed` read against the client's `live` buffer through `wins` |
| [`live_span`](#live_span) | `span` carried into the client's buffer, or none when it cannot be |
| [`maps`](#maps) | whether `span` can be reported to the client |
| [`maps_around`](#maps_around) | as `maps`, for a range that merely surrounds what it describes - a declaration around an edit to its body is still that declaration |
| [`analyzed_span`](#analyzed_span) | a span of the client's buffer carried into the analysis, or none when either end lies inside a window: bytes the analysis never saw name nothing in it |
| [`analyzed_anchor`](#analyzed_anchor) | the analysis offset the client's offset `q` stands at, widened to the start of the window when `q` lies inside one: what the analysis last saw before the edit, which is where a name typed inside the edit is looked up |
| [`client_file`](#client_file) | the file the client's positions index: its live buffer when one is paired |
| [`offset_at`](#offset_at) | the analysis offset of a 0-based LSP (line, character), or none when the line is out of range or the position lies in a paired buffer's window |
| [`bound_at`](#bound_at) | as `offset_at`, for one end of a range the client uses as a filter rather than a cursor: a bound inside a window widens to that window's edge instead of failing, so a visible range that spans an edit still covers what the analysis can say about either side of it |
| [`span_range`](#span_range) | the client's LSP range for a span of the analyzed text, or none when the span cannot be carried into the client's buffer (see `maps`) |
| [`span_range_around`](#span_range_around) | as `span_range`, carrying a range that surrounds the window |
| [`range_of`](#range_of) | the LSP range covering a byte span in `file` |
| [`span_text`](#span_text) | an owned copy of the source text a span covers, nil-terminated, or nil on an empty span / allocation failure |
| [`units_between`](#units_between) | the LSP `character` units, in the negotiated encoding, of the bytes [from, to) of `text`, as the column of `to` on a line that starts at `from` |
| [`offset_in_text`](#offset_in_text) | the byte offset of a 0-based LSP (line, character) within raw text |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `ENC_UTF16` | `Encoding` | `0` |  |
| `ENC_UTF8` | `Encoding` | `1` |  |
| `ENC_UTF32` | `Encoding` | `2` |  |

## Types

### Encoding

```mach
pub def Encoding: u8
```

the LSP position encoding in force: which code units the `character` column
counts. UTF-16 is the protocol default and the 1.0 contract. UTF-8 counts
bytes (so the column is the byte offset outright). UTF-32 counts codepoints.

### LspRange

```mach
pub rec LspRange {
    start_line: usize;
    start_char: usize;
    end_line:   usize;
    end_char:   usize;
}
```

a 0-based LSP range, the form a `Location` / hover range needs

| Field | Type | |
| :--- | :--- | :--- |
| `start_line` | `usize` | 0-based start line |
| `start_char` | `usize` | 0-based start character (in the negotiated encoding) |
| `end_line` | `usize` | 0-based end line |
| `end_char` | `usize` | 0-based end character (in the negotiated encoding) |

### Text

```mach
pub rec Text {
    file:      *mach.base.source.SourceFile;
    len:       usize;
    live:      *mach.base.source.SourceFile;
    live_len:  usize;
    wins:      *mach.lsp.textdiff.Window;
    win_count: usize;
    blind:     bool;
}
```

a source file paired with the byte length of its text

`src.SourceFile` does not carry its length, so the only way to learn it is to
scan for the terminating NUL. Doing that inside `span_text` meant every symbol
name copied out of a document rescanned the whole document, which made the
cost of a response grow with the PRODUCT of how many spans it names and how
big the file is. On a 2000-line module that was two thirds of documentSymbol's
time, spent entirely on rediscovering one number.

The length travels with the file rather than beside it because a bound passed
separately is a bound a caller can take from the wrong file, and a span copied
against another file's length reads off the end of this one. `text_of` is the
only way to build one, so the pair is correct by construction.

A Text may also be READ AGAINST a newer buffer. A project snapshot built before
the client's latest edits indexes text the client no longer has, and answering
from it is still better than not answering, provided no position crosses
the boundary unmapped. So the analyzed file can carry the client's `live` file
and the windows where the two differ (`textdiff`): every offset the analysis
reports is carried into `live` on the way out, and every position the client
sends is carried back on the way in. This is the single conversion point, so a
feature answering from a stale snapshot needs no knowledge that it is doing so.

| Field | Type | |
| :--- | :--- | :--- |
| `file` | `*mach.base.source.SourceFile` | the source file every analysis offset indexes |
| `len` | `usize` | byte length of `file.text`, excluding the terminator |
| `live` | `*mach.base.source.SourceFile` | the client's buffer when it differs from `file`, else nil |
| `live_len` | `usize` | byte length of `live.text` |
| `wins` | `*mach.lsp.textdiff.Window` | where `file` and `live` differ, ordered, borrowed. meaningful only when `live` is set |
| `win_count` | `usize` | how many windows `wins` holds |
| `blind` | `bool` | the differences could not be computed, so nothing maps |

## Functions

### use_encoding

```mach
pub fun use_encoding(e: Encoding)
```

adopt `e` as what a `character` column means to this process

| Parameter | |
| :--- | :--- |
| `e` | the negotiated encoding |

### encoding

```mach
pub fun encoding() Encoding
```

the encoding this process adopted

| Parameter | |
| :--- | :--- |
| **returns** | the adopted encoding, UTF-16 before `initialize` |

### negotiate

```mach
pub fun negotiate(params: *json.value.Value, alloc: *Allocator) Encoding
```

the encoding an `initialize` request settles on

A client lists what it accepts in `capabilities.general.positionEncodings`.
UTF-8 is preferred because it matches mach's byte offsets, then UTF-32. UTF-16
is the protocol's guarantee, so it is what a client offering nothing gets. Both
processes ask this of the same request, so they read every column alike.

| Parameter | |
| :--- | :--- |
| `params` | the `initialize` params |
| `alloc` | allocator for the decoded names, released before returning |
| **returns** | the encoding to answer with |

### encoding_name

```mach
pub fun encoding_name(e: Encoding) str
```

the protocol's name for an encoding

| Parameter | |
| :--- | :--- |
| `e` | the encoding |
| **returns** | the name `ServerCapabilities.positionEncoding` carries |

### text_of

```mach
pub fun text_of(file: *mach.base.source.SourceFile) Text
```

pair `file` with its text length, which its line index holds

| Parameter | |
| :--- | :--- |
| `file` | the source file to measure, may be nil |
| **returns** | the file paired with its length |

### text_against

```mach
pub fun text_against(analyzed: *mach.base.source.SourceFile, live: *mach.base.source.SourceFile, wins: *mach.lsp.textdiff.Windows) Text
```

`analyzed` read against the client's `live` buffer through `wins`

Texts with no differences pair as `text_of` would. `wins` is borrowed and must
outlive the pairing. nil means the differences are unknown, and the pairing
then maps nothing rather than guessing.

| Parameter | |
| :--- | :--- |
| `analyzed` | the file the analysis offsets index |
| `live` | the client's current buffer |
| `wins` | the windows where `analyzed` became `live`, or nil when unknown |
| **returns** | the pairing |

### live_span

```mach
pub fun live_span(t: Text, span: mach.base.source.Span, enclosing: bool) opt[mach.base.source.Span]
```

`span` carried into the client's buffer, or none when it cannot be

A span between two windows moves by what the windows before it changed. A span
that ENCLOSES windows - a declaration around an edit - still has both ends
between windows and keeps its meaning, so it is carried when `enclosing`
allows. a caller whose span's content is the claim refuses it. A span with an
end inside a window has no counterpart.

| Parameter | |
| :--- | :--- |
| `t` | the pairing the span's offsets index |
| `span` | a span of `t.file` |
| `enclosing` | whether a span around whole windows may be carried |
| **returns** | the same bytes' span in the client's buffer, or none |

### maps

```mach
pub fun maps(t: Text, span: mach.base.source.Span) bool
```

whether `span` can be reported to the client

A span that encloses the window is refused: a name, a reference, a highlight
is a claim about exactly those bytes, and a change inside them changed what it
names. A declaration's full range is not such a claim. see `maps_around`.

| Parameter | |
| :--- | :--- |
| `t` | the pairing the span indexes |
| `span` | a span of `t.file` |
| **returns** | true when the span can be carried into the client's buffer |

### maps_around

```mach
pub fun maps_around(t: Text, span: mach.base.source.Span) bool
```

as `maps`, for a range that merely surrounds what it describes - a
declaration around an edit to its body is still that declaration

| Parameter | |
| :--- | :--- |
| `t` | the pairing the span indexes |
| `span` | a span of `t.file` |
| **returns** | true when the span, or one surrounding the window, can be carried |

### analyzed_span

```mach
pub fun analyzed_span(t: Text, span: mach.base.source.Span) opt[mach.base.source.Span]
```

a span of the client's buffer carried into the analysis, or none when either
end lies inside a window: bytes the analysis never saw name nothing in it

| Parameter | |
| :--- | :--- |
| `t` | the pairing |
| `span` | a non-empty span of `client_file(t)` |
| **returns** | the same bytes' span in `t.file`, or none |

### analyzed_anchor

```mach
pub fun analyzed_anchor(t: Text, q: usize) usize
```

the analysis offset the client's offset `q` stands at, widened to the start
of the window when `q` lies inside one: what the analysis last saw before
the edit, which is where a name typed inside the edit is looked up

| Parameter | |
| :--- | :--- |
| `t` | the pairing |
| `q` | an offset into `client_file(t)` |
| **returns** | an offset into `t.file` |

### client_file

```mach
pub fun client_file(t: Text) *mach.base.source.SourceFile
```

the file the client's positions index: its live buffer when one is paired

| Parameter | |
| :--- | :--- |
| `t` | the pairing |
| **returns** | the file the client's positions index |

### offset_at

```mach
pub fun offset_at(t: Text, line: usize, ch: usize) opt[usize]
```

the analysis offset of a 0-based LSP (line, character), or none when the
line is out of range or the position lies in a paired buffer's window. the
position indexes the client's buffer. its column is resolved, in the negotiated encoding, by walking
that line's UTF-8, clamped to the line's end

| Parameter | |
| :--- | :--- |
| `t` | the pairing the analysis indexes |
| `line` | 0-based LSP line |
| `ch` | 0-based LSP character, in the negotiated encoding |
| **returns** | some(offset) into `t.file`, or none |

### bound_at

```mach
pub fun bound_at(t: Text, line: usize, ch: usize, is_end: bool) opt[usize]
```

as `offset_at`, for one end of a range the client uses as a filter rather
than a cursor: a bound inside a window widens to that window's edge instead
of failing, so a visible range that spans an edit still covers what the
analysis can say about either side of it

| Parameter | |
| :--- | :--- |
| `t` | the pairing the analysis indexes |
| `line` | 0-based LSP line |
| `ch` | 0-based LSP character |
| `is_end` | whether this is the range's end |
| **returns** | some(offset) into `t.file`, or none for an out-of-range line |

### span_range

```mach
pub fun span_range(t: Text, span: mach.base.source.Span) opt[LspRange]
```

the client's LSP range for a span of the analyzed text, or none when the span
cannot be carried into the client's buffer (see `maps`)

| Parameter | |
| :--- | :--- |
| `t` | the pairing the span indexes |
| `span` | a span of `t.file` |
| **returns** | the 0-based range in the client's buffer, or none |

### span_range_around

```mach
pub fun span_range_around(t: Text, span: mach.base.source.Span) opt[LspRange]
```

as `span_range`, carrying a range that surrounds the window. see `maps_around`

| Parameter | |
| :--- | :--- |
| `t` | the pairing the span indexes |
| `span` | a span of `t.file` |
| **returns** | the 0-based range in the client's buffer, or none |

### range_of

```mach
pub fun range_of(file: *mach.base.source.SourceFile, span: mach.base.source.Span) LspRange
```

the LSP range covering a byte span in `file`. a zero-length span
yields an empty range at its offset. columns are reported in the negotiated encoding's code-unit
offsets within their line

| Parameter | |
| :--- | :--- |
| `file` | the source file the span addresses |
| `span` | the byte range to convert |
| **returns** | the equivalent 0-based LSP range |

### span_text

```mach
pub fun span_text(t: Text, span: mach.base.source.Span, alloc: *Allocator) str
```

an owned copy of the source text a span covers, nil-terminated, or
nil on an empty span / allocation failure. used to render the spelling of a
decl name or type as written

| Parameter | |
| :--- | :--- |
| `t` | the source file paired with its length |
| `span` | the byte range to copy |
| `alloc` | allocator backing the returned string |
| **returns** | owned copy of the span text, or nil |

### units_between

```mach
pub fun units_between(text: str, from: usize, to: usize) usize
```

the LSP `character` units, in the negotiated encoding, of the bytes [from, to) of `text`, as the column of `to` on
a line that starts at `from`

| Parameter | |
| :--- | :--- |
| `text` | the text holding both offsets |
| `from` | byte offset the column is counted from |
| `to` | byte offset whose column is measured |
| **returns** | the column in the adopted encoding |

### offset_in_text

```mach
pub fun offset_in_text(text: str, line: usize, ch: usize, enc: Encoding) opt[usize]
```

the byte offset of a 0-based LSP (line, character) within raw text

The file-based `offset_at` needs a `SourceFile` and its line index, which an
open document does not carry: it owns text. Incremental sync applies edits to
that text before any of it reaches the compiler, so the conversion has to work
from the bytes alone. Lines break as the compiler's line index breaks them,
and a character past the end of its line lands at the line's end rather than
failing, which is what a client sends when it means "end of line".

| Parameter | |
| :--- | :--- |
| `text` | the buffer to index |
| `line` | 0-based LSP line |
| `ch` | 0-based LSP character, in `enc` units |
| `enc` | the units `ch` counts |
| **returns** | some(offset), or none when the line is past the end of the text |

