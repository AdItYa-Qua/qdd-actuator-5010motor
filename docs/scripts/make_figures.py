from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # repository root
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import FancyBboxPatch
from PIL import Image
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
R=str(ROOT/'render')+'/'; O=str(ROOT/'docs/figures')+'/'
INK='#14110f'; ACC='#1d2bd8'
# ---------- section with part labels
img=np.asarray(Image.open(R+'r_section.png').convert('RGB'))
def sec_ax(w=11,h=6.2):
    fig,ax=plt.subplots(figsize=(w,h)); ax.imshow(img,extent=(-8,56,41.6,-41.6)); ax.set_xlim(-30,82); ax.set_ylim(43,-43); ax.axis('off'); return fig,ax
fig,ax=sec_ax()
L=[('Rear cover',(-1.7,22),(-26,30)),('Rotor bell (steel)',(0.9,16),(-26,19)),('686ZZ rotor bearings',(4.5,4.8),(-26,6)),('Bell hub, pressed on Ø6 shaft',(-1.5,4.2),(-26,12)),('Magnets ×14',(9,-25.6),(-26,-22)),
   ('Stator + coils',(9,19),(12,41)),('Mid housing',(20,31),(30,41)),('Shaft spacer',(22,-3.3),(-26,-5)),('Sun 15T (on shaft)',(27,-3.8),(-26,-13.5)),
   ('Planet 30T',(27,8.6),(62,8)),('MR105ZZ ×2 / planet',(25,17.2),(62,16)),('Planet pin Ø5',(33,13.5),(62,24)),('Ring 75T (held)',(27,24),(46,41)),
   ('Carrier',(40,6),(62,-2)),('61806 output bearing',(37.5,-19.8),(62,-22)),('Wave spring',(44.6,-19.2),(62,-30)),('Front housing',(45,-28),(62,-38)),
   ('Output flange',(46.5,-8),(62,-12)),('M2.5×25 screws',(10,-29.8),(-26,-30))]
for t,p,q in L:
    ax.annotate(t,xy=p,xytext=q,fontsize=9.5,color=INK,va='center',ha='left' if q[0]>p[0] else 'left',
                arrowprops=dict(arrowstyle='-',color='#444',lw=0.8,shrinkA=0,shrinkB=0),bbox=dict(boxstyle='round,pad=0.2',fc='white',ec='#cfd3db',lw=0.6))
    ax.plot(*p,'o',ms=3.5,color='#111')
ax.annotate('',xy=(80,0),xytext=(57,0),arrowprops=dict(arrowstyle='->',lw=1.2,color=ACC)); ax.text(70,2.5,'output →',color=ACC,fontsize=9,ha='center',va='top')
ax.plot([-8,56],[0,0],ls=(0,(6,3,1,3)),color='#555',lw=0.7)
fig.savefig(O+'section_labels.png',dpi=170,bbox_inches='tight'); plt.close(fig)
# ---------- load paths
fig,ax=sec_ax()
def chain(pts,c,lw=2.6):
    for a,b in zip(pts[:-1],pts[1:]):
        ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='-|>',color=c,lw=lw,mutation_scale=14,shrinkA=0,shrinkB=0))
    for p in pts: ax.plot(*p,'o',ms=5,color=c,mec='white',mew=1)
