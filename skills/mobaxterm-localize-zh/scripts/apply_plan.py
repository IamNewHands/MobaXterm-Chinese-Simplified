"""Build a separate PE copy from an explicitly reviewed, hash-bound plan.

No installation, process termination, registry changes or downloads.
"""
import argparse
import collections
import ctypes
import json
import os
import shutil
import struct
from pathlib import Path
import pefile
from pe_resources import (resources,resource_rva,fingerprint,edit_dfm,string_table,encode_table,
    placeholders,section_at,checked_span,ansi_slot,pchar_slot)

POOL_KEY=(10,'CODEX_ZH_TEXT',0)

def number(value):return int(value,0) if isinstance(value,str) else int(value)

def update_resources(path,updates):
    if os.name!='nt':raise OSError('Resource updates require Windows')
    api=ctypes.WinDLL('kernel32',use_last_error=True)
    api.BeginUpdateResourceW.argtypes=[ctypes.c_wchar_p,ctypes.c_bool];api.BeginUpdateResourceW.restype=ctypes.c_void_p
    api.UpdateResourceW.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_ushort,ctypes.c_void_p,ctypes.c_uint32];api.UpdateResourceW.restype=ctypes.c_bool
    api.EndUpdateResourceW.argtypes=[ctypes.c_void_p,ctypes.c_bool];api.EndUpdateResourceW.restype=ctypes.c_bool
    handle=api.BeginUpdateResourceW(str(path),False)
    if not handle:raise ctypes.WinError(ctypes.get_last_error())
    def ident(value):return ctypes.c_void_p(value) if isinstance(value,int) else ctypes.cast(ctypes.c_wchar_p(value),ctypes.c_void_p)
    try:
        for (kind,name,language),data in updates.items():
            buffer=ctypes.create_string_buffer(data)
            if not api.UpdateResourceW(handle,ident(kind),ident(name),language,buffer,len(data)):
                raise ctypes.WinError(ctypes.get_last_error())
    except BaseException:
        api.EndUpdateResourceW(handle,True);raise
    if not api.EndUpdateResourceW(handle,False):raise ctypes.WinError(ctypes.get_last_error())

def reviewed_plan(plan,source):
    if plan.get('schema')!=1 or plan.get('reviewed') is not True:raise ValueError('Plan is not explicitly reviewed (schema 1)')
    if fingerprint(source).lower()!=str(plan.get('target_sha256','')).lower():raise ValueError('Target SHA-256 mismatch')
    for field in ('resource_edits','literal_edits','pchar_edits','pointer_edits'):
        if not isinstance(plan.get(field,[]),list):raise ValueError('Invalid '+field)

def source_location(pe,offset,size=1):
    section=section_at(pe,offset,size)
    if section.Name.rstrip(b'\0')==b'.rsrc':raise ValueError('Use resource edits for resource-section text')
    return section,pe.get_rva_from_offset(offset)

def verify_reference(raw,pe,ref,literal_offset):
    offset=number(ref['offset']);kind=ref['kind']
    source_location(pe,offset,4)
    expected=pe.OPTIONAL_HEADER.ImageBase+pe.get_rva_from_offset(literal_offset)
    if struct.unpack('<I',checked_span(raw,offset,4))[0]!=expected:raise ValueError('Literal reference mismatch')
    if kind=='immediate':
        if checked_span(raw,offset-1,1)[0] not in (0x68,0xb8,0xb9,0xba,0xbb,0xbe,0xbf):raise ValueError('Unexpected immediate opcode')
    elif kind!='data-pointer':raise ValueError('Reference kind must be reviewed: immediate or data-pointer')

