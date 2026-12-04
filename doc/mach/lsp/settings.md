[mach](../README.md) / [lsp](README.md) / **settings**

# mach.lsp.settings

what a client configures at `initialize` (#264)

The whole surface is three `initializationOptions` keys and the LSP trace
value; nothing changes after `initialize` except the trace level, which
`$/setTrace` moves. Each key has an environment variable behind it, and the
precedence is: option, then environment, then default.

  trace              "off" | "messages" | "bodies"    MACH_LSP_TRACE
  traceFile          path                             MACH_LSP_TRACE_FILE
  requestDeadlineMs  integer >= 1000                  MACH_LSP_REQUEST_DEADLINE_MS

The trace level has one more source, the LSP `initialize.trace` value, after
the environment: an editor's default `trace: "off"` does not silence a trace
the user turned on in the environment, and an explicit option does. With no
file named, the trace goes to stderr.

A key this server does not know, and a value it cannot use, is ignored with a
note in the trace, whether it came from an option or the environment.
`initialize` never fails because of configuration: a client that sends a
newer server's settings still gets a working one.

Both halves of the server read these: the supervisor owns the request
deadline, and the worker answers `initialize`. They resolve the same frame
with this module, so they cannot disagree about what it said. The worker is
the one that writes the notes.

Source: [`src/lsp/settings.mach`](../../../src/lsp/settings.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Settings`](#settings) | `rec` | the configuration one `initialize` carried |
| [`Effective`](#effective-1) | `rec` | what the server runs with, once options, environment and defaults are applied |

| On `Settings` | |
| :--- | :--- |
| [`parse`](#parse) | the configuration in an `initialize` request's params |
| [`dnit`](#dnit) | |
| [`effective`](#effective) | apply the environment and the defaults under what the client configured |

| On `Effective` | |
| :--- | :--- |
| [`effective_dnit`](#effective_dnit) | |

| Functions | |
| :--- | :--- |
| [`settle_trace`](#settle_trace) | apply the environment's trace settings when no `initialize` ever did, so what the trace kept for it is written or dropped |
| [`lsp_level`](#lsp_level) | the trace level a `$/setTrace` or `initialize.trace` value names: the LSP spelling, where `verbose` is what this server calls bodies |

| Constants | |
| :--- | :--- |
| [`TRACE_OFF`](#constants) | how much a trace records, as `trace` spells it |
| [`TRACE_MESSAGES`](#constants), [`TRACE_BODIES`](#constants) | |
| [`MIN_DEADLINE_MS`](#constants) | the smallest request deadline that may be configured, in milliseconds |
| [`DEFAULT_DEADLINE_MS`](#constants) | the request deadline when nothing configures one |
| [`FROM_OPTION`](#constants) | where an effective value came from, as the trace names it |
| [`FROM_ENV`](#constants), [`FROM_LSP`](#constants), [`FROM_DEFAULT`](#constants) | |

---

## Settings

```mach
pub rec Settings {
    trace:       opt[u8];
    lsp_trace:   opt[u8];
    trace_file:  str;
    deadline_ms: opt[i64];
}
```

the configuration one `initialize` carried

| Field | Type | |
| :--- | :--- | :--- |
| `trace` | `opt[u8]` | the `trace` option, when valid |
| `lsp_trace` | `opt[u8]` | the LSP `initialize.trace` value, when valid |
| `trace_file` | `str` | the `traceFile` option, owned, or nil |
| `deadline_ms` | `opt[i64]` | the `requestDeadlineMs` option, when valid |

### parse

```mach
pub fun parse(params: *json.value.Value, alloc: *Allocator, report: bool) Settings
```

the configuration in an `initialize` request's params

The notes about ignored keys and values are only worth writing once the trace
they go to is configured, which these very settings decide. So a caller parses
quietly, applies the result, and parses again with `report` to write them.

| Parameter | |
| :--- | :--- |
| `params` | the request's `params`, or nil |
| `alloc` | allocator for the owned trace file path |
| `report` | write a trace note for each ignored key or value |
| **returns** | the settings; release with `dnit` |

### dnit

```mach
pub fun dnit(s: *Settings, alloc: *Allocator)
```

### effective

```mach
pub fun effective(s: *Settings, alloc: *Allocator, report: bool) Effective
```

apply the environment and the defaults under what the client configured

| Parameter | |
| :--- | :--- |
| `s` | the parsed options, or nil when there were none |
| `alloc` | allocator for the owned file path |
| `report` | note each unusable environment value, and the result |
| **returns** | the effective settings; release with `effective_dnit` |

## Effective

```mach
pub rec Effective {
    level:       u8;
    file:        str;
    deadline_ms: i64;
}
```

what the server runs with, once options, environment and defaults are applied

| Field | Type | |
| :--- | :--- | :--- |
| `level` | `u8` | the trace level |
| `file` | `str` | the trace file, owned, or nil for stderr |
| `deadline_ms` | `i64` | the request deadline |

### effective_dnit

```mach
pub fun effective_dnit(e: *Effective, alloc: *Allocator)
```

## Functions

### settle_trace

```mach
pub fun settle_trace(alloc: *Allocator)
```

apply the environment's trace settings when no `initialize` ever did, so what
the trace kept for it is written or dropped

### lsp_level

```mach
pub fun lsp_level(v: *json.value.Value, alloc: *Allocator) opt[u8]
```

the trace level a `$/setTrace` or `initialize.trace` value names: the LSP
spelling, where `verbose` is what this server calls bodies

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TRACE_OFF` | `u8` | `trace.LEVEL_OFF` | how much a trace records, as `trace` spells it |
| `TRACE_MESSAGES` | `u8` | `trace.LEVEL_MESSAGES` |  |
| `TRACE_BODIES` | `u8` | `trace.LEVEL_BODIES` |  |
| `MIN_DEADLINE_MS` | `i64` | `1000` | the smallest request deadline that may be configured, in milliseconds |
| `DEFAULT_DEADLINE_MS` | `i64` | `120000` | the request deadline when nothing configures one |
| `FROM_OPTION` | `str` | `"option"` | where an effective value came from, as the trace names it |
| `FROM_ENV` | `str` | `"environment"` |  |
| `FROM_LSP` | `str` | `"initialize.trace"` |  |
| `FROM_DEFAULT` | `str` | `"default"` |  |

