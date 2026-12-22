"""Python 3 with numpy, Pillow, shapely. USGS NHD and Natural Earth."""
from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw
from shapely.geometry import shape
root=Path(__file__).parent
def read(n):return json.loads((root/(n+'.geojson')).read_text())
W,H=4400,2200
im=Image.new('RGB',(W,H),'#0000ff')
p=ImageDraw.Draw(im)
def xy(coords):
    lon,lat=np.array(coords).T
    t=(lat-38.79)/3.79
    mid=np.interp(lat,[38.79,39.6,40.5,41.4,42,42.57],[-75.04,-75.3,-75.24,-74.88,-75.23,-74.68])
    x=t*W
    y=H/2+(lon-mid)*np.minimum(1040,(1-t)*1450)
    return list(zip(x,y))
# AWS Terrain Tiles, Terrarium z8, x73–75 y94–98, smoothed before contouring
grid='#969dff'
for feature in read('relief43')['features']:
    p.line(xy(feature['geometry']['coordinates']),'#ffe3a2',1)
bay=shape(read('atlantic'))
pink='#ff92c5'
rivers=[]
for r in read('network')['features']:
    a=r['properties']
    order=a['StreamOrde']
    main=a['GNIS_NAME'].endswith('Delaware River')
    width=(max(5,4+31*(a['TotDASqKM']/33000)**1.4) if main else 2**(order-2)*0.78)
    rivers.append((main,order,int(width),xy(r['geometry']['coordinates'])))
rivers.sort(key=lambda r:r[:2])
rand=np.random.default_rng(16)
# Approximate representative sites, not locations of individual animals
sites=[
(-75.48,39.26,212,'#007769','Bombay Hook','Paludi salmastre','La marea attraversa i canali della palude. Gli uccelli migratori vi trovano riparo e nutrimento.','https://www.fws.gov/locations/bombay-hook-national-wildlife-refuge'),
(-74.89,39.12,192,'#c55429','Reeds Beach','Spiagge sabbiose','In primavera i piovanelli maggiori si fermano sulla spiaggia per nutrirsi delle uova dei limuli.','https://dep.nj.gov/wp-content/uploads/dsr/trends-red-knot.pdf'),
(-75.26,39.89,164,'#007769','Tinicum · Philadelphia','Palude urbana','Il Darby Creek attraversa una zona umida di acqua dolce soggetta alle maree nel rifugio John Heinz.','https://www.fws.gov/locations/john-heinz-national-wildlife-refuge-tinicum'),
(-74.73,40.18,163,'#007769','Abbott Marshlands','Acque dolci di marea','Stagni, boschi umidi e paludi di acqua dolce convivono vicino a Trenton.','https://www.nj.gov/drbc/library/documents/May2015_wetlands-month_AbbottMarshlands.pdf'),
(-75.01,41.05,184,'#65841a','Delaware Water Gap','Piana alluvionale','Le piene collegano periodicamente il corso del fiume alle terre circostanti.','https://home.nps.gov/dewa/learn/nature/floodplains.htm'),
(-75.06,41.61,132,'#7257ad','Upper Delaware','Fondali fluviali','Il mollusco filtratore Alasmidonta heterodon dipende per parte della sua vita da un piccolo pesce, Etheostoma olmstedi.','https://www.nps.gov/upde/learn/nature/nongame-fish-species.htm'),
(-75.13,42.01,91,'#286999','Catskills · East Branch','Acque fredde','Le acque fredde rilasciate dai bacini artificiali favoriscono la presenza delle trote anche in estate.','https://extapps.dec.ny.gov/docs/fish_marine_pdf/ffthecatskills.pdf')]
centers=[]
for n,(lon,lat,R,c,*_) in enumerate(sites):
    x,y=xy([(lon,lat)])[0]
    centers.append((x,y))
    # Small crosses with a minimum spacing, concentrated around each site.
    used=[]
    for _ in range(int(R*18)):
        t=rand.uniform(0,2*np.pi)
        r=R*rand.beta(1.7,1.8)*(1+.18*np.sin(3*t+n)+.12*np.cos(5*t-n))
        u,v=round(x+r*np.cos(t)),round(y+.86*r*np.sin(t))
        if any((u-a)**2+(v-b)**2<11**2 for a,b in used):continue
        used.append((u,v))
        h=int(rand.integers(3,6))
        p.line((u-h,v,u+h,v),'#ffe3a2',1)
        p.line((u,v-h,u,v+h),'#ffe3a2',1)
for pad,color in [(0,pink)]:
    poly=xy(bay.exterior.coords)
    p.polygon(poly,color)
    for island in bay.interiors: p.polygon(xy(island.coords),'#0000ff')
    if pad:p.line(poly,color,pad,joint='curve')
    for main,o,w,line in rivers:
        if pad and not main:continue
        p.line(line,color if main else '#f276ab',w+pad,joint='curve')
        if main:
            for x,y in [line[0],line[-1]]:
                r=(w+pad)/2
                p.ellipse((x-r,y-r,x+r,y+r),color)
for i in range(80,W,160):
    for j in range(60,H,160):
        p.line((i-9,j,i+9,j),grid,1)
        p.line((i,j-9,i,j+9),grid,1)
mask=Image.new('L',im.size)
ImageDraw.Draw(mask).polygon([(0,0),(W,H//2),(0,H)],255)
im.putalpha(mask)
im.save(root/'Atlantico.png')
page=Image.new('RGB',(W+320,H+320),'#faf9f6')
page.paste(im,(160,160),mask)
page.save(root/'Atlantico-sketch.png')
page.thumbnail((980,600))
page.save(root/'Atlantico-preview.png')
marks=cards=''
for i,site in enumerate(reversed(sites),1):
    _,_,_,c,title,habitat,desc,url=site
    x,y=centers[-i]
    marks+=f'<a href="#s{i}" aria-label="{title}" style="left:{x/W*100}%;top:{y/H*100}%;background:#0000ff">{i}</a>'
    cards+=f'<article id="s{i}" style="border-color:{c}"><b style="color:{c}">{i} · {habitat}</b><h2>{title}</h2>{desc} <a href="{url}">Fonte ↗</a></article>'
(root/'Atlantico.html').write_text('''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Delaware · Sette habitat</title>
<style>body{margin:4vw auto;width:90%;max-width:1180px;background:#faf9f6;color:#382831;font:16px/1.5 system-ui}h1,h2{font-family:Georgia;font-weight:400;margin:6px 0}h1{font-size:clamp(28px,4vw,60px)}nav{position:relative;margin:30px 0}img{display:block;width:100%}nav a{position:absolute;transform:translate(-50%,-50%);border:2px solid white;color:white;text-decoration:none;text-align:center;width:26px;line-height:26px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr));gap:22px}article{padding:14px;border-top:2px solid}article:target{background:#ffedc8}a{color:inherit}b{font-size:14px}</style>
<h1>Delaware · Dalle sorgenti alla baia</h1>Tocca i numeri per esplorare i sette luoghi, dalla punta verso il lato largo.
<nav><img src="Atlantico.png" alt="Il Delaware e i suoi affluenti in rosa">'''+marks+'</nav><main>'+cards+'</main><p>Le posizioni sono indicative. I piccoli + gialli indicano gli habitat. Le forme sono interpretazioni grafiche e non misurano estensione, numero di specie o abbondanza. Cartografia adattata da USGS e Natural Earth.</p></html>',encoding='utf8')
