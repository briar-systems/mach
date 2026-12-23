[mach](../README.md) / [manifest](README.md) / **operation**

# mach.manifest.operation

the operations `mach project` makes on a project's manifest, each callable on its own

an edit names a key as `mach build --set` does, reads its value as the manifest reads the key,
refuses what the key's domain does not admit, and changes the text through the edit engine.
an entry is added, copied, renamed and removed with the keys that name it kept in step. no
edit reaches the disk until `commit`, which holds the edited text to the load path a build
takes, the schema, the model and every cell of the plan, then writes it in one atomic replace
or refuses it and leaves the file as it was. everything a call returns, and all it allocates
on the way, is owned by the allocator it is handed, which is meant to be an arena

Source: [`src/manifest/operation.mach`](../../../src/manifest/operation.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.manifest.domain`](domain.md), [`mach.manifest.schema`](schema.md), [`mach.manifest.select`](select.md).

| Type | | |
| :--- | :--- | :--- |
| [`Project`](#project) | `rec` | a project's manifest held for editing |
| [`Model`](#model) | `rec` | a manifest read and checked, with the interner its names are held in |
| [`Outcome`](#outcome) | `rec` | what a commit did |
| [`Reading`](#reading) | `rec` | what the manifest writes under a key |
| [`Described`](#described) | `rec` | one key a scope holds, described for a person editing it |
| [`TargetLine`](#targetline) | `rec` | a declared target, as the project's page lists it |
| [`ProfileLine`](#profileline) | `rec` | a declared profile, as the project's page lists it |
| [`ArtifactLine`](#artifactline) | `rec` | an artifact, a family's member among them, as the project's page lists it |
| [`Summary`](#summary) | `rec` | a project's manifest as `mach project info` shows it, its dependencies aside, which the package manager reports |
| [`DepSource`](#depsource) | `def` | the source key of a dependency `mach dep add` and `mach init` declare |
| [`DepTableSpec`](#deptablespec) | `rec` | a `[dep.<name>]` table to declare |

| Functions | |
| :--- | :--- |
| [`open`](#open) | the project at `root`, its manifest read from disk |
| [`of_text`](#of_text) | a project whose manifest `text` is held as read from `path`, for a caller that read it |
| [`quoted`](#quoted) | `text` as a TOML string |
| [`set`](#set) | set a key to a value, as `mach project set <path> <key>=<value>` does |
| [`extend`](#extend) | add a string to a list, as `mach project set <path> <key>+=<value>` does, writing the list where the manifest does not, and leaving it as it is, with a note, where it holds the string |
| [`reduce`](#reduce) | remove every element of a list that is a string, as `mach project set <path> <key>-=<value>` does |
| [`unset`](#unset) | remove a key, as `mach project unset <path> <key>` does, so it takes its default |
| [`entry_added`](#entry_added) | the text with the entry `name` of `section` added: an empty table under its own header after the last entry of its section, or a copy of the entry `from` with every table under it |
| [`entry_removed`](#entry_removed) | the text with the entry `name` of `section` removed, with every table under it, as written and with nothing done to what names it |
| [`add`](#add) | add an entry, as `mach project add <path> <section> <name> [--from <name>]` does |
| [`prefill`](#prefill) | fill the required keys a new entry leaves out with what the manifest and the catalogs give, so the entry is one a build reads where they give enough: a target's system and architecture from a name that spells them, a key's default where its domain has one, `*` for a list that admits it, the first of a closed set with no default, and false for a flag |
| [`shell_word`](#shell_word) | a word for a shell: as it is where every byte is plain, else in single quotes |
| [`remove`](#remove) | remove an entry, as `mach project remove <path> <section> <name>` does, refused while another entry names it |
| [`rename`](#rename) | rename an entry, as `mach project rename <path> <section> <old> <new>` does, with every key that names it rewritten to the new name |
| [`check`](#check) | the edited text held to the load path a build takes: parsed, checked against the schema, decoded and realized, its profiles' passes and relaxations checked against mirl, every declared target resolved against mink's catalog, every cell of artifact, target and profile it declares resolved and its steps expanded as a build does, and its outputs held apart |
| [`commit`](#commit) | hold the edited text to `check`, then write it over the manifest in one atomic replace, or with `write` false only say what would change |
| [`reading`](#reading-1) | what the edited text writes under `key`, as `mach project get` reads it |
| [`describe`](#describe) | the keys a scope holds, as `mach project keys` lists them: every section of the document root with no scope, every key of a section's or an entry's rows for one, or the one key a scope names, each with its value and its domain where the scope is edited |
| [`target_line`](#target_line) | a declared target as a page lists it, marked when it is the host's |
| [`summary`](#summary-1) | the project's page, read from the edited text once it passes `check`, its work directory and each artifact's out resolved for the one target and profile the selection names |
| [`dep_added`](#dep_added) | the text with the dependency `spec` declares added, as `mach project add <path> dep` adds an entry and `set` writes its keys, the manifest's text alone and nothing fetched |
| [`dep_removed`](#dep_removed) | the text with the dependency `name` removed, as `mach project remove <path> dep` removes it |
| [`pin_written`](#pin_written) | the text with `[dep.<name>].pin` set to `pin`: the declaration's key when the manifest declares the dependency, and otherwise a table of the pin alone, the pin of an identity the closure reaches through another dependency |
| [`pin_dropped`](#pin_dropped) | the text without the table of `name`, one that holds its pin alone |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `DEP_SOURCE_GIT` | `DepSource` | `1` | a `git = "<url>"` dependency, with an optional `ref` or `version` |
| `DEP_SOURCE_PATH` | `DepSource` | `2` | a `path = "<dir>"` dependency |

## Types

### Project

```mach
pub rec Project {
    root:    str;
    shown:   str;
    path:    str;
    read:    str;
    text:    str;
    notes:   Vector[str];
    sources: *mach.base.source.SourceMap;
}
```

a project's manifest held for editing

| Field | Type | |
| :--- | :--- | :--- |
| `root` | `str` | the project directory |
| `shown` | `str` | the project's path as the person spelled it, which a fix a refusal names repeats |
| `path` | `str` | the manifest's path |
| `read` | `str` | the manifest's text as read |
| `text` | `str` | the text as the edits so far leave it |
| `notes` | `Vector[str]` | what the edits did beyond what each was asked, such as a reference rewritten |
| `sources` | `*mach.base.source.SourceMap` | receives the texts a refusal points into |

### Model

```mach
pub rec Model {
    itn: *mach.base.intern.Interner;
    m:   Manifest;
}
```

a manifest read and checked, with the interner its names are held in

| Field | Type | |
| :--- | :--- | :--- |
| `itn` | `*mach.base.intern.Interner` | holds the manifest's names |
| `m` | `Manifest` | the manifest |

### Outcome

```mach
pub rec Outcome {
    changed: bool;
    diff:    str;
    written: bool;
}
```

what a commit did

| Field | Type | |
| :--- | :--- | :--- |
| `changed` | `bool` | the edits change the text |
| `diff` | `str` | the change as a unified diff, each hunk headed by the table it is in, "" for none |
| `written` | `bool` | the manifest on disk now holds the edited text |

### Reading

```mach
pub rec Reading {
    key:   mach.manifest.schema.Key;
    value: *toml.value.Value;
}
```

what the manifest writes under a key

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `mach.manifest.schema.Key` | the key, read against the schema |
| `value` | `*toml.value.Value` | what the manifest writes under it, nil when it writes nothing |

### Described

```mach
pub rec Described {
    key:    str;
    row:    *mach.manifest.schema.KeyRow;
    value:  *toml.value.Value;
    domain: mach.manifest.domain.Domain;
}
```

one key a scope holds, described for a person editing it

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `str` | the key, its segments joined by dots, `<name>` standing for an entry not named |
| `row` | `*mach.manifest.schema.KeyRow` | the key's row |
| `value` | `*toml.value.Value` | what the manifest writes under it, nil when it writes nothing |
| `domain` | `mach.manifest.domain.Domain` | the values it admits where it is edited |

### TargetLine

```mach
pub rec TargetLine {
    name: str;
    arch: str;
    sys:  str;
    abi:  str;
    host: bool;
}
```

a declared target, as the project's page lists it

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the table key |
| `arch` | `str` | its architecture |
| `sys` | `str` | its system |
| `abi` | `str` | its calling convention |
| `host` | `bool` | it is the host's system and architecture, so its programs run here |

### ProfileLine

```mach
pub rec ProfileLine {
    name:     str;
    default:  bool;
    optimize: bool;
    debug:    bool;
}
```

a declared profile, as the project's page lists it

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the table key |
| `default` | `bool` | a command with no -p takes it |
| `optimize` | `bool` | it optimizes |
| `debug` | `bool` | it emits debug information |

### ArtifactLine

```mach
pub rec ArtifactLine {
    name:    str;
    kind:    str;
    entry:   str;
    default: bool;
    targets: Vector[str];
    out:     str;
}
```

an artifact, a family's member among them, as the project's page lists it

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | its name |
| `kind` | `str` | its kind as the manifest writes it |
| `entry` | `str` | its entry source |
| `default` | `bool` | a command with no -a builds it |
| `targets` | `Vector[str]` | the targets it builds for, as written |
| `out` | `str` | the file it is written to for the summary's target and profile, nil where it writes no one file or does not build for that target |

### Summary

```mach
pub rec Summary {
    id:        str;
    version:   str;
    mach:      str;
    compiler:  str;
    admitted:  bool;
    root:      str;
    src:       str;
    work:      str;
    targets:   Vector[TargetLine];
    profiles:  Vector[ProfileLine];
    artifacts: Vector[ArtifactLine];
}
```

a project's manifest as `mach project info` shows it, its dependencies aside, which the
package manager reports

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `str` | `[project].id` |
| `version` | `str` | `[project].version` |
| `mach` | `str` | `[project].mach`, the compiler range |
| `compiler` | `str` | the running compiler's version |
| `admitted` | `bool` | the range admits the running compiler |
| `root` | `str` | the project directory |
| `src` | `str` | `[project].src` |
| `work` | `str` | the work directory for the summary's target and profile, the template where it cannot be resolved |
| `targets` | `Vector[TargetLine]` | the declared targets, or the host's alone where none is declared |
| `profiles` | `Vector[ProfileLine]` | the declared profiles |
| `artifacts` | `Vector[ArtifactLine]` | the artifacts, a family's members among them |

### DepSource

```mach
pub def DepSource: u8
```

the source key of a dependency `mach dep add` and `mach init` declare

### DepTableSpec

```mach
pub rec DepTableSpec {
    name:    str;
    source:  DepSource;
    value:   str;
    ref:     str;
    version: str;
}
```

a `[dep.<name>]` table to declare

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the dependency name, a project id |
| `source` | `DepSource` | which key `value` is written under |
| `value` | `str` | the git URL or the path |
| `ref` | `str` | the `ref`, written only for a git source and only when not empty |
| `version` | `str` | the `version` range, written only for a git source, only when set, and in place of a ref |

## Functions

### open

```mach
pub fun open(a: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, root: str, shown: str) res[Project, mach.base.fail.Fail]
```

the project at `root`, its manifest read from disk

| Parameter | |
| :--- | :--- |
| `a` | owns the project and every text its edits make |
| `sources` | receives the manifest's text and every value an edit is given |
| `root` | the project directory |
| `shown` | the project's path as the person spelled it |
| **returns** | the project. a refusal when the manifest cannot be read or is not TOML |

### of_text

```mach
pub fun of_text(a: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, root: str, shown: str, path: str, text: str) Project
```

a project whose manifest `text` is held as read from `path`, for a caller that read it

### quoted

```mach
pub fun quoted(a: *std.allocator.Allocator, text: str) res[str, mach.base.fail.Fail]
```

`text` as a TOML string

### set

```mach
pub fun set(a: *std.allocator.Allocator, p: *Project, key: str, value: str) err[mach.base.fail.Fail]
```

set a key to a value, as `mach project set <path> <key>=<value>` does

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and a refusal's text |
| `p` | the project |
| `key` | the key, its segments joined by dots, such as `profile.release.optimize` |
| `value` | the value as given: a string-shaped key takes it as written, any other reads it as TOML, so a list is written `["a", "b"]` |
| **returns** | ok, the edit in `p.text`. a refusal naming the key when no row names it, it names a table, its entry is not declared, the value is not of its shape or its domain does not admit the value, or the text cannot be edited in place |

### extend

```mach
pub fun extend(a: *std.allocator.Allocator, p: *Project, key: str, value: str) err[mach.base.fail.Fail]
```

add a string to a list, as `mach project set <path> <key>+=<value>` does, writing the list
where the manifest does not, and leaving it as it is, with a note, where it holds the string

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and a refusal's text |
| `p` | the project |
| `key` | the list's key |
| `value` | the string |
| **returns** | ok, the edit in `p.text`. a refusal as `set` refuses, or naming a key that is not a list |

### reduce

```mach
pub fun reduce(a: *std.allocator.Allocator, p: *Project, key: str, value: str) err[mach.base.fail.Fail]
```

remove every element of a list that is a string, as `mach project set <path> <key>-=<value>`
does

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and a refusal's text |
| `p` | the project |
| `key` | the list's key |
| `value` | the string |
| **returns** | ok, the edit in `p.text`. a refusal as `extend` refuses, or naming a list that does not hold the string |

### unset

```mach
pub fun unset(a: *std.allocator.Allocator, p: *Project, key: str) err[mach.base.fail.Fail]
```

remove a key, as `mach project unset <path> <key>` does, so it takes its default

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and a refusal's text |
| `p` | the project |
| `key` | the key |
| **returns** | ok, the edit in `p.text`. a refusal as `set` refuses, or naming a key the manifest does not write |

### entry_added

```mach
pub fun entry_added(a: *std.allocator.Allocator, text: str, section: Slice[str], name: str, from: str) res[str, mach.base.fail.Fail]
```

the text with the entry `name` of `section` added: an empty table under its own header after
the last entry of its section, or a copy of the entry `from` with every table under it

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and a refusal's text |
| `text` | the manifest text |
| `section` | the section's segments, such as `dep` or `artifact.boot.region` |
| `name` | the entry's name |
| `from` | the entry of the same section to copy, nil for none |
| **returns** | the new text. a refusal when the manifest declares the entry, does not declare `from` or the entry a nested section is under, or cannot be edited in place |

### entry_removed

```mach
pub fun entry_removed(a: *std.allocator.Allocator, text: str, section: Slice[str], name: str) res[str, mach.base.fail.Fail]
```

the text with the entry `name` of `section` removed, with every table under it, as written
and with nothing done to what names it

### add

```mach
pub fun add(a: *std.allocator.Allocator, p: *Project, section: str, name: str, from: str) err[mach.base.fail.Fail]
```

add an entry, as `mach project add <path> <section> <name> [--from <name>]` does. the keys
it is given after are each a `set` of the new entry's

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and a refusal's text |
| `p` | the project |
| `section` | the section, such as `target` or `artifact.boot.region` |
| `name` | the entry's name |
| `from` | the entry of the same section to copy, nil for none |
| **returns** | ok, the edit in `p.text`. a refusal as `entry_added` refuses |

### prefill

```mach
pub fun prefill(a: *std.allocator.Allocator, p: *Project, section: str, name: str, out: *Vector[str]) err[mach.base.fail.Fail]
```

fill the required keys a new entry leaves out with what the manifest and the catalogs give, so
the entry is one a build reads where they give enough: a target's system and architecture
from a name that spells them, a key's default where its domain has one, `*` for a list that
admits it, the first of a closed set with no default, and false for a flag. a key nothing
gives is left for the author, and `check` names it

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and the assignments |
| `p` | the project, the entry added |
| `section` | the entry's section, such as `target` |
| `name` | the entry's name |
| `out` | receives each assignment made, as `<key>=<value>` or `<key>+=<value>` under the entry, the operands `mach project add` takes after the name |
| **returns** | ok, the edits in `p.text`. a refusal of one of them |

### shell_word

```mach
pub fun shell_word(a: *std.allocator.Allocator, s: str) str
```

a word for a shell: as it is where every byte is plain, else in single quotes. `*` is a glob,
and a leading `=` expands in zsh. owned by `a`, or `s` itself

### remove

```mach
pub fun remove(a: *std.allocator.Allocator, p: *Project, section: str, name: str) err[mach.base.fail.Fail]
```

remove an entry, as `mach project remove <path> <section> <name>` does, refused while another
entry names it

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and a refusal's text |
| `p` | the project |
| `section` | the section |
| `name` | the entry's name |
| **returns** | ok, the edit in `p.text`. a refusal naming each key that names the entry with the command that takes the name out of it, or as `entry_removed` refuses |

### rename

```mach
pub fun rename(a: *std.allocator.Allocator, p: *Project, section: str, old: str, new: str) err[mach.base.fail.Fail]
```

rename an entry, as `mach project rename <path> <section> <old> <new>` does, with every key
that names it rewritten to the new name

| Parameter | |
| :--- | :--- |
| `a` | owns the edited text and a refusal's text |
| `p` | the project |
| `section` | the section |
| `old` | the entry's name |
| `new` | the name it takes |
| **returns** | ok, the edit in `p.text` and a note for each key rewritten. a refusal when the section names its entries by project id, the manifest does not declare `old` or declares `new`, or the entry is not written under a header of its own |

### check

```mach
pub fun check(a: *std.allocator.Allocator, p: *Project) res[Model, mach.base.fail.Fail]
```

the edited text held to the load path a build takes: parsed, checked against the schema,
decoded and realized, its profiles' passes and relaxations checked against mirl, every
declared target resolved against mink's catalog, every cell of artifact, target and profile
it declares resolved and its steps expanded as a build does, and its outputs held apart

| Parameter | |
| :--- | :--- |
| `a` | owns the model and a refusal's text |
| `p` | the project |
| **returns** | the model. the first refusal, pointing into the edited text, named as edited and not written where it is not the text read |

### commit

```mach
pub fun commit(a: *std.allocator.Allocator, p: *Project, write: bool) res[Outcome, mach.base.fail.Fail]
```

hold the edited text to `check`, then write it over the manifest in one atomic replace, or
with `write` false only say what would change

| Parameter | |
| :--- | :--- |
| `a` | owns the outcome and a refusal's text |
| `p` | the project |
| `write` | replace the manifest. false leaves the disk as it is, as `--dry-run` does |
| **returns** | the outcome. the refusal `check` makes, or of a manifest that changed on disk since it was read, the file left as it was |

### reading

```mach
pub fun reading(a: *std.allocator.Allocator, p: *Project, key: str) res[Reading, mach.base.fail.Fail]
```

what the edited text writes under `key`, as `mach project get` reads it

### describe

```mach
pub fun describe(a: *std.allocator.Allocator, p: *Project, scope: str, out: *Vector[Described]) err[mach.base.fail.Fail]
```

the keys a scope holds, as `mach project keys` lists them: every section of the document
root with no scope, every key of a section's or an entry's rows for one, or the one key a
scope names, each with its value and its domain where the scope is edited

| Parameter | |
| :--- | :--- |
| `a` | owns the descriptions and a refusal's text |
| `p` | the project |
| `scope` | a key read against the schema, nil or "" for the document root |
| `out` | receives the descriptions, in the order the schema lists the rows |
| **returns** | ok. a refusal naming a scope that names no row, or a domain's failure |

### target_line

```mach
pub fun target_line(itn: *mach.base.intern.Interner, td: *TargetDef) TargetLine
```

a declared target as a page lists it, marked when it is the host's

### summary

```mach
pub fun summary(a: *std.allocator.Allocator, p: *Project, selection: *mach.manifest.select.Selectors) res[Summary, mach.base.fail.Fail]
```

the project's page, read from the edited text once it passes `check`, its work directory and
each artifact's out resolved for the one target and profile the selection names

| Parameter | |
| :--- | :--- |
| `a` | owns the summary and a refusal's text |
| `p` | the project |
| `selection` | the `-t` and `-p` patterns. an axis given none takes the manifest's default, and a target left to it is each artifact's own |
| **returns** | the summary. the refusal `check` makes, and the selection's when it names an unknown target or profile or resolves to several cells |

### dep_added

```mach
pub fun dep_added(a: *std.allocator.Allocator, text: str, spec: *DepTableSpec) res[str, mach.base.fail.Fail]
```

the text with the dependency `spec` declares added, as `mach project add <path> dep` adds
an entry and `set` writes its keys, the manifest's text alone and nothing fetched

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and a refusal's text |
| `text` | the manifest text |
| `spec` | the dependency |
| **returns** | the new text. a refusal when the name is not a project id, the dependency is already declared, or the text cannot be edited in place |

### dep_removed

```mach
pub fun dep_removed(a: *std.allocator.Allocator, text: str, name: str) res[str, mach.base.fail.Fail]
```

the text with the dependency `name` removed, as `mach project remove <path> dep` removes it

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and a refusal's text |
| `text` | the manifest text |
| `name` | the dependency's name |
| **returns** | the new text. a refusal when the dependency is not declared or the text cannot be edited in place |

### pin_written

```mach
pub fun pin_written(a: *std.allocator.Allocator, text: str, name: str, pin: str) res[str, mach.base.fail.Fail]
```

the text with `[dep.<name>].pin` set to `pin`: the declaration's key when the manifest declares
the dependency, and otherwise a table of the pin alone, the pin of an identity the closure
reaches through another dependency

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and a refusal's text |
| `text` | the manifest text |
| `name` | the dependency's name |
| `pin` | the identity its source realizes it at |
| **returns** | the new text. a refusal when the text cannot be edited in place |

### pin_dropped

```mach
pub fun pin_dropped(a: *std.allocator.Allocator, text: str, name: str) res[str, mach.base.fail.Fail]
```

the text without the table of `name`, one that holds its pin alone. a manifest holding no
pin for it is returned as it is

| Parameter | |
| :--- | :--- |
| `a` | owns the returned text and a refusal's text |
| `text` | the manifest text |
| `name` | the dependency's name |
| **returns** | the new text. a refusal when the text cannot be edited in place |

