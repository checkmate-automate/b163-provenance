# Builds binary_basepoint_scan.json from results/res_*.json (scan.py output) and halfpoints.json (half.py output).
import os,json,glob
D=os.path.dirname(os.path.abspath(__file__))
hp=json.load(open(os.path.join(D,'halfpoints.json')))
out={}
for f in sorted(glob.glob(os.path.join(D,'results','res_*.json'))):
    nm=os.path.basename(f)[4:-5]; d=json.load(open(f))
    mult=[x for x in d['mult'][1:] if x>0]; div=[x for x in d['div'][1:] if x>0]
    h=hp.get(nm,{})
    out[nm]=dict(field_bits=d['M'],Gx='%x'%d['gx'],K=len(d['mult']),
        min_x_bits_kG=min(x.bit_length() for x in mult) if mult else None,
        min_x_bits_G_over_k=min(x.bit_length() for x in div) if div else None,
        x_G_over_2='%x'%d['div'][1] if len(d['div'])>1 and d['div'][1]>0 else None,
        x_G_over_4='%x'%d['div'][3] if len(d['div'])>3 and d['div'][3]>0 else None,
        **({'half_x_both':h['half'],'quarter_x_all':h['quarter']} if h else {}))
json.dump(out,open(os.path.join(D,'binary_basepoint_scan.json'),'w'),indent=1)
print('curves:',len(out))
