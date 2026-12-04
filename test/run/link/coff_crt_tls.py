#!/usr/bin/env python3
# writes coff_crt_tls.lib beside this script: an archive of one x86-64 COFF member, tlssup.obj,
# that supplies the TLS directory as a CRT built with -fdata-sections does, which
# coff_crt_tls.mach links (Microsoft PE Format, The .tls Section, Archive (Library) File Format,
# COFF Symbol Table, COMDAT Sections).
#
#   test/run/link/coff_crt_tls.py
#
# the member, tlssup.obj:
#   section 1 .tls             the template's start, `_tls_start`, 8 zero bytes
#   section 2 .tls$ZZZ         the template's end, `_tls_end`, 8 zero bytes
#   section 3 .CRT$XLA         the callback array's first bound, `__xl_a`, a null pointer
#   section 4 .CRT$XLZ         the callback array's last bound, `__xl_z`, a null pointer
#   section 5 .rdata$_tls_used COMDAT NODUPLICATES: `_tls_used`, the TLS directory, naming the
#                              template's ends, `_tls_index` and the callbacks past `__xl_a`
#   section 6 .bss$_tls_index  COMDAT NODUPLICATES: `_tls_index`, the 4-byte index cell
#   section 7 .CRT$XLC         COMDAT NODUPLICATES: `__xl_c`, a pointer to `tls_hit_callback`
#   section 8 .text$tls_hit    COMDAT NODUPLICATES: `tls_hit_callback`, which stores 7 in `tls_hit`
#   section 9 .data$tls_hit    COMDAT NODUPLICATES: `tls_hit`, a 4-byte cell, zero
# no code refers to `_tls_used`, which the loader reads through the TLS data directory, and none
# to `__xl_c`, which the loader reaches as an element of the callback array. the archive's
# linker member indexes `_tls_index`, `_tls_used` and `tls_hit` at the member. the bytes are a
# function of this script alone: no time stamp.
import os, struct, zlib

READ = 0x40000000
WRITE = 0x80000000
EXECUTE = 0x20000000
CODE = 0x20
DATA = 0x40
BSS = 0x80
COMDAT = 0x1000
ALIGN4 = 0x00300000
ALIGN8 = 0x00400000
ALIGN16 = 0x00500000
NODUPLICATES = 1
ADDR64 = 0x0001
ADDR32NB = 0x0003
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


# each section: name, characteristics, bytes (None for zero fill of `size`), size, relocations as
# (offset, symbol name, type), and whether it is a COMDAT whose leader is the symbol defined first
code = bytes([0xC7, 0x05, 0, 0, 0, 0, 7, 0, 0, 0, 0xC3]).ljust(16, b'\xcc')
sections = [
    (b'.tls', DATA | READ | WRITE | ALIGN8, bytes(8), 8, [], False),
    (b'.tls$ZZZ', DATA | READ | WRITE | ALIGN8, bytes(8), 8, [], False),
    (b'.CRT$XLA', DATA | READ | ALIGN8, bytes(8), 8, [], False),
    (b'.CRT$XLZ', DATA | READ | ALIGN8, bytes(8), 8, [], False),
    (b'.rdata$_tls_used', DATA | READ | ALIGN8 | COMDAT, struct.pack('<QQQQII', 0, 0, 0, 8, 0, 0), 40,
     [(0, b'_tls_start', ADDR64), (8, b'_tls_end', ADDR64), (16, b'_tls_index', ADDR64), (24, b'__xl_a', ADDR64)], True),
    (b'.bss$_tls_index', BSS | READ | WRITE | ALIGN4 | COMDAT, None, 4, [], True),
    (b'.CRT$XLC', DATA | READ | ALIGN8 | COMDAT, bytes(8), 8, [(0, b'tls_hit_callback', ADDR64)], True),
    (b'.text$tls_hit', CODE | READ | EXECUTE | ALIGN16 | COMDAT, code, 16, [(2, b'tls_hit', REL32_4)], True),
    (b'.data$tls_hit', DATA | READ | WRITE | ALIGN4 | COMDAT, bytes(4), 4, [], True),
]
# the external each section defines at its start
defines = [b'_tls_start', b'_tls_end', b'__xl_a', b'__xl_z', b'_tls_used', b'_tls_index', b'__xl_c', b'tls_hit_callback', b'tls_hit']


def symbol(name, value, section, typ, storage, aux=b''):
    return name8(name) + struct.pack('<IhHBB', value, section, typ, storage, len(aux) // 18) + aux


symbols = []
index = {}
for i, (name, flags, data, size, relocs, comdat) in enumerate(sections):
    checksum = zlib.crc32(data or b'', 0xFFFFFFFF) ^ 0xFFFFFFFF if data else 0
    aux = struct.pack('<IHHIHB3x', size, len(relocs), 0, checksum, 0, NODUPLICATES if comdat else 0)
    symbols.append(symbol(name, 0, i + 1, 0, STATIC, aux))
    index[defines[i]] = sum(len(s) // 18 for s in symbols)
    symbols.append(symbol(defines[i], 0, i + 1, FUNCTION if flags & CODE else 0, EXTERNAL))
count = sum(len(s) // 18 for s in symbols)

headers = 20 + 40 * len(sections)
at = headers
bodies = b''
table = b''
for name, flags, data, size, relocs, comdat in sections:
    raw = 0
    if data is not None:
        raw = at
        bodies += data
        at += len(data)
    reloc_at = at if relocs else 0
    for offset, target, typ in relocs:
        bodies += struct.pack('<IIH', offset, index[target], typ)
        at += 10
    table += section_name(name) + struct.pack('<6I2HI', 0, 0, size, raw, reloc_at, 0, len(relocs), 0, flags)
head = struct.pack('<HHIIIHH', 0x8664, len(sections), 0, at, count, 0, 0)
obj = head + table + bodies + b''.join(symbols) + struct.pack('<I', 4 + len(strings)) + strings
assert len(head + table) == headers


def member(name, data):
    header = name.ljust(16) + b'0'.ljust(12) + b'0'.ljust(6) + b'0'.ljust(6) + b'644'.ljust(8) + str(len(data)).encode().ljust(10) + b'`\n'
    return header + data + (b'\n' if len(data) % 2 else b'')


names = [b'_tls_index', b'_tls_used', b'tls_hit']
index_size = 4 + 4 * len(names) + sum(len(n) + 1 for n in names)
member_at = 8 + 60 + index_size + index_size % 2
linker = struct.pack('>I', len(names)) + struct.pack('>I', member_at) * len(names) + b''.join(n + b'\0' for n in names)
archive = b'!<arch>\n' + member(b'/', linker) + member(b'tlssup.obj/', obj)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coff_crt_tls.lib'), 'wb') as f:
    f.write(archive)
