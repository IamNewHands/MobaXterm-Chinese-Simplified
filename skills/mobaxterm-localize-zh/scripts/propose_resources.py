"""Generate a review draft; does not fetch, patch, install or launch anything."""
import argparse
import collections
import json
import re
from pathlib import Path
import pefile
from dfm import Reader
from pe_resources import resources,fingerprint,is_display_path,has_chinese,placeholders,string_table

# A short token reused in unrelated contexts ("15", "OK", "none") is the main source of
# wrong global matches. Only sentence-like sources may be matched by value alone.
LETTER=re.compile(r'[A-Za-z]')
# A single token carrying digits or punctuation is a version, algorithm, command or
# template ("RSA-2048", "mosh-server", "%host"); plain words stay translatable.
TOKEN_MACHINE=re.compile(r'[0-9%$@#=<>{}]|\w-\w|/\\')
TEMPLATE_MARK=re.compile(r'[<>{}]')

def is_translatable_source(text):
    value=(text or '').strip()
    if not LETTER.search(value):return False
    if TEMPLATE_MARK.search(value):return False
    return not (' ' not in value and TOKEN_MACHINE.search(value))

def has_letter(text):
    return bool(re.search('[A-Za-z]',text))

def is_help_keyword(path):
    return bool(path) and path[-1]=='HelpKeyword'

# HelpKeyword doubles as the toolbar display name, so plain words must be translated, but
# the same field also holds templates and commands ("<SSH login>", "mosh-server", "%host").
TEMPLATE_LIKE=re.compile(r'[<>{}%$\\/=#@\d]|\w-\w|^-|-$')

def is_template_like(text):
    return bool(TEMPLATE_LIKE.search(text))

def propose(target,reference_original,reference_translated,encoding='cp936',include_help_keyword=True):
    files=[pefile.PE(str(p)) for p in (target,reference_original,reference_translated)]
    current,english,chinese=[resources(p) for p in files]
    by_name={(t,n):d for (t,n,l),d in chinese.items()};context={};candidates=collections.defaultdict(set)
    for (kind,name,lang),data in english.items():
        translated=by_name.get((kind,name))
        if translated is None:continue
        if data[:4]==b'TPF0' and translated[:4]==b'TPF0':
            original=Reader(data,encoding).parse();localized=Reader(translated,encoding).parse()
            pairs=[(path,v[0],localized.strings[path][0]) for path,v in original.strings.items()
                if is_display_path(path) and path in localized.strings and v[3]!=7 and localized.strings[path][3]!=7]
        elif kind==6:pairs=[(str(i),a,b) for i,(a,b) in enumerate(zip(string_table(data),string_table(translated)))]
        else:continue
        for path,old,new in pairs:
            if is_help_keyword(path) and (not include_help_keyword or is_template_like(old)):continue

            if old and old!=new and has_chinese(new) and placeholders(old)==placeholders(new):
                context[(kind,name,path,old)]=new;candidates[old].add(new)
    unique={old:next(iter(values)) for old,values in candidates.items()
        if len(values)==1 and is_translatable_source(old)}
    edits=[];skipped=[]
    for (kind,name,lang),data in current.items():
        if data[:4]==b'TPF0':
            reader=Reader(data,encoding).parse()
            for path,(old,start,end,tag) in reader.strings.items():
                if not is_display_path(path) or tag==7:continue
                if is_help_keyword(path) and not include_help_keyword:
                    if old in unique or (kind,name,path,old) in context:skipped.append([kind,name,list(path),old,'help_keyword'])
                    continue
                if is_help_keyword(path) and is_template_like(old):
                    if old in unique or (kind,name,path,old) in context:skipped.append([kind,name,list(path),old,'template_like'])
                    continue
                new=context.get((kind,name,path,old))
                if new is None and old in unique and not is_help_keyword(path):
                    # Value-only matching is for sentences; a HelpKeyword can be a toolbar
                    # display name persisted in configuration, so it needs the same control.
                    new=unique[old]
                if new:edits.append({'type':kind,'name':name,'language':lang,'path':list(path),'old':old,'new':new})
        elif kind==6:
            for index,old in enumerate(string_table(data)):
                new=context.get((kind,name,str(index),old),unique.get(old))
                if new:edits.append({'type':kind,'name':name,'language':lang,'index':index,'old':old,'new':new})
    for p in files:p.close()
    return {'schema':1,'reviewed':False,'target_sha256':fingerprint(target),'ansi_encoding':encoding,
        'resource_edits':edits,'literal_edits':[],'pointer_edits':[],'skipped_help_keyword':skipped,
        'notes':['Review every change, especially Text, HelpKeyword, commands, placeholders and persisted option names.',
        'Numeric-only, symbol-only and identifier-like sources are not matched by value across resources; review context matches too.',
        'This is a resource proposal, not evidence that the running UI is fully translated.',
        'Generated translations remain subject to the reference source rights; do not commit them by default.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--target',required=True);p.add_argument('--reference-original',required=True)
    p.add_argument('--reference-translated',required=True);p.add_argument('--out',required=True);p.add_argument('--ansi-encoding',default='cp936')
    p.add_argument('--include-help-keyword',action='store_true',default=True,help='propose HelpKeyword display names (default); template/command-like values are always skipped')
    p.add_argument('--skip-help-keyword',dest='include_help_keyword',action='store_false',help='leave every HelpKeyword value in English')
    a=p.parse_args()
    out=Path(a.out)
    if out.resolve() in {Path(v).resolve() for v in (a.target,a.reference_original,a.reference_translated)}:raise ValueError('Output aliases an input')
    result=propose(a.target,a.reference_original,a.reference_translated,a.ansi_encoding,a.include_help_keyword)
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'reviewed':False,'proposed_resource_edits':len(result['resource_edits']),
        'skipped_help_keyword':len(result['skipped_help_keyword'])}))

if __name__=='__main__':main()
