#!/usr/bin/env python3
# the compiler's test corpus: every file under run/, gpu/ and reactor/ builds for every target
# that takes it and exits 0 where the host can run it, every file under refuse/ is refused with
# the diagnostic it names, a manifest among them (a `mach.toml` whose header names it, checked
# as a project manifest is and refused with exit 1), every artifact holds to its target's rules, every project under
# project/ runs its steps on the host, and every project manifest of the tree (its own, each
# package's under dep/ and any under test/) loads. every error kind the compiler has is named by a
# refuse/ file or by a project step asserting `error[<kind>]`, or is listed in uncovered_kinds, which
# only shrinks: a kind that gains a case leaves it. every target file has an -optimized one beside
# it, or a line in target/unoptimized saying why not.
#
#   test/run.py [--mach <path>] [--mink <path>] [--std <dir>] [--root <dir>] [--wasi-mach <path>] [--jobs <n>] [--kinds] [--native | --foreign] [--digests <file>] [--write-digests <file>] [--debug-parity] [--clean] [filter...]
#
# a filter is a substring of a file's path or a target's name. build output goes to test/out.
# a target file's rules hold of the blocks of `mink dump`: `has` some block holds every part,
# `lacks` none does, `each` every block holding the first part holds the rest, and
# `inside <parts> | <parts>` every block holding the first parts lies within the addresses of a
# block holding the second. a part `Key: %n` holds of a line whose key is Key and whose value
# is a multiple of n, as a symbol's address aligned to n. a block's addresses are a section's or a segment's, a PE section's
# from the image base, or a PE function table entry's, from its start to its end.
# a `# targets:` line in a file's header names the targets that take it: a refuse/ file is
# tried on the host alone without one, and a run/, gpu/ or reactor/ file on every target taking its kind.
# a `# flags:` line adds its words to the file's build after the target's, as `--set simd=require`.
# an `# errors:` line in a refuse/ file's header is how many errors the build reports, as `1` for a
# mistake that must be reported once. an `# at:` line is the `line:column` its first error stands at,
# and a `# says:` line text that error's message holds, as the names a refusal must give.
# a `# has:`, `# lacks:` or `# inside:` line is a rule of a target file's kind on the file's own
# artifact, on every target that builds it, as a code shape that only one file's program has.
# a path a `# flags:` line names, from test/, is an input the build links, such as a foreign
# object checked in beside the file with the script that writes it (run/link/coff_unwind.*).
# a directory under project/ is a project and its `steps` file, one command a line, run in order
# in one fresh work directory under test/out: `<exit> <subcommand> [args...]`, with `| <text>`
# after it when a line of the command's output must hold that text, `|! <text>` when no line may,
# and `#` for a comment. a step led by `@<tool>` runs only where the tool is installed, so a project
# can build with a tool a host lacks, and one led by `@<system>` only on that host, as
# `@windows-x86_64 0 run . --target win`, so it can run a program built for one system. `,` joins
# several. a step `has <file> | <parts>`, `lacks` or `each` holds a target file's
# rule of that kind of the `mink dump` of a file the steps before it built, as
# `has out/obj/main.o | Name: .rodata ; AddressAlignment: %4`. a step `copy <from> | <to>` copies a
# file of the copy over another, so the steps after it build an edited project. a step
# `text <file> | <regex>` finds the regular expression in a text file the steps before it wrote, any
# character of it matched by `.`, as `text out/ir/a.mirl | (s\d+).* in \1;`. a step
# `same <file> | <file>` holds two files the steps before it wrote to the same bytes. its
# std is copied in as `dep/std`, as `mach dep pull` realizes a path dependency. `{work}` in a step's
# words or in a manifest of the copy is the copy's absolute path, and `file://{work}` its file URL,
# `file:///D:/a/b` for `D:\a\b` on windows, and each `<name>.bundle` in the copy is cloned to a
# bare repository `<name>.git` beside it, so a `git` source can be a `file://` URL. output is
# matched with the copy's file URL spelled `file://{work}` again, so the checkout name cannot
# satisfy a match. `{sep}` in a step's text is the host's path separator.
# a `# reports:` line lists, `;` apart, lines the build's report of its optimisation passes
# (`mach build --passes`) must hold on the host's optimised target, as `vectorise main.copy_u32 1`,
# so a pass that stops firing on the file shows.
# a `# traps: <what>` line says the program trips a run-time check, so where the build's checks
# are on its run must end by the trap: SIGILL, or the exit a `local` tool reports a trap with
# (`TOOL_TRAP`). where they are off it exits 0 as every run does. the checks are
# on where the target's and the file's flags say `--checks`, and otherwise where they say neither
# `--no-checks` nor `-O`, as a profile that states no `checks` key has them.
# each artifact of a target the host cannot run runs under the tool its target file names on a
# `local` line (an emulator, or a validator for a module) wherever that tool is installed.
# --native takes only the targets the host runs itself, with the projects, the manifests and the
# refusals no target line aims. --foreign takes every other target and nothing else, so the two
# together are the whole corpus. a run or a project step whose tool is absent is skipped and
# counted on its target's line or under the projects and in the summary, never reported as passing. a
# target whose file names no tool has no runner, and its line says so.
# a file builds in the work directory its worker keeps for the target and the file's flags, under one name
# there, so the compiler's object cache serves std to every file after the first. --clean gives each build
# an empty one of its own, so nothing the cache holds has a part in the run.
# --write-digests writes the digest of the object the compiler builds of wasi/entry.mach with each
# target file's flags. --digests holds the compiler to such a file, and the compiler --wasi-mach names
# with it: one built for wasi-wasm32, as the release ships it, run under wasmtime. an object depends on
# its source and target alone, so one that differs shows a fault of the compiler on this host, as one
# reading static tables laid out for another. the wasi builds are skipped where wasmtime is absent.
# --debug-parity does none of the above. it builds each file of the optimized targets with and without
# --debug and fails where the two listings hold other code, naming each function that differs, since
# debug information must describe the code and never change it. a target that writes no listing is
# passed over, and its line says so. nothing runs it but a person whose change touches the optimizer,
# the backend or debug information.
# exit 0: nothing failed and nothing was skipped. exit 1: something failed. exit 77: nothing
# failed and some run, step or wasi compiler build was skipped.
import argparse, concurrent.futures, hashlib, json, os, pathlib, re, shutil, signal, subprocess, sys, threading

