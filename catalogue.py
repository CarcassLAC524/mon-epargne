# Construit une fois la liste publique et générique des placements : nom, code ISIN, symbole Yahoo.
import json,time,io,re,zipfile,datetime,urllib.request,urllib.parse,urllib.error
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0','Accept':'application/json'};codes={};refus=0;T0=time.time();info={}
def brut(u,t=20):
    global refus
    for k in range(2):
        if refus>20:return None
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t) as r:codes[r.status]=codes.get(r.status,0)+1;return r.read()
        except urllib.error.HTTPError as e:
            codes[e.code]=codes.get(e.code,0)+1
            if e.code!=429:return None
            refus+=1;time.sleep(4)
        except Exception as e:codes[type(e).__name__]=codes.get(type(e).__name__,0)+1
def js(u):
    b=brut(u)
    try:return json.loads(b)
    except Exception:return None
A=datetime.date.today();d0=A-datetime.timedelta(days=10)
q=js('https://registers.esma.europa.eu/solr/esma_registers_firds_files/select?q=*&fq='+urllib.parse.quote(f'publication_date:[{d0}T00:00:00Z TO {A}T23:59:59Z]')+'&wt=json&rows=500')
docs=(q or {}).get('response',{}).get('docs',[]);F={}
for d in docs:
    m=re.match(r'FULINS_([CE])_(\d{8})_',d.get('file_name',''))
    if m:F.setdefault((m[1],m[2]),[]).append(d['download_link'])
info['fichiers']={f'{k[0]} {k[1]}':len(v) for k,v in F.items()}
BR=re.compile(r'carmignac|comgest|amundi|r-?co\b|rothschild|echiquier|sextant|moneta|oddo|lazard|m&g|pictet|fidelity|fid\.? ?f|jpm|blackrock|bgf|bsf|francaise|cpr|natixis|mirova|sycomore|varenne|hmg|eleva|candriam|axa|groupama|covea|mandarine|tikehau|dnca|clartan|centifolia|tocqueville|ofi|bnp|lbpam|ecofi|gay.?lussac|independance|magellan|schroder|ssgf|invesco|franklin|templeton|morgan|msif|goldman|nordea|dws|allianz|robeco|threadneedle|pimco|flossbach|ethna|r co|gemequity|hsbc|swiss life|uff|afer|agipi|keren|montbleu|amilton|sanso|trusteam|roche|raymond james|quadrige|ibk|thematics|loomis|harris|dorval|ostrum|seeyond|gemway|gems',re.I)
P={'E':{'XPAR','ALXP','XETR','XETA','XAMS','XBRU','MTAA','XMIL','XMAD'},'C':{'XPAR','XETR','XETA','XAMS','ETFP','XMIL'}}
S={}
def lire(k,url):
    b=brut(url,120)
    if not b:return
    z=zipfile.ZipFile(io.BytesIO(b))
    for n in z.namelist():
        for _,e in ET.iterparse(z.open(n)):
            if e.tag.rsplit('}',1)[-1]!='RefData':continue
            i=c=nm=mic='';
            for x in e.iter():
                t=x.tag.rsplit('}',1)[-1]
                if t=='Id' and not i:i=x.text or ''
                elif t=='FullNm':nm=x.text or ''
                elif t=='ClssfctnTp':c=x.text or ''
                elif t=='TradgVnRltdAttrbts':
                    for y in x:
                        if y.tag.rsplit('}',1)[-1]=='Id':mic=y.text or ''
            e.clear()
            if k=='E' and c[:2]=='ES' and mic in P['E']:g='act'
            elif k=='C' and c[:2]=='CE' and mic in P['C'] and i[:2] in('FR','LU','IE','DE'):g='etf'
            elif k=='C' and c[:2]!='CE' and i[:2] in('FR','LU','IE') and (i[:2]=='FR' or BR.search(nm)):g='fds'
            else:continue
            o=S.setdefault(i,{'g':g,'n':nm,'c':c,'m':set()});o['m'].add(mic)
            if g=='etf':o['g']='etf'
for k in 'EC':
    l=sorted([x for x in F if x[0]==k])
    if l:
        for u in F[l[-1]]:lire(k,u)
info['isin']={g:sum(o['g']==g for o in S.values()) for g in('act','etf','fds')}
def pr(i):
    o=S[i];return(0 if i[:2]=='FR' else 1,0 if 'XPAR' in o['m'] else 1,i)
L=[]
for g,cap in(('act',2600),('etf',3000),('fds',4000)):L+=sorted([i for i in S if S[i]['g']==g],key=pr)[:cap]
info['demandes']=len(L)
OK=('.PA','.AS','.BR','.DE','.MI','.MC','.LS','.F')
def ch(i):
    if time.time()-T0>1500:return i,None
    d=js('https://query1.finance.yahoo.com/v1/finance/search?newsCount=0&quotesCount=8&q='+i);r=(d or {}).get('quotes') or []
    r=[z for z in r if z.get('symbol')]
    if not r:return i,None
    if S[i]['g']=='act':z=r[0]
    else:z=min(r,key=lambda z:next((k for k,s in enumerate(OK) if z['symbol'].endswith(s)),9))
    return i,(z['symbol'],z.get('longname') or z.get('shortname') or '')
C={}
with ThreadPoolExecutor(6) as x:
    for i,z in x.map(ch,L):
        if z and z[0] not in C:C[z[0]]={'i':i,'g':S[i]['g'],'n':z[1] or S[i]['n'],'f':S[i]['n'],'c':S[i]['c']}
info['trouves']=len(C);info['s_recherche']=round(time.time()-T0)
old=json.load(open('resultat.json'))['liste']
for s,c in old.items():
    g={'Actions':'act','ETF':'etf','Crypto':'cry'}.get(c['g'])
    if g and s not in C and c['n'].strip()!='nan':C[s]={'i':'','g':g,'n':c['n'] or s,'f':'','c':''}
def lot(l):
    d=js('https://query1.finance.yahoo.com/v7/finance/spark?range=5d&interval=1d&symbols='+urllib.parse.quote(','.join(l)));o={}
    try:
        for z in d['spark']['result']:
            m=z['response'][0]['meta'];o[z['symbol']]=(m.get('regularMarketPrice'),m.get('currency'),m.get('regularMarketTime'))
    except Exception:pass
    return o
Z=list(C);p={}
with ThreadPoolExecutor(3) as x:
    for o in x.map(lot,[Z[k:k+20] for k in range(0,len(Z),20)]):p.update(o)
for s in Z:
    a=p.get(s)
    if not a or not a[0] or not a[2] or time.time()-a[2]>20*86400:C.pop(s)
    else:C[s]['d']=a[1]
info.update(retenus={g:sum(c['g']==g for c in C.values()) for g in('act','etf','fds','cry')},devises={d:sum(c['d']==d for c in C.values()) for d in {c['d'] for c in C.values()}},avec_isin=sum(bool(c['i']) for c in C.values()),codes=codes,refus=refus,secondes=round(time.time()-T0))
json.dump(info,open('bilan.json','w'),ensure_ascii=False,indent=1);json.dump(C,open('brut.json','w'),ensure_ascii=False,indent=0);print(info)
