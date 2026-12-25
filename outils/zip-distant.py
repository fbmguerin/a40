# extrait quelques fichiers d'un gros zip distant avec des requetes HTTP partielles
# usage : zip-distant.py url-du-zip dossier fichier [...]
import sys,io,zipfile,urllib.request,os
class R(io.RawIOBase):
    B=16<<20
    def __init__(s,u):
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes=0-0','User-Agent':'curl/8'}),timeout=25)
        s.u=r.geturl(); s.n=int(r.headers['Content-Range'].split('/')[1]); s.p=0; s.c=(0,b'')
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else (s.p+o if w==1 else s.n+o); return s.p
    def read(s,k=-1):
        if k<0: k=s.n-s.p
        out=b''
        while k>0 and s.p<s.n:
            a,b=s.c
            if not(a<=s.p<a+len(b)):
                e=min(s.n,s.p+max(s.B if s.n-s.p>s.B else 0,min(k,s.B),65536))-1
                b=urllib.request.urlopen(urllib.request.Request(s.u,headers={'Range':'bytes=%d-%d'%(s.p,e),'User-Agent':'curl/8'}),timeout=280).read(); a=s.p; s.c=(a,b)
            t=b[s.p-a:s.p-a+k]; out+=t; s.p+=len(t); k-=len(t)
        return out
z=zipfile.ZipFile(R(sys.argv[1])); d=sys.argv[2]; os.makedirs(d,exist_ok=True)
for n in sys.argv[3:]:
    if n in z.namelist(): open(os.path.join(d,os.path.basename(n)),'wb').write(z.read(n))
print(os.path.basename(d),'ok',sorted(os.listdir(d)))
