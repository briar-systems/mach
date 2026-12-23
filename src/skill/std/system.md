# std files, command line, environment, processes, time

## Filesystem and paths

A `Path` (`std.types.path`) is a UTF-8 `str`, so a literal passes as one.

| Task | Call (`fs:` is `std.filesystem`) | Error |
|---|---|---|
| open | `fs.open(p)`, `fs.create(p, mode)`, `fs.open_append(p, mode)` give a `stream.File` | `io_error.Error` |
| on a file | `std.io.stream`: `read`, `write`, `seek` (`SEEK_SET`, `SEEK_CUR`, `SEEK_END`), `sync`, `close(?f)`. Also `stream.STDIN`, `STDOUT`, `STDERR` | `io_error.Error` |
| one effect | `fs.remove_file`, `remove_dir`, `rename`, `create_dir`, `symlink`, `metadata`, `metadata_link` | `io_error.Error` |
| query | `fs.exists`, `is_file`, `is_dir` give `res[bool, io_error.Error]`, a missing path is `ok` false | `io_error.Error` |
| whole file | `fs.read_string(?a, p)`, `read_bytes(?a, p)`, `write_bytes(p, data, len, mode)`, `append_bytes` | `fs.FsError` |
| trees | `fs.read_dir(?a, p)`, `create_dir_all(?a, p, mode)`, `remove_all(?a, p)` | `fs.FsError` |
| atomic replace | `fs.replace_bytes_atomic(?a, p, data, len, 0o644, 0o755)` (file mode, directory mode) | `fs.FsError` |
| temporary | `fs.temp_create(?a, prefix)` gives a `TempFile{file, path}`, released by `fs.temp_close_and_remove(?tf)` | |

`FsError` names the step that refused: `io`, `alloc`, `read`, `write`, `removal`, `exhausted`, `published` (replaced, but the directory flush failed). Modes are octal `i32`. Each path call has a `_native` twin taking host units (UTF-16 on windows) for names that are not valid UTF-8. A `read_dir` entry is a tag: `name: str`, or `unspellable` for such a name.

`path.filename(p)` and `path.extension(p)` (no dot, nil if none) borrow from `p`, and `is_abs(p)` tests it. `join`, `parent`, `stem`, `clean`, `resolve` and `clone` give `res[Path, A.Error]`, freed with `str_free`.

```mach
use A: std.allocator;
use std.allocator.page;
use fs: std.filesystem;
use io_error: std.io.error;
use std.io.stream;
use std.collections.vector;
use std.collections.vector.Vector;
use std.print;
use std.runtime;
use std.text.string.str_free;
use std.types.error.err;
use std.types.option.opt;
use std.types.path;
use std.types.path.Path;
use std.types.result.res;
use std.types.size.usize;
use std.types.string.str;
use std.types.string.str_len;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }

    val dir_made: err[fs.FsError] = fs.create_dir_all(?a, "out/demo", 0o755);
    if (sel dir_made.err) { ret 2; }
    val joined: res[Path, A.Error] = path.join(?a, "out/demo", "note.txt");
    if (sel joined.err) { ret 3; }
    val p: Path = joined.ok;
    fin { str_free(?a, p); }

    val text:  str             = "one\ntwo\n";
    val wrote: err[fs.FsError] = fs.write_bytes(p, text, str_len(text), 0o644);
    if (sel wrote.err) { ret 4; }

    val opened: res[stream.File, io_error.Error] = fs.open(p);
    if (sel opened.err) {
        print.eprintlnf("open failed: {}", io_error.kind_name(opened.err.kind));
        ret 5;
    }
    var f: stream.File = opened.ok;
    fin { stream.close(?f); }
    # wrong: fin { stream.close(f); }   -> type.mismatch

    var listing: res[Vector[fs.Listed], fs.FsError] = fs.read_dir(?a, "out/demo");
    if (sel listing.err) { ret 6; }
    fin { fs.listed_dnit(?listing.ok); }
    var i: usize = 0;
    for (i < vector.length[fs.Listed](?listing.ok)) {
        val got: opt[*fs.Listed] = vector.get[fs.Listed](?listing.ok, i);
        if (sel got.some) {
            val e: *fs.Listed = got.some;
            if (sel e.name) { print.printlnf("entry {}", e.name); }
        }
        i = i + 1;
    }
    ret 0;
}
```

## Command line

`std_args.of(argc::usize, argv)` wraps main's arguments, `std_args.get(args, i)` gives `opt[str]`, index 0 the program name. To parse, declare `Flag` and `Command` values as data (module `val`s) and call `parse`. It allocates nothing, and a flag is identified by its address. It reads `--name value`, `--name=value`, `-n value`, clusters `-vv`, `--no-name` for `negatable`, and `--` ends flags. Your program declares its own `--help` and picks exit codes. `std.args.help.render(?line, ?w, width)` prints a help page from the same records.

