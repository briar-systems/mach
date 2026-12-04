#!/usr/bin/env python3
# writes coff_crt_init.lib beside this script: an archive of one x86-64 COFF member, crtinit.obj,
# that lays the C runtime's function tables as a CRT does, each entry in a COMDAT as a compiler
# building with -fdata-sections or /Gw emits it, which coff_crt_init.mach links (Microsoft PE
# Format, Archive (Library) File Format, COFF Symbol Table, COMDAT Sections; CRT initialization).
#
#   test/run/link/coff_crt_init.py
#
# the member, crtinit.obj, for each of the tables .CRT$XI (C initializers), .CRT$XC (C++
# initializers), .CRT$XD (thread-local initializers), .CRT$XP (pre-terminators) and .CRT$XT
# (terminators), taking XI as the example:
#   .CRT$XIA   the table's first bound, `__xi_a`, a null pointer
#   .CRT$XIZ   the table's last bound, `__xi_z`, a null pointer
#   .CRT$XIU   COMDAT NODUPLICATES: `__xi_u`, a pointer to `run_xi`
#   .text$XI   COMDAT NODUPLICATES: `run_xi`, which sets the table's bit in `crt_hits`
# and .data$crt_hits, COMDAT NODUPLICATES: `crt_hits`, a 4-byte cell, zero.
# no code refers to an entry, which the runtime reaches only by walking its table between the
# bounds. the archive's linker member indexes every bound and `crt_hits` at the member. the bytes
# are a function of this script alone: no time stamp.
import os, struct, zlib

READ = 0x40000000
WRITE = 0x80000000
EXECUTE = 0x20000000
CODE = 0x20
DATA = 0x40
COMDAT = 0x1000
ALIGN4 = 0x00300000
ALIGN8 = 0x00400000
ALIGN16 = 0x00500000
NODUPLICATES = 1
ADDR64 = 0x0001
REL32_4 = 0x0008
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


# each table and the bit its entry sets in `crt_hits`
TABLES = [(b'XI', 1), (b'XC', 2), (b'XD', 4), (b'XP', 8), (b'XT', 16)]

# each section: name, characteristics, bytes, relocations as (offset, symbol name, type), whether
# it is a COMDAT whose leader is the symbol it defines, and that symbol
sections = []
for t, bit in TABLES:
    low = t.lower()
    rt = b'.CRT$' + t
    sections.append((rt + b'A', DATA | READ | ALIGN8, bytes(8), [], False, b'__' + low + b'_a'))
    sections.append((rt + b'Z', DATA | READ | ALIGN8, bytes(8), [], False, b'__' + low + b'_z'))
    sections.append((rt + b'U', DATA | READ | ALIGN8 | COMDAT, bytes(8), [(0, b'run_' + low, ADDR64)], True, b'__' + low + b'_u'))
    # or dword [rip + crt_hits], bit; ret
    code = (bytes([0x81, 0x0D, 0, 0, 0, 0]) + struct.pack('<I', bit) + bytes([0xC3])).ljust(16, b'\xcc')
    sections.append((b'.text$' + t, CODE | READ | EXECUTE | ALIGN16 | COMDAT, code, [(2, b'crt_hits', REL32_4)], True, b'run_' + low))
sections.append((b'.data$crt_hits', DATA | READ | WRITE | ALIGN4 | COMDAT, bytes(4), [], True, b'crt_hits'))


def symbol(name, value, section, typ, storage, aux=b''):
    return name8(name) + struct.pack('<IhHBB', value, section, typ, storage, len(aux) // 18) + aux


symbols = []
index = {}
for i, (name, flags, data, relocs, comdat, define) in enumerate(sections):
    checksum = zlib.crc32(data, 0xFFFFFFFF) ^ 0xFFFFFFFF
    aux = struct.pack('<IHHIHB3x', len(data), len(relocs), 0, checksum, 0, NODUPLICATES if comdat else 0)
    symbols.append(symbol(name, 0, i + 1, 0, STATIC, aux))
    index[define] = sum(len(s) // 18 for s in symbols)
    symbols.append(symbol(define, 0, i + 1, FUNCTION if flags & CODE else 0, EXTERNAL))
count = sum(len(s) // 18 for s in symbols)

headers = 20 + 40 * len(sections)
at = headers
bodies = b''
table = b''
for name, flags, data, relocs, comdat, define in sections:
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


def member(name, data):
    header = name.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6) + b'644'.ljust(8) + str(len(data)).encode().ljust(10) + b'`\n'
    return header + data + (b'\n' if len(data) % 2 else b'')


names = sorted([b'__' + t.lower() + e for t, _ in TABLES for e in (b'_a', b'_z')] + [b'crt_hits'])
index_size = 4 + 4 * len(names) + sum(len(n) + 1 for n in names)
member_at = 8 + 60 + index_size + index_size % 2
linker = struct.pack('>I', len(names)) + struct.pack('>I', member_at) * len(names) + b''.join(n + b'\0' for n in names)
archive = b'!<arch>\n' + member(b'/', linker) + member(b'crtinit.obj/', obj)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coff_crt_init.lib'), 'wb') as f:
    f.write(archive)
