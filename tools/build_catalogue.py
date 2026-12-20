import json, csv, sys, collections
D='/tmp/fv/data/x/package/data/'
v1=json.load(open(D+'google-fonts-v1.json')); v2=json.load(open(D+'google-fonts-v2.json'))
L=json.load(open(D+'licenses.json')); V=json.load(open(D+'variable.json'))
found=dict(l.rstrip('\n').split('\t') for l in open('/tmp/fv/lic/found.tsv'))
tags=collections.defaultdict(dict)
for row in csv.reader(open('/tmp/fv/data/families.csv')):
    if len(row)<4: continue
    fam,_,tag,score=row[:4]
    if not tag.startswith('/') or tag.startswith('/Quality'): continue
    try: s=float(score)
    except: continue
    tags[fam][tag]=max(s,tags[fam].get(tag,0))
def lic(id):
    if id in L:
        t=L[id]['license']['type']
        return 'OFL' if 'Open Font' in t else 'Apache' if 'Apache' in t else 'UFL' if 'Ubuntu' in t else None
    return {'ofl':'OFL','apache':'Apache','ufl':'UFL'}.get(found.get(id))
out=[]; drop=[]
for id,f in v1.items():
    l=lic(id)
    if not l: drop.append(id); continue
    vv=v2[id]['variants']; nw=[];iw=[]
    for w,st in vv.items():
        if not w.isdigit(): continue
        if 'normal' in st: nw.append(int(w))
        if 'italic' in st: iw.append(int(w))
    ax={}
    if id in V:
        for a,r in V[id]['axes'].items():
            if a=='ital': continue
            ax[a]=[float(r['min']),float(r['max'])]
            ax[a]=[int(x) if x==int(x) else x for x in ax[a]]
    t=[]
    for tag,s in sorted(tags.get(f['family'],{}).items(), key=lambda x:-x[1]):
        parts=tag.strip('/').split('/')
        if parts[0]=='Expressive' and s<50: continue
        if parts[0]!='Expressive' and s<20: continue
        t.append('/'.join(parts))
    out.append({'f':f['family'],'c':f['category'],'n':sorted(nw),'i':sorted(iw),'a':ax or None,'t':t,'l':l,'s':f['subsets'],'u':f['lastModified']})
out.sort(key=lambda x:x['f'].lower())
for o in out:
    if not o['a']: del o['a']
print(len(out),'kept; dropped',drop,file=sys.stderr)
with open('/tmp/fv/site/fonts.json','w') as fp:
    fp.write('[\n'+',\n'.join(json.dumps(o,separators=(',',':'),ensure_ascii=False) for o in out)+'\n]\n')
c=collections.Counter(x for o in out for x in o['t']); print(c.most_common(80),file=sys.stderr)

# ---- curation: core vs extras ----
q=collections.defaultdict(list)
for r in csv.reader(open('/tmp/fv/data/families.csv')):
    if len(r)>=4 and r[2].startswith('/Quality'):
        try:q[r[0]].append(float(r[3]))
        except:pass
NOV={'Theme/Pixel','Theme/Distressed','Theme/Wacky','Theme/Blackletter','Theme/Medieval','Theme/Blobby','Theme/Shaded','Theme/Inline','Theme/Tuscan','Theme/Woodtype','Theme/Brush','Special use/Symbols','Special use/Barcode','Special use/Redaction','Purpose/Learn To Write','Theme/Art Nouveau','Theme/Stencil'}
def nov(f):
    return (f['c']=='handwriting' or any(t in NOV for t in f['t']) or any(t.startswith('Script') for t in f['t'])
        or (f['c']=='display' and any(t in ('Expressive/Childlike','Expressive/Cute','Expressive/Awkward') for t in f['t'])))
qual=lambda f:(sum(q[f['f']])/len(q[f['f']]) if q[f['f']] else 0)+len(set(f['n']+f['i']))
novs=sorted([f for f in out if 'latin' in f['s'] and nov(f) and 'Purpose/Learn To Write' not in f['t'] and 'Special use/Barcode' not in f['t'] and 'Special use/Redaction' not in f['t']],key=lambda f:-qual(f))
keep=set();caps=collections.Counter()
for f in novs:
    g='pixel' if 'Theme/Pixel' in f['t'] else 'script' if (f['c']=='handwriting' or any(t.startswith('Script') for t in f['t'])) else 'other'
    lim={'pixel':6,'script':70,'other':50}[g]
    if caps[g]<lim: caps[g]+=1; keep.add(f['f'])
for f in out:
    if 'latin' not in f['s'] or (nov(f) and f['f'] not in keep): f['x']=1
print('core',sum(1 for f in out if 'x' not in f),'extras',sum(1 for f in out if 'x' in f),caps,file=sys.stderr)
with open('/tmp/fv/site/fonts.json','w') as fp:
    fp.write('[\n'+',\n'.join(json.dumps(o,separators=(',',':'),ensure_ascii=False) for o in out)+'\n]\n')
