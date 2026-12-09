"""Normalize only toolbar labels; preserve every unrelated INI byte."""
import pathlib,json,argparse,codecs,datetime

def convert(data,mapping,restore=False):
    if not isinstance(mapping,dict) or not all(isinstance(k,str) and isinstance(v,str) and k and v for k,v in mapping.items()):
        raise ValueError('Mapping must contain nonempty string pairs')
    if len(set(mapping.values()))!=len(mapping):raise ValueError('Mapping must be reversible (unique translations)')
    if any(any(c in value for c in '\r\n\0|') for pair in mapping.items() for value in pair):
        raise ValueError('Toolbar labels cannot contain line breaks, NUL or metadata separators')
    if any(value in mapping and value!=key for key,value in mapping.items()):
        raise ValueError('Mapping would change again on a repeated run')
    if data.startswith(codecs.BOM_UTF16_LE):encoding='utf-16le';bom=codecs.BOM_UTF16_LE
    elif data.startswith(codecs.BOM_UTF16_BE):encoding='utf-16be';bom=codecs.BOM_UTF16_BE
    elif data.startswith(codecs.BOM_UTF8):encoding='utf-8';bom=codecs.BOM_UTF8
    else:
        bom=b''
        if all(x<128 for x in data):encoding='cp936'
        else:
            try:data.decode('utf-8');encoding='utf-8'
            except UnicodeDecodeError:encoding='cp936'
    mapping={v:k for k,v in mapping.items()} if restore else mapping
    text=data[len(bom):].decode(encoding)
    lines=text.splitlines(keepends=True);active=False;changes=[];section=[];out=[]
    for line in lines:
        stripped=line.strip()
        if stripped.startswith('[') and stripped.endswith(']'):
            active=stripped.lower()=='[toptoolbarbtns]'
        if active:section.append(line)
        new=line
        if active and not stripped.startswith((';','#','[')) and '=' in line:
            key,value=line.split('=',1)
            if key.strip().lower().startswith('btn'):
                token=value.strip();prefix=''
                if token.startswith('Toolbar|'):prefix='Toolbar|';token=token[len(prefix):]
                # Session|... encodes a user session, never a toolbar label.
                if token in mapping:
                    leading=value[:len(value)-len(value.lstrip())]
                    trailing=value[len(value.rstrip()):]
                    replacement=prefix+mapping[token]
                    new=key+'='+leading+replacement+trailing
                    if new!=line:changes.append({'key':key.strip(),'old':prefix+token,'new':replacement})
        out.append(new)
    result=bom+''.join(out).encode(encoding)
    return result,changes,section,encoding

def normalize(path,backup_dir,mapping,restore=False,apply=False):
    path=pathlib.Path(path)
    if not path.exists():return {'changed':0,'reason':'INI file absent'}
    before=path.read_bytes();after,changes,section,encoding=convert(before,mapping,restore)
    if not changes:return {'changed':0,'reason':'No toolbar labels require conversion'}
    if not apply:return {'changed':0,'would_change':len(changes),'dry_run':True,'encoding':encoding,'changes':changes}
    backup_dir=pathlib.Path(backup_dir);backup_dir.mkdir(parents=True,exist_ok=True)
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup=backup_dir/('toolbar-section-'+stamp+'.json')
    backup.write_text(json.dumps({'path':str(path),'encoding':encoding,'section_before':section,'changes':changes},ensure_ascii=False,indent=2),encoding='utf-8')
    try:path.write_bytes(after)
    except:
        path.write_bytes(before);raise
    assert path.read_bytes()==after
    return {'changed':len(changes),'section_backup':str(backup),'encoding':encoding}

def self_test():
    names={'Session':'会话','Settings':'设置','New tab':'新标签页','Doc':'文档'}
    samples=[
        '[Misc]\r\nA=untouched\r\n[TopToolbarBtns]\r\nBtn0=Session\r\nBtn1=Toolbar|Settings\r\nBtn2=Session|my server\r\nBtn3=Unrecognized custom\r\n[Other]\r\nKeep=all bytes\r\n',
        '[Misc]\nName=中文示例\n[TopToolbarBtns]\nBtn0=New tab\nBtn1=Doc\n; keep comment\n[Other]\nKey=值\n',
        '[Misc]\nA=untouched\n',
    ]
    checked=0
    for text in samples:
        for encoding,bom in [('utf-8',b''),('utf-8',codecs.BOM_UTF8),('cp936',b''),('utf-16le',codecs.BOM_UTF16_LE)]:
            before=bom+text.encode(encoding)
            after,changes,_,_=convert(before,names)
            restored,_,_,_=convert(after,names,True)
            assert restored==before,(text,encoding)
            assert convert(after,names)[0]==after
            assert b'Session|my server' in after or encoding=='utf-16le' or 'Session|my server' not in text
            checked+=1
    # All known toolbar names, order and the metadata prefix round-trip.
    all_buttons='[TopToolbarBtns]\r\n'+''.join(f'Btn{i}=Toolbar|{name}\r\n' for i,name in enumerate(names))
    before=all_buttons.encode('utf-8');after,changes,_,_=convert(before,names)
    assert len(changes)==len(names)
    assert convert(after,names,True)[0]==before
    return {'encoding_and_unrelated_bytes_cases':checked,'sample_toolbar_names_roundtrip':len(names),'idempotence':True,'session_entries_preserved':True}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--path');parser.add_argument('--mapping');parser.add_argument('--backup-dir');parser.add_argument('--apply',action='store_true');parser.add_argument('--restore',action='store_true');parser.add_argument('--self-test',action='store_true');args=parser.parse_args()
    if args.self_test:result=self_test()
    else:
        if not args.path or not args.mapping:parser.error('--path and --mapping are required')
        if args.apply and not args.backup_dir:parser.error('--apply requires --backup-dir')
        mapping=json.loads(pathlib.Path(args.mapping).read_text(encoding='utf-8-sig'))
        result=normalize(args.path,args.backup_dir,mapping,args.restore,args.apply)
    print(json.dumps(result,ensure_ascii=True))
