import math, json
from OCP.gp import gp_Pnt, gp_Ax1, gp_Ax2, gp_Dir, gp_Trsf, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeTorus, BRepPrimAPI_MakeSphere, BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse, BRepAlgoAPI_Common
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.TopLoc import TopLoc_Location

A=math.radians(20); TAN=math.tan(A); inv=lambda a: math.tan(a)-a
m=0.6; J=0.0125
Z=gp_Dir(0,0,1)
def polywire(pts):
    mp=BRepBuilderAPI_MakePolygon()
    for p in pts: mp.Add(gp_Pnt(*p))
    mp.Close(); return mp.Wire()
def revolve(prof):
    f=BRepBuilderAPI_MakeFace(polywire([(r,0,z) for r,z in prof])).Face()
    return BRepPrimAPI_MakeRevol(f,gp_Ax1(gp_Pnt(0,0,0),Z),2*math.pi).Shape()
def prism(pts2d,z0,h):
    f=BRepBuilderAPI_MakeFace(polywire([(x,y,z0) for x,y in pts2d])).Face()
    return BRepPrimAPI_MakePrism(f,gp_Vec(0,0,h)).Shape()
def cyl(r,z0,h,x=0,y=0): return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z0),Z),r,h).Shape()
def cut(a,*bs):
    for b in bs: a=BRepAlgoAPI_Cut(a,b).Shape()
    return a
def fuse(a,*bs):
    for b in bs: a=BRepAlgoAPI_Fuse(a,b).Shape()
    return a
def comp(shapes):
    bb=BRep_Builder(); c=TopoDS_Compound(); bb.MakeCompound(c)
    for s in shapes: bb.Add(c,s)
    return c
def vol(s):
    g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); return g.Mass()
def trsf(dx=0,dy=0,dz=0,rotz=0,flipx=False):
    t=gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),Z),rotz)
    if flipx:
        f=gp_Trsf(); f.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0)),math.pi); t.Multiply(f)
    t2=gp_Trsf(); t2.SetTranslation(gp_Vec(dx,dy,dz)); t2.Multiply(t); return t2
def move(s,**k): return BRepBuilderAPI_Transform(s,trsf(**k),True).Shape()
def holes6(r,z0,h,d,phase): return [cyl(d/2,z0,h,r*math.cos(phase+i*math.pi/3),r*math.sin(phase+i*math.pi/3)) for i in range(6)]
def holes3(r,z0,h,d,phase): return [cyl(d/2,z0,h,r*math.cos(phase+i*2*math.pi/3),r*math.sin(phase+i*2*math.pi/3)) for i in range(3)]
def cham(r0,r1,z0,z1,c):  # chamfered rectangle profile for revolve
    return [[r0+c,z0],[r1-c,z0],[r1,z0+c],[r1,z1-c],[r1-c,z1],[r0+c,z1],[r0,z1-c],[r0,z0+c]]

# ---------------- gear profiles ----------------
def ext_pts(z,x,N=14):
    r=m*z/2; rb=r*math.cos(A); ra=r+m*(1+x); rf=r-m*(1.25-x)
    s=m*(math.pi/2+2*x*TAN)-J; psi=s/(2*r)
    h=lambda R: psi+inv(A)-inv(math.acos(min(1,rb/R)))
    r0=max(rb,rf); P=lambda R,t:(R*math.cos(t),R*math.sin(t)); pts=[]
    for i in range(z):
        c=2*math.pi*i/z; h0=h(r0); hT=h(ra)
        if rf<rb: pts.append(P(rf,c-h0))
        for k in range(N+1):
            R=r0+(ra-r0)*(k/N)**1.3; pts.append(P(R,c-h(R)))
        for k in range(1,3): pts.append(P(ra,c-hT+2*hT*k/3))
        for k in range(N,-1,-1):
            R=r0+(ra-r0)*(k/N)**1.3; pts.append(P(R,c+h(R)))
        if rf<rb: pts.append(P(rf,c+h0))
        a0=c+h0; a1=c+2*math.pi/z-h0
        for k in range(1,4): pts.append(P(rf,a0+(a1-a0)*k/4))
    return pts
