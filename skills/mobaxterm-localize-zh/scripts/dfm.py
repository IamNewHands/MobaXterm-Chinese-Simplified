"""Read Delphi binary DFM values without changing non-text bytes."""
import struct

class Reader:
    def __init__(self,data,ansi_encoding='cp936'):
        self.data=data; self.pos=0; self.strings={}; self.classes={}
        self.ansi_encoding=ansi_encoding
    def read(self,n):
        b=self.data[self.pos:self.pos+n]
        if len(b)!=n: raise ValueError(('truncated',self.pos,n))
        self.pos+=n
        return b
    def u8(self): return self.read(1)[0]
    def u32(self): return struct.unpack('<I',self.read(4))[0]
    def short(self,encoding='cp1252'): return self.read(self.u8()).decode(encoding)
    def props(self,path):
        while True:
            name=self.short()
            if not name: break
            self.value(path+(name,))
    def value(self,path):
        start=self.pos; t=self.u8()
        if t==1:
            i=0
            while self.data[self.pos]:
                self.value(path+(str(i),)); i+=1
            self.pos+=1
        elif t in (2,3,4,5,15,16,17,19,21):
            self.read({2:1,3:2,4:4,5:10,15:4,16:8,17:8,19:8,21:8}[t])
        elif t in (6,7,12,18,20):
            if t in (6,7): s=self.short(self.ansi_encoding if t==6 else 'cp1252')
            else:
                n=self.u32()
                s=self.read(n*2 if t==18 else n).decode({12:self.ansi_encoding,18:'utf-16le',20:'utf-8'}[t],errors='strict')
            self.strings[path]=(s,start,self.pos,t)
        elif t==10: self.read(self.u32())
        elif t==11:
            while self.short(): pass
        elif t==14:
            i=0
            while self.data[self.pos]:
                # Optional collection item order precedes vaList.
                if self.data[self.pos] in (2,3,4): self.value(path+('order',str(i)))
                if self.u8()!=1: raise ValueError(('collection',self.pos))
                self.props(path+(str(i),)); i+=1
            self.pos+=1
        elif t not in (0,8,9,13): raise ValueError(('unknown value',t,self.pos,path))
    def component(self,path=()):
        if self.data[self.pos]&0xf0==0xf0:
            flags=self.u8()&0xf
            if flags&2: self.value(path+('childpos',))
        cls=self.short(); name=self.short(); path=path+(name,)
        self.classes[path]=cls
        self.props(path)
        while self.data[self.pos]: self.component(path)
        self.pos+=1
    def parse(self):
        if self.read(4)!=b'TPF0': raise ValueError('Not DFM')
        self.component()
        if self.pos!=len(self.data): raise ValueError(('trailing data',self.pos,len(self.data)))
        return self

def encode_string(text):
    b=text.encode('utf-8')
    return b'\x14'+struct.pack('<I',len(b))+b