T=[(9,25.4),(0.9,21),(0.9,6.2),(-1.5,4.2),(-1.5,1.8),(20,1.8),(27,4.2),(27,13.5),(34.5,13.5),(40,9),(46.5,6),(55,6)]
chain(T,'#e07b00')
Rr=[(27,19.5),(27,24.3),(24,27.5),(20,30.5),(6,30.5)]
chain(Rr,'#d62728')
ax.annotate('',xy=(6,41),xytext=(6,30.5),arrowprops=dict(arrowstyle='-|>',color='#d62728',lw=2.6,mutation_scale=14))
Lg=[(47,-12),(40,-16.2),(37.5,-19.8),(40,-25.5),(33,-26.5),(24,-30.5),(6,-30.5)]
ax.annotate('',xy=(48,-14),xytext=(60,-34),arrowprops=dict(arrowstyle='-|>',color='#1f5fd6',lw=3,mutation_scale=16))
chain(Lg,'#1f5fd6')
ax.annotate('',xy=(6,-41),xytext=(6,-30.5),arrowprops=dict(arrowstyle='-|>',color='#1f5fd6',lw=2.6,mutation_scale=14))
def box(x,y,t,c): ax.text(x,y,t,fontsize=9.3,color=c,va='center',ha='left',bbox=dict(boxstyle='round,pad=0.35',fc='white',ec=c,lw=1))
box(58,14,'① Torque path\nmagnets → bell → shaft → sun\n→ planets → pins → carrier\n→ flange → output (2.22 N·m)','#e07b00')
box(-29,36,'② Ring reaction (1.91 N·m)\nring → press fit + 3 dowels\n→ mid housing → robot frame','#d62728')
box(58,-38,'③ Leg load (200 N at 30 mm)\nflange → carrier hub → 61806\n→ front housing → register/screws\n→ mid housing → robot frame','#1f5fd6')
box(-29,-36,'Gear teeth never carry\nthe leg load','#333')
fig.savefig(O+'load_paths.png',dpi=170,bbox_inches='tight'); plt.close(fig)
# ---------- gear front view
g=np.asarray(Image.open(R+'r_gears.png').convert('RGB'))
fig,ax=plt.subplots(figsize=(8.2,6.4)); ax.imshow(g,extent=(-27,27,-27,27)); ax.set_xlim(-27,52); ax.set_ylim(-27,27); ax.axis('off')
ax.annotate('',xy=(13.5,0),xytext=(0,0),arrowprops=dict(arrowstyle='<->',lw=1.4,color='k')); ax.text(8.5,3.2,'a = 13.5',ha='center',fontsize=9.5,fontweight='bold',bbox=dict(boxstyle='round,pad=0.2',fc='white',ec='none',alpha=0.85))
p2=np.array([13.5*np.cos(np.radians(120)),13.5*np.sin(np.radians(120))]); p3=p2*[1,-1]
u=(p3-p2)/np.linalg.norm(p3-p2); a1=p2+u*9.42; a2=p3-u*9.42
ax.annotate('',xy=a2,xytext=a1,arrowprops=dict(arrowstyle='<->',lw=1.4,color='#c0392b')); ax.text(a1[0]-1.0,0,'gap\n4.54',color='#c0392b',ha='right',va='center',fontsize=9,fontweight='bold')
for t,y in [('Sun: 15 teeth, x = +0.30, tip Ø10.56',16),('Planets: 30 teeth ×3, x = −0.30, tip Ø18.84',8),('Ring: 75 teeth, x = −0.30, tip Ø43.44',0),
            ('Module 0.6 mm, 20° pressure angle',-8),('Ratio i = 1 + 75/15 = 6.000',-14),('Face width 8 mm',-20)]:
    ax.text(29,y,t,fontsize=9.5,va='center')
