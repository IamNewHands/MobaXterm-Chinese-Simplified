# -*- coding: utf-8 -*-
"""Localize Delphi AnsiString constants that live in the CODE section.

Some UI text never reaches a resource: Delphi compiles short string literals
into the code section as AnsiString constants laid out as

    FF FF FF FF | uint32 length | bytes | NUL padding

and refers to them from data tables.  The font-charset combo of the terminal
font dialog is such a case: a (string pointer, codepage) table lists 19 labels
and the strings themselves sit in the code section.

Because the surrounding bytes are code, a replacement must not be longer than
the original.  This tool rewrites the length field, writes the new bytes and
NUL-fills the rest of the slot, so every offset and pointer stays valid.

Usage:
    python patch_code_strings.py <exe> [<pairs.json>]

Without a pairs file the built-in table for MobaXterm 26.6 is used.  A pairs
file is a JSON list of {"old": "<ascii>", "new": "<utf-8 text>"} objects.
The PE checksum is recomputed afterwards.
"""
import json
import struct
import sys

import pefile

# Font-charset labels of the terminal font dialog (MobaXterm 26.6).
CHARSET_LABELS = [
    ('ANSI    (English)',                    '\u82f1\u8bed', 4),
    ('DEFAULT    (System)',                  '\u7cfb\u7edf', 4),
    ('SYMBOL    (Symbols)',                  '\u7b26\u53f7', 4),
    ('SHIFTJIS    (Japanese)',               '\u65e5\u8bed', 4),
    ('HANGEUL    (Korean/Wansung)',          '\u97e9\u8bed/\u5b8c\u6210\u578b', 4),
    ('GB2312    (Simplified Chinese)',       '\u7b80\u4f53\u4e2d\u6587', 4),
    ('CHINESEBIG5    (Traditional Chinese)', '\u7e41\u4f53\u4e2d\u6587', 4),
    ('OEM    (OS charset)',                  '\u7cfb\u7edf\u4ee3\u7801\u9875', 4),
    ('JOHAB    (Korean/Johab)',              '\u97e9\u8bed/Johab', 4),
    ('HEBREW    (Hebrew)',                   '\u5e0c\u4f2f\u6765', 4),
    ('ARABIC    (Arabic)',                   '\u963f\u62c9\u4f2f', 4),
    ('GREEK    (Greek)',                     '\u5e0c\u814a', 3),
    ('TURKISH    (Turkish)',                 '\u571f\u8033\u5176\u8bed', 3),
    ('VIETNAMESE    (Vietnamese)',           '\u8d8a\u5357\u8bed', 4),
    ('THAI    (Thai)',                       '\u6cf0\u8bed', 4),
    ('EASTEUROPE    (East Europe)',          '\u4e1c\u6b27', 4),
    ('RUSSIAN    (Cyrillic)',                '\u897f\u91cc\u5c14\u6587', 4),
    ('MAC    (Macintosh)',                   '\u9ea6\u91d1\u5854', 4),
    ('BALTIC    (Baltic)',                   '\u6ce2\u7f57\u7684\u6d77', 2),
]


def charset_pairs():
    pairs = []
    for old, zh, pad in CHARSET_LABELS:
        code = old.split('(')[0].rstrip()
        pairs.append({'old': old, 'new': code + ' ' * pad + '(' + zh + ')'})
    return pairs


def find_constant(data, old):
    """Return the file offset of the AnsiString body, verifying the length field."""
    needle = old.encode('ascii')
    idx = data.find(needle)
    if idx < 0:
        raise SystemExit('missing constant: ' + old)
    if data.find(needle, idx + 1) >= 0:
        raise SystemExit('constant is not unique: ' + old)
    stored = struct.unpack_from('<I', data, idx - 4)[0]
    if stored != len(needle):
        raise SystemExit('length field %d != %d: %s' % (stored, len(needle), old))
    return idx


def apply(path, pairs):
    data = bytearray(open(path, 'rb').read())
    for pair in pairs:
        old, new = pair['old'], pair['new']
        ob = old.encode('ascii')
        nb = new.encode('cp936')
        if len(nb) > len(ob):
            raise SystemExit('replacement too long (%d > %d): %s' % (len(nb), len(ob), new))
        idx = find_constant(data, old)
        struct.pack_into('<I', data, idx - 4, len(nb))
        data[idx:idx + len(ob)] = nb + b'\x00' * (len(ob) - len(nb))
    open(path, 'wb').write(bytes(data))
    pe = pefile.PE(path)
    pe.OPTIONAL_HEADER.CheckSum = pe.generate_checksum()
    pe.write(path)
    pe.close()
    print('patched %d constants in %s' % (len(pairs), path))


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    pairs = charset_pairs()
    if len(argv) > 2:
        pairs = json.load(open(argv[2], encoding='utf-8'))
    apply(argv[1], pairs)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
