# Editor support

`mach lsp` is the language server. It speaks the Language Server Protocol over stdin and stdout, and it is the compiler you installed, so it reads source and `mach.toml` exactly as `mach build` does.

## Starting it

```sh
mach lsp
```

An editor starts it with no arguments and no path: the client names its workspace in `initialize`. Point the editor's LSP client at `mach` with the argument `lsp`, for files ending in `.mach`.

What a load says about the project itself, such as a manifest it refuses, is published on the project's `mach.toml`. The server does that on its own, when the project loads and when the manifest changes on disk, so a client does not register `mach.toml` to see it. Registering `mach.toml` too is harmless. A document named `mach.toml` is the manifest and never Mach source: the server publishes nothing for its buffer and answers every request on it with `null`. The manifest is read from disk, so an edit to it counts once it is saved.

The server answers diagnostics, hover, definition, type definition, references, rename, document highlight, document and workspace symbols, folding and selection ranges, call hierarchy, semantic tokens, inlay hints, signature help, quick fixes, formatting and completion.

The process an editor starts is a supervisor. It runs the analysis in a second process, started as `mach lsp --worker`, so a fault in the analysis is a worker it replaces and reports rather than a server the editor loses. `--worker` is private: its name and behaviour may change in any release, and an editor never passes it.

## Configuration

The server reads its configuration once, from the `initialize` request. Each setting has an environment variable behind it, and the order is the `initializationOptions` key, then the environment variable, then the default.

| `initializationOptions` key | Environment | Value |
|---|---|---|
| `trace` | `MACH_LSP_TRACE` | `"off"`, `"messages"` or `"bodies"` |
| `traceFile` | `MACH_LSP_TRACE_FILE` | The file the trace is appended to |
| `requestDeadlineMs` | `MACH_LSP_REQUEST_DEADLINE_MS` | An integer of at least `1000` |
| `maxWorlds` | `MACH_LSP_MAX_WORLDS` | An integer of at least `0`, `2` by default |

```json
{ "initializationOptions": { "trace": "messages", "traceFile": "/home/me/mach-lsp.log" } }
```

- A relative `traceFile` is a path under the workspace root, the first of `workspaceFolders`, else `rootUri`. With neither, or when the path climbs out of the root, it is ignored. A relative `MACH_LSP_TRACE_FILE` is under the directory the server was started in.
- A key the server does not know, or a value it cannot use, is ignored and noted in the trace. Configuration never fails `initialize`.
- `workspace/didChangeConfiguration` is ignored.
- `requestDeadlineMs` bounds how long the worker may spend on one message while a request waits for it. Past it, every waiting request is answered `ServerCancelled` and the worker is replaced. Loading a project does not count against it. Once the editor closes the server's input, a worker that makes no progress for that long is ended, loading or not.
- `maxWorlds` bounds how many targets besides the selected one keep the project loaded at a time. The server loads one for an open file only that target checks, and for a field rename or reference list. A module that reads `$bin` is also checked under each other artifact that reaches it, for at most `maxWorlds` of them, taken in the same order every time, and the rest are not reported. With `0` it loads none, and refuses a field rename it would need one for.

## Tracing

The server speaks JSON-RPC on stdout, so it cannot log there. A trace is appended to `traceFile`, else `MACH_LSP_TRACE_FILE`, else written to stderr. With nothing configured the server logs nothing.

| Level | Effect |
|---|---|
| `off` | No trace |
| `messages` | One line per message, and the server's own notes |
| `bodies` | Also message bodies, truncated at 512 bytes each |

A message body is your source: every `didOpen` carries a whole file. `messages` records only what each message is, its direction, method, id, size and timing. Use `bodies` only when you need a message's contents.

`MACH_LSP_TRACE` takes `off`, `messages` or `bodies`, and any other non-empty value means `messages`, so `MACH_LSP_TRACE=1` works. The level at startup is the first given of the `trace` option, `MACH_LSP_TRACE`, and `initialize.trace`. After startup, `$/setTrace` moves it for the rest of the session.

## How a project is read

The server reads a project for one target and one profile, the ones `mach build .` selects when it is given no `-t` and no `-p`. It selects no artifact. Every artifact's entry is loaded, so a file is checked wherever an entry reaches it, and a project of several artifacts with no `default = true` among them loads as any other does.

`$bin` in a module is the artifact whose entry reaches it. A module several artifacts reach reads the one marked `default = true` when that one reaches it, else the first by name. The order of the tables in `mach.toml` never decides it. A module no entry reaches has no `$bin`, and reading it there is refused with `comptime.path_unavailable`.

## Limits

- The server needs a host that starts processes and threads. The WASI compiler has neither, so its `mach lsp` is refused with `process.spawn`.
- References and rename read every module some declared target loads or the editor has open, and every `$if` arm, whichever target takes it. A name is found by what introduced it, so an alias is renamed on its own and leaves what it stands for alone.
- A field belongs to the type it is read from, which only a check gives. Where the selected target leaves that open, the server loads the project for the others, up to `maxWorlds` of which stay loaded.
- A rename that cannot cover every use is refused, and the message says where: a file that does not parse, a module no declared target loads and the editor does not have open, a field read from a generic value, or a name that means different things under two targets. A name a dependency declares, the name of a module and a tag's case are refused too.
- A module only another target reaches, through an artifact the selected target does not build or an `$if` arm it does not take, is parsed and not checked further.
- The first semantic answer after opening a project waits for the whole project to load. Syntax-only features, and most requests after the first load, answer from the last snapshot while a rebuild runs. References, incoming calls, renames and quick fixes wait for the rebuild, since their answer must cover every edit.