if os.name == 'posix':
    import resource

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# the error kinds no case names yet
UNCOVERED = 'uncovered_kinds'


def header(path):
    # the leading `# key: value` comment lines of a test file
    out = {}
    for line in open(path, encoding='utf-8-sig'):
        m = re.match(r'#\s*([a-z]+):\s*(.*\S)\s*$', line)
        if not m:
            break
        out[m.group(1)] = m.group(2)
    return out


def parts(text):
    return [p.strip() for p in text.split(';')]


def inside_rule(path, n, rest):
    # the parts of an `inside <parts> | <parts>` rule
    inner, bar, outer = rest.partition('|')
    if not bar:
        sys.exit(f'{path}:{n}: `inside` needs `<parts> | <parts>`')
    return parts(inner), parts(outer)


def file_rules(path):
    # the `# has:`, `# lacks:` and `# inside:` rules of a file's header
    h = header(path)
    rules = [(verb, parts(h[verb]), 0) for verb in ('has', 'lacks') if verb in h]
    if 'inside' in h:
        rules.append(('inside', inside_rule(path, 0, h['inside']), 0))
    return rules


def aimed(path, target, default):
    # whether the `# targets:` line of a file's header, or the default without one, names a target
    return target in header(path).get('targets', default).replace(',', ' ').split()


def corpus(kind):
    found = []
    for d, _, fs in os.walk(os.path.join(HERE, kind)):
        found += [os.path.join(d, f) for f in fs if f.endswith('.mach')]
    return sorted(found)


class Target:
    # one file of test/target: the flags that build for it, the corpus it takes, its rules
    def __init__(self, path):
        self.name = os.path.basename(path)[:-len('.target')]
        self.flags, self.takes, self.rules, self.local = [], 'run', [], []
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            verb, _, rest = line.partition(' ')
            rest = rest.strip()
            if verb == 'flags':
                self.flags = rest.split()
            elif verb == 'takes':
                self.takes = rest
            elif verb == 'local':
                self.local = rest.split()
            elif verb in ('has', 'lacks', 'each'):
                self.rules.append((verb, parts(rest), n))
            elif verb == 'inside':
                self.rules.append((verb, inside_rule(path, n, rest), n))
            else:
                sys.exit(f'{path}:{n}: unknown line `{verb}`')
        if '--target' not in self.flags:
            sys.exit(f'{path}: no `flags --target ...` line')
        self.system = self.flags[self.flags.index('--target') + 1]


def blocks(dump):
    # the field lines of each block of a `mink dump`, innermost blocks apart
    stack, done = [[]], []
    for line in dump.splitlines():
        s = line.strip()
        # a block opens on `{` or `[`, which a flag list follows with its value: `Flags [ (0x22)`
        if s.endswith(('{', '[')) or re.search(r'[{\[] \(0x[0-9a-f]+\)$', s):
            stack.append([])
        elif s in ('}', ']'):
            done.append(stack.pop())
        elif s:
            stack[-1].append(s)
    return done + stack


def field(part, line):
    # `Key: a b` holds of a line whose key is Key and whose value has the words a and b,
    # `Key: %n` of one whose value is a multiple of n, and `Key` alone of a line whose key or
    # flag name is Key
    key, sep, words = part.partition(': ')
    if not sep:
        return re.split('[: ]', line, maxsplit=1)[0] == part
    lkey, lsep, lwords = line.partition(': ')
    if not lsep or lkey != key:
        return False
    if words.startswith('%'):
        value = lwords.split()[0] if lwords.split() else ''
        return re.fullmatch(r'(0x[0-9a-fA-F]+|[0-9]+)', value) is not None and int(value, 0) % int(words[1:], 0) == 0
    return set(words.split()) <= set(lwords.split())


def holds(block, parts):
    return all(any(field(p, line) for line in block) for p in parts)


def span(block, base):
    # the addresses a section (Address, Size), a segment (VirtualAddress, MemSize), a PE section
    # (VirtualAddress, VirtualSize from the image base) or a PE function table entry (StartAddress,
    # EndAddress) occupies, or None
    got = {}
    for line in block:
        key, sep, value = line.partition(': ')
        if sep and key in ('Address', 'Size', 'VirtualAddress', 'MemSize', 'VirtualSize', 'StartAddress', 'EndAddress'):
            got[key] = int(value.split()[0], 0)
    for at, size in (('Address', 'Size'), ('VirtualAddress', 'MemSize')):
        if at in got and size in got:
            return got[at], got[at] + got[size]
    if 'StartAddress' in got and 'EndAddress' in got:
        return got['StartAddress'], got['EndAddress']
    if base is not None and 'VirtualAddress' in got and 'VirtualSize' in got:
        return base + got['VirtualAddress'], base + got['VirtualAddress'] + got['VirtualSize']
    return None


def judge(rules, dump):
    # the rules a dump breaks, each as text
    bs, broken = blocks(dump), []
    # a PE image's sections state their addresses from its base
    m = re.search(r'^\s*ImageBase: (0x[0-9a-fA-F]+)', dump, re.M)
    base = int(m.group(1), 16) if m else None
    for verb, parts, n in rules:
        if verb == 'inside':
            # every block holding the inner parts lies within the addresses of a block holding the outer ones
            inner, outer = parts
            said = ' ; '.join(inner) + ' | ' + ' ; '.join(outer)
            spans = [span(b, base) for b in bs if holds(b, outer)]
            for b in bs:
                mine = span(b, base) if holds(b, inner) else None
                if mine and not any(o and o[0] <= mine[0] and mine[1] <= o[1] for o in spans):
                    broken.append(f'line {n}: inside {said}')
                    break
            continue
        said = ' ; '.join(parts)
        if verb == 'has' and not any(holds(b, parts) for b in bs):
            broken.append(f'line {n}: has {said}')
        if verb == 'lacks' and any(holds(b, parts) for b in bs):
            broken.append(f'line {n}: lacks {said}')
        if verb == 'each' and any(holds(b, parts[:1]) and not holds(b, parts[1:]) for b in bs):
            broken.append(f'line {n}: each {said}')
    return broken