| Query on `Parsed` | Gives |
|---|---|
| `given(p, f)`, `on(p, f)` | any occurrence. Last occurrence, false when negated |
| `value(p, f)`, `occurrences(p, f)` | last value or nil. Count |
| `values(p, f)` and `next_value` | every occurrence |
| `operand_count(p)`, `operand(p, n)` | operands, `opt[str]` |
| `rest(p)` | after `--` on a `passthrough` command |
| `walk(p)` and `step` | every event in order |
| `p.refusal`, `describe(p, ?w)` | why the line was refused, and its message |
| `p.command`, `p.depth` | which subcommand (listed in `commands`) matched |

## Environment

| Task | Call (`std.process.env`) |
|---|---|
| read, allocating | `env.value(?a, name)` gives `res[opt[OwnedString], EnvError]` |
| read into a buffer | `env.get(name, ?buf[0], cap)` gives `res[opt[usize], EnvError]`, the full length. `>= cap` means truncated |
| paths | `env.current_dir(?a)`, `env.executable_path(?a)` |
| user folders | `env.home_dir(?a)`, `config_dir`, `cache_dir`, `state_dir`, `runtime_dir`, failing with `env.DirError` |
| list | `env.environ(?a)` |

`EnvError` is `native: io_error.Error`, `alloc`, `changed`, `unavailable`. std cannot set a variable: give a child its own list.

```mach
use A: std.allocator;
use std.allocator.page;
use std_args: std.args;
use std.collections.slice.Slice;
use std.io.writer;
use std.print;
use std.process.env;
use std.runtime;
use std.text.parse;
use std.types.bool.bool;
use std.types.bool.false;
use std.types.bool.true;
use std.types.error.err;
use std.types.option.opt;
use std.types.result.res;
use std.types.size.usize;
use std.types.string.OwnedString;
use std.types.string.owned_dnit;
use std.types.string.str;

val VERBOSE: std_args.Flag = std_args.Flag{long: "verbose", short: 'v', value: nil, repeat: true, negatable: false, help: "say more"};
val COUNT:   std_args.Flag = std_args.Flag{long: "count", short: 'n', value: "n", repeat: false, negatable: false, help: "how many"};
val COLOR:   std_args.Flag = std_args.Flag{long: "color", short: 0, value: nil, repeat: false, negatable: true, help: "color output"};

val FLAGS_N: usize                   = 3;
val FLAGS:   [FLAGS_N]*std_args.Flag = [FLAGS_N]*std_args.Flag{?VERBOSE, ?COUNT, ?COLOR};

val ROOT: std_args.Command = std_args.Command{
    name: "demo", aliases: Slice[str]{data: nil, size: 0}, help: "a demo", usage: "<file>...",
    flags: Slice[*std_args.Flag]{data: ?FLAGS[0], size: FLAGS_N},
    commands: Slice[*std_args.Command]{data: nil, size: 0},
    operand_min: 1, operand_max: std_args.OPERANDS_ANY, passthrough: false,
};

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var line: std_args.Parsed = std_args.parse(?ROOT, std_args.of(argc::usize, argv));
    if (sel line.refusal.some) {
        var mem:       writer.Memory;
        var buf:       [256]u8;
        var w:         writer.Writer           = writer.memory(?mem, ?buf[0], 256);
        val described: err[writer.WriteError] = std_args.describe(?line, ?w);
        print.eprintln(writer.memory_text(?mem));
        # prints: unknown flag '--bogus' for 'demo'
        ret 2;
    }
    var n: i64 = 1;
    if (std_args.given(?line, ?COUNT)) {
        val parsed: res[i64, parse.ParseError] = parse.parse_i64_exact(std_args.value(?line, ?COUNT), 10);
        if (sel parsed.err) { print.eprintln("--count wants an integer"); ret 2; }
        n = parsed.ok;
    }
    val loud:  usize = std_args.occurrences(?line, ?VERBOSE);
    val color: bool  = std_args.on(?line, ?COLOR);
    print.printlnf("n {} verbose {} color {}", n, loud, color);
    # demo -vv -n 5 --no-color a b prints: n 5 verbose 2 color 0
    var i: usize = 0;
    for (i < std_args.operand_count(?line)) {
        val op: opt[str] = std_args.operand(?line, i);
        if (sel op.some) { print.printlnf("operand {}", op.some); }
        i = i + 1;
    }

    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }
    val home: res[opt[OwnedString], env.EnvError] = env.value(?a, "HOME");
    if (sel home.err) { ret 3; }
    if (sel home.ok.some) {
        var h: OwnedString = home.ok.some;
        fin { owned_dnit(?h); }
        print.printlnf("HOME {} ({} bytes)", h.data, h.len);
    }
    ret 0;
}
```

