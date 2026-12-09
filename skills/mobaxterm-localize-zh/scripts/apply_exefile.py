# -*- coding: utf-8 -*-
"""Replace named EXEFILE entries of a MobaXterm executable.

Uses BeginUpdateResourceW / UpdateResourceW / EndUpdateResourceW so Windows
rebuilds the resource directory itself; every entry that is not listed stays
byte-identical.  The PE checksum is recomputed afterwards.

Usage:
    python apply_exefile.py <src-exe> <dst-exe> <name>=<blob> [<name>=<blob> ...]

The destination is overwritten from <src-exe> first, so repeated runs always
start from the same input.
"""
import ctypes
import ctypes.wintypes as wt
import shutil
import sys

import pefile

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.BeginUpdateResourceW.argtypes = [wt.LPCWSTR, wt.BOOL]
k32.BeginUpdateResourceW.restype = wt.HANDLE
k32.UpdateResourceW.argtypes = [wt.HANDLE, wt.LPCWSTR, wt.LPCWSTR, wt.WORD,
                                ctypes.c_void_p, wt.DWORD]
k32.UpdateResourceW.restype = wt.BOOL
k32.EndUpdateResourceW.argtypes = [wt.HANDLE, wt.BOOL]
k32.EndUpdateResourceW.restype = wt.BOOL

TYPE_NAME = 'EXEFILE'


def apply(dst, entries):
    """entries: {name: bytes}; name is the EXEFILE string id."""
    h = k32.BeginUpdateResourceW(dst, False)
    if not h:
        raise OSError(ctypes.get_last_error(), 'BeginUpdateResourceW')
    try:
        for name, data in entries.items():
            buf = ctypes.create_string_buffer(data, len(data))
            if not k32.UpdateResourceW(h, TYPE_NAME, name, 0, buf, len(data)):
                raise OSError(ctypes.get_last_error(), 'UpdateResourceW ' + name)
    except BaseException:
        k32.EndUpdateResourceW(h, True)
        raise
    if not k32.EndUpdateResourceW(h, False):
        raise OSError(ctypes.get_last_error(), 'EndUpdateResourceW')


def fix_checksum(path):
    pe = pefile.PE(path)
    pe.OPTIONAL_HEADER.CheckSum = pe.generate_checksum()
    pe.write(path)
    pe.close()


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    src, dst = argv[1], argv[2]
    entries = {}
    for spec in argv[3:]:
        name, _, path = spec.partition('=')
        if not path:
            print('bad argument (expected name=blob):', spec)
            return 2
        entries[name] = open(path, 'rb').read()
    shutil.copyfile(src, dst)
    apply(dst, entries)
    fix_checksum(dst)
    for name, data in entries.items():
        print('%-12s %8d bytes' % (name, len(data)))
    print('wrote', dst)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
