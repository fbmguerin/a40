# decompresse un fichier .lz4 (format frame) avec la liblz4 du systeme
# usage : unlz4.py entree.lz4 sortie
import ctypes,ctypes.util,sys
L=ctypes.CDLL(ctypes.util.find_library('lz4') or 'liblz4.so.1'); L.LZ4F_decompress.restype=ctypes.c_size_t
s=open(sys.argv[1],'rb').read(); c=ctypes.c_void_p(); L.LZ4F_createDecompressionContext(ctypes.byref(c),100)
cap=8<<20; b=ctypes.create_string_buffer(cap); p=0
with open(sys.argv[2],'wb') as f:
    r=1
    while r!=0:
        o=ctypes.c_size_t(cap); i=ctypes.c_size_t(len(s)-p)
        r=L.LZ4F_decompress(c,b,ctypes.byref(o),s[p:] if p else s,ctypes.byref(i),None)
        assert not L.LZ4F_isError(ctypes.c_size_t(r)) and (i.value or o.value),(r,p)
        p+=i.value; f.write(ctypes.string_at(b,o.value))
