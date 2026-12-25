# compare deux arbres materiels (FDT) contenus dans des tables dtb/dtbo Android ou des images recovery v1
# usage : compare-fdt.py a.img numeroA b.img numeroB
import struct,sys
def fdts(p):
    d=open(p,'rb').read()
    if d[:8]==b'ANDROID!':
        n,o=struct.unpack('<IQ',d[1632:1644]); d=d[o:o+n]
    m,t,hs,es,n,eo,_,_=struct.unpack('>8I',d[:32]); r=[]
    for i in range(n):
        s,o=struct.unpack('>2I',d[eo+i*es:eo+i*es+8]); r.append((struct.unpack('>4I',d[eo+i*es+16:eo+i*es+32])[:2],d[o:o+s]))
    return r
def flat(b):
    _,_,so,st=struct.unpack('>4I',b[:16]); out={}; p=so; path=[]
    while 1:
        t,=struct.unpack('>I',b[p:p+4]); p+=4
        if t==1:
            e=b.index(b'\0',p); path.append(b[p:e].decode('latin1')); p=(e+4)&~3; out.setdefault('/'.join(path)+'/',b'')
        elif t==2: path.pop()
        elif t==3:
            l,no=struct.unpack('>2I',b[p:p+8]); p+=8; e=b.index(b'\0',st+no); out['/'.join(path)+':'+b[st+no:e].decode()]=b[p:p+l]; p=(p+l+3)&~3
        elif t==9: return out
a,ia,b,ib=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); x=flat(fdts(a)[ia][1]); y=flat(fdts(b)[ib][1])
skip=('phandle','__symbols__','__fixups__','__local_fixups__')
f=lambda d:{k:v for k,v in d.items() if not any(s in k for s in skip)}
x,y=f(x),f(y); ch=[k for k in x if k in y and x[k]!=y[k]]
print('==',a.split('/')[-1],ia,'contre',b.split('/')[-1],ib,': elements',len(x),len(y),'| absents',len(set(x)-set(y)),'| ajoutes',len(set(y)-set(x)),'| modifies',len(ch))
if len(sys.argv)>5:
    for t,s in(('-',sorted(set(x)-set(y))),('+',sorted(set(y)-set(x))),('~',ch)):
        for k in s[:int(sys.argv[5])]: print(' ',t,k[:150])
