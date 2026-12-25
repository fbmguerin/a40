# liste les partitions d'un fichier PIT Samsung (tailles en Mo, blocs de 512 octets)
# usage : infos-pit.py fichier.pit
import struct,sys
d=open(sys.argv[1],'rb').read(); magic,n=struct.unpack('<2I',d[:8]); assert magic==0x12349876
s=lambda b:b.split(b'\0')[0].decode('latin1')
for i in range(n):
    e=d[28+132*i:28+132*(i+1)]; v=struct.unpack('<9I',e[:36])
    print('%3d  %-12s %9.2f Mo  %s'%(v[2],s(e[36:68]),v[6]*512/1048576,s(e[68:100]) or '-'))
