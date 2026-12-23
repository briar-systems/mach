[mach](../../README.md) / [compile](../README.md) / [offer](README.md) / **storage**

# mach.compile.offer.storage

owned inline bodies and their dependency index

Source: [`src/compile/offer/storage.mach`](../../../../src/compile/offer/storage.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Offer`](#offer) | `rec` | a module's offer: mirl's text of the bodies it offers and its names list, a line per symbol the text states (mirl.opt.offer), and the modules whose declarations its bodies name, all drawn from `a` |

| Functions | |
| :--- | :--- |
| [`dnit`](#dnit) | give back an offer's storage, leaving it empty |

---

## Types

### Offer

```mach
pub rec Offer {
    a:            *std.allocator.Allocator;
    text:         *u8;
    text_len:     u32;
    names:        *u8;
    names_len:    u32;
    referred:     *u32;
    referred_len: u32;
    always:       bool;
}
```

a module's offer: mirl's text of the bodies it offers and its names list, a line per symbol the text states
(mirl.opt.offer), and the modules whose declarations its bodies name, all drawn from `a`. all nil when it offers
nothing. its storage never moves while it is held, so a unit's run reads it as views

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*std.allocator.Allocator` | the allocator its storage is drawn from, nil when it holds none |
| `text` | `*u8` | the text of the offered bodies |
| `text_len` | `u32` | its length |
| `names` | `*u8` | its names list |
| `names_len` | `u32` | their length |
| `referred` | `*u32` | the modules its lowered code refers to (lower_context.Unit), ascending, whose offers hold the bodies of the functions its own bodies declare |
| `referred_len` | `u32` | their count |
| `always` | `bool` | it holds a function that states `inline("always")`, whose calls every importer expands however far the import lies |

## Functions

### dnit

```mach
pub fun dnit(o: *Offer)
```

give back an offer's storage, leaving it empty

