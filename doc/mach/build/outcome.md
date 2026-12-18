[mach](../README.md) / [build](README.md) / **outcome**

# mach.build.outcome

what a build produced: artifacts, test dispatchers, declassifications, worst severity

an outcome owns everything it records, and a refused record leaves it as it was. a
failure is a `fail.Fail` and folds into the severity, while the failures and
diagnostics themselves went to the build's readout sink as they happened.

Source: [`src/build/outcome.mach`](../../../src/build/outcome.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.report.testrun`](../report/testrun.md).

| Type | | |
| :--- | :--- | :--- |
| [`BuildSeverity`](#buildseverity) | `def` |  |
| [`BuildOutcome`](#buildoutcome) | `rec` | what a build produced |
| [`Point`](#point) | `rec` | a place in a source file a remark names: the one byte there |
| [`Remark`](#remark) | `rec` | one remark of a build, as its record and its text show it (`mach.compile.remark`) |
| [`Declassified`](#declassified) | `rec` | one declassification of the source, a `:>T` |

| Functions | |
| :--- | :--- |
| [`outcome_init`](#outcome_init) | an empty outcome whose records `oa` will own |
| [`outcome_dnit`](#outcome_dnit) | release an outcome and everything it recorded; nil is a no-op |
| [`record_artifact`](#record_artifact) | every record_* copies what it stores into the outcome's allocator; a refused copy or push leaves the outcome exactly as it was and releases the copies made before the refusal |
| [`record_test`](#record_test) | t's text is borrowed; the outcome keeps its own copy |
| [`remark_dnit`](#remark_dnit) | give back what a remark the outcome holds owns through `a`, the outcome's allocator |
| [`record_remark`](#record_remark) | r's texts but its kind, cause and fact, which are static, are borrowed; the outcome keeps its own copies |
| [`record_declassified`](#record_declassified) | d's texts are borrowed; the outcome keeps its own copies |
| [`severity_of`](#severity_of) | the build severity a failure stands at |
| [`fold_fail`](#fold_fail) | a reported or user failure is the user's; the severity never regresses |
| [`merge`](#merge) | capacity is reserved for all three transfers before any element moves, so a refused reservation leaves both outcomes exactly as they were |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `BUILD_OK` | `BuildSeverity` | `0` |  |
| `BUILD_USER` | `BuildSeverity` | `1` |  |
| `BUILD_ENVIRONMENT` | `BuildSeverity` | `2` |  |
| `BUILD_INTERNAL` | `BuildSeverity` | `3` |  |

## Types

### BuildSeverity

```mach
pub def BuildSeverity: u8
```

### BuildOutcome

```mach
pub rec BuildOutcome {
    severity:     BuildSeverity;
    artifacts:    Vector[Artifact];
    tests:        Vector[mach.report.testrun.TestArtifact];
    declassified: Vector[Declassified];
    remarks:      Vector[Remark];
}
```

what a build produced. owned by the allocator outcome_init was given: every
artifact path and test artifact in it is released together by outcome_dnit, and
a refused record_* leaves the outcome exactly as it was. what happened along the
way, failures and diagnostics included, went to the build's readout sink

| Field | Type | |
| :--- | :--- | :--- |
| `severity` | `BuildSeverity` | the worst standing recorded, BUILD_OK to BUILD_INTERNAL; ordered, compared with > |
| `artifacts` | `Vector[Artifact]` | the outputs written, in build order |
| `tests` | `Vector[mach.report.testrun.TestArtifact]` | the test dispatchers built, for the runner |
| `declassified` | `Vector[Declassified]` | the declassifications a check listed, in module then source order |
| `remarks` | `Vector[Remark]` | the remarks a build that asked for mirl's report gave (`mach.build.remarks`), in source order |

### Point

```mach
pub rec Point {
    file:   str;
    line:   usize;
    column: usize;
    byte:   usize;
    digest: [32]u8;
}
```

a place in a source file a remark names: the one byte there

| Field | Type | |
| :--- | :--- | :--- |
| `file` | `str` | the path of its file, as a record names it, nil for no place |
| `line` | `usize` | its line, from 1 |
| `column` | `usize` | its column, from 1, in bytes |
| `byte` | `usize` | its byte offset in the file, from 0 |
| `digest` | `[32]u8` | the sha256 of the text of its file the build compiled |

### Remark

```mach
pub rec Remark {
    kind:      str;
    cause:     str;
    fact:      str;
    function:  str;
    message:   str;
    help:      str;
    parameter: str;
    at:        Point;
    against:   Point;
}
```

one remark of a build, as its record and its text show it (`mach.compile.remark`)

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `str` | the optimization missed, a static name |
| `cause` | `str` | why, a static name: `fact`, `shape` or `cost` |
| `fact` | `str` | the missing fact, a static name, nil for a remark of another cause |
| `function` | `str` | the symbol of the function holding what it is about |
| `message` | `str` | what it says |
| `help` | `str` | the fix it names |
| `parameter` | `str` | the parameter the fact is about, nil for none |
| `at` | `Point` | where the source holds what it is about |
| `against` | `Point` | where the source holds what stands against the missing fact, its file nil where the remark places none |

### Declassified

```mach
pub rec Declassified {
    file:     str;
    line:     usize;
    column:   usize;
    function: str;
    secret:   str;
}
```

one declassification of the source, a `:>T`

| Field | Type | |
| :--- | :--- | :--- |
| `file` | `str` | the path of its file |
| `line` | `usize` | its line, from 1 |
| `column` | `usize` | its column, from 1 |
| `function` | `str` | the function or `test <name>` it stands in, "\<module>" outside both |
| `secret` | `str` | the type of the value it declassifies, as the source spells it |

## Functions

### outcome_init

```mach
pub fun outcome_init(oa: *std.allocator.Allocator) BuildOutcome
```

an empty outcome whose records `oa` will own

### outcome_dnit

```mach
pub fun outcome_dnit(bo: *BuildOutcome)
```

release an outcome and everything it recorded; nil is a no-op

### record_artifact

```mach
pub fun record_artifact(bo: *BuildOutcome, kind: Spelled, path: str) err[std.allocator.Error]
```

every record_* copies what it stores into the outcome's allocator; a refused
copy or push leaves the outcome exactly as it was and releases the copies
made before the refusal

### record_test

```mach
pub fun record_test(bo: *BuildOutcome, t: mach.report.testrun.TestArtifact) err[std.allocator.Error]
```

t's text is borrowed; the outcome keeps its own copy. a nil text stays nil

### remark_dnit

```mach
pub fun remark_dnit(a: *std.allocator.Allocator, r: *Remark)
```

give back what a remark the outcome holds owns through `a`, the outcome's allocator

### record_remark

```mach
pub fun record_remark(bo: *BuildOutcome, r: Remark) err[std.allocator.Error]
```

r's texts but its kind, cause and fact, which are static, are borrowed; the outcome keeps its own copies

### record_declassified

```mach
pub fun record_declassified(bo: *BuildOutcome, d: Declassified) err[std.allocator.Error]
```

d's texts are borrowed; the outcome keeps its own copies

### severity_of

```mach
pub fun severity_of(f: *mach.base.fail.Fail) BuildSeverity
```

the build severity a failure stands at

| Parameter | |
| :--- | :--- |
| `f` | the failure |
| **returns** | BUILD_ENVIRONMENT for an environment failure, BUILD_INTERNAL for an internal message, BUILD_USER otherwise |

### fold_fail

```mach
pub fun fold_fail(bo: *BuildOutcome, f: *mach.base.fail.Fail)
```

a reported or user failure is the user's; the severity never regresses

### merge

```mach
pub fun merge(agg: *BuildOutcome, unit: *BuildOutcome) err[std.allocator.Error]
```

capacity is reserved for all three transfers before any element moves, so
a refused reservation leaves both outcomes exactly as they were

