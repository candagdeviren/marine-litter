"""Builds coastal_segment and coastal_facility from the OpenStreetMap extract."""
import json, sys
import geopandas as gpd
from shapely.geometry import LineString, Point
from shapely.ops import linemerge, polygonize, unary_union, substring
from shapely import STRtree
CRS=5253
j=json.load(open('data/marmaris_bodrum_osm.json'))['elements']
coast=[LineString([(p['lon'],p['lat']) for p in w['geometry']]) for w in j if w['type']=='way' and w.get('tags',{}).get('natural')=='coastline']
coast=gpd.GeoSeries(coast,crs=4326).to_crs(CRS).union_all()
dist={}
for e in j:
    t=e.get('tags',{})
    if e['type']=='relation' and t.get('boundary')=='administrative' and t.get('name')=='Marmaris':
        ls=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['type']=='way']
        dist[t['name']]=gpd.GeoSeries(list(polygonize(unary_union(ls))),crs=4326).to_crs(CRS).union_all()
segs=[];dropped=0
for d in('Marmaris',):
    c=coast.intersection(dist[d].buffer(50))
    m=linemerge([g for g in c.geoms if g.geom_type=='LineString'])
    parts=sorted(m.geoms if m.geom_type.startswith('Multi') else [m],key=lambda g:-g.length)
    n0=len(segs)
    for g in parts:
        ring=g.is_ring
        if g.length<300: dropped+=1; continue      # tiny islets and clipping remnants
        n=max(1,round(g.length/1000))
        for i in range(n):
            s=substring(g,i/n,(i+1)/n,normalized=True)
            segs.append((d,ring,s))
    print(d,'segments',len(segs)-n0,'km',round(sum(s[2].length for s in segs[n0:])/1000,1),'parts',len(parts))
print('dropped',dropped)
tree=STRtree([s[2] for s in segs])
q=lambda v:'NULL' if v is None else "'"+str(v).replace("'","''")+"'"
fac=[];seen=set()
for e in j:
    t=e.get('tags',{})
    k='marina' if t.get('leisure')=='marina' else 'harbour' if t.get('harbour')=='yes' else 'pier' if t.get('man_made')=='pier' else 'beach_resort' if t.get('leisure')=='beach_resort' else 'beach' if t.get('natural')=='beach' else None
    if not k: continue
    p=(e['lon'],e['lat']) if e['type']=='node' else (e['center']['lon'],e['center']['lat']) if 'center' in e else None
    ref=f"{e['type']}/{e['id']}"
    if not p or ref in seen: continue
    seen.add(ref); fac.append([ref,k,t.get('name'),Point(p)])
pts=gpd.GeoSeries([f[3] for f in fac],crs=4326).to_crs(CRS)
keep=[]
for f,p in zip(fac,pts):
    i=int(tree.nearest(p))
    if segs[i][2].distance(p)<=300: keep.append((f[0],f[1],f[2],p,i+1))
from collections import Counter
print('facilities',len(fac),'kept',len(keep),Counter(k[1] for k in keep),Counter((segs[k[4]-1][0]) for k in keep if k[1]=='marina'))
with open('sql/02_real_data.sql','w') as f:
    f.write("-- Real data: (c) OpenStreetMap contributors, ODbL 1.0. Extracted 21 December 2026 (UTC) via Overpass API\nSET search_path TO litter, public;\n\nBEGIN;\n")
    cnt=Counter()
    for i,(d,isl,g) in enumerate(segs,1):
        cnt[d]+=1; code=f"{d[:3].upper()}-{cnt[d]:03d}"
        w='LINESTRING('+','.join(f'{x:.1f} {y:.1f}' for x,y in g.coords)+')'
        f.write(f"INSERT INTO coastal_segment VALUES ({i},'{code}',{str(isl).lower()},{g.length:.1f},ST_GeomFromText('{w}',5253));\n")
    for i,(r,k,n,p,s) in enumerate(keep,1):
        f.write(f"INSERT INTO coastal_facility VALUES ({i},{s},'{r}','{k}',{q(n)},ST_SetSRID(ST_MakePoint({p.x:.1f},{p.y:.1f}),5253));\n")
    f.write("COMMIT;\n")
gpd.GeoDataFrame({'segment_id':range(1,len(segs)+1),'district':[s[0] for s in segs],'geometry':[s[2] for s in segs]},crs=CRS).to_pickle('data/segs.pkl')
gpd.GeoDataFrame({'ref':[k[0] for k in keep],'type':[k[1] for k in keep],'name':[k[2] for k in keep],'geometry':[k[3] for k in keep]},crs=CRS).to_pickle('data/fac.pkl')
gpd.GeoSeries(dist,crs=CRS).to_pickle('data/dist.pkl')
