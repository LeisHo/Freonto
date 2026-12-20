"""Stage 2 of the catalogue build.

Takes the Google Fonts catalogue written by build_catalogue.py and
  1. adds fonts from Fontsource (non-Google, plus Google families the metadata package lacks),
     Fontshare (ITF Free Font License) and Font Library (fontlibrary.org),
  2. adds derived "Style" tags (Modern, Retro, Swiss, Bauhaus, Clean, ...),
  3. decides which new fonts are everyday "core" fonts and which are extras.

Usage: python3 tools/build_extra.py <google fonts.json> <families.csv> <out fonts.json>
Sources live in tools/sources/ (see README there for where they came from).
"""
import json, csv, re, sys, os, collections

src_json, fam_csv, out_path = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
S = lambda p: os.path.join(HERE, 'sources', p)
F = json.load(open(src_json))
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
have = {norm(f['f']) for f in F}
names = {f['f'] for f in F}

# ---------- Google tag scores (for derived tags) ----------
score = collections.defaultdict(dict)
if os.path.exists(fam_csv):
    for r in csv.reader(open(fam_csv)):
        if len(r) >= 4 and r[2].startswith('/'):
            try: score[r[0]][r[2].strip('/')] = float(r[3])
            except ValueError: pass

def add(rec):
    k = norm(rec['f'])
    if k in have or rec['f'] in names: return False
    have.add(k); names.add(rec['f']); F.append(rec); return True

def name_tags(name, cat):
    n = name.lower(); t = []
    if re.search(r'grotes', n): t.append('Sans/Grotesque')
    if re.search(r'pixel|8.?bit|bitmap|\bdot|lcd|matrix|segment|dseg|5by7|teleindicadores', n): t.append('Theme/Pixel')
    if 'stencil' in n: t.append('Theme/Stencil')
    if re.search(r'brush', n): t.append('Theme/Brush')
    if re.search(r'blackletter|fraktur|gothic|textura', n) and cat != 'sans-serif': t.append('Theme/Blackletter')
    if re.search(r'round', n) and cat == 'sans-serif': t.append('Sans/Rounded')
    if cat == 'monospace': t.append('Monospace/Monospace')
    if cat == 'handwriting': t.append('Script/Handwritten')
    return t

