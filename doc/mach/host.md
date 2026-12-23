[mach](README.md) / **host**

# mach.host

the host the compiler runs on: every primitive whose spelling differs by the
operating system the compiler itself was built for. a compiler module calls
these and holds no host conditional of its own. the target a build produces
is the target module's concern, not this one's

Source: [`src/host.mach`](../../src/host.mach)

Uses types from [`mach.base.fail`](base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`NativeTextError`](#nativetexterror) | `tag` | why text could not be put in native units |
| [`ProbeKind`](#probekind) | `def` | what a component is, read without following it |
| [`Probe`](#probe) | `rec` | cause: what refused the probe, read only for PROBE_ABSENT and PROBE_FAILED |
| [`Cursor`](#cursor) | `rec` | a contained walk's hold on a path: on posix a descriptor for the directory the next component is read beneath, opened one component at a time |
| [`Fault`](#fault) | `rec` | a refusal to read the running image's identity |

| Functions | |
| :--- | :--- |
| [`open_dir`](#open_dir) | open the directory `name` in the open directory `dir`, never following a symlink there |
| [`native_text`](#native_text) | `text` in std.runtime.native units, owned and terminated: converted from UTF-8 once on windows, the bytes as they are elsewhere |
| [`native_text_dnit`](#native_text_dnit) | release a native text |
| [`native_text_message`](#native_text_message) | the refusal of a native text conversion as text |
| [`compare_env_names`](#compare_env_names) | compare two environment variable names in native units by the host's identity, returning -1, 0 or 1, as std.process.env.compare_names_native orders them: ordinal case-insensitive UTF-16 order on windows, byte order elsewhere |
| [`program_resolve`](#program_resolve) | locate an executable the way a shell would: a name with a path separator is used directly and must be an existing executable file |
| [`cursor_open`](#cursor_open) | start a contained walk at `root`, opening it as a directory on posix |
| [`cursor_close`](#cursor_close) | release the directory a cursor holds, a closed cursor holds none |
| [`cursor_probe`](#cursor_probe) | the component's kind |
| [`cursor_make`](#cursor_make) | a directory for a missing component |
| [`cursor_unlink`](#cursor_unlink) | remove a stale non-directory component, never following it |
| [`cursor_enter`](#cursor_enter) | step beneath a component already read as a real directory, checking that what was opened is still one, so one a symlink has since replaced is refused |
| [`cursor_root`](#cursor_root) | the root itself, which posix opened as a directory |
| [`image_digest`](#image_digest) | the sha-256 of the running image's file, read through a handle checked to be the file the process maps |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `OPEN_NOFOLLOW` | `i32` | `native_os.O_NOFOLLOW` where `$mach.build.sys == $mach.sys.linux \|\| $mach.build.sys == $mach.sys.darwin`; `0` otherwise | the open flag that refuses a symlink at the leaf, and the one that keeps an open from blocking on a fifo |
| `OPEN_NONBLOCK` | `i32` | `native_os.O_NONBLOCK` where `$mach.build.sys == $mach.sys.linux \|\| $mach.build.sys == $mach.sys.darwin`; `0` otherwise | the open flag that refuses a symlink at the leaf, and the one that keeps an open from blocking on a fifo |
| `PERMISSIONS` | `bool` | `false` where `$mach.build.sys == $mach.sys.windows`; `true` otherwise | whether the host keeps posix permission bits on a file |
| `PROBE_ABSENT` | `ProbeKind` | `0` |  |
| `PROBE_FAILED` | `ProbeKind` | `1` |  |
| `PROBE_LINK` | `ProbeKind` | `2` |  |
| `PROBE_DIR` | `ProbeKind` | `3` |  |
| `PROBE_FILE` | `ProbeKind` | `4` |  |
| `PROBE_OTHER` | `ProbeKind` | `5` |  |
| `FAULT_UNAVAILABLE` | `u8` | `1` | why the running image's identity could not be read: unavailable on this host or in this process, or an internal fault of the reader |
| `FAULT_INTERNAL` | `u8` | `2` |  |

## Types

### NativeTextError

```mach
pub tag NativeTextError: u8 {
    native: i64;
    alloc:  std.allocator.Error;
}
```

why text could not be put in native units

| Case | Payload | |
| :--- | :--- | :--- |
| `native` | `i64` | the conversion refused it, malformed UTF-8 on windows. the native code |
| `alloc` | `std.allocator.Error` | the owned copy could not be acquired |

### ProbeKind

```mach
pub def ProbeKind: u8
```

what a component is, read without following it

| Field | Type | |
| :--- | :--- | :--- |
| `absent` |  | nothing by that name |
| `failed` |  | the host refused to say |
| `link` |  | a symlink, wherever it leads |
| `dir` |  | a real directory |
| `file` |  | a regular file |
| `other` |  | anything else, as a device or a fifo |

### Probe

```mach
pub rec Probe {
    kind:  ProbeKind;
    cause: mach.base.fail.Cause;
}
```

cause: what refused the probe, read only for PROBE_ABSENT and PROBE_FAILED

### Cursor

```mach
pub rec Cursor {
    alloc: *std.allocator.Allocator;
    root:  str;
    fd:    usize;
}
```

a contained walk's hold on a path: on posix a descriptor for the directory the next
component is read beneath, opened one component at a time. windows reads
each prefix by path, beneath the same root

### Fault

```mach
pub rec Fault { kind: u8; message: str; }
```

a refusal to read the running image's identity

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `u8` | FAULT_UNAVAILABLE or FAULT_INTERNAL |
| `message` | `str` | the text of what refused |

## Functions

### open_dir

```mach
pub fun open_dir(dir: usize, name: str, out: *usize) i64
```

open the directory `name` in the open directory `dir`, never following a symlink there. a
host with no OPEN_NOFOLLOW follows one

| Parameter | |
| :--- | :--- |
| `dir` | handle of the directory `name` is in |
| `name` | the directory's name, one component |
| `out` | receives the handle on success |
| **returns** | 0 on success, otherwise the negative native error code, of a symlink too |

### native_text

```mach
pub fun native_text(a: *std.allocator.Allocator, text: str) res[NativeName, NativeTextError]
```

`text` in std.runtime.native units, owned and terminated: converted from
UTF-8 once on windows, the bytes as they are elsewhere

| Parameter | |
| :--- | :--- |
| `a` | allocator for the units, which native_text_dnit releases |
| `text` | the UTF-8 text, nil read as empty |
| **returns** | the units and their length, or the refusal |

### native_text_dnit

```mach
pub fun native_text_dnit(a: *std.allocator.Allocator, name: *NativeName)
```

release a native text. an empty one owns no units

### native_text_message

```mach
pub fun native_text_message(error: NativeTextError) str
```

the refusal of a native text conversion as text

### compare_env_names

```mach
pub fun compare_env_names(a: *std.allocator.Allocator, left: *Unit, left_length: usize, right: *Unit, right_length: usize) res[i32, mach.base.fail.Fail]
```

compare two environment variable names in native units by the host's
identity, returning -1, 0 or 1, as std.process.env.compare_names_native
orders them: ordinal case-insensitive UTF-16 order on windows, byte order
elsewhere

| Parameter | |
| :--- | :--- |
| `a` | allocates the text of a refusal |
| `left` | the first name's units |
| `left_length` | how many there are |
| `right` | the second name's units |
| `right_length` | how many there are |
| **returns** | the order, or the refusal of a name past the platform's length limit |

### program_resolve

```mach
pub fun program_resolve(a: *std.allocator.Allocator, name: str) res[str, mach.base.fail.Fail]
```

locate an executable the way a shell would: a name with a path separator is used directly
and must be an existing executable file. any other name is searched on PATH as
std.process.exec.resolve does, the current directory never among it

| Parameter | |
| :--- | :--- |
| `a` | allocator for the returned path |
| `name` | the program name or path |
| **returns** | the resolved path, owned by the caller, or why nothing can be run by that name |

### cursor_open

```mach
pub fun cursor_open(c: *Cursor, alloc: *std.allocator.Allocator, root: str, label: str) err[mach.base.fail.Fail]
```

start a contained walk at `root`, opening it as a directory on posix

| Parameter | |
| :--- | :--- |
| `c` | the cursor to set up, closed with cursor_close |
| `alloc` | allocator for the walk's refusals and windows paths |
| `root` | the walk's root, borrowed for the cursor's life |
| `label` | what the root is, as the refusal names it |
| **returns** | nothing, or the refusal when the root cannot be opened |

### cursor_close

```mach
pub fun cursor_close(c: *Cursor) err[mach.base.fail.Fail]
```

release the directory a cursor holds, a closed cursor holds none

| Parameter | |
| :--- | :--- |
| `c` | the cursor |
| **returns** | nothing, or the refusal of the close, which still leaves the cursor closed |

### cursor_probe

```mach
pub fun cursor_probe(c: *Cursor, component: str, prefix: str) res[Probe, mach.base.fail.Fail]
```

the component's kind. windows resolves the prefix against the root

### cursor_make

```mach
pub fun cursor_make(c: *Cursor, component: str, prefix: str) opt[mach.base.fail.Cause]
```

a directory for a missing component. one a concurrent writer made first is as good

### cursor_unlink

```mach
pub fun cursor_unlink(c: *Cursor, component: str, prefix: str) opt[mach.base.fail.Cause]
```

remove a stale non-directory component, never following it

### cursor_enter

```mach
pub fun cursor_enter(c: *Cursor, enter: str, invalid: str, label: str, rel: str, component: str, prefix: str) err[mach.base.fail.Fail]
```

step beneath a component already read as a real directory, checking that
what was opened is still one, so one a symlink has since replaced is refused

| Parameter | |
| :--- | :--- |
| `c` | the walk, left on the component on success |
| `enter` | the refusal of a component that cannot be opened, formatted with label, rel, prefix and the native detail |
| `invalid` | the refusal of one that opened as something else, formatted with label, rel and prefix |
| `label` | what the walked path is, as a refusal names it |
| `rel` | the walked path |
| `component` | the component's name |
| `prefix` | the walked path up to and with the component |
| **returns** | ok, or the refusal |

### cursor_root

```mach
pub fun cursor_root(c: *Cursor) Probe
```

the root itself, which posix opened as a directory. windows reads it by path,
so a symlinked root is refused there as any component is

### image_digest

```mach
pub fun image_digest(alloc: *std.allocator.Allocator, out: *u8) err[Fault]
```

the sha-256 of the running image's file, read through a handle checked to be
the file the process maps