## Processes

- **No PATH search.** `run`, `output` and `spawn` take a path. Resolve a bare name with `exec.resolve(?a, name)` first.
- `argv` is a nil-terminated `[N]*u8` passed as `?argv[0]`, its first entry the program name.
- The environment is `os.Environment.inherit{}` or `os.Environment.given{envp}` (`use system_os: std.system.os;`). A zeroed one is refused.
- An `exec.Error` may still own an unreaped child (`exec.retained(e)`, pid 0 for none): wait for it or terminate it.

| Call (`std.process.exec`) | Gives |
|---|---|
| `exec.run(path, argv, envp)` | `res[exec.ExitStatus, exec.Error]` once the child exits |
| `exec.run_shell(cmd, cwd, envp)` | the same through the host shell, `cwd` nil to inherit |
| `exec.output(?a, path, argv, envp)` | `res[exec.Output, exec.Error]`: `.status` and `.bytes`, stdout only |
| `exec.spawn`, `spawn_in`, `spawn_redirected`, `spawn_grouped` | `res[exec.Child, exec.Error]` |
| `exec.spawn_with_options(path, argv, envp, opts)` | `opts` from `exec.spawn_options()`: `cwd`, `stdin`, `stdout`, `stderr` handles, `grouped`, `detached`, `foreground` |
| `exec.wait(child)`, `try_wait`, `terminate_child` | reap, poll, signal |
| `exec.wait_within(child, ?scope)` | wait bounded by a `std.sync.cancel` scope, terminating the group when it ends |
| status | `exec.exited(s)`, `exec.code(s)`, `exec.signaled(s)`, `exec.signal(s)` |
| end this process | return from `main`, or `exec.exit(code)` |

## Time

`time.now()` is wall-clock `Time{sec, nsec}` for timestamps and dates. `time.instant()` is monotonic `Instant` for measuring and every deadline, and the two do not convert. Both return a `res`. `Duration` is `i64` nanoseconds built from `duration.NANOSECOND`, `MICROSECOND`, `MILLISECOND`, `SECOND`, `MINUTE`, `HOUR`, with plain operators.

| Task | Call |
|---|---|
| measure | `time.elapsed(start)` gives `time.Elapsed` (`res[Duration, io_error.Error]`) |
| deadline | `time.instant_add(i, d)`, `time.remaining(deadline)` (negative once passed) |
| unix time | `time.time_unix_sec(t)`, `time_unix_msec`, `time.unix(sec, nsec)` |
| render a duration | `duration.format_duration(d, ?buf[0], cap)` gives a `str` in `buf` such as `2ms`, nil if too small (24 always fits) |
| convert | `duration.duration_msec(d)`, `duration_sec(d)` |
| calendar | `std.chrono.date`: `date_from_time(t)`, `datetime_from_time(t)` (UTC), `datetime_with_offset`, `days_in_month`, `is_leap_year` |
| RFC 3339 | `std.chrono.format`: `rfc3339(dt, fraction, ?buf[0], len)`, `read_rfc3339(s, len)` |
| sleep | `system_os.sleep(nsec)` |

```mach
use A: std.allocator;
use std.allocator.page;
use std.chrono.duration;
use std.chrono.time;
use std.collections.vector;
use std.print;
use std.process.exec;
use std.runtime;
use system_os: std.system.os;
use std.text.string.str_free;
use std.types.error.err;
use std.types.result.res;
use std.types.string.str;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }

    val found: res[str, exec.Error] = exec.resolve(?a, "echo");
    if (sel found.err) { print.eprintln(exec.message(found.err)); ret 2; }
    fin { str_free(?a, found.ok); }

    val started: time.InstantClock = time.instant();
    if (sel started.err) { ret 3; }

    var args: [3]*u8                       = [3]*u8{"echo", "hello", nil};
    val ran:  res[exec.Output, exec.Error] = exec.output(?a, found.ok, ?args[0], system_os.Environment.inherit{});
    if (sel ran.err) { print.eprintln(exec.message(ran.err)); ret 4; }
    var out: exec.Output = ran.ok;
    fin { vector.dnit[u8](?out.bytes); }
    print.printlnf("code {} bytes {}", exec.code(out.status), vector.length[u8](?out.bytes));
    # prints: code 0 bytes 6

    val took: time.Elapsed = time.elapsed(started.ok);
    if (sel took.err) { ret 5; }
    var buf: [24]u8;
    print.printlnf("took {} (over 1s: {})", duration.format_duration(took.ok, ?buf[0], 24), took.ok > duration.SECOND);
    ret 0;
}
```