def ring_pts(z,x,N=12):
    r=m*z/2; rb=r*math.cos(A); ra=r-m*(1-x); rf=r+m*(1.25+x)
    w=m*(math.pi/2+2*x*TAN)+J; psi=w/(2*r)
    h=lambda R: psi+inv(A)-inv(math.acos(min(1,rb/R)))
    P=lambda R,t:(R*math.cos(t),R*math.sin(t)); pts=[]
    for k in range(z):
        c=(2*k+1)*math.pi/z; hi=h(ra); ho=h(rf)
        for j in range(N+1):
            R=ra+(rf-ra)*j/N; pts.append(P(R,c-h(R)))
        for j in range(1,3): pts.append(P(rf,c-ho+2*ho*j/3))
        for j in range(N,-1,-1):
            R=ra+(rf-ra)*j/N; pts.append(P(R,c+h(R)))
        a0=c+hi; a1=c+2*math.pi/z-hi
        for j in range(1,3): pts.append(P(ra,a0+(a1-a0)*j/3))
    return pts

# ---------------- bought-part generators ----------------
def bearing(d,D,B,nb,db,shields=True):
    ri,ro=d/2,D/2; rp=(ri+ro)/2; rb=db/2; c=min(0.15,B*0.04)
    rio=rp-0.36*db; roi=rp+0.36*db; g=rb*1.03
    inner=cut(revolve(cham(ri,rio,0,B,c)),BRepPrimAPI_MakeTorus(gp_Ax2(gp_Pnt(0,0,B/2),Z),rp,g).Shape())
    outer=cut(revolve(cham(roi,ro,0,B,c)),BRepPrimAPI_MakeTorus(gp_Ax2(gp_Pnt(0,0,B/2),Z),rp,g).Shape())
    balls=[BRepPrimAPI_MakeSphere(gp_Pnt(rp*math.cos(2*math.pi*i/nb),rp*math.sin(2*math.pi*i/nb),B/2),rb).Shape() for i in range(nb)]
    parts=[inner,outer]+balls
    if shields:
        t=min(0.25,B*0.06); off=min(0.25,B*0.06)
        for z0 in (off,B-off-t): parts.append(revolve([[rio+0.12,z0],[roi,z0],[roi,z0+t],[rio+0.12,z0+t]]))
    return comp(parts)
def shcs(d,L,dk,k,s):  # head bearing face at z=0, head toward +z, shank toward -z
    head=revolve([[0,0],[dk/2,0],[dk/2,k-0.2],[dk/2-0.2,k],[0,k]])
    R=s/math.sqrt(3); hexp=[(R*math.cos(i*math.pi/3),R*math.sin(i*math.pi/3)) for i in range(6)]
    head=cut(head,prism(hexp,k-0.6*k,0.7*k))
    shank=revolve([[0,-L],[d/2-0.2,-L],[d/2,-L+0.2],[d/2,0.01],[0,0.01]])
    return fuse(head,shank)
def pin(d,L,c=0.3): return revolve([[0,0],[d/2-c,0],[d/2,c],[d/2,L-c],[d/2-c,L],[0,L]])

custom={}; bought={}
AL,AL7,ST=2.70,2.81,7.85
DOW=[math.radians(a) for a in (15,135,255)]

# ---------------- custom parts (all in assembly coordinates, axis Z, output +Z) ----------------
mid=revolve([[6.5,2],[13,2],[13,14],[15,14],[15,18],[32,18],[32,32],[26,32],[26,22],[6.5,22],[6.5,16],[6.0,16],[6.0,7],[6.5,7]])
mid=cut(mid,*holes6(28.5,24,8.01,2.5,math.pi/6),*holes6(29.75,18,8,2.05,0),*[cyl(1.5,22,8,26*math.cos(a),26*math.sin(a)) for a in DOW])
custom['01_mid_housing']=(mid,AL,'6061-T6 aluminium')

cover=revolve([[6,-3.2],[32,-3.2],[32,18],[27.5,18],[27.5,-0.2],[6,-0.2]])
cover=cut(cover,*holes6(29.75,-3.3,21.4,2.7,0))
custom['02_rear_cover']=(cover,AL,'6061-T6 aluminium')

