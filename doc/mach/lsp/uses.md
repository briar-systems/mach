[mach](../README.md) / [lsp](README.md) / **uses**

# mach.lsp.uses

references, rename and prepareRename

A name is found by what introduced it (`naming`), which covers every declared target: an `$if`
arm this one does not take and a module it does not reach are read like the rest. A field is
different. Nothing but the type it is read from says whose it is, and a type is one target's
answer, so what the snapshot leaves untyped is asked of the other targets' worlds.

References lists what was found. A rename that cannot be sure it found every use, or that would
change what the code means, is refused and says where: half a rename breaks a build the editor
may not be showing.

Source: [`src/lsp/uses.mach`](../../../src/lsp/uses.mach)

Uses types from [`mach.lsp.request`](request.md).

| Functions | |
| :--- | :--- |
| [`references`](#references) | answer textDocument/references with a Location for every use of what the name at the cursor means, its declaration among them, whatever each file calls it and whichever target reaches it |
| [`prepare_rename`](#prepare_rename) | answer textDocument/prepareRename with the token at the cursor when `rename` would take it as a name to change, an error saying why when it is a name that cannot be changed, and null when it is not a name |
| [`rename`](#rename) | answer textDocument/rename with a WorkspaceEdit giving the name at the cursor a new spelling everywhere it is written |

---

## Functions

### references

```mach
pub fun references(r: *mach.lsp.request.Request)
```

answer textDocument/references with a Location for every use of what the name at the cursor
means, its declaration among them, whatever each file calls it and whichever target reaches it.
empty when the cursor is not on a name

### prepare_rename

```mach
pub fun prepare_rename(r: *mach.lsp.request.Request)
```

answer textDocument/prepareRename with the token at the cursor when `rename` would take it as a
name to change, an error saying why when it is a name that cannot be changed, and null when it is
not a name

### rename

```mach
pub fun rename(r: *mach.lsp.request.Request)
```

answer textDocument/rename with a WorkspaceEdit giving the name at the cursor a new spelling
everywhere it is written

What is renamed is what introduced the name where the cursor is. An alias is renamed in its own
file, and the name of a declaration in every file that writes it, but where an alias stands for
it. The edit is empty when the cursor is not on a name.

