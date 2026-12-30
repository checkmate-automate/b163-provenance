# Item 6: SHA-1 / SHA-0-free (SHA-1, double SHA-1, RIPEMD-160, MD5-prefix) of every line, pair of lines, paragraph and
# whole-entry block of the June (sci.crypt) and July NIST texts and the mirror .ps/.doc text, under whitespace/case normalisations.
import hashlib,re,itertools,subprocess,os
T=0x85e25bfe5c86226cdb12016f7553f9d0e693a268
TB=int.from_bytes(T.to_bytes(20,'big')[::-1],'big'); TR=int(bin(T)[2:].zfill(160)[::-1],2)
tg={T.to_bytes(20,'big'):'seed',TB.to_bytes(20,'big'):'byte-rev',TR.to_bytes(20,'big'):'bit-rev'}
tg16={k[:16]:v for k,v in tg.items()}
# Evidence files resolved relative to this script, so the repository runs from any checkout.
EV=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','evidence','files')
srcs={}
srcs['june_post']=open(os.path.join(EV,'E001b_sci.crypt_NISTs_ECC_params_thread_view_1999-07-23_to_26.txt'),errors='ignore').read()
srcs['july_pdf']=subprocess.run(['pdftotext','-layout',os.path.join(EV,'NIST_Recommended_Elliptic_Curves_July1999.pdf'),'-'],capture_output=True,text=True).stdout
srcs['doc_strings']=subprocess.run(['strings','-n','4',os.path.join(EV,'NISTReCur.doc')],capture_output=True,text=True).stdout
srcs['ps_text']=subprocess.run(['strings','-n','4',os.path.join(EV,'NISTReCur.ps')],capture_output=True,text=True).stdout
def norms(s):
    yield s; yield s.strip(); yield re.sub(r'\s+',' ',s).strip(); yield re.sub(r'\s+','',s); yield s.upper(); yield s.lower(); yield re.sub(r'\s+','',s).upper(); yield re.sub(r'\s+','',s).lower()
    yield s.strip()+'\n'; yield s.strip()+'\r\n'
n=0; hits=[]
def check(s,label):
    global n
    for v in set(norms(s)):
        b=v.encode('latin-1','ignore'); 
        for hh in (hashlib.sha1(b).digest(),hashlib.sha1(hashlib.sha1(b).digest()).digest(),hashlib.new('ripemd160',b).digest()):
            n+=1
            if hh in tg: hits.append((label,tg[hh],v[:60]))
        m=hashlib.md5(b).digest(); n+=1
        if m in tg16: hits.append((label,'md5-prefix:'+tg16[m],v[:60]))
for name,txt in srcs.items():
    lines=[l for l in txt.splitlines() if l.strip()]
    for i,l in enumerate(lines):
        check(l,name+':line')
        if i+1<len(lines): check(l+'\n'+lines[i+1],name+':2lines')
        if i+2<len(lines): check('\n'.join(lines[i:i+3]),name+':3lines')
    for para in re.split(r'\n\s*\n',txt):
        if para.strip(): check(para,name+':para')
    # entry blocks: from one 'Curve' heading to the next
    for blk in re.split(r'(?=Curve [KBP]-\d+)',txt):
        if blk.strip(): check(blk,name+':block')
    # every hex token and every run of hex tokens on a line
    for l in lines:
        toks=re.findall(r'[0-9A-Fa-f]{4,}',l)
        for a in range(len(toks)):
            for b in range(a+1,len(toks)+1): check(' '.join(toks[a:b]),name+':hexrun'); check(''.join(toks[a:b]),name+':hexcat')
print('hashes',n,'hits',hits)