front=revolve([[22,32],[32,32],[32,47.5],[18,47.5],[18,45.1],[21,45.1],[21,37.5],[22,37.5]])
front=fuse(front,revolve([[22,31],[26,31],[26,32],[22,32]]))
front=cut(front,*holes6(28.5,30.9,16.7,3.4,math.pi/6),*holes6(28.5,44.4,3.2,6.0,math.pi/6))
custom['03_front_housing']=(front,AL,'6061-T6 aluminium')

shaft=revolve([[0,-3.0],[3,-3.0],[3,22.6],[0,22.6]])   # plain Ø6 shaft; bell hub pressed on the rear end
sunshaft=fuse(shaft,prism(ext_pts(15,0.30),22.5,8.5))
custom['04_sun_shaft']=(sunshaft,ST,'20MnCr5 case-hardened')

bell=revolve([[3,-3.0],[5,-3.0],[5,0.3],[26.5,0.3],[26.5,17],[25.95,17],[25.95,1.5],[4.0,1.5],[4.0,2.0],[3,2.0]])   # Ø10 hub, Ø6 bore, r3-4 shoulder on 686 inner race
for i in range(5):
    c=2*math.pi*i/5+math.pi/10; hw=math.radians(20); arc=lambda R:[(R*math.cos(c-hw+2*hw*k/12),R*math.sin(c-hw+2*hw*k/12)) for k in range(13)]
    bell=cut(bell,prism(arc(22)+arc(9)[::-1],0.2,1.5))
custom['05_rotor_bell']=(bell,ST,'1018 low-carbon steel')

ringg=cut(cyl(26,22,9),prism(ring_pts(75,-0.30),21.5,10),*[cyl(1.5,22,8,26*math.cos(a),26*math.sin(a)) for a in DOW])
custom['06_ring_gear_75T']=(ringg,ST,'42CrMo4 nitrided')

planet=cut(prism(ext_pts(30,-0.30),23,8),cyl(5,22,10))   # built at origin (XY), z 23-31
custom['07_planet_gear_30T']=(planet,ST,'20MnCr5 case-hardened')

carrier=revolve([[0,31.5],[20,31.5],[20,37.0],[16.5,37.0],[16.5,37.5],[15,37.5],[15,44.5],[0,44.5]])
carrier=cut(carrier,*holes3(13.5,31.4,5.6,5.0,0),*holes3(13.5,31.4,5.7,6.0,math.pi/3),*holes3(7,38.5,6.01,2.05,math.pi/6))
custom['08_carrier']=(carrier,AL7,'7075-T6 aluminium')

flange=cyl(17,44.5,4)
flange=cut(flange,*holes6(12,44.4,4.2,2.05,0),*holes3(7,44.4,4.2,2.7,math.pi/6),*holes3(7,45.9,2.7,4.8,math.pi/6))
custom['09_output_flange']=(flange,AL7,'7075-T6 aluminium')

spacer=revolve(cham(3.0,3.8,21.0,22.5,0.1))
custom['10_shaft_spacer']=(spacer,ST,'steel')

# ---------------- bought parts (built at their own origin) ----------------
P=lambda R,t:(R*math.cos(t),R*math.sin(t))
st=[]; sh=math.pi/12*0.86; tw=1.6
for i in range(12):
    c=2*math.pi*i/12; aB=math.asin(tw/17); aS=math.asin(tw/23.6)
    st+= [P(17,c-aB),P(23.6,c-aS),P(23.6,c-sh)]+[P(25,c-sh+2*sh*k/8) for k in range(9)]+[P(23.6,c+sh),P(23.6,c+aS),P(17,c+aB)]
    a0=c+aB; a1=c+2*math.pi/12-aB; st+=[P(17,a0+(a1-a0)*k/4) for k in range(1,4)]
stator=cut(prism(st,0,10),cyl(13,-1,12))   # z 0-10 (place at z 3.5)
coils=[]
for i in range(12):
    ob=BRepPrimAPI_MakeBox(gp_Pnt(17.3,-3.0,-1.3),5.9,6.0,12.6).Shape()
    ib=BRepPrimAPI_MakeBox(gp_Pnt(16,-1.9,-0.25),8.6,3.8,10.5).Shape()
    coils.append(move(cut(ob,ib),rotz=2*math.pi*i/12))
