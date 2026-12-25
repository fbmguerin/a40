# vbmeta AVB vide : aucune signature, aucun descripteur, flags 3 (verity + verification coupees)
# usage : vbmeta-vide.py sortie.img
import struct,sys
h=b'AVB0'+struct.pack('>II',1,0)+struct.pack('>QQ',0,0)+struct.pack('>I',0)+struct.pack('>10Q',*[0]*10)
h+=struct.pack('>Q',0)+struct.pack('>I',3)+struct.pack('>I',0)+b'avbtool 1.1.0'.ljust(48,b'\0')
h=h.ljust(256,b'\0'); assert len(h)==256 and struct.unpack('>I',h[120:124])[0]==3
open(sys.argv[1],'wb').write(h.ljust(4096,b'\0'))
