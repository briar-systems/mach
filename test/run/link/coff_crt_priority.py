#!/usr/bin/env python3
# writes coff_crt_priority.obj beside this script: an x86-64 COFF object whose C++ initializers
# state priorities in the .CRT$XC groups clang names for an MSVC target, which
# coff_crt_priority.mach links (Microsoft PE Format, Grouped Sections; LLVM,
# getCOFFStaticStructorSection).
#
#   test/run/link/coff_crt_priority.py
#
# the object holds the table's bounds, .CRT$XCA (`__xc_a`) and .CRT$XCZ (`__xc_z`), null pointers,
# and six entries, laid in the object out of their order:
#   .CRT$XCU        no priority          sets digit 6
#   .CRT$XCT00500   priority 500         sets digit 5
#   .CRT$XCL        priority 400         sets digit 4
#   .CRT$XCC00300   priority 300         sets digit 3
#   .CRT$XCC        priority 200         sets digit 2
#   .CRT$XCA00150   priority 150         sets digit 1
# each entry points to a function of its own in .text$n that shifts `hits` left by an octal digit
# and adds its own, so `hits` reads 0o123456 only when the runtime ran them in priority order. the
# bytes are a function of this script alone: no time stamp.
import os, struct

READ = 0x40000000
WRITE = 0x80000000
EXECUTE = 0x20000000
CODE = 0x20
DATA = 0x40
ALIGN4 = 0x00300000
ALIGN8 = 0x00400000
ALIGN16 = 0x00500000
ADDR64 = 0x0001
REL32 = 0x0004
EXTERNAL = 2
STATIC = 3
FUNCTION = 0x20

strings = b''


def name8(name):
    global strings
    if len(name) <= 8:
        return name.ljust(8, b'\0')
    offset = 4 + len(strings)
    strings += name + b'\0'
    return struct.pack('<II', 0, offset)


def section_name(name):
    global strings
    if len(name) <= 8:
        return name.ljust(8, b'\0')
    offset = 4 + len(strings)
    strings += name + b'\0'
    return ('/' + str(offset)).encode().ljust(8, b'\0')


# each entry's section and the digit its function adds
ENTRIES = [(b'.CRT$XCU', 6), (b'.CRT$XCT00500', 5), (b'.CRT$XCL', 4), (b'.CRT$XCC00300', 3), (b'.CRT$XCC', 2), (b'.CRT$XCA00150', 1)]

# each section: name, characteristics, bytes, relocations as (offset, symbol name, type), and the
# symbol it defines
sections = [
    (b'.CRT$XCA', DATA | READ | ALIGN8, bytes(8), [], b'__xc_a'),
    (b'.CRT$XCZ', DATA | READ | ALIGN8, bytes(8), [], b'__xc_z'),
]
for name, digit in ENTRIES:
    run = b'run_' + str(digit).encode()
    sections.append((name, DATA | READ | ALIGN8, bytes(8), [(0, run, ADDR64)], b'entry_' + str(digit).encode()))
    # mov eax, [rip + hits]; lea eax, [rax * 8 + digit]; mov [rip + hits], eax; ret
    code = bytes([0x8B, 0x05, 0, 0, 0, 0, 0x8D, 0x04, 0xC5]) + struct.pack('<I', digit) + bytes([0x89, 0x05, 0, 0, 0, 0, 0xC3])
    sections.append((b'.text$' + str(digit).encode(), CODE | READ | EXECUTE | ALIGN16, code.ljust(32, b'\xcc'), [(2, b'hits', REL32), (15, b'hits', REL32)], run))
sections.append((b'.data$hits', DATA | READ | WRITE | ALIGN4, bytes(4), [], b'hits'))


def symbol(name, value, section, typ, storage, aux=b''):
    return name8(name) + struct.pack('<IhHBB', value, section, typ, storage, len(aux) // 18) + aux


symbols = []
index = {}
for i, (name, flags, data, relocs, define) in enumerate(sections):
    aux = struct.pack('<IHHIHB3x', len(data), len(relocs), 0, 0, 0, 0)
    symbols.append(symbol(name, 0, i + 1, 0, STATIC, aux))
    index[define] = sum(len(s) // 18 for s in symbols)
    symbols.append(symbol(define, 0, i + 1, FUNCTION if flags & CODE else 0, EXTERNAL))
count = sum(len(s) // 18 for s in symbols)

headers = 20 + 40 * len(sections)
at = headers
bodies = b''
table = b''
for name, flags, data, relocs, define in sections:
    raw = at
    bodies += data
    at += len(data)
    reloc_at = at if relocs else 0
    for offset, target, typ in relocs:
        bodies += struct.pack('<IIH', offset, index[target], typ)
        at += 10
    table += section_name(name) + struct.pack('<6I2HI', 0, 0, len(data), raw, reloc_at, 0, len(relocs), 0, flags)
head = struct.pack('<HHIIIHH', 0x8664, len(sections), 0, at, count, 0, 0)
obj = head + table + bodies + b''.join(symbols) + struct.pack('<I', 4 + len(strings)) + strings
assert len(head + table) == headers
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coff_crt_priority.obj'), 'wb') as f:
    f.write(obj)