def build(source,output,plan,overwrite=False):
    source=Path(source).resolve();output=Path(output).resolve()
    if source==output:raise ValueError('In-place application is prohibited')
    if output.exists() and (os.path.samefile(source,output) or not overwrite):raise ValueError('Output aliases source or already exists')
    reviewed_plan(plan,source)
    raw=source.read_bytes();original=pefile.PE(data=raw);before=resources(original)
    if original.FILE_HEADER.Machine!=0x14c and (plan.get('literal_edits') or plan.get('pchar_edits') or plan.get('pointer_edits')):
        raise ValueError('Literal/pointer editing currently supports x86 PE only')
    encoding=plan.get('ansi_encoding','cp936');updates={};grouped=collections.defaultdict(list)
    for edit in plan.get('resource_edits',[]):
        key=(edit['type'],edit['name'],edit['language']);grouped[key].append(edit)
    for key,edits in grouped.items():
        if key not in before:raise ValueError('Unknown resource: '+str(key))
        data=before[key]
        if data[:4]==b'TPF0':updates[key]=edit_dfm(data,edits,encoding)
        elif key[0]==6:
            values=string_table(data);seen=set()
            for edit in edits:
                index=number(edit['index'])
                if not 0<=index<16 or index in seen:raise ValueError('Invalid/duplicate string-table index')
                seen.add(index)
                if values[index]!=edit['old'] or placeholders(edit['old'])!=placeholders(edit['new']):raise ValueError('String-table old value/placeholders mismatch')
                values[index]=edit['new']
            updates[key]=encode_table(values)
        else:raise ValueError('Unsupported resource text format')

    spans=[];literal_spans=[]
    def reserve(offset,data):
        source_location(original,offset,len(data))
        for a,b in spans:
            if offset<b and a<offset+len(data):raise ValueError('Overlapping non-resource edits')
        spans.append((offset,offset+len(data)))
    for edit in plan.get('literal_edits',[]):
        off=number(edit['offset']);source_location(original,off-8,9+len(edit['old']))
        refs=edit.get('references',[])
        if not refs:raise ValueError('Literal edit requires reviewed references')
        for ref in refs:verify_reference(raw,original,ref,off)
        start,data=ansi_slot(raw,off,edit['old'],edit['new'],edit.get('encoding',encoding))
        reserve(start,data);literal_spans.append((start,data))
    for edit in plan.get('pchar_edits',[]):
        off=number(edit['offset']);source_location(original,off,len(edit['old'])+1)
        refs=edit.get('references',[])
        if not refs:raise ValueError('PChar edit requires reviewed references')
        for ref in refs:verify_reference(raw,original,ref,off)
        start,data=pchar_slot(raw,off,edit['old'],edit['new'],edit.get('encoding',encoding))
        reserve(start,data);literal_spans.append((start,data))

    pool=bytearray();pointer_rows=[]
    for edit in plan.get('pointer_edits',[]):
        slot=number(edit['slot_offset']);source_location(original,slot,4)
        ptr=struct.unpack('<I',checked_span(raw,slot,4))[0]
        if ptr!=number(edit['old_pointer']):raise ValueError('Description-table old pointer mismatch')
        old_offset=original.get_offset_from_rva(ptr-original.OPTIONAL_HEADER.ImageBase)
        # Verify the old slot but deliberately do not modify it.
        ansi_slot(raw,old_offset,edit['old'],edit['old'],'ascii')
        if edit.get('following_hex') is not None:
            tail=bytes.fromhex(edit['following_hex'])
            if checked_span(raw,slot+4,len(tail))!=tail:raise ValueError('Description metadata mismatch')
        encoded=edit['new'].encode(edit.get('encoding',encoding))
        pool.extend(b'\0'*(-len(pool)%4));pool.extend(b'\xff'*4+struct.pack('<I',len(encoded)))
        relative=len(pool);pool.extend(encoded+b'\0')
        reserve(slot,b'\0'*4);pointer_rows.append((slot,relative,edit))
    if pool:
        if POOL_KEY in before:raise ValueError('String-pool resource already exists')
        updates[POOL_KEY]=bytes(pool)

    output.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,output)
    update_resources(output,updates)
    changed=bytearray(output.read_bytes());after_pe=pefile.PE(data=bytes(changed))
    actual_spans=[]
    def place(old_offset,data):
        section,rva=source_location(original,old_offset,len(data))
        matching=next((s for s in after_pe.sections if s.Name==section.Name),None)
        if matching is None or matching.VirtualAddress!=section.VirtualAddress:raise ValueError('Non-resource layout changed')
        new_offset=after_pe.get_offset_from_rva(rva)
        changed[new_offset:new_offset+len(data)]=data;actual_spans.append((old_offset,data))
    for start,data in literal_spans:place(start,data)
    if pool:
        pool_rva=resource_rva(after_pe,POOL_KEY)
        for slot,relative,edit in pointer_rows:
            ptr=after_pe.OPTIONAL_HEADER.ImageBase+pool_rva+relative
            place(slot,struct.pack('<I',ptr))
    after_pe.close();output.write_bytes(changed)

    final=pefile.PE(data=bytes(changed));after=resources(final)
    if set(after)!=set(before)|({POOL_KEY} if pool else set()):raise ValueError('Resource identity set changed')
    for key,value in before.items():
        if after[key]!=updates.get(key,value):raise ValueError('Unexpected resource change')
    if pool and after[POOL_KEY]!=bytes(pool):raise ValueError('String-pool verification failed')
    expected_names={s.Name for s in original.sections}
    if {s.Name for s in final.sections}!=expected_names:raise ValueError('Section identity set changed')
    for section in original.sections:
        if section.Name.rstrip(b'\0')==b'.rsrc':continue
        expected=bytearray(section.get_data());start=section.PointerToRawData
        for offset,data in actual_spans:
            if start<=offset<start+section.SizeOfRawData:expected[offset-start:offset-start+len(data)]=data
        other=next(s for s in final.sections if s.Name==section.Name)
        if section.VirtualAddress!=other.VirtualAddress or bytes(expected)!=other.get_data():raise ValueError('Unexpected non-resource bytes/layout changed')
    if fingerprint(source)!=plan['target_sha256'].lower():raise ValueError('Source changed during build')
    result={'schema':1,'source_sha256':fingerprint(source),'output_sha256':fingerprint(output),
        'resource_edits':len(plan.get('resource_edits',[])),'literal_edits':len(plan.get('literal_edits',[])),'pchar_edits':len(plan.get('pchar_edits',[])),'pointer_edits':len(pointer_rows),
        'verification':'All changes match the reviewed resource/string/pointer plan; other non-resource section bytes and RVAs match.',
        'signature':'Resource rewriting may remove/invalidate the original signature.','installed':False,'launched':False}
    original.close();final.close();return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',required=True);p.add_argument('--out',required=True)
    p.add_argument('--plan',required=True);p.add_argument('--report',required=True);p.add_argument('--overwrite',action='store_true');a=p.parse_args()
    report=Path(a.report).resolve()
    if report in {Path(v).resolve() for v in (a.source,a.out,a.plan)}:raise ValueError('Report aliases an input/output')
    result=build(a.source,a.out,json.loads(Path(a.plan).read_text(encoding='utf-8-sig')),a.overwrite)
    report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result))

if __name__=='__main__':main()
