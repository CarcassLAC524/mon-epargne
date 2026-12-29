# Essai à grande échelle, sur une liste générique construite automatiquement.
import json,time,io,re,urllib.request,urllib.parse,urllib.error
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'};codes={};bloque=0;T0=time.time()
def get(u,raw=False,h=H):
    global bloque
    for k in range(2):
        if bloque>15:return None
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=15) as r:codes[r.status]=codes.get(r.status,0)+1;b=r.read();return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            codes[e.code]=codes.get(e.code,0)+1
            if e.code!=429:return None
            bloque+=1;time.sleep(3)
        except Exception as e:codes[type(e).__name__]=codes.get(type(e).__name__,0)+1
    return None
cat={};log={}
def add(s,g,nom=''):
    if s and s not in cat:cat[s]={'g':g,'n':nom}
W=[('CAC_40','.PA'),('CAC_Next_20','.PA'),('CAC_Mid_60','.PA'),('EURO_STOXX_50',''),('DAX','.DE'),('MDAX','.DE'),('AEX_index','.AS'),('BEL_20','.BR'),('IBEX_35','.MC'),('FTSE_MIB','.MI'),('Nasdaq-100',''),('List_of_S%26P_500_companies','')]
def wiki(p):
    a,suf=p;b=get('https://en.wikipedia.org/wiki/'+a,True,{'User-Agent':'essai-cours/1.0'});L=[]
    if not b:return a,L
    for t in pd.read_html(io.StringIO(b.decode())):
        c=[x for x in t.columns if re.search(r'^(ticker|symbol)',str(x),re.I)]
        nm=[x for x in t.columns if re.search(r'compan|name|security',str(x),re.I)]
        if c and len(t)>15:
            for _,r in t.iterrows():
                s=str(r[c[0]]).split(':')[-1].strip()
                if re.fullmatch(r'[A-Za-z0-9.\-]{1,12}',s) and s!='nan':
                    if suf and not s.endswith(suf):s=s.split('.')[0]+suf
                    elif not suf and a!='EURO_STOXX_50':s=s.replace('.','-')
                    L.append((s,str(r[nm[0]]) if nm else ''))
            break
    return a,L
with ThreadPoolExecutor(4) as x:
    for a,L in x.map(wiki,W):
        log['wiki '+a]=len(L)
        for s,n in L:add(s,'Actions',n)
ETF=['amundi etf','amundi pea','amundi msci','lyxor','ishares core','ishares msci','ishares s&p','ishares eur','ishares nasdaq','ishares stoxx','vanguard ucits','vanguard ftse','xtrackers msci','xtrackers','bnp easy','spdr msci','spdr s&p','invesco ucits','wisdomtree','vaneck ucits','hsbc etf','ossiam','global x ucits','l&g ucits','ubs etf']
FND=['carmignac','comgest','amundi','r-co','echiquier','sextant','moneta','oddo','edmond de rothschild','lazard','m&g','pictet','fidelity funds','jpmorgan funds','blackrock global','la francaise','cpr','natixis','sycomore','varenne','hmg','eleva','candriam','axa','groupama','covea','mandarine','tikehau','dnca','clartan','centifolia','tocqueville','ofi','bnp paribas','lbpam','ecofi','gay-lussac','independance','magellan','schroder isf']
def chercher(a):
    q,ty=a;r=[]
    d=get('https://query1.finance.yahoo.com/v1/finance/lookup?formatted=false&count=100&start=0&type=%s&query=%s'%(ty,urllib.parse.quote(q)))
    try:r=[(z['symbol'],z.get('shortName') or z.get('longName') or '') for z in d['finance']['result'][0]['documents']]
    except Exception:pass
    v='lookup'
    if not r:
        d=get('https://query1.finance.yahoo.com/v1/finance/search?newsCount=0&quotesCount=50&q='+urllib.parse.quote(q));w={'etf':'ETF','mutualfund':'MUTUALFUND'}[ty];v='search'
        r=[(z['symbol'],z.get('longname') or z.get('shortname') or '') for z in (d or {}).get('quotes',[]) if z.get('quoteType')==w]
    return ty,q,v,r
with ThreadPoolExecutor(3) as x:
    for ty,q,v,r in x.map(chercher,[(q,'etf') for q in ETF]+[(q,'mutualfund') for q in FND]):
        log[f'{ty} {q}']=[v,len(r)]
        for s,n in r:
            if ty=='etf' and s.endswith(('.PA','.DE','.AS','.MI')):add(s,'ETF',n)
            if ty=='mutualfund' and s.endswith(('.F','.PA')):add(s,'Fonds',n)
for c in 'BTC ETH SOL XRP BNB ADA DOGE TRX AVAX LINK DOT LTC BCH XLM ATOM ETC XMR ALGO FIL VET AAVE XTZ EOS USDC USDT DAI HBAR ICP NEAR CRO SAND MANA THETA AXS EGLD ZEC DASH NEO IOTA SHIB'.split():add(c+'-EUR','Crypto')
for s in('GC=F','SI=F','PL=F','EURUSD=X','EURGBP=X','EURCHF=X'):add(s,'Or et change')
t1=time.time();S=list(cat);n0=sum(v for v in codes.values())
def lot(L):
    d=get('https://query1.finance.yahoo.com/v7/finance/spark?range=5d&interval=1d&symbols='+urllib.parse.quote(','.join(L)));o={}
    try:
        for z in d['spark']['result']:
            m=z['response'][0]['meta'];o[z['symbol']]=(m.get('regularMarketPrice'),m.get('currency'),m.get('regularMarketTime'))
    except Exception:pass
    return o
P={}
with ThreadPoolExecutor(3) as x:
    for o in x.map(lot,[S[i:i+20] for i in range(0,len(S),20)]):P.update(o)
spark=len(P);t2=time.time();R=[s for s in S if s not in P][:400]
def un(s):
    d=get('https://query1.finance.yahoo.com/v8/finance/chart/'+urllib.parse.quote(s)+'?range=5d&interval=1d')
    try:m=d['chart']['result'][0]['meta'];return s,(m.get('regularMarketPrice'),m.get('currency'),m.get('regularMarketTime'))
    except Exception:return s,None
with ThreadPoolExecutor(3) as x:
    for s,p in x.map(un,R):
        if p:P[s]=p
now=time.time();st={}
for s,c in cat.items():
    z=st.setdefault(c['g'],{'liste':0,'cours':0,'recents':0,'devises':{}});z['liste']+=1;p=P.get(s)
    if p and p[0]:z['cours']+=1;z['recents']+=bool(p[2] and now-p[2]<8*86400);z['devises'][p[1]]=z['devises'].get(p[1],0)+1;c['p']=p
res={'total':len(cat),'avec_cours':sum('p' in c for c in cat.values()),'par_type':st,'requetes':codes,'refus_429':bloque,'secondes':{'liste':round(t1-T0),'cours_par_lots':round(t2-t1),'cours_un_par_un':round(now-t2)},'par_lots':spark,'details':log,'liste':cat}
json.dump(res,open('resultat.json','w'),ensure_ascii=False,indent=0);print({k:v for k,v in res.items() if k!='liste'})
