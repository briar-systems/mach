#!/usr/bin/env python3
"""build every documented mach example with a compiler and hold it to what the page says of it.

a fence's info string says what its block is:
  mach                a program or module that builds
  mach error <text>   a block whose build is refused with a message holding <text>
  mach fragment       not a whole program, and not built

in a `mach` block a line `# wrong: <line> -> <key>` is built too: <line> takes the place of the
code line above it, or of the whole declaration when that line is its closing brace, and the
build is refused with the diagnostic <key>. a block showing several files starts each with
`# file: src/<path>.mach`, and builds from the one holding `main`, else the last.

usage: doc-examples.py <mach> [--std <dir>] [--jobs <n>] [page filter...]
"""
import argparse
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAGES = ("src/skill/*.md", "src/skill/*/*.md", "doc/language/*.md", "doc/guide/*.md")

FENCE = re.compile(r"^(\s*)(`{3,})mach(?:[ \t]+(.*?))?\s*$")
WRONG = re.compile(r"^(\s*)# wrong: (.*?)\s+-> ([a-z_]+\.[a-z_0-9]+)\s*$")
FILE = re.compile(r"^# file: src/(\S+\.mach)\s*$")

# the project id the pages use, and the one of a page whose manifest example states another
PROJECT = "example"
PROJECTS = {"src/skill/mach.md": "app"}

# the flags a block's text asks for, those of every rule that matches. a block none matches is
# built as objects for the host
RULES = (
    (re.compile(r"#\[gpu\."), ["--target", "vulkan-spirv"]),
    (re.compile(r"#\[gpu\.stage"), ["--kind", "module"]),
    (re.compile(r'"cooperative_matrix"'), ["--ext", "CooperativeMatrixKHR", "--ext", "SPV_KHR_cooperative_matrix"]),
    # an arm for another architecture stands beside the host's under `$if`
    (re.compile(r"\A(?![\s\S]*\basm x86)[\s\S]*\basm armv8"), ["--target", "linux-aarch64"]),
    (re.compile(r"\A(?![\s\S]*\basm (?:x86|armv8))[\s\S]*\basm rv64"), ["--target", "linux-riscv64"]),
    (re.compile(r"\A(?![\s\S]*\basm (?:x86|armv8|rv64))[\s\S]*\basm rv32"), ["--target", "linux-riscv32"]),
)


class Block:
    def __init__(self, page, line, info, lines):
        self.page, self.line, self.info, self.lines = page, line, info, lines


def blocks(page):
    """the mach blocks of a page, each with the indent of its fence taken off"""
    lines = page.read_text(encoding="utf-8").splitlines()
    name = page.relative_to(ROOT).as_posix()
    i = 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        indent, ticks, info = m.group(1), m.group(2), m.group(3) or ""
        body, start = [], i + 1
        i += 1
        while i < len(lines) and lines[i].strip() != ticks:
            body.append(lines[i].removeprefix(indent))
            i += 1
        i += 1
        yield Block(name, start, info, body)


def replaced(lines, at):
    """the first line of what a wrong line below `at` stands in place of: `at` itself, or for a
    closing brace the head of the declaration it closes, with its attributes"""
    if lines[at].strip() != "}":
        return at
    depth, first = 0, at
    for first in range(at, -1, -1):
        code = lines[first].split("#", 1)[0]
        depth += code.count("}") - code.count("{")
        if depth == 0:
            break
    while first > 0 and lines[first - 1].startswith("#["):
        first -= 1
    return first


def variants(block):
    """(line number, source lines, what the build must say) for a block and each of its wrong
    lines. the last is None for a build that succeeds"""
    if block.info.startswith("error "):
        yield block.line, block.lines, block.info[len("error "):]
        return
    if block.info:
        return
    yield block.line, block.lines, None
    code = None
    for i, line in enumerate(block.lines):
        m = WRONG.match(line)
        if not m:
            if line.lstrip().startswith("# wrong:"):
                sys.exit(f"::error::{block.page}:{block.line + i + 1}: a `# wrong:` line ends in `-> <key>`")
            if line.strip() and not line.lstrip().startswith("#"):
                code = i
            continue
        swapped = list(block.lines)
        if code is None:
            swapped[i] = m.group(1) + m.group(2)
        else:
            first = replaced(block.lines, code)
            old = block.lines[first]
            swapped[first : code + 1] = [old[: len(old) - len(old.lstrip())] + m.group(2)]
        yield block.line + i + 1, swapped, f"[{m.group(3)}]"


def split(lines):
    """the files a block shows, by path under src/, and the one its build starts from"""
    files, current = {}, None
    for line in lines:
        m = FILE.match(line)
        if m:
            current = m.group(1)
            files[current] = []
        elif current:
            files[current].append(line)
    if not files:
        return {"block.mach": lines}, "block.mach"
    mains = [p for p, body in files.items() if any('#[symbol("main")]' in line for line in body)]
    return files, mains[0] if mains else list(files)[-1]


def build(mach, std, page, lines, work):
    files, entry = split(lines)
    for path, body in files.items():
        out = work / "src" / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(body) + "\n", encoding="utf-8")
    text = "\n".join(lines)
    flags = [word for pattern, words in RULES if pattern.search(text) for word in words]
    if "--kind" not in flags:
        flags += ["--kind", "object"]
    command = [mach, "build", f"src/{entry}", "--source", f"{PROJECTS.get(page, PROJECT)}=src",
               "--source", f"std={std}", "--work-dir", "out", *flags]
    try:
        r = subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None, "the build ran past 120 seconds"
    return r.returncode, r.stdout + r.stderr


def judge(mach, std, page, lines, expected):
    """None when the build says what the page does, else what it said instead"""
    with tempfile.TemporaryDirectory() as tmp:
        code, output = build(mach, std, page, lines, pathlib.Path(tmp))
    if expected is None:
        return None if code == 0 else output
    if code == 1 and expected in output:
        return None
    return f"expected a refusal holding {expected!r}, got exit {code}\n{output}"


def main():
    args = argparse.ArgumentParser()
    args.add_argument("mach")
    args.add_argument("--std", default=str(ROOT / "dep" / "std"))
    args.add_argument("--jobs", type=int, default=os.cpu_count())
    args.add_argument("filters", nargs="*")
    opt = args.parse_args()
    mach = str(pathlib.Path(opt.mach).resolve())
    std = str(pathlib.Path(opt.std).resolve())

    runs = []
    for glob in PAGES:
        for page in sorted(ROOT.glob(glob)):
            name = page.relative_to(ROOT).as_posix()
            if opt.filters and not any(f in name for f in opt.filters):
                continue
            for block in blocks(page):
                runs += [(block.page, *v) for v in variants(block)]
    if not runs:
        sys.exit("::error::no mach block was found")

    failed = 0
    with concurrent.futures.ThreadPoolExecutor(opt.jobs) as pool:
        results = pool.map(lambda r: judge(mach, std, r[0], r[2], r[3]), runs)
        for (page, line, _, _), said in zip(runs, results):
            if said is not None:
                failed += 1
                print(f"{page}:{line}: {said.strip()}\n")
    print(f"{len(runs)} examples built, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
