"""Draws the ER and use-case diagrams."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse, Circle, FancyArrowPatch
plt.rcParams['font.family']='DejaVu Sans'
E_,H_,B_='#2B5D73','#D5E6ED','#F7FAFB'; L='#333333'
# ---------- ER ----------
fig,ax=plt.subplots(figsize=(10,8.1)); ax.set_xlim(0,100); ax.set_ylim(0,81); ax.axis('off')
RH=2.55
def ent(x,top,w,name,rows):
    h=RH*(len(rows)+1.25)
    ax.add_patch(Rectangle((x,top-h),w,h,fc=B_,ec=E_,lw=1.4,zorder=3)); ax.add_patch(Rectangle((x,top-RH*1.2),w,RH*1.2,fc=H_,ec=E_,lw=1.4,zorder=3))
    ax.text(x+w/2,top-RH*.6,name,ha='center',va='center',weight='bold',fontsize=10.5,zorder=4)
    for i,(k,n,t) in enumerate(rows):
        y=top-RH*(1.75+i)
        ax.text(x+.8,y,k,va='center',fontsize=7.5,color=E_,weight='bold',zorder=4); ax.text(x+4,y,n,va='center',fontsize=9,weight='bold' if k=='PK' else 'normal',zorder=4)
        ax.text(x+w-.8,y,t,va='center',ha='right',fontsize=7.8,color='#666',zorder=4)
    return (x,top,w,h)
W=24
u=ent(1,73,W,'app_user',[('PK','user_id','int'),('','nickname','varchar'),('','email_hash','char(64)'),('','role','varchar'),('','consent_at','timestamp')])
r=ent(38,73,W,'litter_report',[('PK','report_id','int'),('FK','user_id','int'),('FK','segment_id','int'),('FK','task_id','int, null'),('FK','verified_by','int, null'),('','litter_type','varchar'),('','status','varchar'),('','photo_url','text'),('','reported_at','timestamp'),('','verified_at','timestamp'),('','geom','Point')])
t=ent(75,73,W,'cleanup_task',[('PK','task_id','int'),('FK','segment_id','int'),('FK','assigned_to','int'),('','status','varchar'),('','created_at','timestamp'),('','completed_at','timestamp'),('','collected_kg','numeric')])
s=ent(1,30,W,'survey',[('PK','survey_id','int'),('FK','user_id','int'),('FK','segment_id','int'),('','surveyed_on','date'),('','area_m2','numeric'),('','plastic_count','int'),('','metal_count','int'),('','glass_count','int'),('','paper_count','int'),('','other_count','int')])
c=ent(38,24,W,'coastal_segment',[('PK','segment_id','int'),('','segment_code','varchar'),('','is_island','boolean'),('','length_m','numeric'),('','geom','LineString')])
f=ent(75,24,W,'coastal_facility',[('PK','facility_id','int'),('FK','segment_id','int'),('','osm_ref','varchar'),('','facility_type','varchar'),('','name','text'),('','geom','Point')])
ent(1,51,W,'reward',[('PK','reward_id','int'),('FK','user_id','int'),('','reason','varchar'),('','points','int'),('','earned_on','date')])
def end(p,d,kind):      # p on entity edge, d = unit vector pointing away from entity
    (x,y),(dx,dy)=p,d; nx,ny=-dy,dx
    bar=lambda q,z=.9: ax.plot([x+dx*q-nx*z,x+dx*q+nx*z],[y+dy*q-ny*z,y+dy*q+ny*z],color=L,lw=1.3,zorder=2)
    circ=lambda q: ax.add_patch(Circle((x+dx*q,y+dy*q),.6,fc='white',ec=L,lw=1.3,zorder=2.5))
    if kind[0]=='N':
        for z in(-1,1): ax.plot([x+nx*z,x+dx*1.8],[y+ny*z,y+dy*1.8],color=L,lw=1.3,zorder=2)
        circ(2.5) if kind[1]=='0' else bar(2.4)
    else: bar(1.0); circ(2.2) if kind[1]=='0' else bar(1.8)
def rel(pts,k1,k2,label,at):
    ax.plot(*zip(*pts),color=L,lw=1.3,zorder=1)
    un=lambda a,b:((b[0]>a[0])-(b[0]<a[0]),(b[1]>a[1])-(b[1]<a[1]))
    end(pts[0],un(pts[0],pts[1]),k1); end(pts[-1],un(pts[-1],pts[-2]),k2)
    ax.text(*at,label,ha='center',va='center',fontsize=9.5,style='italic',bbox=dict(fc='white',ec='none',pad=1.2),zorder=5)
rel([(25,68),(38,68)],'11','N0','submits',(31.5,70)); rel([(25,63),(38,63)],'10','N0','verifies',(31.5,64.7))
rel([(13,73),(13,78),(87,78),(87,73)],'11','N0','is assigned',(50,78))
rel([(25,58.7),(31.5,58.7),(31.5,25),(25,25)],'11','N0','conducts',(31.5,42)); rel([(13,73-u[3]),(13,51)],'11','N0','earns',(17,54.1)); rel([(62,60),(75,60)],'N1','10','resolved by',(68.5,62))
rel([(50,73-r[3]),(50,24)],'N0','11','located on',(50,32.8)); rel([(87,73-t[3]),(87,32),(57,32),(57,24)],'N0','11','cleans',(72,32))
rel([(25,15),(38,15)],'N0','11','measured on',(31.5,17)); rel([(62,15),(75,15)],'11','N0','has nearby',(68.5,17))
fig.savefig('diagrams/er.png',dpi=220,bbox_inches='tight',pad_inches=.05); plt.close()
# ---------- Use case ----------
fig,ax=plt.subplots(figsize=(10,5.9)); ax.set_xlim(0,100); ax.set_ylim(0,59); ax.axis('off')
ax.add_patch(Rectangle((19,1),62,57,fc='white',ec=E_,lw=1.6)); ax.text(50,55.3,'Marine Litter System',ha='center',va='center',weight='bold',fontsize=11.5)
def uc(x,y,tx,w=25,h=7.6): ax.add_patch(Ellipse((x,y),w,h,fc='#E6F0F4',ec=E_,lw=1.4,zorder=3)); ax.text(x,y,tx,ha='center',va='center',fontsize=9.3,zorder=4)
def act(x,y,tx):
    ax.add_patch(Circle((x,y+4),1.5,fc='white',ec=L,lw=1.6)); 
    for a in([(x,x),(y+2.5,y-1.5)],[(x-2.8,x+2.8),(y+1,y+1)],[(x,x-2.3),(y-1.5,y-5)],[(x,x+2.3),(y-1.5,y-5)]): ax.plot(*a,color=L,lw=1.6)
    ax.text(x,y-7.6,tx,ha='center',va='center',fontsize=10)
line=lambda a,b: ax.plot([a[0],b[0]],[a[1],b[1]],color=L,lw=1.2,zorder=1)
act(8,43,'Citizen / Sailor'); act(8,17,'Volunteer'); act(92,42,'Municipality\nteam'); act(92,15,'Environmental\nanalyst')
uc(35,49,'Track report status',h=6.8); uc(35,40.5,'View reward points',h=6.8); uc(35,32,'Submit litter report',h=6.8); uc(35,21.5,'Assign nearest\ncoastal segment',h=6.8); uc(35,13,'Join cleanup',h=6.8); uc(35,5,'Record shoreline survey',h=6.8)
uc(65,48.5,'Verify or reject report'); uc(65,38.5,'Open cleanup task'); uc(65,28.5,'Complete cleanup task'); uc(65,17.5,'List dirtiest and\nrepolluted segments'); uc(65,7,'Calculate plastic density\n(SDG 14.1.1b)')
line((11.5,44),(22.5,49)); line((11.5,43),(22.5,41)); line((11.5,42),(23.2,33.2)); line((11.5,19),(24.3,38.8)); line((11.5,18),(23.5,30.6)); line((11.5,17),(22.6,13.3)); line((11.5,16),(23,6.2))
for y in(48.5,38.5,28.5): line((88.5,43),(77.4,y))
line((88.5,42),(76.3,19.6)); line((88.5,16),(77.4,17.2)); line((88.5,15),(77,8.5))
ax.add_patch(FancyArrowPatch((35,28.5),(35,25),arrowstyle='->',mutation_scale=14,ls=(0,(4,3)),lw=1.3,color=L)); ax.text(36,26.8,'«include»',fontsize=8.8,va='center')
fig.savefig('diagrams/usecase.png',dpi=220,bbox_inches='tight',pad_inches=.05)
