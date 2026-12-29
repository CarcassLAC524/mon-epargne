# Complète brut.json avec les grands indices hors zone ESMA (Londres, Suisse, Amérique du Nord) et des actions mondiales très connues.
import json
src=open('essai.py').read().split('W=[(')[0];exec(src)
exec('def wiki(p):'+open('essai.py').read().split('def wiki(p):')[1].split('\nwith ')[0])
C=json.load(open('brut.json'));N={}
W=[('FTSE_100_Index','.L'),('FTSE_250_Index','.L'),('Swiss_Market_Index','.SW'),('SMI_MID','.SW'),('Nasdaq-100',''),('List_of_S%26P_400_companies',''),('List_of_S%26P_600_companies',''),('S%26P/TSX_60','.TO')]
bil={}
with ThreadPoolExecutor(4) as x:
    for a,L in x.map(wiki,W):
        bil[a]=len(L)
        for s,n in L:N.setdefault(s,n)
G='''TSM Taiwan Semiconductor|BABA Alibaba|TM Toyota Motor|SONY Sony|SPOT Spotify|ARM Arm Holdings|MSTR Strategy|SHOP Shopify|NU Nu Holdings|MELI MercadoLibre|SE Sea|JD JD.com|BIDU Baidu|PDD PDD Holdings|NIO NIO|XPEV XPeng|LI Li Auto|INFY Infosys|HDB HDFC Bank|IBN ICICI Bank|VALE Vale|PBR Petrobras|ITUB Itaú Unibanco|RIO Rio Tinto|BHP BHP Group|HMC Honda|MUFG Mitsubishi UFJ|NTES NetEase|GRAB Grab|CPNG Coupang|RIVN Rivian|LCID Lucid|SNAP Snap|PINS Pinterest|RBLX Roblox|SOFI SoFi|HOOD Robinhood|RDDT Reddit|CRCL Circle|CRWV CoreWeave|FIG Figma|KLAR Klarna|SNOW Snowflake|NET Cloudflare|MDB MongoDB|TEAM Atlassian|ZM Zoom|U Unity|RKLB Rocket Lab|ASTS AST SpaceMobile|IONQ IonQ|RGTI Rigetti|QBTS D-Wave Quantum|OKLO Oklo|SMR NuScale Power|NBIS Nebius|MARA MARA Holdings|RIOT Riot Platforms|GME GameStop|AMC AMC Entertainment|BYND Beyond Meat|ONON On Holding|BIRK Birkenstock|FLUT Flutter|CHWY Chewy|DKNG DraftKings|TOST Toast|AFRM Affirm|UPST Upstart|BILL BILL Holdings|TWLO Twilio|OKTA Okta|PATH UiPath|S SentinelOne|AI C3.ai|SOUN SoundHound AI|JMIA Jumia|7203.T Toyota (Tokyo)|7974.T Nintendo|6758.T Sony (Tokyo)|9984.T SoftBank Group|0700.HK Tencent|9988.HK Alibaba (Hong Kong)|1211.HK BYD|1810.HK Xiaomi|3690.HK Meituan|005930.KS Samsung Electronics|000660.KS SK Hynix|IAM.CS Itissalat Al-Maghrib|ATW.CS Attijariwafa Bank'''
for l in G.split('|'):s,n=l.split(' ',1);N[s]=n
N={s:n for s,n in N.items() if s not in C}
def lot(l):
    d=get('https://query1.finance.yahoo.com/v7/finance/spark?range=5d&interval=1d&symbols='+urllib.parse.quote(','.join(l)));o={}
    try:
        for z in d['spark']['result']:
            m=z['response'][0]['meta']
            if m.get('regularMarketPrice') and time.time()-m['regularMarketTime']<20*86400:o[z['symbol']]=(m['currency'],m.get('longName') or m.get('shortName') or '')
    except Exception:pass
    return o
Z=list(N);p={}
with ThreadPoolExecutor(3) as x:
    for o in x.map(lot,[Z[k:k+20] for k in range(0,len(Z),20)]):p.update(o)
for s,(d,n) in p.items():C[s]={'i':'','g':'act','n':N[s] or n,'f':'','c':'','d':d}
bil.update(ajoutes=len(p),refuses=[s for s in Z if s not in p][:60],codes=codes);print(bil)
json.dump(C,open('brut.json','w'),ensure_ascii=False,indent=0);b=json.load(open('bilan.json'));b['complement']=bil;json.dump(b,open('bilan.json','w'),ensure_ascii=False,indent=1)