def errors(text):
    # the code, the message and the `line:column`, None without one, of each error record of a build's
    # NDJSON diagnostics, in order
    out = []
    for line in text.splitlines():
        if line.startswith('{'):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get('record') == 'diagnostic' and r.get('severity') == 'error':
                at = r.get('primary')
                out.append((r.get('code', '?'), r.get('message', ''), f'{at["line"]}:{at["column"]}' if at else None))
    return out


def manifests():
    # every mach.toml of the tree: the root's, and each under dep/ and test/, never one in a build's
    # output or in a package's own copy of its dependencies
    found = [os.path.join(ROOT, 'mach.toml')] if os.path.isfile(os.path.join(ROOT, 'mach.toml')) else []
    for top in ('dep', 'test'):
        for d, subdirs, fs in os.walk(os.path.join(ROOT, top)):
            subdirs[:] = sorted(s for s in subdirs if s not in ('out', 'dep') and os.path.join(d, s) != os.path.join(HERE, 'refuse'))
            if 'mach.toml' in fs:
                found.append(os.path.join(d, 'mach.toml'))
    return found


def manifest_check(cfg, path):
    # a manifest's check: its exit code and its error records. no artifact is named `=`, so a check
    # that selects it stops at the selection, after the whole manifest is accepted and before any
    # dependency is read
    rel = os.path.relpath(path, ROOT)
    p = subprocess.run([cfg.mach, 'check', os.path.dirname(rel) or '.', '--artifact', '=', '--report', 'json'],
                       capture_output=True, text=True, errors='replace', cwd=ROOT)
    return rel, p.returncode, errors(p.stdout + p.stderr)


def manifest_loads(cfg, path):
    # why a manifest does not load, or None
    rel, rc, errs = manifest_check(cfg, path)
    if errs and errs[0][0] == 'selection.unknown':
        return None
    why = f'{errs[0][0]}: {errs[0][1]}' if errs else f'exit {rc} and no diagnostic'
    return f'{rel} does not load: ' + ' '.join(why.split())


def manifest_refused(cfg, path, kind):
    # why a refuse/ manifest is not refused with its kind and exit 1, or None
    rel, rc, errs = manifest_check(cfg, path)
    if errs and errs[0][0] == kind and rc == 1:
        return None
    got = f'{errs[0][0]} ({errs[0][1]})' if errs else 'no diagnostic'
    return f'{rel} exits {rc} with {got}, and must be refused with {kind} and exit 1'


def checks_on(flags):
    # whether a build with `flags` emits the run-time checks: the lever where it is given, and
    # otherwise exactly where it does not optimise
    if '--checks' in flags:
        return True
    if '--no-checks' in flags:
        return False
    return '-O' not in flags and '--optimize' not in flags


def fail(rel, target, what):
    # one line per failure: the file, the target, what went wrong
    return f'{rel} [{target.name}] ' + ' '.join(str(what).split())


# how a trap ends a run, as its return code, by the tool's name: wasmtime exits 128 + SIGABRT. under
# every other tool (qemu raises the guest's signal) the trap instruction ends the run by SIGILL
TOOL_TRAP = {'wasmtime': 134}

# how a trap ends a native run: a windows host reports STATUS_ILLEGAL_INSTRUCTION whole, every
# other host the trap instruction's SIGILL
NATIVE_TRAP = 0xC000001D if os.name == 'nt' else -signal.SIGILL


def trap_code(runner):
    # the return code a trap of a run through `runner` ends with
    if runner:
        return TOOL_TRAP.get(os.path.basename(runner[0]), -signal.SIGILL)
    return NATIVE_TRAP


