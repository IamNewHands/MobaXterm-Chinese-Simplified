# -*- coding: utf-8 -*-
"""Read and repack MobaXterm EXEFILE resource entries.

MobaXterm stores embedded files (CHANGELOG, SEPARAMS, TXTRES, LI, ...) as
resources of type EXEFILE.  Each entry is either plain bytes or an LZMA-alone
stream: one props byte, a little-endian dictionary size, a 64-bit uncompressed
size, then the raw LZMA1 body.

Repacking keeps the original props and dictionary size and re-emits the true
uncompressed size, which both liblzma and the LZMA SDK accept: a decoder that is
told the output size stops after exactly that many bytes and ignores the
trailing end-of-stream marker.

Usage:
    python exefile_entries.py list    <exe>
    python exefile_entries.py extract <exe> <name> <out-file>
    python exefile_entries.py pack    <exe> <name> <in-file> <out-blob>
"""
import lzma
import struct
import sys

import pefile

TYPE_NAME = 'EXEFILE'


def read_entries(path):
    """Return {entry_name: stored_bytes} for every EXEFILE entry in the PE."""
    pe = pefile.PE(path)
    out = {}
    for kind in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        name = str(kind.name) if kind.name else kind.id
        if name != TYPE_NAME:
            continue
        for entry in kind.directory.entries:
            n = str(entry.name) if entry.name else entry.id
            for lang in entry.directory.entries:
                item = lang.data.struct
                out[n] = pe.get_data(item.OffsetToData, item.Size)
    pe.close()
    return out


def params(blob):
    """Decode the LZMA-alone property byte and dictionary size."""
    props = blob[0]
    dic = struct.unpack_from('<I', blob, 1)[0]
    lc = props % 9
    rest = props // 9
    return {'dict_size': dic, 'lc': lc, 'lp': rest % 5, 'pb': rest // 5}


def decode(blob):
    """Return (payload, params) or (blob, None) when the entry is not LZMA."""
    try:
        return lzma.decompress(blob, format=lzma.FORMAT_ALONE), params(blob)
    except lzma.LZMAError:
        return blob, None


def encode(payload, prm):
    """Re-emit an LZMA-alone stream with the original properties."""
    filt = [{'id': lzma.FILTER_LZMA1, 'dict_size': prm['dict_size'],
             'lc': prm['lc'], 'lp': prm['lp'], 'pb': prm['pb']}]
    body = lzma.compress(payload, format=lzma.FORMAT_RAW, filters=filt)
    props = prm['lc'] + 9 * (prm['lp'] + 5 * prm['pb'])
    return (bytes([props]) + struct.pack('<I', prm['dict_size']) +
            struct.pack('<Q', len(payload)) + body)


def decode_body(blob, prm):
    """Decode the raw body of an LZMA-alone stream, ignoring the size field."""
    filt = [{'id': lzma.FILTER_LZMA1, 'dict_size': prm['dict_size'],
             'lc': prm['lc'], 'lp': prm['lp'], 'pb': prm['pb']}]
    return lzma.decompress(blob[13:], format=lzma.FORMAT_RAW, filters=filt)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, exe = argv[1], argv[2]
    entries = read_entries(exe)
    if cmd == 'list':
        for name, blob in sorted(entries.items(), key=lambda kv: -len(kv[1])):
            payload, prm = decode(blob)
            kind = 'lzma' if prm else 'raw'
            print('%-22s stored=%9d payload=%9d %s' %
                  (name, len(blob), len(payload), kind))
        return 0
    if cmd == 'extract' and len(argv) == 5:
        payload, _ = decode(entries[argv[3]])
        open(argv[4], 'wb').write(payload)
        print('wrote', argv[4], len(payload), 'bytes')
        return 0
    if cmd == 'pack' and len(argv) == 6:
        payload = open(argv[4], 'rb').read()
        _, prm = decode(entries[argv[3]])
        blob = payload if prm is None else encode(payload, prm)
        open(argv[5], 'wb').write(blob)
        print('wrote', argv[5], len(blob), 'bytes (payload', len(payload), ')')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
