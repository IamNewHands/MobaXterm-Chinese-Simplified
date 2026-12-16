"""Local PE/Delphi inspection. Does not launch or modify a program."""
import hashlib
import re
import struct
from pathlib import Path
import pefile
from dfm import Reader

DISPLAY_SUFFIXES={'Caption','Hint','TextHint','Title','DisplayLabel'}
DISPLAY_LISTS={'Items.Strings','Tabs.Strings','Lines.Strings'}

def is_display_path(path):
    return bool(path) and (path[-1].rsplit('.',1)[-1] in DISPLAY_SUFFIXES
        or any(p in DISPLAY_LISTS for p in path)
        or path[-1] in ('Text','Filter','HelpKeyword'))

def has_chinese(text):
    return bool(re.search('[\u3400-\u9fff]',text))

def placeholders(text):
    # A conversion letter followed by more letters is prose, not a format spec:
    # the English "a literal % sign" would otherwise look like a "% s" placeholder.
    return re.findall(r'%(?:\d+:)?[-+0 #]*(?:\d+|\*)?(?:\.(?:\d+|\*))?[dDuUxXeEfFgGnNmMpPsScC%](?![A-Za-z])',text)

def fingerprint(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def resources(pe):
    out={}
    for kind in getattr(pe,'DIRECTORY_ENTRY_RESOURCE',()).entries if hasattr(pe,'DIRECTORY_ENTRY_RESOURCE') else ():
        for name in kind.directory.entries:
            for language in name.directory.entries:
                item=language.data.struct
                key=(str(kind.name) if kind.name else kind.id,str(name.name) if name.name else name.id,language.id)
                out[key]=pe.get_data(item.OffsetToData,item.Size)
    return out

def resource_rva(pe,key):
    for kind in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        for name in kind.directory.entries:
            for language in name.directory.entries:
                candidate=(str(kind.name) if kind.name else kind.id,str(name.name) if name.name else name.id,language.id)
                if candidate==key:return language.data.struct.OffsetToData
    raise ValueError('Resource not found: '+str(key))

def string_table(data):
    result=[];pos=0
    for _ in range(16):
        n=struct.unpack_from('<H',data,pos)[0];pos+=2
        result.append(data[pos:pos+n*2].decode('utf-16le'));pos+=n*2
    if any(data[pos:]):raise ValueError('Unexpected string-table tail')
    return result

def encode_table(values):
    if len(values)!=16:raise ValueError('A string-table block must have 16 entries')
    return b''.join(struct.pack('<H',len(v.encode('utf-16le'))//2)+v.encode('utf-16le') for v in values)

def dfm_skeleton(data,reader):
    for text,start,end,kind in sorted(reader.strings.values(),key=lambda x:x[1],reverse=True):
        data=data[:start]+b'<STRING>'+data[end:]
    return data

def section_at(pe,offset,size=1):
    for section in pe.sections:
        if section.PointerToRawData<=offset and offset+size<=section.PointerToRawData+section.SizeOfRawData:
            return section
    raise ValueError('Span is outside a raw PE section')

def checked_span(raw,offset,size):
    if not isinstance(offset,int) or offset<0 or size<0 or offset+size>len(raw):
        raise ValueError('Out-of-bounds byte span')
    return raw[offset:offset+size]

def ansi_slot(raw,offset,old,new,encoding):
    before=old.encode('ascii');after=new.encode(encoding)
    if len(after)>len(before):raise ValueError('Translation exceeds original AnsiString slot')
    expected=b'\xff'*4+struct.pack('<I',len(before))+before+b'\0'
    if checked_span(raw,offset-8,len(expected))!=expected:raise ValueError('AnsiString old value/header mismatch')
    return offset-4,struct.pack('<I',len(after))+after+b'\0'*(len(before)+1-len(after))

def pchar_slot(raw,offset,old,new,encoding):
    # Fixed-slot NUL-terminated constant (PChar): no refcount header, neighbors preserved.
    before=old.encode('ascii');after=new.encode(encoding)
    if len(after)>len(before):raise ValueError('Translation exceeds original PChar slot')
    if checked_span(raw,offset,len(before)+1)!=before+b'\0':raise ValueError('PChar old value mismatch')
    return offset,after+b'\0'*(len(before)+1-len(after))

def edit_dfm(data,edits,ansi_encoding='cp936'):
    reader=Reader(data,ansi_encoding=ansi_encoding).parse();splices=[];seen=set()
    for edit in edits:
        path=tuple(edit['path'])
        if path in seen:raise ValueError('Duplicate DFM edit')
        seen.add(path)
        if not is_display_path(path):raise ValueError('Not an eligible display property: '+str(path))
        value=reader.strings.get(path)
        if not value or value[3]==7:raise ValueError('Missing text or identifier/event property')
        old,start,end,kind=value
        if old!=edit['old']:raise ValueError('DFM old value mismatch: '+str(path))
        if placeholders(old)!=placeholders(edit['new']):raise ValueError('Formatting placeholders changed')
        encoded=edit['new'].encode('utf-8')
        splices.append((start,end,b'\x14'+struct.pack('<I',len(encoded))+encoded))
    result=data
    for start,end,value in sorted(splices,reverse=True):result=result[:start]+value+result[end:]
    after=Reader(result,ansi_encoding=ansi_encoding).parse()
    if reader.classes!=after.classes or set(reader.strings)!=set(after.strings):raise ValueError('DFM structure changed')
    if dfm_skeleton(data,reader)!=dfm_skeleton(result,after):raise ValueError('Non-string DFM bytes changed')
    return result