def execute(argv, timeout, trap=None, code=None):
    # how a run ended, as text, or None when it ended as it must: exited 0, or with `trap`
    # naming the check it trips, by the trap's return code `code`
    try:
        p = subprocess.run(argv, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return f'ran and did not exit in {timeout}s'
    if trap is not None:
        if p.returncode == code:
            return None
        return f'ran and ended with {p.returncode}, not the trap ({code}) it must take on {trap}'
    if p.returncode < 0:
        return f'ran and died of {signal.Signals(-p.returncode).name}'
    if p.returncode != 0:
        return f'ran and exited {p.returncode}'
    return None


# a build that runs longer than this has hung, and fails its file rather than the whole run
BUILD_TIMEOUT = 300


def command(cfg, path, target, work, *extra):
    # the words that build a corpus file for a target into a work directory. an entry build names its
    # entry by a relative path inside the directory it runs in
    return entry_command(cfg, path, os.path.relpath(path, HERE), target, work, *extra)


def entry_command(cfg, path, entry, target, work, *extra):
    # the words that build `entry`, a corpus file or the copy of one, with the flags the file states
    return [cfg.mach, 'build', entry, '--source', 'std=' + cfg.std, *target.flags,
            *header(path).get('flags', '').split(), '--threads', '1', '-w', work, *extra]


# what each worker of the pool is called, which names the work directories it keeps
WORKER = threading.local()
WORKERS = iter(range(1 << 30))


def kept_by_worker(path, target):
    # the directory this worker keeps for the builds of a target with a file's flags. no two builds run in
    # one at once, and builds of other flags share no object, so they get another
    if not hasattr(WORKER, 'name'):
        WORKER.name = f'w{next(WORKERS)}'
    flags = header(path).get('flags', '')
    kind = hashlib.sha256(flags.encode()).hexdigest()[:8] if flags else 'plain'
    return os.path.join('out', 'kept', WORKER.name, target.name, kind)


def staged(path, kept):
    # a corpus file copied under the one name every build in `kept` gives its entry, as the cache keys a
    # module by the program it is built for. None for a file that builds from its own place, as it embeds a
    # file beside it or states a symbol of its own module by name
    with open(path, 'rb') as f:
        text = f.read()
    own = '"' + os.path.basename(path)[:-len('.mach')] + '.'
    if b'#[embed(' in text or own.encode() in text:
        return None
    entry = os.path.join(kept, 'src', 'case.mach')
    os.makedirs(os.path.join(HERE, kept, 'src'), exist_ok=True)
    with open(os.path.join(HERE, entry), 'wb') as f:
        f.write(text)
    return entry


def built_by(cfg, path, target, suffix, *extra):
    # one clean build of a corpus file: its process, None where it hung, and its artifact. files build side
    # by side, so each takes one thread and a work directory of its own, removed after it
    rel = os.path.relpath(path, HERE)
    name = rel[:-len('.mach')].replace(os.sep, '-') + suffix
    # the work directory and the artifact are named inside the directory the build runs in
    out, work = os.path.join('out', 'bin', target.name, name), os.path.join('out', 'work', target.name, name)
    os.makedirs(os.path.join(HERE, os.path.dirname(out)), exist_ok=True)
    p = timed(command(cfg, path, target, work, '-o', out, *extra))
    shutil.rmtree(os.path.join(HERE, work), ignore_errors=True)
    return p, os.path.join(HERE, out)


def timed(cmd):
    # a build run in test/, its process, or None where it hung
    try:
        return subprocess.run(cmd, capture_output=True, text=True, errors='replace', cwd=HERE, timeout=BUILD_TIMEOUT)
    except subprocess.TimeoutExpired:
        return None


def build(cfg, path, target):
    # a corpus file built for a target: its exit code, its error records and its artifact
    kept = kept_by_worker(path, target)
    entry = None if cfg.clean else staged(path, kept)
    if entry is None:
        p, out = built_by(cfg, path, target, '', '--report', 'json')
    else:
        name = os.path.relpath(path, HERE)[:-len('.mach')].replace(os.sep, '-')
        made = os.path.join('out', 'bin', target.name, name)
        os.makedirs(os.path.join(HERE, os.path.dirname(made)), exist_ok=True)
        p = timed(entry_command(cfg, path, entry, target, os.path.join(kept, 'work'), '-o', made, '--report', 'json'))
        out = os.path.join(HERE, made)
    if p is None:
        return None, [('timeout', f'the build did not finish in {BUILD_TIMEOUT}s', None)], out
    return p.returncode, errors(p.stdout + p.stderr), out


# the file whose object every host's compiler must build alike for each target
ENTRY = os.path.join('wasi', 'entry.mach')


def digest(compiler, host, target):
    # the digest of the object a compiler, named for `host`, builds of the entry for a target, or None,
    # and why it built none. the cache's stamp names the compiler and debug information the directory,
    # so the object holds neither
    work = os.path.join('out', 'entry', host, target.name)
    shutil.rmtree(os.path.join(HERE, work), ignore_errors=True)
    cmd = [*compiler, 'build', ENTRY.replace(os.sep, '/'), *target.flags, '--emit', 'obj', '--no-cache', '--no-debug',
           '-w', work.replace(os.sep, '/'), '--report', 'json']
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, errors='replace', cwd=HERE, timeout=BUILD_TIMEOUT)
    except subprocess.TimeoutExpired:
        return None, fail(ENTRY, target, f'the {host} compiler did not build it in {BUILD_TIMEOUT}s')
    if p.returncode != 0:
        errs = errors(p.stdout + p.stderr)
        why = f'{errs[0][0]}: {errs[0][1]}' if errs else f'exit {p.returncode} and no diagnostic: ' + ' '.join((p.stderr or p.stdout).split()[-40:])
        return None, fail(ENTRY, target, f'the {host} compiler does not build it: {why}')
    held = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(HERE, work)) for f in fs if f.endswith('.o')]
    if len(held) != 1:
        return None, fail(ENTRY, target, f'the {host} compiler wrote {len(held)} objects, not 1')
    with open(held[0], 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest(), None


def agrees(compiler, host, target, want):
    # why the object a compiler builds of the entry is not the one the digests hold, or None
    got, why = digest(compiler, host, target)
    if why or want is None:
        return why
    if target.name not in want:
        return fail(ENTRY, target, 'the digests hold no such target')
    return None if got == want[target.name] else fail(ENTRY, target, f'the {host} compiler builds another object than the digests hold')


def reports(cfg, path, target, host):
    # the `# reports:` lines of a file's header its build on the host's optimised target does not
    # report, as failures; nothing on any other target or for a file with no such line
    want = [r.strip() for r in header(path).get('reports', '').split(';') if r.strip()]
    if not want or target.name != host + '-optimized':
        return []
    rel = os.path.relpath(path, HERE)
    p, _ = built_by(cfg, path, target, '-reports', '--passes')
    if p is None:
        return [fail(rel, target, f'does not build with --passes in {BUILD_TIMEOUT}s')]
    if p.returncode != 0:
        return [fail(rel, target, f'does not build with --passes: exit {p.returncode}')]
    # a host names a file with its own separator
    got = {line.strip().replace(os.sep, '/') for line in p.stdout.splitlines()}
    return [fail(rel, target, f'its pass report lacks `{w}`') for w in want if w not in got]


# a label the compiler numbers as it writes a listing, so its number says nothing
LOCAL = re.compile(r'(?<![\w.$])\.?L[A-Za-z_]+\d+\b')


def code_of(listing):
    # what each symbol of a listing holds, apart from debug information: its lines without the
    # directives that give a source place, and with the labels something refers to numbered in the
    # order they are met, so a branch to another place still differs
    lines = [line.strip() for line in listing.splitlines()]
    lines = [line for line in lines if line and line.split()[0] not in ('.file', '.loc')]
    used = {name for line in lines if not line.endswith(':') for name in LOCAL.findall(line)}
    held, symbol, numbers = {}, '', {}
    for line in lines:
        if line.endswith(':'):
            label = line[:-1]
            if not LOCAL.fullmatch(label):
                symbol, numbers = label, {}
            elif label not in used:
                continue
        held.setdefault(symbol, []).append(LOCAL.sub(lambda m: 'L%d' % numbers.setdefault(m.group(), len(numbers)), line))
    return held


def listed(cfg, path, target, debug):
    # what each symbol of each module of a file's build holds, by module and symbol, or None and why
    # there is none, which is `` for a target that writes no listing
    rel = os.path.relpath(path, HERE)
    work = os.path.join('out', 'parity', target.name, rel[:-len('.mach')].replace(os.sep, '-') + debug)
    try:
        p = subprocess.run(command(cfg, path, target, work, '--emit', 'asm', debug, '--report', 'json'), capture_output=True, text=True,
                           errors='replace', cwd=HERE, timeout=BUILD_TIMEOUT)
        errs = errors(p.stdout + p.stderr)
        if errs and errs[0][0] == 'cli.flag_inapplicable':
            return None, ''
        if p.returncode != 0:
            return None, f'does not build with {debug}: ' + (f'{errs[0][0]}: {errs[0][1]}' if errs else f'exit {p.returncode}')
        top = os.path.join(HERE, work, 'asm')
        held = {}
        for f in sorted(pathlib.Path(top).rglob('*.masc')):
            # under a directory of the artifact's name, which each file's build has its own of
            module = pathlib.Path(*f.relative_to(top).parts[1:]).as_posix()
            held.update({(module, symbol): code for symbol, code in code_of(f.read_text(encoding='utf-8', errors='replace')).items()})
        return (held, None) if held else (None, f'writes no listing with {debug}')
    except subprocess.TimeoutExpired:
        return None, f'does not build with {debug} in {BUILD_TIMEOUT}s'
    finally:
        shutil.rmtree(os.path.join(HERE, work), ignore_errors=True)


def parity(cfg, target, path):
    # the symbols of a file's build that --debug changes, and why it could not be compared, or None
    plain, why = listed(cfg, path, target, '--no-debug')
    if plain is None:
        return [], why
    debug, why = listed(cfg, path, target, '--debug')
    if debug is None:
        return [], why
    return sorted(s for s in plain.keys() | debug.keys() if plain.get(s) != debug.get(s)), None


def debug_parity(cfg, work):
    # compares every file of the work, and returns what failed. most files build the same std, so a
    # symbol that differs is named once for each target, with the first file that shows it
    fails, jobs = [], {}
    with concurrent.futures.ThreadPoolExecutor(cfg.jobs) as pool:
        for t, p in work:
            jobs.setdefault(t, []).append((p, pool.submit(parity, cfg, t, p)))
        for t, files in jobs.items():
            changed, broke, compared = {}, [], 0
            for p, job in files:
                symbols, why = job.result()
                if why:
                    broke.append(fail(os.path.relpath(p, HERE), t, why))
                compared += why is None
                for s in symbols:
                    changed.setdefault(s, p)
            broke += [fail(os.path.relpath(p, HERE), t, f'--debug changes the code of {symbol or "no symbol"} in {module}')
                      for (module, symbol), p in changed.items()]
            fails += broke
            print(f'{t.name}: ' + (f'{compared} compared, {len(broke)} failed' if compared or broke else 'no listing'), flush=True)
    return fails


def ended(fails):
    # prints the failures of a run, and exits 1 where there are any
    for f in fails:
        print('FAIL ' + f)
    if fails:
        print(f'{len(fails)} failed')
        sys.exit(1)


def native(target, host):
    # whether the host runs a target's programs itself
    return target.system == host and target.takes == 'run'


def runner_of(target, host):
    # what runs a target's programs, [] for the host itself, or None and why nothing does
    if native(target, host):
        return [], None
    if not target.local:
        return None, 'no runner'
    if not shutil.which(target.local[0]):
        return None, f'{target.local[0]} is not on the path'
    return target.local, None


def one_file(cfg, target, path, host, runner):
    # a file built for a target, run where `runner` runs it, inspected: whether it built, and its failures
    rel = os.path.relpath(path, HERE)
    rc, errs, out = build(cfg, path, target)
    if rc != 0 or not os.path.isfile(out):
        why = f'{errs[0][0]}: {errs[0][1]}' if errs else f'exit {rc} and no diagnostic'
        return False, [fail(rel, target, f'does not build: {why}')]
    fails = reports(cfg, path, target, host)
    if runner is not None:
        trap = header(path).get('traps') if checks_on(target.flags + header(path).get('flags', '').split()) else None
        why = execute(runner + [out], 20 if not runner else 60, trap, trap_code(runner))
        if why:
            fails.append(fail(rel, target, why))
    own = file_rules(path)
    if target.rules or own:
        d = subprocess.run([cfg.mink, 'dump', out], capture_output=True, text=True, errors='replace')
        if d.returncode != 0:
            fails.append(fail(rel, target, 'mink cannot read the artifact'))
        for b in judge(target.rules, d.stdout):
            fails.append(fail(rel, target, f'breaks {target.name}.target {b}'))
        for b in judge(own, d.stdout):
            fails.append(fail(rel, target, f'breaks its own header rule, {b}'))
    return True, fails


def one_refusal(cfg, target, path, kind):
    # a refuse/ file built for a target: whether it was refused as it must be, and its failures
    rel = os.path.relpath(path, HERE)
    rc, errs, _ = build(cfg, path, target)
    codes = [c for c, _, _ in errs]
    if rc == 0:
        return False, [fail(rel, target, f'builds, and must be refused with {kind}')]
    if not codes or codes[0] != kind:
        got = f'{codes[0]} ({errs[0][1]})' if codes else 'no diagnostic'
        return False, [fail(rel, target, f'is refused with {got}, not {kind}')]
    at, says = header(path).get('at'), header(path).get('says')
    if at and errs[0][2] != at:
        return False, [fail(rel, target, f'is refused at {errs[0][2] or "no place"}, not {at}')]
    if says and says not in errs[0][1]:
        return False, [fail(rel, target, f'is refused without `{says}`: {errs[0][1]}')]
    if 'errors' in header(path) and len(codes) != int(header(path)['errors']):
        return False, [fail(rel, target, f'reports {len(codes)} errors ({", ".join(codes)}), not {header(path)["errors"]}')]
    return True, []


def unit_refused_kinds(root, const_to_key):
    # error kinds asserted by in-process unit tests under src/
    found = set()
    src = os.path.join(root, 'src')
    if not os.path.isdir(src):
        return found
    call_re = re.compile(r'expect_(?:syntax|parse)_refusal\([^\n]*?diagnostic_kind\.([A-Z0-9_]+)')
    kind_re = re.compile(r'\bkind:\s*diagnostic_kind\.([A-Z0-9_]+)')
    for d, _, fs in os.walk(src):
        for f in fs:
            if not f.endswith('.mach'):
                continue
            text = open(os.path.join(d, f), encoding='utf-8').read()
            for name in call_re.findall(text):
                if name in const_to_key:
                    found.add(const_to_key[name])
            if 'RefusalCase{' in text:
                for chunk in text.split('RefusalCase{')[1:]:
                    m = kind_re.search(chunk)
                    if m and m.group(1) in const_to_key:
                        found.add(const_to_key[m.group(1)])
    return found


def kind_coverage(root, refused):
    # why uncovered_kinds does not hold, and the error kinds no case names. a kind is covered by a
    # refuse/ file, an in-process unit test assertion under src/, or a project step asserting
    # `error[<kind>]`, and every other one is listed, so the list only shrinks
    kfile = os.path.join(root, 'src', 'base', 'diagnostic', 'kind.mach')
    if not os.path.isfile(kfile):
        return [], []
    rows = re.findall(r'Spec\{kind: ([A-Z0-9_]+), key: "([a-z0-9_.]+)", level: LEVEL_ERROR[^}]*retired: false', open(kfile, encoding='utf-8').read())
    const_to_key = {const: key for const, key in rows}
    kinds = [key for _, key in rows]
    covered = set(refused) | unit_refused_kinds(root, const_to_key)
    for path in projects():
        for step in steps(path):
            text = step[3]
            if isinstance(text, str) and not text.startswith('!'):
                covered.update(re.findall(r'error\[([a-z0-9_.]+)\]', text))
    listed = [l.strip() for l in open(os.path.join(HERE, UNCOVERED), encoding='utf-8') if l.strip() and not l.startswith('#')]
    uncovered = [k for k in kinds if k not in covered]
    print(f'error kinds: {len(kinds)}, with a case: {len(kinds) - len(uncovered)}, listed without one: {len(listed)}')
    fails = [f'{k}: no refuse/ file, unit test, or project step names it, and {UNCOVERED} does not list it' for k in uncovered if k not in listed]
    fails += [f'{UNCOVERED} lists {k}, which has a case or is no live error kind, so remove the line' for k in listed if k not in uncovered]
    return fails, uncovered


def projects():
    # each directory under project/ that holds a `steps` file
    top = os.path.join(HERE, 'project')
    if not os.path.isdir(top):
        return []
    return sorted(os.path.join(top, d) for d in os.listdir(top) if os.path.isfile(os.path.join(top, d, 'steps')))


def steps(path):
    # the commands of a project's `steps` file: (line number, expected exit, argv, text or None,
    # whether the text is one no line may hold, the tools it runs only under), and for a rule step
    # (line number, its verb, the file it dumps, its parts, None, the tools it runs only under), and
    # for a copy, text or same step (line number, its verb, the file it reads, where to, the
    # expression or the other file, None, no tools)
    out = []
    for n, line in enumerate(open(os.path.join(path, 'steps'), encoding='utf-8'), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        command, bar, text = line.partition('|')
        words = command.split()
        tools = []
        if words and words[0].startswith('@'):
            tools, words = words[0][1:].split(','), words[1:]
        if words and words[0] in ('has', 'lacks', 'each'):
            if len(words) != 2 or not bar or not text.strip():
                sys.exit(f'{path}/steps:{n}: a rule step is `[@<tool>] {words[0]} <file> | <parts>`')
            out.append((n, words[0], words[1], parts(text), None, tools))
            continue
        if words and words[0] in ('copy', 'text', 'same') and not tools:
            if len(words) != 2 or not text.strip():
                sys.exit(f'{path}/steps:{n}: a {words[0]} step is `{words[0]} <file> | <{dict(copy="to", text="regex", same="file")[words[0]]}>`')
            out.append((n, words[0], words[1], text.strip(), None, tools))
            continue
        if len(words) < 2 or not words[0].isdigit():
            sys.exit(f'{path}/steps:{n}: a step is `[@<tool>] <exit> <subcommand> [args...]`')
        absent = text.startswith('!')
        out.append((n, int(words[0]), words[1:], text[absent:].strip() if bar else None, absent, tools))
    return out


def one_project(cfg, path):
    # a project's steps run in order in one fresh copy of it: why the first that failed did, or None,
    # and the steps skipped for a tool that is absent or not asked for
    skipped = []
    why = project_steps(cfg, path, skipped)
    return why, skipped


def work_spelled(text, work, toml):
    # `text` with `file://{work}` as the work directory's file URL and any other `{work}` as its
    # path, escaped as a TOML basic string holds it where `toml` says the text is a manifest's
    text = text.replace('file://{work}', pathlib.Path(work).as_uri())
    return text.replace('{work}', work.replace('\\', '\\\\').replace('"', '\\"') if toml else work)


def link_or_copy(src, dst):
    # hardlink read-only std files into project scratch directories so physical directories stay real
    # without copying file bytes; fall back to copy2 across filesystems
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def project_steps(cfg, path, skipped):
    rel = os.path.relpath(path, HERE)
    work = os.path.join(HERE, 'out', rel.replace(os.sep, '-'))
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(path, work, ignore=shutil.ignore_patterns('steps', 'out', 'dep'))
    shutil.copytree(cfg.std, os.path.join(work, 'dep', 'std'), ignore=shutil.ignore_patterns('out', 'dep', '.git'), copy_function=link_or_copy)
    for d, _, names in os.walk(work):
        if os.path.join(work, 'dep') == d or d.startswith(os.path.join(work, 'dep') + os.sep):
            continue
        for name in names:
            if name.endswith('.bundle'):
                bare = os.path.join(d, name[:-len('.bundle')] + '.git')
                c = subprocess.run(['git', 'clone', '-q', '--bare', '--mirror', os.path.join(d, name), bare], capture_output=True, text=True)
                if c.returncode != 0:
                    return f'{rel}: cloning {name} exited {c.returncode}: {c.stderr.strip()}'
                continue
            if name == 'mach.toml':
                manifest = os.path.join(d, name)
                with open(manifest, encoding='utf-8') as f:
                    held = f.read()
                if '{work}' in held:
                    with open(manifest, 'w', encoding='utf-8') as f:
                        f.write(work_spelled(held, work, True))
    for n, code, argv, text, absent, tools in steps(path):
        # a step of another host's is that host's to run, and no skip of this one's
        if any(t in cfg.systems and t != cfg.host for t in tools):
            continue
        missing = [t for t in tools if t not in cfg.systems and not shutil.which(t)]
        if missing:
            skipped.append(f'{rel} step {n} (@{",".join(tools)}): {", ".join(missing)} not on the path')
            continue
        if not isinstance(code, str):
            argv = [work_spelled(word, work, False) for word in argv]
            text = text.replace('{sep}', os.sep) if text is not None else None
        if code == 'copy':
            shutil.copyfile(os.path.join(work, argv), os.path.join(work, text))
            continue
        if code == 'same':
            one, other = (pathlib.Path(work, f).read_bytes() for f in (argv, text))
            if one != other:
                return f'{rel} step {n} ({argv}) differs from {text}'
            continue
        if code == 'text':
            try:
                written = open(os.path.join(work, argv), encoding='utf-8').read()
            except OSError as e:
                return f'{rel} step {n} ({argv}) reads nothing: {e.strerror}'
            if not re.search(text, written, re.DOTALL):
                return f'{rel} step {n} ({argv}) holds nothing `{text}` matches'
            continue
        if isinstance(code, str):
            d = subprocess.run([cfg.mink, 'dump', argv], capture_output=True, text=True, errors='replace', cwd=work)
            if d.returncode != 0:
                return f'{rel} step {n} (mink dump {argv}) exited {d.returncode}: ' + ' '.join((d.stderr or d.stdout).split()[-40:])
            broken = judge([(code, text, n)], d.stdout)
            if broken:
                return f'{rel} step {n} ({argv}) breaks its rule, ' + broken[0]
            continue
        said = ' '.join(argv)
        try:
            p = subprocess.run([cfg.mach, *argv], capture_output=True, text=True, errors='replace', cwd=work, timeout=600)
        except subprocess.TimeoutExpired:
            return f'{rel} step {n} ({said}) did not exit in 600s'
        if p.returncode != code:
            return f'{rel} step {n} ({said}) exited {p.returncode}, not {code}: ' + ' '.join((p.stderr or p.stdout).split()[-40:])
        if text is None:
            continue
        output = (p.stdout + p.stderr).replace(pathlib.Path(work).as_uri(), 'file://{work}')
        held = any(text in line for line in output.splitlines())
        if held == absent:
            return f'{rel} step {n} ({said}) wrote ' + (f'a line holding `{text}`' if absent else f'no line holding `{text}`')
    return None


def foreign_run_set(fails):
    # the untargeted test/run/ files built on foreign targets that take `run`
    path = os.path.join(HERE, 'run', 'foreign')
    chosen = set()
    if not os.path.isfile(path):
        fails.append('test/run/foreign is missing')
        return chosen
    for line in open(path, encoding='utf-8'):
        entry = line.strip()
        if not entry or entry.startswith('#'):
            continue
        full = os.path.normpath(os.path.join(HERE, 'run', entry))
        if not os.path.isfile(full):
            fails.append(f'test/run/foreign lists {entry}, which does not exist under test/run/')
            continue
        hdr = header(full)
        if 'targets' in hdr:
            fails.append(f'test/run/foreign lists {entry}, which already has `# targets:`')
            continue
        if 'reports' in hdr:
            fails.append(f'test/run/foreign lists {entry}, which has `# reports:`')
            continue
        chosen.add(full)
    return chosen


def main():
    # a run that traps leaves no core file, and every run inherits the limit. windows writes none
    if os.name == 'posix':
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    ap = argparse.ArgumentParser()
    ap.add_argument('--mach', default='mach')
    ap.add_argument('--mink', default='mink')
    ap.add_argument('--std', default=os.path.join(ROOT, 'dep', 'std'))
    ap.add_argument('--root', default=ROOT, help="the compiler's source tree, for its diagnostic kinds")
    ap.add_argument('--wasi-mach', help='a compiler built for wasi-wasm32, which builds wasi/entry.mach for every target under wasmtime')
    side = ap.add_mutually_exclusive_group()
    side.add_argument('--native', action='store_true', help='take only the targets the host runs itself, the projects and the manifests')
    side.add_argument('--foreign', action='store_true', help='take only the targets the host does not run itself')
    ap.add_argument('--digests', metavar='<file>', help='hold the object of wasi/entry.mach for every target to these digests')
    ap.add_argument('--write-digests', metavar='<file>', help='write the digests --digests reads')
    ap.add_argument('--debug-parity', action='store_true', help='only check that --debug changes no code of the optimized targets')
    ap.add_argument('--clean', action='store_true', help='build every file in an empty work directory of its own, with nothing cached')
    ap.add_argument('--jobs', type=int, default=os.cpu_count() or 1)
    ap.add_argument('--kinds', action='store_true', help='list the error kinds no case names')
    ap.add_argument('filter', nargs='*')
    cfg = ap.parse_args()
    # the builds run in test/, so a tool named by a path is named from anywhere
    for name in ('mach', 'mink', 'wasi_mach'):
        tool = getattr(cfg, name)
        if tool and os.path.dirname(tool):
            setattr(cfg, name, os.path.abspath(tool))
    keep = lambda s: not cfg.filter or any(f in s for f in cfg.filter)

    tdir = os.path.join(HERE, 'target')
    targets = [Target(os.path.join(tdir, f)) for f in sorted(os.listdir(tdir)) if f.endswith('.target')]
    info = subprocess.run([cfg.mach, 'info'], capture_output=True, text=True, errors='replace').stdout
    host = re.search(r'^host\s+(\S+)', info, re.M).group(1)
    cfg.host, cfg.systems = host, {t.system for t in targets}
    fails = []

    # every system the compiler lists is under test or declined with a reason
    declined = {l.split()[0] for l in open(os.path.join(tdir, 'declined'), encoding='utf-8') if l.strip() and not l.startswith('#')}
    records = subprocess.run([cfg.mach, 'info', 'targets', '--report', 'json'], capture_output=True, text=True, errors='replace').stderr.splitlines()
    listed = [r['name'] for r in map(json.loads, records) if r.get('record') == 'target']
    for name in listed:
        if name not in declined and not any(t.system == name for t in targets):
            fails.append(f'{name}: the compiler lists it, and no file of test/target builds for it or declines it')

    # every target is built optimized too, or says why not
    names = {t.name for t in targets}
    single = {l.split()[0] for l in open(os.path.join(tdir, 'unoptimized'), encoding='utf-8') if l.strip() and not l.startswith('#')}
    lone = {n for n in names if not n.endswith('-optimized') and n + '-optimized' not in names}
    fails += [f'{n}: no {n}-optimized.target, and test/target/unoptimized does not list it' for n in sorted(lone - single)]
    fails += [f'test/target/unoptimized lists {n}, which has an optimized leg or is no target, so remove the line' for n in sorted(single - lone)]

    refusals = []
    rtop = os.path.join(HERE, 'refuse')
    bad_manifests = sorted(os.path.join(d, 'mach.toml') for d, _, fs in os.walk(rtop) if 'mach.toml' in fs)
    for path in corpus('refuse') + bad_manifests:
        h = header(path)
        if 'refuse' not in h:
            fails.append(f'{os.path.relpath(path, HERE)} names no `# refuse: <kind>`')
        else:
            refusals.append((path, h['refuse']))

    want = json.load(open(cfg.digests, encoding='utf-8')) if cfg.digests else None
    tested = [t for t in targets if native(t, host) and not cfg.foreign or not native(t, host) and not cfg.native]
    foreign_run = foreign_run_set(fails)

    def files_of(t):
        # the corpus files built for a target. foreign targets that take `run` build explicitly
        # targeted files plus the curated ABI/backend subset in test/run/foreign
        is_foreign_run = not native(t, host) and t.takes == 'run'
        out = []
        for p in corpus(t.takes):
            if not (keep(p) or keep(t.name)):
                continue
            if not aimed(p, t.name, t.name):
                continue
            if is_foreign_run and 'targets' not in header(p) and os.path.normpath(p) not in foreign_run:
                continue
            out.append(p)
        return out

    if cfg.debug_parity:
        ended(debug_parity(cfg, [(t, p) for t in tested if t.name.endswith('-optimized') for p in files_of(t)]))
        print('ok')
        sys.exit(0)

    with concurrent.futures.ThreadPoolExecutor(cfg.jobs) as pool:
        work = []
        for t in tested:
            work += [(t, p, None) for p in files_of(t)]
            work += [(t, p, k) for p, k in refusals if p.endswith('.mach') and aimed(p, t.name, host) and (keep(p) or keep(t.name))]
        jobs = {}
        for t, p, kind in work:
            built, refused = jobs.setdefault(t, ([], []))
            if kind is None:
                built.append(pool.submit(one_file, cfg, t, p, host, runner_of(t, host)[0]))
            else:
                refused.append(pool.submit(one_refusal, cfg, t, p, kind))
        loads = [] if cfg.foreign else [pool.submit(manifest_loads, cfg, m) for m in manifests() if keep(m)]
        loads += [] if cfg.foreign else [pool.submit(manifest_refused, cfg, p, k) for p, k in refusals if p.endswith('.toml') and keep(p)]
        sequences = [] if cfg.foreign else [pool.submit(one_project, cfg, p) for p in projects() if keep(p)]
        # the compilers held to the digests
        entries = [t for t in targets if keep(t.name) or keep(ENTRY)]
        wasi_idle = bool(cfg.wasi_mach) and not shutil.which('wasmtime')
        hosts = {host: [cfg.mach]} if want is not None else {}
        if cfg.wasi_mach and not wasi_idle:
            # wasmtime gives the compiler the directory the build runs in, which holds the entry and the work directory
            hosts['wasi'] = ['wasmtime', 'run', '--dir', '.', cfg.wasi_mach]
        held = {h: [pool.submit(agrees, c, h, t, want) for t in entries] for h, c in hosts.items()}
        written = {t.name: pool.submit(digest, [cfg.mach], host, t) for t in targets} if cfg.write_digests else {}
        # runs a target's tool could make, skipped on this host, apart from targets with no runner at all
        runs_skipped = 0
        for t, (files, mine) in jobs.items():
            done, turned = [j.result() for j in files], [j.result() for j in mine]
            built, refused = sum(ok for ok, _ in done), sum(ok for ok, _ in turned)
            broke = [f for _, fs in done + turned for f in fs]
            fails += broke
            idle = runner_of(t, host)[1]
            if idle is None:
                runs = f'{built} ran'
            elif idle == 'no runner':
                runs = idle
            else:
                runs = f'{built} runs skipped ({idle})'
                runs_skipped += built
            print(f'{t.name}: {built} built, {runs}, {refused} refused, {len(broke)} failed')
        failed = [why for why, _ in (j.result() for j in sequences) if why]
        skipped = [step for _, s in (j.result() for j in sequences) for step in s]
        fails += failed
        print(f'projects: {len(sequences) - len(failed)} passed, {len(failed)} failed, {len(skipped)} steps skipped')
        for step in skipped:
            print(f'  skipped {step}')
        for h, results in held.items():
            broke = [why for why in (j.result() for j in results) if why]
            fails += broke
            print(f'{h} compiler: {len(results) - len(broke)} entries built, {len(broke)} failed')
        wasi_skipped = len(entries) if wasi_idle else 0
        if wasi_idle:
            print(f'wasi compiler: {wasi_skipped} builds skipped (wasmtime is not on the path)')
        if written:
            digests = {name: j.result() for name, j in written.items()}
            fails += [why for _, why in digests.values() if why]
            with open(cfg.write_digests, 'w', encoding='utf-8') as f:
                json.dump({name: d for name, (d, _) in digests.items() if d}, f, indent=4)
        print(f'runs: {runs_skipped} runs skipped')
        broken = [why for why in (j.result() for j in loads) if why]
        fails += broken
        print(f'manifests: {len(loads) - len(broken)} loaded or refused, {len(broken)} failed')

    kinds_fails, uncovered = kind_coverage(cfg.root, {k for _, k in refusals})
    fails += kinds_fails
    if cfg.kinds:
        print('\n'.join(uncovered))
    ended(fails)
    if runs_skipped or skipped or wasi_skipped:
        print(f'0 failed, {runs_skipped} runs, {len(skipped)} steps and {wasi_skipped} wasi compiler builds skipped')
        sys.exit(77)
    print('ok')
    sys.exit(0)


main()
