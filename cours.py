# Relève les cours publics de tout le catalogue, convertis en euros. Aucune donnée personnelle : la liste est la même pour tous.
import json,time,sys,urllib.request,urllib.parse,urllib.error,os
from concurrent.futures import ThreadPoolExecutor
S=[l.split('|')[0] for l in open('catalogue.txt',encoding='utf-8') if l.strip()];UA={'User-Agent':'Mozilla/5.0','Accept':'application/json'};stop=[0]
def lot(l):
    u='https://query1.finance.yahoo.com/v7/finance/spark?range=1d&interval=1d&symbols='+urllib.parse.quote(','.join(l))
    for k in range(3):
        if stop[0]>8:return{}
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20) as r:d=json.load(r)
            o={}
            for z in d['spark']['result']:
                try:m=z['response'][0]['meta'];o[z['symbol']]=(float(m['regularMarketPrice']),m['currency'],int(m['regularMarketTime']))
                except Exception:pass
            return o
        except urllib.error.HTTPError as e:
            if e.code==429:stop[0]+=1
            time.sleep(3*(k+1))
        except Exception:time.sleep(2)
    return{}
def tous(L):
    p={}
    with ThreadPoolExecutor(3) as x:
        for o in x.map(lot,[L[k:k+20] for k in range(0,len(L),20)]):p.update(o)
    return p
p=tous(S);old={}
if os.path.exists('cours.json'):old=json.load(open('cours.json'))['c']
DIV={'GBp':('GBP',100),'GBX':('GBP',100),'ZAc':('ZAR',100),'ILA':('ILS',100)}
dev={DIV.get(x[1],(x[1],1))[0] for x in p.values()}-{'EUR'}
fx=tous(['EUR'+d+'=X' for d in sorted(dev|{'USD'})]+['GC=F','SI=F'])
tx={'EUR':1.0};tx.update({k[3:6]:1/v[0] for k,v in fx.items() if k.startswith('EUR') and v[0]>0})
c=dict((k,v) for k,v in old.items() if k in set(S)|{'XAU','XAG'});neuf=0
for s,(x,d,t) in p.items():
    b,q=DIV.get(d,(d,1))
    if x>0 and b in tx and t>0:c[s]=[float('%.6g'%(x/q*tx[b])),t//86400];neuf+=1
for s,k in(('GC=F','XAU'),('SI=F','XAG')):
    if s in fx and 'USD' in tx:c[k]=[float('%.6g'%(fx[s][0]*tx['USD']/31.1034768)),fx[s][2]//86400]
print('cours relevés',neuf,'sur',len(S),'taux',tx,'or',c.get('XAU'),'argent',c.get('XAG'),'refus',stop[0])
if neuf<.8*len(S):sys.exit('Relevé incomplet : on garde le fichier précédent.')
json.dump({'t':int(time.time()),'c':c},open('cours.json','w'),separators=(',',':'))
