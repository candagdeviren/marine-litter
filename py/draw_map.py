"""Study area map: real OSM coast and marinas, artificial report counts."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, geopandas as gpd, pandas as pd, psycopg2, numpy as np
from matplotlib.lines import Line2D
con=psycopg2.connect(host='localhost',user='postgres',password='x',dbname='litterdb')
q=pd.read_sql("select segment_id,count(*) n from litter.litter_report where status not in ('reported','rejected') group by 1",con).set_index('segment_id').n
s=pd.read_pickle('data/segs.pkl'); f=pd.read_pickle('data/fac.pkl'); d=gpd.GeoSeries(pd.read_pickle('data/dist.pkl'))
s['n']=s.segment_id.map(q).fillna(0)
cls=[(0,0,'#b9b8b3',1.2,'no report'),(1,2,'#86b6ef',2.4,'1–2'),(3,9,'#2a78d6',3.4,'3–9'),(10,99,'#0d366b',4.6,'10 or more')]
fig,ax=plt.subplots(figsize=(7.4,7.0)); d.plot(ax=ax,color='#f3f2ee',ec='none')
for a,b,c,w,l in cls: s[(s.n>=a)&(s.n<=b)].plot(ax=ax,color=c,lw=w,capstyle='round',zorder=2+w)
m=f[f['type']=='marina']; ax.scatter(m.geometry.x,m.geometry.y,s=62,marker='^',c='#eb6834',ec='white',lw=1.2,zorder=9)
x0,y0,x1,y1=s.total_bounds; ax.set_xlim(x0-1500,x1+1500); ax.set_ylim(y0-1500,y1+1500); ax.set_aspect('equal')
h=[Line2D([],[],color=c,lw=w,label=f"{l} ({int(((s.n>=a)&(s.n<=b)).sum())} segments)") for a,b,c,w,l in cls]+[Line2D([],[],marker='^',ls='',mfc='#eb6834',mec='white',ms=9,label=f'Marina ({len(m)}, OSM)')]
ax.legend(handles=h,title='Verified reports per segment\n(simulated records)',loc='lower right',fontsize=8.5,title_fontsize=8.8,framealpha=1,edgecolor='#ccc')
X,Y=x0,y1-1000
ax.plot([X,X+10000],[Y,Y],color='#222',lw=3); ax.text(X+5000,Y-700,'10 km',ha='center',va='top',fontsize=9)
ax.annotate('N',(X+1200,Y-4200),(X+1200,Y-8200),ha='center',fontsize=11,weight='bold',arrowprops=dict(arrowstyle='-|>',color='#222',lw=1.8))
ax.tick_params(labelsize=7.5,colors='#555'); ax.ticklabel_format(style='plain',useOffset=False); plt.setp(ax.get_yticklabels(),rotation=90,va='center')
ax.set_xlabel('Easting (m), TUREF / TM27 (EPSG:5253)',fontsize=8.5,color='#444'); ax.set_ylabel('Northing (m)',fontsize=8.5,color='#444')
for sp in ax.spines.values(): sp.set_color('#bbb')
fig.savefig('fig/map.png',dpi=200,bbox_inches='tight',pad_inches=.05)
