[mach](../README.md) / [compile](README.md) / **offer**

# mach.compile.offer

choose and bind inline bodies across compilation units

Source: [`src/compile/offer.mach`](../../../src/compile/offer.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.offer.storage`](offer/storage.md), [`mach.compile.project`](project.md), [`mach.compile.wake`](wake.md), [`mach.session.module`](../session/module.md).

| Type | | |
| :--- | :--- | :--- |
| [`Candidate`](#candidate) | `rec` | an offer a unit may bind, as its run reads it: views of the text, the names and the modules referred to of an offer held on a module's entry, which outlive the unit's compile |
| [`Bound`](#bound) | `rec` | owned selection and its borrowed inputs |
| [`Handover`](#handover) | `rec` | the hand-over of a pass's offers to the units that bind them, each module's handed over once: by its unit's run as soon as its lowering ran, empty when that lowering failed or made no offer, or by the owner when the pass begins or its unit begins without running, as its entry holds it |

| Functions | |
| :--- | :--- |
| [`made`](#made) | whether the build makes offers: its inliner runs and the target's family compiles one module per unit |
| [`make`](#make) | the offer of the lowered module `m`, made by its unit's run before the compile reads it, its storage and a failure's words drawn from `a`, which any thread may use |
| [`handover_init`](#handover_init) | the hand-over of a pass over the modules of `p` in `h`, drawn from `a`, every module handed over as its entry holds its offer but the `count` modules at `pending`, whose units hand theirs over as they run or begin |
| [`handover_dnit`](#handover_dnit) | the hand-over given back, once no run reads it |
| [`hand`](#hand) | module `mid`'s offer `o` handed over, views of bytes that stay put until the pass ends, its waiters woken |
| [`handover_cancel`](#handover_cancel) | the pass ended: a run still waiting stops waiting and compiles nothing |
| [`chosen`](#chosen) | the offers module `m` of a unit binds and the pieces of each, chosen on `m` as lowered before any is bound: the offers of the modules `from` names, those its lowered code refers to and its own for a test object, and of every module an offer with a chosen piece refers to in turn, since the functions a chosen body declares are those modules' (mirl.opt.offer, `choose`), up to STEPS_MOST steps on, and past them where the offer holds an `inline("always")` function |
| [`attach`](#attach) | bind into module `m` the pieces `b` chose of each offer (mirl.opt.offer, `bind`), the offers taken by ascending module so the order is fixed, each piece bound where it fits the module as it stands with those bound before it |

---

## Types

### Candidate

```mach
pub rec Candidate {
    text:     View;
    names:    View;
    referred: Slice[u32];
    always:   bool;
}
```

an offer a unit may bind, as its run reads it: views of the text, the names and the modules referred to of an offer
held on a module's entry, which outlive the unit's compile

| Field | Type | |
| :--- | :--- | :--- |
| `text` | `View` | the offered bodies |
| `names` | `View` | the offer's names list (mirl.opt.offer) |
| `referred` | `Slice[u32]` | the modules whose declarations its bodies name, whose offers hold the bodies of those functions |
| `always` | `bool` | it holds a function that states `inline("always")` |

### Bound

```mach
pub rec Bound {
    choice: *mirl.opt.offer.Choice;
    offers: std.collections.vector.Vector[Binding];
    read:   std.collections.vector.Vector[u32];
}
```

owned selection and its borrowed inputs

| Field | Type | |
| :--- | :--- | :--- |
| `choice` | `*mirl.opt.offer.Choice` | selected pieces before any body is bound |
| `offers` | `std.collections.vector.Vector[Binding]` | selected offers in module order |
| `read` | `std.collections.vector.Vector[u32]` | every module whose offer the choice read, ascending, those with nothing chosen among them: the choice follows from these offers and the unit alone. it is the caller's, held apart from the choice |

### Handover

```mach
pub rec Handover {
    lock:      std.sync.mutex.Mutex;
    woken:     mach.compile.wake.Wake;
    handed:    *bool;
    offers:    *Candidate;
    count:     u32;
    cancelled: bool;
    a:         *std.allocator.Allocator;
}
```

the hand-over of a pass's offers to the units that bind them, each module's handed over once: by its unit's run
as soon as its lowering ran, empty when that lowering failed or made no offer, or by the owner when the pass begins
or its unit begins without running, as its entry holds it. a unit's run waits for each module it binds to be handed
over, then reads views of those that hold an offer, which never move while the pass runs. every field is read and
written under `lock`, and a hand-over or the pass's end wakes the waiters

| Field | Type | |
| :--- | :--- | :--- |
| `lock` | `std.sync.mutex.Mutex` | held for every read and write of the rest |
| `woken` | `mach.compile.wake.Wake` | waited on by a run whose binds are not all handed over |
| `handed` | `*bool` | per module, whether it was handed over |
| `offers` | `*Candidate` | per module, its offer as handed over |
| `count` | `u32` | the modules both cover |
| `cancelled` | `bool` | the pass ended, so a run still waiting compiles nothing |
| `a` | `*std.allocator.Allocator` | where both are drawn from |

## Functions

### made

```mach
pub fun made(p: *mach.compile.project.Project) bool
```

whether the build makes offers: its inliner runs and the target's family compiles one module per unit

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | true when it does |

### make

```mach
pub fun make(a: *std.allocator.Allocator, m: *Module, referred: Slice[u32]) res[mach.compile.offer.storage.Offer, mach.base.fail.Fail]
```

the offer of the lowered module `m`, made by its unit's run before the compile reads it, its storage and a failure's
words drawn from `a`, which any thread may use. it reads `m` and the modules `referred` names alone and names no
string

| Parameter | |
| :--- | :--- |
| `a` | the allocator the offer's storage is drawn from |
| `m` | the lowered module |
| `referred` | the modules the module's lowered code refers to (lower_context.Unit), ascending |
| **returns** | the offer, empty when it offers nothing |

### handover_init

```mach
pub fun handover_init(h: *Handover, p: *mach.compile.project.Project, a: *std.allocator.Allocator, pending: *mach.session.module.ModuleId, count: u32) err[mach.base.fail.Fail]
```

the hand-over of a pass over the modules of `p` in `h`, drawn from `a`, every module handed over as its entry holds
its offer but the `count` modules at `pending`, whose units hand theirs over as they run or begin. read on the owner
before any unit, and `h` must not move while a run reads it

| Parameter | |
| :--- | :--- |
| `h` | receives the hand-over |
| `p` | the project |
| `a` | holds its tables |
| `pending` | the modules whose units hand theirs over |
| `count` | how many |
| **returns** | ok, or the allocator's refusal |

### handover_dnit

```mach
pub fun handover_dnit(h: *Handover)
```

the hand-over given back, once no run reads it

| Parameter | |
| :--- | :--- |
| `h` | the hand-over, left holding nothing |

### hand

```mach
pub fun hand(h: *Handover, mid: u32, o: *mach.compile.offer.storage.Offer)
```

module `mid`'s offer `o` handed over, views of bytes that stay put until the pass ends, its waiters woken. a module
is handed over once, by its unit's run or its unit's begin, never both

| Parameter | |
| :--- | :--- |
| `h` | the pass's hand-over |
| `mid` | the module |
| `o` | its offer, which outlives the pass |

### handover_cancel

```mach
pub fun handover_cancel(h: *Handover)
```

the pass ended: a run still waiting stops waiting and compiles nothing

| Parameter | |
| :--- | :--- |
| `h` | the pass's hand-over |

### chosen

```mach
pub fun chosen(h: *Handover, m: *Module, from: Slice[u32], a: *std.allocator.Allocator, out: *std.allocator.Allocator) res[opt[Bound], mach.base.fail.Fail]
```

the offers module `m` of a unit binds and the pieces of each, chosen on `m` as lowered before any is bound: the
offers of the modules `from` names, those its lowered code refers to and its own for a test object, and of every
module an offer with a chosen piece refers to in turn, since the functions a chosen body declares are those modules'
(mirl.opt.offer, `choose`), up to STEPS_MOST steps on, and past them where the offer holds an `inline("always")`
function. each is read once it is handed over. which pieces are chosen depends on the modules alone, never on the
order their offers are added in or handed over, so the binary does not depend on timing. every module so reached is
one the unit imports, directly or not, so its unit runs first. storage from `a`, the unit's, and what outlives it
from `out`

| Parameter | |
| :--- | :--- |
| `h` | the pass's hand-over |
| `m` | the unit's module, as lowered |
| `from` | the modules the choice starts from |
| `a` | the unit's storage |
| `out` | holds the modules read and a failure's words, which outlive the unit's storage |
| **returns** | the offers and their pieces, or none when the pass ended first |

### attach

```mach
pub fun attach(m: *Module, a: *std.allocator.Allocator, words: *std.allocator.Allocator, b: *Bound) err[mach.base.fail.Fail]
```

bind into module `m` the pieces `b` chose of each offer (mirl.opt.offer, `bind`), the offers taken by ascending
module so the order is fixed, each piece bound where it fits the module as it stands with those bound before it.
scratch storage from `a`, the words of a failure from `words`. a refusal is a defect of the offer. the choice is
given back either way

| Parameter | |
| :--- | :--- |
| `m` | the unit's module |
| `a` | the unit's scratch storage |
| `words` | where a failure's words are drawn from |
| `b` | the offers and their pieces chosen |
| **returns** | the failure binding one, ok when every piece it binds is bound |

