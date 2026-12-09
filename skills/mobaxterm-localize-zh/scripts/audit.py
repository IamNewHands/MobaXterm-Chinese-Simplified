"""Read-only inventory. References are candidates requiring manual review."""
import argparse
import collections
import json
import re
import struct
from pathlib import Path
import pefile
from dfm import Reader
from pe_resources import resources,fingerprint,is_display_path,has_chinese

def runtime_inventory(pe,raw):
    if pe.FILE_HEADER.Machine!=0x14c:raise ValueError('Runtime reference inventory currently supports x86 PE only; omit --runtime for resource audit')
    import capstone
    disassembler=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    literals={};base=pe.OPTIONAL_HEADER.ImageBase
    for section in pe.sections:
        if section.Name.rstrip(b'\0')==b'.rsrc':continue
        start=section.PointerToRawData;end=start+section.SizeOfRawData
        for match in re.finditer(b'\xff'*4,raw[start:end]):
            offset=start+match.start()+8
            if offset+4>=end:continue
            n=struct.unpack_from('<I',raw,offset-4)[0]
            if not 2<=n<=4096 or offset+n>=end:continue
            data=raw[offset:offset+n]
            if raw[offset+n]!=0 or not all(32<=c<127 or c in (9,10,13) for c in data):continue
            text=data.decode('ascii')
            if not re.search('[A-Za-z]{2}',text):continue
            va=base+section.VirtualAddress+offset-start
            literals[va]={'offset':offset,'text':text,'references':[]}
    # Byte-pattern references are not a proof of instruction boundaries.
    for section in pe.sections:
        if section.Name.rstrip(b'\0')==b'.rsrc':continue
        start=section.PointerToRawData;end=start+section.SizeOfRawData
        executable=bool(section.Characteristics&0x20000000)
        for offset in range(start,end-3):
            if executable:
                if offset==start or raw[offset-1] not in (0x68,0xb8,0xb9,0xba,0xbb,0xbe,0xbf):continue
            elif offset%4:continue
            va=struct.unpack_from('<I',raw,offset)[0]
            if va in literals:
                ref={'offset':offset,'kind':'candidate-immediate' if executable else 'data-pointer'}
                if executable:
                    address=base+section.VirtualAddress+offset-1-start
                    instructions=list(disassembler.disasm(raw[offset-1:min(offset+50,end)],address))[:8]
                    ref['context']=[{'address':hex(i.address),'mnemonic':i.mnemonic,'operands':i.op_str} for i in instructions]
                literals[va]['references'].append(ref)
    return list(literals.values())

def audit(path,include_runtime=False,ansi_encoding='cp936'):
    path=Path(path);raw=path.read_bytes();pe=pefile.PE(data=raw)
    display=[];forms=[];errors=[];keys=[]
    for key,data in resources(pe).items():
        keys.append({'type':key[0],'name':key[1],'language':key[2],'size':len(data)})
        if data[:4]!=b'TPF0':continue
        try:reader=Reader(data,ansi_encoding=ansi_encoding).parse()
        except Exception as error:
            errors.append({'resource':list(key),'error':str(error)});continue
        forms.append({'resource':list(key),'components':len(reader.classes)})
        for prop,(text,start,end,kind) in reader.strings.items():
            if kind==7 or not is_display_path(prop):continue
            display.append({'type':key[0],'name':key[1],'language':key[2],'path':list(prop),
                'text':text,'has_chinese':has_chinese(text),'has_latin':bool(re.search('[A-Za-z]{3}',text)),
                'classification':'needs-review' if re.search('[A-Za-z]{3}',text) and not has_chinese(text) else 'other'})
    runtime=runtime_inventory(pe,raw) if include_runtime else []
    result={'schema':1,'exe_name':path.name,'sha256':fingerprint(path),'machine':hex(pe.FILE_HEADER.Machine),
        'ansi_encoding':ansi_encoding,'resources':keys,'forms':forms,'parse_errors':errors,'display_properties':display,
        'runtime_ansi_literals':runtime,'limitations':['No program was launched.','English technical identifiers are not automatically translation defects.',
        'Runtime inventory covers recognizable ASCII AnsiString slots, not all Unicode/constructed text.',
        'Candidate references require instruction/data-layout review before patching.']}
    pe.close();return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--exe',required=True);parser.add_argument('--out',required=True)
    parser.add_argument('--runtime',action='store_true');parser.add_argument('--ansi-encoding',default='cp936');args=parser.parse_args()
    result=audit(args.exe,args.runtime,args.ansi_encoding)
    out=Path(args.out)
    if out.resolve()==Path(args.exe).resolve():raise ValueError('Report must not overwrite source executable')
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'forms':len(result['forms']),'display_properties':len(result['display_properties']),
        'parse_errors':len(result['parse_errors']),'runtime_literals':len(result['runtime_ansi_literals'])}))
    if result['parse_errors']:raise SystemExit(2)

if __name__=='__main__':main()
