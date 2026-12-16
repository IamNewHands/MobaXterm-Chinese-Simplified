import importlib.util
import json
import pathlib
import struct
import sys
import tempfile
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/'skills/mobaxterm-localize-zh/scripts'
sys.path.insert(0,str(SCRIPTS))
from dfm import Reader
from pe_resources import edit_dfm,ansi_slot,pchar_slot,placeholders
from toolbar_config import convert,normalize,self_test
from apply_plan import reviewed_plan,build
import propose_resources as propose_guards

def short(text):
    data=text.encode('ascii');return bytes([len(data)])+data

def make_dfm():
    # A generated form with an event, nested title, tab list and identifier.
    return (b'TPF0'+short('TForm')+short('Example')+
        short('BoundLabel.Caption')+b'\x06'+short('Available buttons:')+
        short('OnClick')+b'\x07'+short('ButtonClick')+
        short('Tabs.Strings')+b'\x01\x06'+short('General')+b'\x06'+short('Terminal')+b'\0'+
        b'\0\0')

class ResourceTests(unittest.TestCase):
    def test_nested_caption_and_tab_list(self):
        before=make_dfm()
        after=edit_dfm(before,[{'path':['Example','BoundLabel.Caption'],'old':'Available buttons:','new':'可用按钮：'},
            {'path':['Example','Tabs.Strings','1'],'old':'Terminal','new':'终端'}])
        parsed=Reader(after).parse()
        self.assertEqual(parsed.strings[('Example','BoundLabel.Caption')][0],'可用按钮：')
        self.assertEqual(parsed.strings[('Example','Tabs.Strings','1')][0],'终端')
        self.assertEqual(parsed.strings[('Example','OnClick')][0],'ButtonClick')
    def test_event_rejected(self):
        with self.assertRaises(ValueError):edit_dfm(make_dfm(),[{'path':['Example','OnClick'],'old':'ButtonClick','new':'别的事件'}])
    def test_wrong_old_rejected(self):
        with self.assertRaises(ValueError):edit_dfm(make_dfm(),[{'path':['Example','BoundLabel.Caption'],'old':'Wrong','new':'新'}])
    def test_duplicate_rejected(self):
        edit={'path':['Example','BoundLabel.Caption'],'old':'Available buttons:','new':'可用按钮：'}
        with self.assertRaises(ValueError):edit_dfm(make_dfm(),[edit,edit])
    def test_placeholder_order(self):
        self.assertNotEqual(placeholders('%s %d'),placeholders('%d %s'))
    def test_word_artifact_is_not_a_placeholder(self):
        # "a literal % sign" is prose; treating it as "% s" blocks a correct translation.
        self.assertEqual(placeholders('To get a literal % sign, enter %%.'),['%%'])
        self.assertEqual(placeholders('%d items and %s'),['%d','%s'])
    def test_truncated_dfm_rejected(self):
        with self.assertRaises((ValueError,IndexError)):Reader(make_dfm()[:-3]).parse()

class LiteralTests(unittest.TestCase):
    def test_fixed_slot_preserves_neighbors(self):
        raw=b'BEFORE!!'+b'\xff'*4+struct.pack('<I',11)+b'New session\0'+b'AFTER'
        start,data=ansi_slot(raw,16,'New session','新建会话','cp936')
        out=raw[:start]+data+raw[start+len(data):]
        self.assertEqual(len(raw),len(out));self.assertEqual(out[:12],raw[:12]);self.assertTrue(out.endswith(b'AFTER'))
        self.assertEqual(struct.unpack_from('<I',out,12)[0],8)
    def test_too_long_rejected(self):
        raw=b'\xff'*4+struct.pack('<I',3)+b'Doc\0'
        with self.assertRaises(ValueError):ansi_slot(raw,8,'Doc','文档','cp936')
    def test_header_mismatch_rejected(self):
        with self.assertRaises(ValueError):ansi_slot(b'\0'*20,8,'Doc','文','cp936')
    def test_negative_span_rejected(self):
        with self.assertRaises(ValueError):ansi_slot(b'',0,'Doc','文','cp936')
    def test_pchar_slot_preserves_neighbors(self):
        raw=b'HEAD'+b'Sorry, the files do not exist.\0'+b'TAIL'
        start,data=pchar_slot(raw,4,'Sorry, the files do not exist.','抱歉，文件不存在。','cp936')
        out=raw[:start]+data+raw[start+len(data):]
        self.assertEqual(len(raw),len(out));self.assertEqual(out[:4],b'HEAD');self.assertTrue(out.endswith(b'TAIL'))
        self.assertTrue(out[4:].startswith('抱歉，文件不存在。'.encode('cp936')+b'\0'))
    def test_pchar_old_mismatch_and_too_long_rejected(self):
        raw=b'Doc\0'
        with self.assertRaises(ValueError):pchar_slot(raw,0,'Other','其他','cp936')
        with self.assertRaises(ValueError):pchar_slot(raw,0,'Doc','文档文档','cp936')

