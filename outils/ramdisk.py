# noyau et ramdisk d'une image recovery : empreintes, format, proprietes, fstab
# usage : ramdisk.py recovery.img [...]
import struct,sys,hashlib,gzip,lzma
def cpio(b):
    o=0
    while b[o:o+6]==b'070701':
        h=[int(b[o+6+8*i:o+14+8*i],16) for i in range(13)]; nl=h[11]; fs=h[6]; nm=b[o+110:o+110+nl-1].decode('latin1'); s=(o+110+nl+3)&~3
        if nm=='TRAILER!!!': return
        yield nm,b[s:s+fs]; o=(s+fs+3)&~3
for p in sys.argv[1:]:
    d=open(p,'rb').read(); ks,_,rs=struct.unpack('<3I',d[8:20]); pg=struct.unpack('<I',d[36:40])[0]; r=lambda x:(x+pg-1)//pg*pg
    k=d[pg:pg+ks]; rd=d[pg+r(ks):pg+r(ks)+rs]
    print('==',p.split('/')[-1],'| noyau sha256',hashlib.sha256(k).hexdigest()[:16],'| ramdisk',rd[:4].hex())
    try: b=gzip.decompress(rd) if rd[:2]==b'\x1f\x8b' else lzma.decompress(rd)
    except Exception as e: print('  ramdisk non lu',e); continue
    F=dict(cpio(b)); print('  fichiers',len(F),'| init.recovery:',[n for n in F if n.startswith('init.recovery')])
    for n in ('prop.default','default.prop'):
        if n in F and F[n]:
            print('  ',' ; '.join(l for l in F[n].decode('latin1').split('\n') if any(x in l for x in('ro.product.device=','ro.twrp','ro.build.version.release=','ro.adb.secure','ro.build.date=','ro.bootimage.build.date=','ro.product.system.device','ro.build.version.security_patch','ro.debuggable','ro.build.type')))[:600])
    for n in F:
        if n.endswith(('recovery.fstab','twrp.fstab','twrp.flags')) and F[n]: print('  --',n); print('\n'.join('     '+l[:150] for l in F[n].decode('latin1').split('\n') if l.strip() and not l.startswith('#') and any(x in l for x in('/system','/vendor','/data','/product','/recovery','/boot','/dtb','/vbmeta','/misc')))[:1500])