fig.savefig(O+'gears.png',dpi=170,bbox_inches='tight'); plt.close(fig)
# ---------- ratio window
fig,ax=plt.subplots(figsize=(8,3.3))
ax.axhspan(5.4,10,color='#e8f5ec'); ax.axhline(5.4,color='#0f7a3d',lw=1.2,ls='--'); ax.text(3.45,5.55,'i ≥ 5.4 (torque target)',color='#0f7a3d',fontsize=9)
ax.text(3.45,9.5,'QDD range i ≤ 10',color='#0f7a3d',fontsize=9,va='top')
ms=[0.5,0.6,0.8]; im=[1+90/15,1+75/15,1+56/15]; cols=['#9aa3ad',ACC,'#c0392b']
b=ax.barh([f'm = {m} mm' for m in ms],im,color=cols,height=0.55)
for y,(v,t) in enumerate(zip(im,['7.0 — passes, weaker teeth','6.0 — chosen','4.7 — fails'])): ax.text(v+0.1,y,t,va='center',fontsize=9.5)
ax.set_xlim(0,10.5); ax.set_xlabel('highest ratio that fits (ring pitch Ø ≤ 45 mm, sun = 15 teeth)'); ax.invert_yaxis()
ax.axvline(5.4,color='#0f7a3d',lw=1.2,ls='--'); [s.set_visible(False) for s in (ax.spines['top'],ax.spines['right'])]
ax.cla()
ax.barh(range(3),im,color=cols,height=0.55); ax.set_yticks(range(3)); ax.set_yticklabels([f'm = {m} mm' for m in ms]); ax.invert_yaxis()
ax.axvspan(5.4,10,color='#e8f5ec',zorder=0); ax.axvline(5.4,color='#0f7a3d',lw=1.2,ls='--')
ax.set_ylim(2.5,-1.0); ax.text(5.55,-0.65,'needed: 5.4 ≤ i ≤ 10',color='#0f7a3d',fontsize=9.5,fontweight='bold')
for y,(v,t) in enumerate(zip(im,['7.0  passes, smaller teeth','6.0  chosen','4.7  too low'])): ax.text(v+0.12,y,t,va='center',fontsize=9.5,fontweight='bold' if y==1 else None)
ax.set_xlim(0,10.5); ax.set_xlabel('highest ratio that fits (ring pitch Ø ≤ 45 mm, sun = 15 teeth)')
[s.set_visible(False) for s in (ax.spines['top'],ax.spines['right'])]
fig.savefig(O+'ratio.png',dpi=170,bbox_inches='tight'); plt.close(fig)
# ---------- thermal
fig,ax=plt.subplots(figsize=(8,3.4)); I=np.linspace(0,20,200)
for Rth,ls in [(3.9,'-'),(5.9,'--')]: ax.plot(I,40+1.5*I**2*0.05*Rth,ls,color='#c0392b',lw=1.8,label=f'R_th = {Rth} K/W')
ax.fill_between(I,40+1.5*I**2*0.05*3.9,40+1.5*I**2*0.05*5.9,color='#c0392b',alpha=0.1)
ax.axhline(100,color='k',lw=1); ax.text(0.3,102,'100 °C winding limit',fontsize=9)
ax.axvline(10,color=ACC,lw=1.2,ls=':'); ax.text(10.2,48,'10 A continuous\n→ 69–84 °C',color=ACC,fontsize=9.5)
ax.set_xlabel('continuous phase current I [A]'); ax.set_ylabel('winding temperature [°C]'); ax.set_ylim(35,160); ax.set_xlim(0,20); ax.legend(frameon=False,loc='upper left')
[s.set_visible(False) for s in (ax.spines['top'],ax.spines['right'])]
fig.savefig(O+'thermal.png',dpi=170,bbox_inches='tight'); plt.close(fig)
# ---------- decision flow map
ph=[('Phase 1\nBrief & motor','D1–D7','Kt 0.0127,\npeak 30 A,\ncont. 10 A,\ntargets'),('Phase 2\nReducer & ratio','D8–D14','planetary,\nring held,\nm 0.6, i = 6.000'),
    ('Phase 3\nGear geometry','D15–D22','15 / 30 / 75,\n3 planets,\nshift ±0.3,\nb = 8 mm'),('Phase 4\nStrength','D23','bending\nSF ≥ 3.8,\ncontact\nSF 1.8'),
    ('Phase 5\nBearings & loads','D24–D27','686, MR105,\n61806,\n3 load paths'),('Phase 6\nParts & fits','D28–D33','shaft, carrier,\nhousings,\nscrews, fits,\nassembly'),
    ('Phase 7\nChecks','D34–D37','69–84 °C,\n0.106°,\nstiffness,\n≈ 513 g')]
fig,ax=plt.subplots(figsize=(11,3.0)); ax.set_xlim(0,7*1.6); ax.set_ylim(0,2.4); ax.axis('off')
for k,(t,d,s) in enumerate(ph):
    x=k*1.6+0.05
    ax.add_patch(FancyBboxPatch((x,0.15),1.38,2.05,boxstyle='round,pad=0.02,rounding_size=0.08',fc='#f1f2f7',ec=ACC,lw=1.2))
    ax.text(x+0.69,1.9,t,ha='center',va='center',fontsize=8.8,fontweight='bold',color=INK)
    ax.text(x+0.69,1.48,d,ha='center',va='center',fontsize=9,color=ACC,fontweight='bold')
    ax.text(x+0.69,0.75,s,ha='center',va='center',fontsize=8.6,color='#333',linespacing=1.4)
    if k<6: ax.annotate('',xy=(x+1.6,1.2),xytext=(x+1.43,1.2),arrowprops=dict(arrowstyle='-|>',color=ACC,lw=1.4))
fig.savefig(O+'flow.png',dpi=170,bbox_inches='tight'); plt.close(fig)
print('figs ok')
