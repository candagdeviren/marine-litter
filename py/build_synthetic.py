"""Generates the artificial records (users, reports, tasks, surveys). Fixed seed, so the output is reproducible.
Assumption taken from Mutlu et al. (2020): litter increases with pleasure craft, i.e. near marinas and in summer."""
import hashlib, math, random
from datetime import datetime, timedelta
import geopandas as gpd, pandas as pd
from shapely import STRtree
from shapely.geometry import Point
R=random.Random(352)
segs=pd.read_pickle('data/segs.pkl'); fac=pd.read_pickle('data/fac.pkl')
G=list(segs.geometry); tree=STRtree(G); N=len(G)
mar=[g for g,t in zip(fac.geometry,fac['type']) if t=='marina']; use=[g for g,t in zip(fac.geometry,fac['type']) if t!='marina']
START,END=datetime(2025,1,1),datetime(2026,11,30)
MONTH=[.35,.35,.45,.65,.9,1.3,1.7,1.8,1.35,.9,.5,.4]
base=[]
for g in G:
    dm=min(g.distance(m) for m in mar); du=min(g.distance(u) for u in use)
    base.append((0.35+2.2*math.exp(-dm/1500)+0.7*math.exp(-du/400))*R.lognormvariate(0,.35))
f=lambda t:"'"+t.strftime('%Y-%m-%d %H:%M')+"'"
out=[]
# users
roles=['citizen']*170+['volunteer']*50+['municipality']*20+['analyst']*10
nm={'citizen':['sailor','blue','wave','marti','poyraz','coast'],'volunteer':['cleanbay','volunteer'],'municipality':['team'],'analyst':['analyst']}
U={r:[] for r in nm}; consent={}
for i,r in enumerate(roles,1):
    c=datetime(2024,10,1)+timedelta(minutes=R.randrange(90*1440)); consent[i]=c; U[r].append(i)
    n=f"{R.choice(nm[r])}_{i:03d}"; h=hashlib.sha256(f'gmt352-salt:{n}@example.org'.encode()).hexdigest()
    out.append(f"INSERT INTO app_user VALUES ({i},'{n}','{h}','{r}',{f(c)});")
def when(limit=END):
    while True:
        t=START+timedelta(days=R.randrange((limit-START).days))
        if R.random()<MONTH[t.month-1]/1.8: return t.replace(hour=R.randint(8,20),minute=R.randrange(60))
def spot(s):
    while True:                      # point 5-40 m from the shoreline whose nearest segment is s
        p=G[s].interpolate(R.uniform(.08,.92),normalized=True); a=R.uniform(0,2*math.pi); d=R.uniform(5,40)
        q=Point(round(p.x+d*math.cos(a),1),round(p.y+d*math.sin(a),1))
        if int(tree.nearest(q))==s: return q
w=[b**2.2 for b in base]
tasks=[];reports=[];used={}
def rep(s,t,status,task=None,ver=None):
    who=R.choice(U['citizen']) if R.random()<.8 else R.choice(U['volunteer'])
    reports.append(dict(u=who,s=s,k=task,v=R.choice(U['municipality']) if ver else None,l=R.choices(['plastic','metal','glass','paper','other'],[58,10,9,11,12])[0],st=status,t=t,vt=ver,p=spot(s)))
ev=[]
while len(ev)<250:
    s=R.choices(range(N),w)[0]; t=when()
    if any(abs((t-o).days)<22 for o in used.get(s,[])): continue
    used.setdefault(s,[]).append(t); ev.append((t,s))
ev.sort()
extra=[1]*250
for _ in range(240): extra[R.randrange(250)]+=1
for k,((t,s),n) in enumerate(zip(ev,extra),1):
    ts=[t+timedelta(hours=R.uniform(0,96)) if i else t for i in range(n)]
    vs=[x+timedelta(hours=R.uniform(2,60)) for x in ts]
    c=max(vs)+timedelta(hours=R.uniform(1,48))
    summer=t.month in(6,7,8); d=c+timedelta(days=min(21,R.gammavariate(2.2,2.6 if summer else 1.6))+.2)
    if d<END: st='completed'
    elif c<END: st='in_progress' if R.random()<.6 else 'planned'
    else:
        ts=[min(x,END-timedelta(days=3)) for x in ts]; vs=[x+timedelta(hours=20) for x in ts]; c=max(vs)+timedelta(hours=5); st='planned'
    kg=round(max(2,n*R.lognormvariate(2.7,.5)*base[s]**.5),1)
    tasks.append((k,s+1,R.choice(U['municipality']),st,c,d if st=='completed' else None,kg if st=='completed' else None))
    for x,v in zip(ts,vs):
        rs='assigned' if st!='completed' else 'closed' if d+timedelta(days=4)<END else 'cleaned'
        rep(s,x,rs,k,v)
