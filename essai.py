# Essai : les cours arrivent-ils depuis GitHub ? Liste générique de placements courants.
import json,time,urllib.request,urllib.parse,urllib.error
G={'Actions':['FR0000120073','FR0000121014','FR0000120321','FR0000120271','FR0000131104','FR0000120578','FR0000121972','FR0000125486','NL0000235190','FR0000133308','US0378331005','US5949181045'],
'ETF':['LU1681043599','IE00B4L5Y983','IE00BK5BQT80','FR0011871128','FR0013412020','IE00B5BMR087','LU1829221024','FR0013412285','IE00BKM4GZ66','FR0011550185'],
'Fonds actions':['FR0010148981','FR0000292278','LU1100076550','LU0099574567','FR0010321810','FR0000284689'],
'Fonds obligataires':['FR0010149120','LU0336084032','IE00B80G9288','FR0010032573','LU0151325312'],
'Fonds diversifiés':['FR0010135103','FR0010097683','LU0243957239','FR0011253624','FR0010434019'],
'Crypto':['=BTC-EUR','=ETH-EUR','=SOL-EUR','=XRP-EUR'],'Or et change':['=GC=F','=EURUSD=X','=SI=F']}
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'};n=0
def get(u):
    global n
    for k in range(3):
        n+=1
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=15) as r:return json.load(r),r.status
        except urllib.error.HTTPError as e:
            c=e.code
            if c!=429:return None,c
            time.sleep(4*(k+1))
        except Exception as e:c=type(e).__name__
    return None,c
out=[]
for g,L in G.items():
    for x in L:
        r={'groupe':g,'id':x.lstrip('=')} if x[0]=='=' else {'groupe':g,'id':x}
        if x[0]=='=':s=x[1:]
        else:
            d,c=get('https://query1.finance.yahoo.com/v1/finance/search?newsCount=0&quotesCount=6&q='+x);q=(d or {}).get('quotes') or [];r['recherche']=c
            r['trouves']=[(z.get('symbol'),z.get('exchange'),z.get('longname') or z.get('shortname')) for z in q];s=q[0]['symbol'] if q else None
        if s:
            d,c=get('https://query1.finance.yahoo.com/v8/finance/chart/'+urllib.parse.quote(s)+'?range=5d&interval=1d');r['cours_http']=c
            try:m=d['chart']['result'][0]['meta'];r.update(symbole=s,cours=m.get('regularMarketPrice'),devise=m.get('currency'),date=time.strftime('%Y-%m-%d',time.gmtime(m['regularMarketTime'])),nom=m.get('longName') or m.get('shortName'))
            except Exception as e:r['erreur']=str(e)[:80]
        out.append(r);print(json.dumps(r,ensure_ascii=False),flush=True);time.sleep(.4)
json.dump({'requetes':n,'lignes':out},open('resultat.json','w'),ensure_ascii=False,indent=1)
