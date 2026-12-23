[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / [project](README.md) / **edit**

# mach.cli.cmd.project.edit

`mach project edit`: a project's manifest edited in a terminal ui, every action one of the
operations of mach.manifest.operation and shown as the `mach project` command that makes it,
the edits held until `w` writes them. where no terminal ui can be drawn, the manifest opens
in `$VISUAL` or `$EDITOR` and is checked when the editor closes

Source: [`src/cli/cmd/project/edit.mach`](../../../../../src/cli/cmd/project/edit.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md), [`mach.cli.args`](../../args.md), [`mach.manifest.operation`](../../../manifest/operation.md).

| Type | | |
| :--- | :--- | :--- |
| [`Branch`](#branch) | `rec` | one node of the section tree |
| [`Row`](#row) | `rec` | one key of the selected scope, as the table shows it |
| [`App`](#app) | `rec` | the editor's whole state |

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach project edit`: the terminal ui where one can be drawn, else the manifest in an editor |

---

## Types

### Branch

```mach
pub rec Branch {
    key:     u64;
    parent:  u64;
    kind:    Node;
    section: str;
    name:    str;
}
```

one node of the section tree

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `u64` | the tree key, never 0, the same for one section or entry across every read of the tree |
| `parent` | `u64` | the parent's key, 0 for a section |
| `kind` | `Node` | what it stands for |
| `section` | `str` | the section's key |
| `name` | `str` | the entry's name, nil for a section or a group |

### Row

```mach
pub rec Row {
    full:    str;
    short:   str;
    value:   str;
    meaning: str;
    about:   *mach.manifest.operation.Described;
}
```

one key of the selected scope, as the table shows it

| Field | Type | |
| :--- | :--- | :--- |
| `full` | `str` | the key, every segment written |
| `short` | `str` | the key under the scope |
| `value` | `str` | its literal, "-" where the manifest does not write it |
| `meaning` | `str` | what it states, or for an unwritten key what leaving it out means |
| `about` | `*mach.manifest.operation.Described` | the schema's description of it |

### App

```mach
pub rec App {
    cx:       *mach.cli.args.Call;
    p:        *mach.manifest.operation.Project;
    branches: Vector[Branch];
    known:    Vector[Identity];
    selected: u64;
    rows:     Vector[Row];
    row:      usize;
    shown:    u64;
    asking:   bool;
    ask:      Ask;
    ask_key:  str;
    buffer:   [1024]u8;
    text:     loom.widgets.field.Text;
    choices:  Vector[str];
    values:   Vector[str];
    picking:  bool;
    pick:     Pick;
    pick_key: str;
    choice:   usize;
    deleting: bool;
    quitting: bool;
    writing:  bool;
    diff:     str;
    problem:  str;
    command:  str;
    status:   str;
    noted:    usize;
    quit:     bool;
    tree:     u64;
    keys:     u64;
    other:    bool;
    chain:    str;
    next:     usize;
    want:     u8;
    reveal:   bool;
    helping:  bool;
    help:     str;
    jumping:  bool;
    jumps:    Vector[u64];
}
```

the editor's whole state

| Field | Type | |
| :--- | :--- | :--- |
| `cx` | `*mach.cli.args.Call` | the call |
| `p` | `*mach.manifest.operation.Project` | the project, holding every edit made since the last write |
| `branches` | `Vector[Branch]` | the section tree |
| `known` | `Vector[Identity]` | every branch the tree has held, each one's tree key its place here |
| `selected` | `u64` | the selected branch's key |
| `rows` | `Vector[Row]` | the keys of the selected scope |
| `row` | `usize` | the selected row |
| `shown` | `u64` | the branch the rows were read for |
| `asking` | `bool` | the text field is open |
| `ask` | `Ask` | what it asks for |
| `ask_key` | `str` | the key it edits |
| `buffer` | `[1024]u8` | the field's bytes |
| `text` | `loom.widgets.field.Text` | the text over buffer |
| `choices` | `Vector[str]` | the completions or the picker's labels |
| `values` | `Vector[str]` | the picker's values, one a label |
| `picking` | `bool` | the picker is open |
| `pick` | `Pick` | what it chooses |
| `pick_key` | `str` | the key it edits |
| `choice` | `usize` | the picker's choice |
| `deleting` | `bool` | the delete dialog is open |
| `quitting` | `bool` | the quit dialog is open |
| `writing` | `bool` | the diff of the edits is open, asking to write them |
| `diff` | `str` | that diff |
| `problem` | `str` | why the manifest as edited is refused, "" while it checks |
| `command` | `str` | the `mach project` command the last action is |
| `status` | `str` | what the last action did, or why it was refused |
| `noted` | `usize` | how many of the project's notes are shown |
| `quit` | `bool` | the loop ends after this frame |
| `tree` | `u64` | the section tree's id, which holds the focus while the tree is the pane in use |
| `keys` | `u64` | the keys table's id |
| `other` | `bool` | the picker's last choice opens the text field, for a list that takes any value |
| `chain` | `str` | the entry whose required keys are asked for in turn after it was added, nil for none |
| `next` | `usize` | the row of that entry the next one is looked for from |
| `want` | `u8` | the pane to give the focus to on the next frame, WANT_ for none |
| `reveal` | `bool` | open the group of the selected entry on the next frame, as an add selects one |
| `helping` | `bool` | the key reference is open |
| `help` | `str` | its text, joined from HELP when first shown |
| `jumping` | `bool` | the find picker is open |
| `jumps` | `Vector[u64]` | the branch each find choice selects, its key in values, "" for the branch itself |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call, p: *mach.manifest.operation.Project) res[i64, mach.base.fail.Fail]
```

`mach project edit`: the terminal ui where one can be drawn, else the manifest in an editor

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| `p` | the project opened for editing |
| **returns** | exit.OK, or the status of an interrupt that ended it; a refusal of the terminal, of the editor, or of a discarded edit |

