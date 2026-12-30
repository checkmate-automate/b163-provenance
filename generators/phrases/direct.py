# Direct (non-hash) text/number encodings of the B-163 seed, read backwards. Both byte orders, bit-reversed, nibble-swapped.
import itertools,re,sys
S=bytes.fromhex('85E25BFE5C86226CDB12016F7553F9D0E693A268')
CTL={'SEED':bytes.fromhex('D5014E4B60EF2BA8B6211B4062BA3224E0427DD3'),'XKEY':bytes.fromhex('BD029BBE7F51960BCF9EDB2B61F06F0FEB5A38B6')}
import os
words=set()
# Word list path: first argument, then $WORDS_ALPHA, then words_alpha.txt beside this script.
# Source: https://github.com/dwyl/english-words (words_alpha.txt, 370k entries); not vendored here.
# Without it the small built-in list below is used, which scores far fewer incidental words.
for p in (sys.argv[1] if len(sys.argv)>1 else '', os.environ.get('WORDS_ALPHA',''),
          os.path.join(os.path.dirname(os.path.abspath(__file__)),'words_alpha.txt')):
    if p and os.path.exists(p): words|={w.strip().lower() for w in open(p,errors='ignore') if len(w.strip())>=3}
if not words: words={w for w in "the and for are but not you all any can had her was one our out day get has him his how man new now old see two way who boy did its let put say she too use curve seed random jerry raise nsa nist field binary koblitz give deserves prime point order hash secure test".split()}
def bitrev(b): return bytes(int(f'{x:08b}'[::-1],2) for x in b)
def nibswap(b): return bytes(((x&15)<<4)|(x>>4) for x in b)
def variants(b):
    yield 'BE',b; yield 'LE',b[::-1]; yield 'bitrev',bitrev(b)[::-1]; yield 'bitrev-bytes',bitrev(b); yield 'nibswap',nibswap(b)
def bits(b): return ''.join(f'{x:08b}' for x in b)
def chunks(bs,n,off=0): return [int(bs[i:i+n],2) for i in range(off,len(bs)-n+1,n)]
def score(s):
    s2=re.sub('[^a-z]',' ',s.lower()); ws=[w for w in s2.split() if len(w)>=3]; hit=[w for w in ws if w in words]
    return len(hit),hit
def decode(name,b):
    out=[]
    n=int.from_bytes(b,'big')
    # 8-bit ASCII / EBCDIC
    out.append(('ascii8',''.join(chr(x) if 32<=x<127 else '.' for x in b)))
    try: out.append(('ebcdic',b.decode('cp037',errors='replace')))
    except: pass
    bs=bits(b)
    for off in range(0,7):
        out.append((f'ascii7@{off}',''.join(chr(x) if 32<=x<127 else '.' for x in chunks(bs,7,off))))
    for off in range(0,6):
        out.append((f'sixbit@{off}',''.join(chr(x+32) for x in chunks(bs,6,off))))
        out.append((f'6bit-az@{off}',''.join((chr(x-1+97) if 1<=x<=26 else ' ') for x in chunks(bs,6,off))))
    for off in range(0,5):
        out.append((f'5bit-az@{off}',''.join((chr(x-1+97) if 1<=x<=26 else ' ') for x in chunks(bs,5,off))))
        out.append((f'5bit-AZ0@{off}',''.join((chr(x+97) if x<26 else ' ') for x in chunks(bs,5,off))))
    # radix conversions of the whole integer
    for base,alpha,nm in ((26,'abcdefghijklmnopqrstuvwxyz','base26'),(27,' abcdefghijklmnopqrstuvwxyz','base27'),(36,'0123456789abcdefghijklmnopqrstuvwxyz','base36'),(37,' 0123456789abcdefghijklmnopqrstuvwxyz','base37')):
        m=n; s=''
        while m: s=alpha[m%base]+s; m//=base
        out.append((nm,s))
    out.append(('decimal',str(n)))
    # RAD-50 (PDP-11): 16-bit words, 3 chars each, alphabet " ABCDEFGHIJKLMNOPQRSTUVWXYZ$.%0123456789"
    r50=' ABCDEFGHIJKLMNOPQRSTUVWXYZ$.%0123456789'
    for wo in ('big','little'):
        s=''
        for i in range(0,20,2):
            w=int.from_bytes(b[i:i+2],wo)
            if w<40**3: s+=r50[w//1600]+r50[(w//40)%40]+r50[w%40]
            else: s+='???'
        out.append((f'rad50-{wo}',s))
    return out
for label,b in [('B163',S)]+list(CTL.items()):
    best=[]
    for vn,vb in variants(b):
        for en,s in decode(vn,vb):
            k,h=score(s); best.append((k,vn,en,s,h))
    best.sort(reverse=True)
    print(f'== {label}: top readings by dictionary words found')
    for k,vn,en,s,h in best[:6]: print(f'  {k} words {vn:12s} {en:14s} {s[:60]!r} {h[:6]}')
    print('  ascii8 BE :',repr(decode("BE",b)[0][1]),' LE:',repr(decode("LE",b[::-1])[0][1]))
    n=int.from_bytes(b,'big'); d=str(n); print('  decimal:',d,' longest digit run:',max(len(m.group()) for m in re.finditer(r'(\d)\1*',d)))
