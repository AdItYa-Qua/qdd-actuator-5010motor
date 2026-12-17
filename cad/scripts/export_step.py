from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # repository root
import sys, math, os
exec(open(ROOT/'cad/scripts/build.py').read())
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.TDataStd import TDataStd_Name
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_UniformAbscissa
from OCP.TopoDS import TopoDS
D=dict(placed)
print('stator-coil overlap', round(vol(BRepAlgoAPI_Common(D['B01_stator_5010_12N_1'],D['B02_stator_coils_x12_1']).Shape()),4))
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
d=BRepExtrema_DistShapeShape(D['10_shaft_spacer'],D['01_mid_housing']); d.Perform(); print('spacer gap',round(d.Value(),3))
out=str(ROOT/'cad/step')
def wstep(shape,path):
    w=STEPControl_Writer(); Interface_Static.SetCVal_s('write.step.unit','MM'); w.Transfer(shape,STEPControl_AsIs); w.Write(path)
for n,(s,dd,mat) in custom.items(): wstep(s,f'{out}/{n}.step')
for n,(s,dd,mat,l) in bought.items(): wstep(s,f'{out}/{n}.step')
# named assembly with instancing
doc=TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
stool=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
top=stool.NewShape(); TDataStd_Name.Set_s(top,TCollection_ExtendedString('QDD_actuator_5010_6to1'))
labels={}
for n,(s,dd,mat) in custom.items():
    L=stool.AddShape(s,False); TDataStd_Name.Set_s(L,TCollection_ExtendedString(n)); labels[n]=L
for n,(s,dd,mat,l) in bought.items():
    L=stool.AddShape(s,False); TDataStd_Name.Set_s(L,TCollection_ExtendedString(n)); labels[n]=L
for n,s,t in inst:
    base=n if n in labels else n.rsplit('_',1)[0]
    c=stool.AddComponent(top,labels[base],TopLoc_Location(t))
    TDataStd_Name.Set_s(c,TCollection_ExtendedString(n))
stool.UpdateAssemblies()
w=STEPCAFControl_Writer(); w.SetNameMode(True); w.Transfer(doc,STEPControl_AsIs); w.Write(f'{out}/00_QDD_assembly.step')
# section preview data (plane y=0)
import json
segs=[]
for n,s in placed:
    sec=BRepAlgoAPI_Section(s,gp_Pln(gp_Pnt(0,0,0),gp_Dir(0,1,0))); sec.Build()
    e=TopExp_Explorer(sec.Shape(),TopAbs_EDGE); pl=[]
    while e.More():
        cur=BRepAdaptor_Curve(TopoDS.Edge(e.Current())); u=GCPnts_UniformAbscissa(cur,0.15)
        if u.IsDone():
            pl.append([(round(cur.Value(u.Parameter(i)).X(),3),round(cur.Value(u.Parameter(i)).Z(),3)) for i in range(1,u.NbPoints()+1)])
        e.Next()
    segs.append((n,pl))
json.dump(segs,open(ROOT/'render/section.json','w'))
print('done')
