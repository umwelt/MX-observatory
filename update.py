import os,json,re,datetime,pathlib,concurrent.futures,math
from urllib.parse import urlsplit
import requests
from bs4 import BeautifulSoup
OUT=pathlib.Path(__file__).parent/'public'/'datos.json'
NOW=datetime.datetime.now(datetime.timezone.utc)
data=json.loads(OUT.read_text()).get('data',{}) if OUT.exists() else {}
errors={}; results={}
config={'inf':('910406','M'),'core':('910407','M'),'services':('910409','M'),'informal':('444610','M')}
for name in ('micro','poverty','income'):
    code=os.getenv('SERIES_'+name.upper(),'').strip()
    if re.fullmatch(r'\d+',code): config[name]=(code,'M' if name=='micro' else 'T')
class SourceError(Exception):
    """Only fixed, non-sensitive diagnostic messages."""
def get(url):
    try:
        parts=urlsplit(url)
        if parts.scheme!='https' or parts.netloc not in ('www.inegi.org.mx','www.imss.gob.mx'):
            raise SourceError('Origen no autorizado')
        r=requests.get(url,timeout=30,allow_redirects=False,headers={'User-Agent':'ObservatorioSalarioMX/1.0'})
        if r.status_code!=200:
            raise SourceError('Respuesta HTTP no válida')
        return r
    except requests.RequestException:
        raise SourceError('Error de conexión') from None
def public_url(url):
    return bool(isinstance(url,str) and (re.fullmatch(r'https://www\.inegi\.org\.mx/app/indicadores/\?ind=\d+',url) or re.fullmatch(r'https://www\.imss\.gob\.mx/prensa/archivo/\d{6}/\d+',url)))

def inegi(item):
    name,(code,freq)=item
    token=os.environ.get('INEGI_TOKEN','').strip()
    if not token: raise ValueError('Missing token')
    for bank in ('BIE','BISE','BIE-BISE'):
        try:
            url=f'https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/INDICATOR/{code}/es/00/false/{bank}/2.0/{token}?type=json'
            ss=[s for s in get(url).json().get('Series',[]) if str(s.get('INDICADOR'))==code]
            if len(ss)==1: break
        except (SourceError,ValueError): continue
    else: raise ValueError('Series not found')
    obs={}
    for o in ss[0]['OBSERVATIONS']:
        m=re.fullmatch(r'(\d{4})/(\d{1,2})',str(o['TIME_PERIOD']))
        if not m: continue
        y,n=map(int,m.groups()); n=n*3 if freq=='T' else n
        if not 1<=n<=12 or y<2023: continue
        try: v=float(o['OBS_VALUE'])
        except (ValueError,TypeError): continue
        if not math.isfinite(v): continue
        if name in ('informal','poverty') and not 0<=v<=100: raise ValueError('Unexpected unit')
        if name in ('inf','core','services') and not -20<=v<=40: raise ValueError('Unexpected inflation unit')
        obs[f'{y:04d}-{n:02d}']=v
    if not obs: raise ValueError('Empty series')
    return name,obs,f'https://www.inegi.org.mx/app/indicadores/?ind={code}'
def store(name,obs,url):
    for k,v in obs.items():
        if not '2024-01'<=k<='2027-12' or k>=NOW.strftime('%Y-%m'): continue
        y,m=k.split('-')
        data.setdefault(k,{})[name]={'v':v,'r':obs.get(f'{int(y)-1}-{m}'),'url':url,'retrieved':NOW.isoformat()}
    results[name]='Datos recuperados; revisar definición y unidad de la serie'
