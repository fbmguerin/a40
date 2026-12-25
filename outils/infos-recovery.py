# compare un recovery a une image boot qui fonctionne : meme noyau ? dtbo embarque ? taille ?
# usage : infos-recovery.py recovery.img boot.img dtbo.img
import struct,sys,hashlib
def lit(p):
    d=open(p,'rb').read(); assert d[:8]==b'ANDROID!'
    ks,_,rs,_,ss,_,_,pg,v=struct.unpack('<9I',d[8:44]); r=lambda x:(x+pg-1)//pg*pg
    n,o=struct.unpack('<IQ',d[1632:1644]) if v>=1 else (0,0)
    return dict(taille=len(d),v=v,noyau=d[pg:pg+ks],ramdisk=rs,dtbo=d[o:o+n] if n else b'',cmd=d[64:576].split(b'\0')[0].decode('latin1'),nom=d[48:64].split(b'\0')[0].decode('latin1'))
r,b=lit(sys.argv[1]),lit(sys.argv[2]); t=open(sys.argv[3],'rb').read(); h=lambda x:hashlib.sha256(x).hexdigest()[:16]
print('recovery',r['taille'],'octets (place 55574528) | en-tete v%d'%r['v'],'| ramdisk',r['ramdisk'],'| cmdline',r['cmd'],'| nom',r['nom'])
print('noyau recovery',h(r['noyau']),'| noyau boot',h(b['noyau']),'->','IDENTIQUES' if r['noyau']==b['noyau'] else 'differents')
print('dtbo embarque',len(r['dtbo']),'octets ->','identique au dtbo installe' if r['dtbo'] and t.startswith(r['dtbo'].rstrip(b'\0')[:len(t)]) else ('different' if r['dtbo'] else 'ABSENT'))
