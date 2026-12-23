import re,sys,collections as C
c=C.Counter();sh=C.defaultdict(set);p=None
for l in open(sys.argv[1],encoding='latin-1'):
    m=re.match(r'<(f\w+)>\s+<!(.*?)>',l)
    if m: p=dict(re.findall(r'\$(\w)=(\S+)',m[2]));p['n']=m[1];continue
    m=re.match(r'<f\w+\.[^,>]+,(..?)(\w)[^>]*>\s+(.*)',l)
    if m and p:
        k=(p.get('I'),p.get('L'),p.get('H'));c[k]+=len(re.split(r'[.,]',re.sub(r'<.*?>','',m[3])));sh[k].add((p.get('Q'),p.get('B')))
print('sect lang main mots bifolios')
for k,v in sorted(c.items(),key=str):print(*k,v,len(sh[k]))
