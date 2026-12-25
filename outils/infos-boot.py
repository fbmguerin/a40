# resume une image boot ou recovery : tailles, version d'en-tete, noyau
# usage : infos-boot.py image.img [...]
import sys,struct,re
for a in sys.argv[1:]:
    d=open(a,'rb').read(); k,_,r,_,s,_,_,p,hv,osv=struct.unpack('<10I',d[8:48]); x=''
    if hv>=1: x=' recovery_dtbo %d @%d'%struct.unpack('<IQ',d[1632:1644])
    m=re.search(rb'Linux version [^\n\0]{0,110}',d); foot=d[-64:-60]==b'AVBf'
    print(a.split('/')[-2]+'/'+a.split('/')[-1],'| noyau',k,'ramdisk',r,'second',s,'page',p,'v',hv,x,'| os',osv>>25,'patch',2000+((osv>>4)&127),osv&15,'| pied AVB',foot,'| SEANDROID',b'SEANDROIDENFORCE' in d,'|',m and m[0].decode('latin1')); print('   cmdline:',d[64:576].rstrip(b'\0').decode('latin1'))