class ConfigurationTests(unittest.TestCase):
    def test_multiencoding_roundtrip_and_idempotence(self):
        self.assertEqual(self_test()['encoding_and_unrelated_bytes_cases'],12)
    def test_user_entry_not_translated(self):
        before=b'[TopToolbarBtns]\nBtn0=Session|Settings\nBtn1=Toolbar|Settings\n'
        out,changes,_,_=convert(before,{'Settings':'设置'})
        self.assertIn(b'Session|Settings',out);self.assertEqual(len(changes),1)
    def test_nonreversible_mapping_rejected(self):
        with self.assertRaises(ValueError):convert(b'',{'A':'同名','B':'同名'})
    def test_mapping_cannot_inject_ini_lines_or_chain(self):
        for mapping in ({'A':'中文\nInjected=1'},{'A':'Toolbar|中文'},{'A':'B','B':'中文'}):
            with self.assertRaises(ValueError):convert(b'',mapping)
    def test_utf16_big_endian_roundtrip(self):
        import codecs
        before=codecs.BOM_UTF16_BE+'[TopToolbarBtns]\r\nBtn0=Settings\r\n'.encode('utf-16be')
        out,_,_,_=convert(before,{'Settings':'设置'})
        self.assertEqual(convert(out,{'Settings':'设置'},True)[0],before)
    def test_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as temp:
            path=pathlib.Path(temp)/'settings.ini';before=b'[TopToolbarBtns]\nBtn0=Settings\n';path.write_bytes(before)
            result=normalize(path,None,{'Settings':'设置'})
            self.assertTrue(result['dry_run']);self.assertEqual(path.read_bytes(),before)
    def test_apply_creates_section_only_backup_and_restores(self):
        with tempfile.TemporaryDirectory() as temp:
            path=pathlib.Path(temp)/'settings.ini';before=b'[Other]\nSecret=not-in-backup\n[TopToolbarBtns]\nBtn0=Settings\n';path.write_bytes(before)
            result=normalize(path,pathlib.Path(temp)/'backup',{'Settings':'设置'},apply=True)
            saved=pathlib.Path(result['section_backup']).read_text(encoding='utf-8')
            self.assertNotIn('not-in-backup',saved)
            normalize(path,pathlib.Path(temp)/'backup',{'Settings':'设置'},restore=True,apply=True)
            self.assertEqual(path.read_bytes(),before)

class ProposeGuardTests(unittest.TestCase):
    # The 24.3 -> 26.6 case showed value-only matching turning "15" into "12" and
    # leaving template/command HelpKeyword values translated. These pin the guards.
    def test_numeric_and_symbol_sources_never_matched_by_value(self):
        self.assertFalse(propose_guards.is_translatable_source('15'))
        self.assertFalse(propose_guards.is_translatable_source('115'))
        self.assertFalse(propose_guards.is_translatable_source('-'))
        self.assertFalse(propose_guards.is_translatable_source('RSA-2048'))
        self.assertFalse(propose_guards.is_translatable_source('mosh-server'))
        self.assertFalse(propose_guards.is_translatable_source('<SSH login>'))
    def test_sentences_and_display_words_stay_translatable(self):
        self.assertTrue(propose_guards.is_translatable_source('New session'))
        self.assertTrue(propose_guards.is_translatable_source('Multi monitors'))
        self.assertTrue(propose_guards.is_translatable_source('OK'))
        self.assertTrue(propose_guards.is_translatable_source('Cancel'))
    def test_template_like_help_keyword_detected(self):
        for text in ('<SSH login>', 'mosh-server', '%host', 'user/name'):
            self.assertTrue(propose_guards.is_template_like(text), text)
        for text in ('Print', 'New tab', 'MultiExec'):
            self.assertFalse(propose_guards.is_template_like(text), text)
    def test_help_keyword_path_detected(self):
        self.assertTrue(propose_guards.is_help_keyword(['Form','BtnPrint','HelpKeyword']))
        self.assertFalse(propose_guards.is_help_keyword(['Form','BtnPrint','Caption']))

class GuardTests(unittest.TestCase):
    def test_unreviewed_refused(self):
        with self.assertRaises(ValueError):reviewed_plan({'schema':1,'reviewed':False},__file__)
    def test_wrong_hash_refused_before_output(self):
        with tempfile.TemporaryDirectory() as temp:
            out=pathlib.Path(temp)/'copy.exe'
            with self.assertRaises(ValueError):build(__file__,out,{'schema':1,'reviewed':True,'target_sha256':'0'*64})
            self.assertFalse(out.exists())
    def test_source_alias_refused(self):
        with self.assertRaises(ValueError):build(__file__,__file__,{})

if __name__=='__main__':unittest.main()