for i in range(110):
    s=R.choices(range(N),w)[0]
    if i<45: t=when(END-timedelta(days=4)); rep(s,t,'rejected',None,t+timedelta(hours=R.uniform(2,60)))
    elif i<85: t=END-timedelta(days=min(45,4+R.expovariate(1/11)),hours=R.uniform(0,8)); rep(s,t,'verified',None,t+timedelta(hours=R.uniform(2,60)))
    else: rep(s,END-timedelta(hours=R.uniform(2,70)),'reported')
reports.sort(key=lambda r:r['t'])
n=lambda v:'NULL' if v is None else v
R3=random.Random(14)                 # 100 of the 250 tasks are done by volunteers
for i in R3.sample(range(250),100): t=list(tasks[i]); t[2]=R3.choice(U['volunteer']); tasks[i]=tuple(t)
for k,s,a,st,c,d,kg in tasks: out.append(f"INSERT INTO cleanup_task VALUES ({k},{s},{a},'{st}',{f(c)},{f(d) if d else 'NULL'},{n(kg)});")
for i,r in enumerate(reports,1):
    out.append(f"INSERT INTO litter_report VALUES ({i},{r['u']},{r['s']+1},{n(r['k'])},{n(r['v'])},'{r['l']}','{r['st']}','photos/{i:04d}.jpg',{f(r['t'])},{f(r['vt']) if r['vt'] else 'NULL'},ST_SetSRID(ST_MakePoint({r['p'].x},{r['p'].y}),5253));")
# surveys: 50 permanently monitored segments, one visit per season (8 visits)
mon=set()
while len(mon)<50: mon.add(R.choices(range(N),[b**1.2 for b in base])[0])
def pois(l):
    x=0;p=R.random();c=q=math.exp(-l) if l<600 else 0
    if l>60: return max(0,round(R.gauss(l,l**.5)))
    while p>c: x+=1;q*=l/x;c+=q
    return x
sv=[]
for s in sorted(mon):
    who=R.choice(U['volunteer'])
    for y in(2025,2026):
        for m in(2,5,8,10):
            d=datetime(y,m,R.randint(1,28)); area=R.choice([500,800,1000,1000])
            tot=34*base[s]*MONTH[m-1]**.6*R.lognormvariate(0,.3)*area/100
            sv.append((who,s+1,d,area,[pois(tot*q) for q in(.60,.09,.08,.11,.12)]))
sv.sort(key=lambda x:x[2])
for i,(a,s,d,ar,c) in enumerate(sv,1): out.append(f"INSERT INTO survey VALUES ({i},{a},{s},'{d:%Y-%m-%d}',{ar},{','.join(map(str,c))});")
with open('sql/03_synthetic_data.sql','w') as h:
    h.write("-- Artificial records (generated with py/build_synthetic.py, seed 352). Period: 2025-01-01 to 2026-11-30\nSET search_path TO litter, public;\n\nBEGIN;\n"+'\n'.join(out)+"\n")
    for t,c in(('app_user','user_id'),('cleanup_task','task_id'),('litter_report','report_id'),('survey','survey_id')): h.write(f"SELECT setval(pg_get_serial_sequence('litter.{t}','{c}'), (SELECT max({c}) FROM {t}));\n")
    h.write("""-- Reward points: verified report 10, survey 20, completed volunteer cleanup 50
INSERT INTO reward (user_id, reason, points, earned_on)
SELECT user_id, 'report', 10, verified_at::date FROM litter_report WHERE status NOT IN ('reported', 'rejected');
INSERT INTO reward (user_id, reason, points, earned_on)
SELECT user_id, 'survey', 20, surveyed_on FROM survey;
INSERT INTO reward (user_id, reason, points, earned_on)
SELECT t.assigned_to, 'cleanup', 50, t.completed_at::date
FROM cleanup_task t JOIN app_user u ON u.user_id = t.assigned_to
WHERE t.status = 'completed' AND u.role = 'volunteer';
""")
    h.write("COMMIT;\nANALYZE;\n")
