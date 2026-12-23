[mach](../README.md) / [lsp](README.md) / **remarks**

# mach.lsp.remarks

the remarks the last build that asked for mirl's report wrote for a project (`mach.build.remarks`), shown as hints
on a document whose text still hashes as that build compiled it. the server never compiles code for them: it
reads the remark file again only when the file changes, and finds where it lies again only when the manifest does

Source: [`src/lsp/remarks.mach`](../../../src/lsp/remarks.mach)

Uses types from [`mach.build.remarks`](../build/remarks.md), [`mach.lsp.json`](json.md), [`mach.session`](../session.md).

| Type | | |
| :--- | :--- | :--- |
| [`Held`](#held) | `rec` | what is known of one project's remark file |
| [`Store`](#store) | `rec` | the remark files of the workspace's projects |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty store taking its entries from `alloc`, released with `dnit` |
| [`dnit`](#dnit) | release every remark file the store holds |
| [`push`](#push) | append a hint for each remark the project at `root` was given of the document at `path`, whose text is `text`, where the text still hashes as the build compiled it |

---

## Types

### Held

```mach
pub rec Held {
    root:      str;
    man_mtime: i64;
    path:      str;
    modified:  i64;
    size:      usize;
    text:      str;
    read:      mach.build.remarks.Read;
}
```

what is known of one project's remark file

| Field | Type | |
| :--- | :--- | :--- |
| `root` | `str` | the project root, owned |
| `man_mtime` | `i64` | the manifest's mtime the path was found under |
| `path` | `str` | the remark file, owned, nil where the manifest names none |
| `modified` | `i64` | the remark file's mtime when read, in nanoseconds |
| `size` | `usize` | its size when read |
| `text` | `str` | its text, owned, nil where there was none to read |
| `read` | `mach.build.remarks.Read` | its records, views into `text`, held while `text` is |

### Store

```mach
pub rec Store {
    alloc: *Allocator;
    held:  std.collections.vector.Vector[Held];
}
```

the remark files of the workspace's projects

## Functions

### init

```mach
pub fun init(alloc: *Allocator) Store
```

an empty store taking its entries from `alloc`, released with `dnit`

### dnit

```mach
pub fun dnit(s: *Store)
```

release every remark file the store holds

### push

```mach
pub fun push(s: *Store, b: *mach.lsp.json.Buf, session: *mach.session.Session, root: str, man_mtime: i64, path: str, text: str, written: usize) usize
```

append a hint for each remark the project at `root` was given of the document at `path`, whose text is `text`,
where the text still hashes as the build compiled it

| Parameter | |
| :--- | :--- |
| `s` | the store |
| `b` | the diagnostics array being written |
| `session` | the session the manifest is read through, the editor's own |
| `root` | the project root |
| `man_mtime` | the manifest's mtime as the project last saw it |
| `path` | the document's absolute path |
| `text` | the document's text |
| `written` | entries already in the array |
| **returns** | entries in the array after these |