bought['B01_stator_5010_12N']=(stator,7.65,'0.2 mm Si-steel laminations',[trsf(dz=3.5)])
bought['B02_stator_coils_x12']=(comp(coils),8.96*0.55,'copper (≈55% fill)',[trsf(dz=3.5)])
mags=[]
for i in range(14):
    c=2*math.pi*i/14; h=math.pi/14*0.9
    pts=[P(25.95,c-h+2*h*k/10) for k in range(11)]+[P(25.3,c+h-2*h*k/10) for k in range(11)]
    mags.append(prism(pts,0,12))
bought['B03_magnet_arc_x14']=(comp(mags),7.5,'N52 NdFeB',[trsf(dz=3)])
bought['B04_bearing_686ZZ']=(bearing(6,13,5,8,2.0),7.8,'52100 steel',[trsf(dz=2),trsf(dz=16)])
aC=13.5; beta=[0,2*math.pi/3,4*math.pi/3]; gam=[b+math.pi-math.pi/30 for b in beta]
bought['B05_bearing_MR105ZZ']=(bearing(5,10,4,8,1.5875),7.8,'52100 steel',[trsf(dx=aC*math.cos(b),dy=aC*math.sin(b),dz=z) for b in beta for z in (23,27)])
bought['B06_bearing_61806']=(bearing(30,42,7,18,3.5,shields=False),7.8,'52100 steel',[trsf(dz=37.5)])
# wave spring: 3-wave crest-to-crest washer, OD 42, ID 37.2, t 0.2, free height 0.6
secs=BRepOffsetAPI_ThruSections(True,True)
N=96
for k in range(N+1):
    th=2*math.pi*k/N; zc=0.3+0.2*math.sin(3*th); ct,stt=math.cos(th),math.sin(th)
    secs.AddWire(polywire([(18.6*ct,18.6*stt,zc-0.1),(21*ct,21*stt,zc-0.1),(21*ct,21*stt,zc+0.1),(18.6*ct,18.6*stt,zc+0.1)]))
try:
    secs.Build(); wave=secs.Shape(); ok=vol(wave)>1
except Exception as e: ok=False
if not ok: wave=revolve([[18.6,0.2],[21,0.2],[21,0.4],[18.6,0.4]])
bought['B07_wave_spring_42']=(wave,7.8,'spring steel',[trsf(dz=44.5)])
bought['B08_pin_D5x14']=(pin(5,14),7.85,'hardened steel ISO 8734',[trsf(dx=aC*math.cos(b),dy=aC*math.sin(b),dz=23) for b in beta])
bought['B09_dowel_D3x8']=(pin(3,8,0.25),7.85,'hardened steel ISO 8734',[trsf(dx=26*math.cos(a),dy=26*math.sin(a),dz=22) for a in DOW])
bought['B10_screw_M3x20_SHCS']=(shcs(3,20,5.5,3,2.5),7.85,'class 12.9 ISO 4762',[trsf(dx=28.5*math.cos(math.pi/6+i*math.pi/3),dy=28.5*math.sin(math.pi/6+i*math.pi/3),dz=44.4) for i in range(6)])
bought['B11_screw_M2.5x25_SHCS']=(shcs(2.5,25,4.5,2.5,2),7.85,'class 12.9 ISO 4762',[trsf(dx=29.75*math.cos(i*math.pi/3),dy=29.75*math.sin(i*math.pi/3),dz=-3.2,flipx=True) for i in range(6)])
bought['B12_screw_M2.5x6_SHCS']=(shcs(2.5,6,4.5,2.5,2),7.85,'class 12.9 ISO 4762',[trsf(dx=7*math.cos(math.pi/6+i*2*math.pi/3),dy=7*math.sin(math.pi/6+i*2*math.pi/3),dz=45.9) for i in range(3)])

# ---------------- assembly instances ----------------
inst=[]  # (name, shape, trsf)
for n,(s,d,mat) in custom.items():
    if n=='07_planet_gear_30T':
        for i,b in enumerate(beta): inst.append((f'{n}_{i+1}',s,trsf(dx=aC*math.cos(b),dy=aC*math.sin(b),rotz=gam[i])))
    else: inst.append((n,s,gp_Trsf()))
for n,(s,d,mat,locs) in bought.items():
    for i,t in enumerate(locs): inst.append((f'{n}_{i+1}',s,t))
placed=[(n,BRepBuilderAPI_Transform(s,t,True).Shape()) for n,s,t in inst]
