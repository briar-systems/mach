[mach](../README.md) / [lsp](README.md) / **image**

# mach.lsp.image

the executable image this process runs from, as the system names it

a process that re-spawns itself must run the file it was loaded from, and
argv[0] does not name it: it is whatever the caller chose, often a bare name
the shell found on PATH, and a spawn does no PATH search. searching PATH again
is no answer either, since PATH may have changed or may name another binary.

Source: [`src/lsp/image.mach`](../../../src/lsp/image.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Image`](#image) | `rec` | a nul-terminated image path in native units |

| On `Image` | |
| :--- | :--- |
| [`resolve`](#resolve) | this process's image |
| [`dnit`](#dnit) | release what resolve gave, leaving the image empty |

---

## Image

```mach
pub rec Image {
    path:  *Unit;
    units: usize;
}
```

a nul-terminated image path in native units

| Field | Type | |
| :--- | :--- | :--- |
| `path` | `*Unit` | the path |
| `units` | `usize` | the units allocated for it, 0 when it is not owned |

### resolve

Declared by the first of these arms whose condition holds.

Where `$mach.build.sys == $mach.sys.linux`:

```mach
pub fun resolve(alloc: *Allocator, out: *Image) bool
```

Where `$mach.build.sys == $mach.sys.darwin`:

```mach
pub fun resolve(alloc: *Allocator, out: *Image) bool
```

Where `$mach.build.sys == $mach.sys.windows`:

```mach
pub fun resolve(alloc: *Allocator, out: *Image) bool
```

this process's image

| Parameter | |
| :--- | :--- |
| `alloc` | unused, the kernel's own link needs no storage |
| `out` | receives the image |
| **returns** | whether the image was found |

### dnit

```mach
pub fun dnit(alloc: *Allocator, img: *Image)
```

release what resolve gave, leaving the image empty

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator resolve was given |
| `img` | the image |