STD = {100:'Thin',200:'ExtraLight',300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold',900:'Black'}
def split_keys(keys):
    n = sorted({int(k) for k in keys if not k.startswith('i')}); i = sorted({int(k[1:]) for k in keys if k.startswith('i')})
    return n, i

added = collections.Counter()
LICMAP = {'OFL-1.1':'OFL','OFL-1.1 AND CC-BY-4.0':'OFL','MIT':'MIT','mit':'MIT','CC0-1.0':'CC0','Unlicense':'Unlicense','Apache-2.0':'Apache'}

# ---------- Fontsource ----------
LEGACY = {'arima-madurai','bjcree','fredoka-one','source-sans-pro','source-serif-pro','merienda-one','coda-caption','gentium-book-basic','kantumruy','montserrat-subrayada','noto-sans-phags-pa','playwrite-nz-basic-guides','betania-patmos-gdl','betania-patmos-in-gdl'}
for m in json.load(open(S('fontsource.json'))):
    if m['category'] == 'symbols' or m['id'].startswith('yakuhan') or m['id'] in LEGACY: continue
    lic = LICMAP.get(m['license'])
    if not lic: continue
    cat = {'slab-serif':'serif','other':'display'}.get(m['category'], m['category'])
    ws = sorted(set(m['weights'])); it = 'italic' in m['styles']
    t = name_tags(m['family'], cat)
    if m['category'] == 'slab-serif': t.append('Slab/Geometric')
    rec = {'f':m['family'],'c':cat,'n':ws if 'normal' in m['styles'] else [],'i':ws if it else [],'t':t,'l':lic,'s':m['subsets'],'u':m['lastModified'],
           'h':['fs',m['type']+'/'+m['id']],'sp':'https://fontsource.org/fonts/'+m['id']}
    if not rec['n'] and not rec['i']: rec['n'] = ws
    if m.get('licenseUrl'): rec['lu'] = m['licenseUrl']
    if add(rec): added['fontsource-'+m['type']] += 1

# ---------- Fontshare (ITF Free Font License) ----------
FS_TAGS = {'Editorial':'Purpose/Editorial','Magazines':'Purpose/Editorial','Books':'Purpose/Easy Reading','Reading':'Purpose/Easy Reading','Text':'Purpose/Easy Reading',
           'Branding':'Purpose/Branding','Logos':'Purpose/Branding','Logo':'Purpose/Branding','Logotype':'Purpose/Branding','Posters':'Purpose/Posters','Poster':'Purpose/Posters',
           'Headlines':'Purpose/Posters','Banners':'Purpose/Posters','Websites':'Purpose/Web and UI','Apps':'Purpose/Web and UI','Screen':'Purpose/Web and UI','Code':'Monospace/Monospace',
           'Programming':'Monospace/Monospace','Experimental':'Expressive/Innovative','Funny':'Expressive/Playful','Fun':'Expressive/Playful','Kids':'Expressive/Childlike','Comic':'Expressive/Playful',
           'Fashion':'Expressive/Sophisticated','Wedding':'Expressive/Fancy','Calligraphy':'Script/Formal','Grunge':'Theme/Distressed'}
for slug, name, cats, lic, tags, wts, _v in json.load(open(S('fontshare.json'))):
    c0 = cats.split(',')[0].strip().lower()
    cat = {'sans':'sans-serif','serif':'serif','slab':'serif','display':'display','handwritten':'handwriting','script':'handwriting'}[c0]
    if 'Monospaced' in tags: cat = 'monospace'
    toks = wts.split(); n = sorted({int(x) for x in toks if x.isdigit()}); i = sorted({int(x[:-1]) for x in toks if x.endswith('i') and x[:-1].isdigit()})
    t = name_tags(name, cat) + sorted({FS_TAGS[x] for x in tags.split(',') if x in FS_TAGS})
    if c0 == 'slab': t.append('Slab/Geometric')
    if c0 == 'script': t.append('Script/Formal')
    if 'Blackletter' in cats: t.append('Theme/Blackletter')
    rec = {'f':name,'c':cat,'n':n,'i':i,'t':t,'l':'ITF','s':['latin','latin-ext'],'u':'2024-01-01','h':['sh',slug],'sp':'https://www.fontshare.com/fonts/'+slug}
    if add(rec): added['fontshare'] += 1

# ---------- Font Library ----------
# Older Font Library uploads of families already in the catalogue under another name.
FL_DUPES = {'Avería', 'Avería Serif', 'Crimson', 'Old Standard', 'Source Serif Pro', 'Gentium Basic', 'Charis'}
FL_LIC = {'OFL':'OFL','MIT':'MIT','Apache':'Apache','PD':'PD','CC0':'CC0','Vera':'Vera'}
FL_CAT = {'sans':'sans-serif','seri':'serif','disp':'display','hand':'handwriting','mono':'monospace'}
FL_LINES = [l for fn in ('fontlibrary.txt', 'fontlibrary-more.txt') if os.path.exists(S(fn)) for l in open(S(fn), encoding='utf-8')]
for line in FL_LINES:
    line = line.rstrip('\n')
    if not line: continue
    slug, name, c, lic, dl, enc = line.split('|', 5)
    cat = FL_CAT.get(c, 'display'); kind, rest = enc[0], enc[2:]
    rec = {'f':name,'c':cat,'t':name_tags(name, cat),'l':FL_LIC[lic],'s':['latin'],'u':'2026-12-18','h':['fl',slug],'sp':'https://fontlibrary.org/en/font/'+slug,'dl':int(dl)}
    if kind == '1':
        fam, keys = rest.rsplit(':', 1); rec['n'], rec['i'] = split_keys(keys.split())
        if fam != name: rec['ff'] = fam
    else:
        prefix, body = rest.split(':', 1); fm = {}
        if kind == 'S':
            for k in body.split():
                it = k.startswith('i'); w = int(k.lstrip('i'))
                fm[k] = prefix + ((STD[w] + 'Italic') if it and w != 400 else 'Italic' if it else STD[w])
        else:
            for kv in body.split(','):
                k, suf = kv.split('=', 1); fm[k] = prefix + suf
        rec['n'], rec['i'] = split_keys(fm.keys()); rec['fm'] = fm
    if not rec['n'] and not rec['i']: continue
    if name in FL_DUPES: continue
    if add(rec): added['fontlibrary'] += 1

# ---------- GitHub (foundries' own repos, files served from raw.githubusercontent.com) ----------
# tools/sources/github.json: one entry per family, files picked per weight key, pinned to a commit.
# Each repo's license was checked by hand (OFL/MIT/CC0/Bitstream Vera) when it was added.
if os.path.exists(S('github.json')):
    for g in json.load(open(S('github.json'), encoding='utf-8')):
        n, i = split_keys(g['gf'].keys())
        rec = {'f':g['f'],'c':g['c'],'n':n,'i':i,'t':name_tags(g['f'], g['c']) + [h for h in g['hints'] if '/' in h],'l':g['l'],'s':['latin','latin-ext'],
               'u':'2026-12-20','h':['gh', g['repo'] + '@' + g['sha']],'gf':g['gf'],'sp':'https://github.com/' + g['repo']}
        if g.get('var'): rec['gv'] = 1; rec['n'] = [300,400,500,600,700] if n else []; rec['i'] = [300,400,500,600,700] if i else []
        if 'Deco' in g['hints']: rec['dh'] = 1
        if add(rec): added['github'] += 1

# ---------- derived Style tags ----------
def sc(f, tag):
    return score.get(f['f'], {}).get(tag, 50 if tag in f['t'] else 0)

# Contemporary serifs picked by name (checked by eye); the rules above catch the rest.
MODERN_SERIF = (r'fraunces|newsreader|young ?serif|instrument serif|dm serif|literata|source serif 4|roboto (serif|slab)|\bbitter\b|zilla|\baleo\b|besley|brygada|gloock|petrona|piazzolla|bodoni moda|'
                r'\byrsa|\brasa\b|spectral|\blora\b|crimson pro|\beczar|faustina|domine|noticia|ibm plex serif|noto serif display|kingsbridge|goodfish|gupter|hedvig letters serif|ysabeau|'
                r'wittgenstein|gelasio|merriweather|amstelvar|stix two text|libertinus serif|comprehension|tenderness|\bmedio\b|minipax|erode|gambetta|zodiak|sentient|rowan|boska|bespoke serif|'
                r'gambarino|melodrama|lustria|playfair\b|vollkorn|alegreya\b|\bunna\b|rosario|caladea|kaisei|\bsono\b|tinos|linden hill|halant|cormorant\b|\bprata|ovo\b|cardo|labrada|radley|marcellus')
# Art Deco and its neighbours (Moderne, Nouveau/Secession, inline and engraved caps, Didone display,
# tall geometric caps), picked by name; Google's Art Deco / Art Nouveau / Didone tags count too.
DECO = (r'\bdeco\b|moderne|nouveau|gatsby|poiret|limelight|monoton|federo|gruppo|megrim|josefin|tenor sans|marcellus|italiana|\bforum\b|cinzel decorative|'
        r'abril fatface|bodoni moda|playfair display|yeseva|rozha|vidaloka|\bprata\b|\belsie\b|diplomata|fascinate|\bdorsa\b|smythe|pompiere|big shoulders inline|'
        r'bungee (hairline|inline|shade)|syncopate|julius sans|\bsail\b|emblema|plaster|bellefair|aboreto|gilda display|fredericka|kalnia|nixie one|wire one|poller one|'
        r'righteous|geostar|miltonian|bigelow|flamenco|aladin|amarante|aubrey|faculty glyphic|metamorphous|lancelot|almendra display|della respira|gravitas one|^ultra$|'
        r'unica one|six caps|gloock|dm serif display|imbue|antic didone|belleza|brassia|ouroboros|stint ultra|antonio|corben|playfair\b|cormorant unicase|vast shadow')
def style_tags(f):
    n = f['f'].lower(); t = set(f['t']); c = f['c']; ws = set(f['n'] + f['i']); out = []
    vintage = sc(f, 'Expressive/Vintage') >= (40 if c == 'display' else 55) or t & {'Theme/Art Deco','Theme/Woodtype','Theme/Tuscan','Theme/Art Nouveau','Theme/Inline','Theme/Shaded','Slab/Clarendon','Serif/Fat Face','Serif/Scotch'} \
        or re.search(r'retro|vintage|antique|typewriter|courier|old ?style|soviet|propagand|deco\b|western|victorian|edwardian|nouveau|70s|80s|90s|disco|groovy|funky|saloon|rodeo|cowboy|carnival|circus|diner|motel|jazz|swing|gazette|telegraph|1920|1930|1940|1950|1960|tt2020|keypunch|teleindicadores|'
                     r'hemingway|boeticher|hilo|ducados|blue highway|canada1500|effloresce|deftone|mourier|chaumont|ranchers|bahiana|grotesque bourgeoisie|broadaxe|tambourine|the alarm|anarchist|echotopia|strike nest|semyon|sputnik|journal 74|mops antiqua|schilder|sturkopf|saarland', n)
    swiss = c == 'sans-serif' and (sc(f, 'Sans/Neo Grotesque') >= 50 or sc(f, 'Sans/Grotesque') >= 60 or re.search(r'grotes|swiss|helvet|din\b|d-din|switzer|neue haas|inter\b|arimo|work sans|public sans|schibsted|hanken|supreme|general sans|archivo|figtree|geist', n))
    bauhaus = (c in ('sans-serif','display') and (sc(f, 'Sans/Geometric') >= 60 or re.search(r'bauhaus|futura|josefin|jost|spartan|kumbh|poppins|outfit|urbanist|questrial|didact|century gothic|avant|renner|satoshi|chillax|panchang|geomini|plus jakarta|lexend|montserrat|raleway|comfortaa|tenor', n))) \
        or (c == 'display' and t & {'Theme/Art Deco'})
    techy = t & {'Sans/Superellipse','Expressive/Futuristic','Expressive/Innovative','Theme/Techno'}
    fresh = (f.get('h') or [''])[0] == 'sh' or (c == 'sans-serif' and max(sc(f, 'Sans/Neo Grotesque'), sc(f, 'Sans/Geometric'), sc(f, 'Sans/Superellipse'), sc(f, 'Sans/Grotesque')) >= 40)
    curated_ms = c == 'serif' and re.search(MODERN_SERIF, n)
    modern_serif = c == 'serif' and (curated_ms or not vintage and not t & {'Serif/Old Style Garalde','Serif/Humanist Venetian','Theme/Blackletter','Theme/Medieval'} and bool(
        (f.get('h') or [''])[0] == 'sh' or 'Slab/Geometric' in t or sc(f, 'Slab/Geometric') >= 50
        or sc(f, 'Expressive/Innovative') >= 50 or sc(f, 'Expressive/Futuristic') >= 40
        or (sc(f, 'Purpose/Web and UI') >= 60 and sc(f, 'Expressive/Vintage') < 30)
        ))
    modern = (not vintage and c in ('sans-serif','display','monospace') and bool(swiss or bauhaus or techy or fresh)) or modern_serif
    calm = sc(f, 'Expressive/Calm') + sc(f, 'Expressive/Business') + sc(f, 'Expressive/Competent')
    rough = sc(f, 'Expressive/Rugged') >= 75 or t & {'Expressive/Awkward','Expressive/Childlike','Theme/Distressed','Theme/Wacky','Theme/Pixel'}
    clean = c == 'sans-serif' and not vintage and not rough and len(ws) >= 3 and (calm >= 120 or swiss or bauhaus or (not f['t'] or set(f['t']) <= {'Sans/Grotesque','Sans/Rounded','Monospace/Monospace','Purpose/Branding','Purpose/Web and UI','Purpose/Editorial','Purpose/Posters','Purpose/Easy Reading'}) and len(ws) >= 5)
    if modern: out.append('Style/Modern')
    if modern_serif: out.append('Style/Modern serif')
    if f.get('dh') or t & {'Theme/Art Deco','Theme/Art Nouveau'} or ('Serif/Didone' in t and c in ('display','serif') and sc(f, 'Serif/Didone') >= 60) or (c != 'handwriting' and re.search(DECO, n)):
        out.append('Style/Deco and Moderne')
    if vintage: out.append('Style/Retro')
    if swiss: out.append('Style/Swiss')
    if bauhaus: out.append('Style/Bauhaus')
    if clean: out.append('Style/Clean')
    if t & {'Serif/Old Style Garalde','Serif/Transitional','Serif/Humanist Venetian','Serif/Didone'} or re.search(r'garamond|caslon|baskerville|bodoni|didot|jenson|libertine', n): out.append('Style/Classic')
    if sc(f, 'Expressive/Sophisticated') >= 50 or sc(f, 'Expressive/Fancy') >= 60 or t & {'Serif/Didone','Script/Formal'}: out.append('Style/Elegant')
    if sc(f, 'Expressive/Happy') >= 60 or sc(f, 'Expressive/Playful') >= 60 or sc(f, 'Expressive/Cute') >= 50 or 'Sans/Rounded' in t: out.append('Style/Friendly')
    if t & {'Theme/Techno','Expressive/Futuristic'} or re.search(r'tech|cyber|digital|robot|orbit|space|future|quantum|terminal|lcd|segment|dseg', n): out.append('Style/Techy')
    if re.search(r'condensed|narrow|compressed|\bcond\b|tall|oswald|bebas|anton|big shoulders|league gothic|fjalla|pathway gothic', n) or ('wdth' in (f.get('a') or {}) and f['a']['wdth'][0] <= 75): out.append('Style/Condensed')
    if re.search(r'expanded|extended|wide|panchang|unbounded|syncopate|krona|lexend zetta|michroma', n) or ('wdth' in (f.get('a') or {}) and f['a']['wdth'][1] >= 125): out.append('Style/Wide')
    if re.search(r'typewriter|courier|special elite|cutive|tt2020|keypunch|gnutypewriter|anonymous', n): out.append('Style/Typewriter')
    if c in ('sans-serif','serif') and len(ws) >= 4 and f['i'] and not rough and not (vintage and c == 'sans-serif'): out.append('Style/Body text')
    if c == 'display' or sc(f, 'Expressive/Loud') >= 60: out.append('Style/Headline')
    if sc(f, 'Expressive/Rugged') >= 70 or 'Theme/Distressed' in t: out.append('Style/Grunge')
    return out

for f in F:
    f['t'] = style_tags(f) + [x for x in f['t'] if not x.startswith('Style/')]
    f['t'] = list(dict.fromkeys(f['t']))

# ---------- core vs extras for new fonts ----------
NOV = re.compile(r'pixel|bitmap|8.?bit|dseg|lcd|segment|matrix|minecraft|crass|mustache|butts|dodgy|trashy|sloppy|ugly|scramble', re.I)
for f in F:
    h = f.get('h')
    if not h or 'x' in f: continue
    latin = 'latin' in f['s']; ws = set(f['n'] + f['i'])
    novelty = NOV.search(f['f']) or 'Theme/Pixel' in f['t'] or 'Theme/Blackletter' in f['t']
    if h[0] == 'sh':
        core = not novelty
    elif h[0] == 'fl':
        core = latin and not novelty and (f['c'] == 'serif' or (f['c'] in ('sans-serif','monospace') and len(ws) >= 2))
    else:
        core = latin and not novelty and (f['c'] in ('sans-serif','serif','monospace') or (f['c'] == 'display' and len(ws) >= 3))
    if not core: f['x'] = 1
# Leis wants more retro fonts on show: clean retro fonts (not grunge, pixel or blackletter) are core,
# whichever source or stage put them in extras.
promoted = 0
for f in F:
    if f.get('x') and 'Style/Retro' in f['t'] and 'latin' in f['s'] and f['c'] in ('display','serif','sans-serif') \
            and not {'Style/Grunge','Theme/Pixel','Theme/Blackletter','Theme/Distressed','Expressive/Awkward','Theme/Wacky'} & set(f['t']) and not NOV.search(f['f']):
        del f['x']; promoted += 1
# Same for the Deco and Moderne look Leis asked for.
for f in F:
    if f.get('x') and 'Style/Deco and Moderne' in f['t'] and 'latin' in f['s'] and not {'Style/Grunge','Theme/Pixel','Theme/Distressed'} & set(f['t']) and not NOV.search(f['f']):
        del f['x']; promoted += 1
print('retro/deco promoted to core', promoted, file=sys.stderr)
for f in F: f.pop('dl', None); f.pop('dh', None)

F.sort(key=lambda x: x['f'].lower())
with open(out_path, 'w') as fp:
    fp.write('[\n' + ',\n'.join(json.dumps(o, separators=(',', ':'), ensure_ascii=False) for o in F) + '\n]\n')
st = collections.Counter(t for f in F for t in f['t'] if t.startswith('Style/'))
stc = collections.Counter(t for f in F if 'x' not in f for t in f['t'] if t.startswith('Style/'))
print('total', len(F), 'core', sum(1 for f in F if 'x' not in f), 'added', dict(added), file=sys.stderr)
print('style tags (all / core):', {k: (v, stc[k]) for k, v in sorted(st.items())}, file=sys.stderr)
