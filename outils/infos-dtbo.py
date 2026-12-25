# liste les entrees d'une table DTBO/DTB Android (magic d7b7ab1e)
# usage : infos-dtbo.py dtbo.img [...]
import struct,sys
for a in sys.argv[1:]:
    d=open(a,'rb').read(); m,tot,hs,es,n,eo,pg,v=struct.unpack('>8I',d[:32]); print('==',a.split('/')[-1],'magic %08x'%m,'total',tot,'entrees',n,'page',pg,'version',v)
    for i in range(n):
        s,o,idd,rev,c0,c1,c2,c3=struct.unpack('>8I',d[eo+i*es:eo+i*es+32]); print('  %d taille %d offset %d id 0x%x rev 0x%x custom %x %x %x %x'%(i,s,o,idd,rev,c0,c1,c2,c3),'fdt',d[o:o+4]==b'\xd0\x0d\xfe\xed')