def imss(k):
    y,m=map(int,k.split('-')); ny,nm=(y+1,1) if m==12 else (y,m+1)
    archive=f'https://www.imss.gob.mx/prensa/archivo/{ny:04d}{nm:02d}'
    url=None
    for page in range(8):
        soup=BeautifulSoup(get(archive+('?page='+str(page) if page else '')).text,'html.parser')
        for a in soup.select('a[href]'):
            match=re.search(r'/prensa/archivo/\d{6}/\d+',a['href'])
            if not match: continue
            context=' '.join((a.get_text(' ',strip=True),a.get('title',''),a.parent.get_text(' ',strip=True)))
            if re.search(r'puestos de trabajo afiliados al instituto mexicano del seguro social',context,re.I):
                url='https://www.imss.gob.mx'+match.group()
                break
        if url: break
    if not url: raise ValueError('Missing bulletin')
    t=BeautifulSoup(get(url).text,'html.parser').get_text(' ',strip=True)
    months='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
    if not re.search(rf'{months[m-1]}\s+de\s+{y}',t,re.I): raise ValueError('Wrong period')
    patterns={'jobs':r'([\d,]{8,12})\s*(?:\([^)]*\)\s*)?puestos de trabajo','employers':r'([\d,]{7,11})\s*(?:\([^)]*\)\s*)?patrones\b'}
    vals={}
    for name,p in patterns.items():
        a=[int(v.replace(',','')) for v in re.findall(p,t,re.I)]
        a=[v for v in a if (10_000_000<=v<=40_000_000 if name=='jobs' else 500_000<=v<=2_000_000)]
        if len(set(a))==1: vals[name]=a[0]
    if not vals: raise ValueError('Ambiguous figures')
    return k,vals,url
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    fs={pool.submit(inegi,item):item[0] for item in config.items()}
    for f in concurrent.futures.as_completed(fs):
        try: store(*f.result())
        except Exception as e: errors[fs[f]]='Consulta no completada (serie, unidad o conexión)'
    months=[f'{y}-{m:02d}' for y in range(2024,2028) for m in range(1,13) if f'{y}-{m:02d}'<NOW.strftime('%Y-%m')]
    pending=[k for k in months if any(n not in data.get(k,{}) for n in ('jobs','employers')) or k==months[-1]]
    fs={pool.submit(imss,k):k for k in pending}
    for f in concurrent.futures.as_completed(fs):
        try:
            k,vs,url=f.result()
            for n,v in vs.items(): data.setdefault(k,{})[n]={'v':v,'url':url,'retrieved':NOW.isoformat()}
        except Exception as e: errors['imss_'+fs[f]]='Comunicado no localizado o formato no reconocido'
for k,row in data.items():
    y,m=k.split('-')
    for n in ('jobs','employers'):
        if n in row: row[n]['r']=data.get(f'{int(y)-1}-{m}',{}).get(n,{}).get('v')
for n in ('micro','poverty','income'):
    if n not in config: errors[n]='Conector pendiente de serie oficial'
# Rebuild the public payload from an explicit schema; never publish raw API objects.
clean={}
for period,row in data.items():
    if not re.fullmatch(r'202[4-7]-(0[1-9]|1[0-2])',period): continue
    for name,item in row.items():
        if name not in ('inf','core','services','informal','jobs','employers','micro','poverty','income'): continue
        if not isinstance(item,dict) or not public_url(item.get('url')): continue
        v,ref=item.get('v'),item.get('r')
        if type(v) not in (int,float) or not math.isfinite(v): continue
        if type(ref) not in (int,float) or not math.isfinite(ref): ref=None
        retrieved=item.get('retrieved','')
        if not isinstance(retrieved,str) or not re.fullmatch(r'[0-9T:.+Z-]{10,40}',retrieved): retrieved=None
        clean.setdefault(period,{})[name]={'v':v,'r':ref,'url':item['url'],'retrieved':retrieved}
payload=json.dumps({'version':1,'updated':NOW.isoformat(),'data':clean,'errors':errors,'results':results},ensure_ascii=False,indent=2,allow_nan=False)
token=os.environ.get('INEGI_TOKEN','').strip()
if token and token in payload:
    raise SystemExit('Publicación bloqueada: contenido sensible detectado')
OUT.write_text(payload)
print('Actualización terminada. Incidencias:',len(errors))
