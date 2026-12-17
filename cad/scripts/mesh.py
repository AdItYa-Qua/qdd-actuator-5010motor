from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # repository root
import sys, json, math
exec(open(ROOT/'cad/scripts/build.py').read())
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut

def mesh(shape):
    BRepMesh_IncrementalMesh(shape, 0.03, False, 0.3, True)
    pos = []; idx = []
    e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face(e.Current()); loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            tr = loc.Transformation(); base = len(pos) // 3
            for i in range(1, tri.NbNodes() + 1):
                p = tri.Node(i).Transformed(tr); pos += [round(p.X(), 3), round(p.Y(), 3), round(p.Z(), 3)]
            rev = f.Orientation() == TopAbs_REVERSED
            for i in range(1, tri.NbTriangles() + 1):
                a, b, c = tri.Triangle(i).Get()
                idx += [base + a - 1, base + c - 1, base + b - 1] if rev else [base + a - 1, base + b - 1, base + c - 1]
        e.Next()
    return pos, idx

def cut(shape, box):
    return BRepAlgoAPI_Cut(shape, box).Shape()

quarter = BRepPrimAPI_MakeBox(gp_Pnt(0, -100, -50), 100, 100, 150).Shape()   # removes x>0, y<0
half = BRepPrimAPI_MakeBox(gp_Pnt(-100, -100, -50), 200, 100, 150).Shape()    # removes y<0
out = {'full': [], 'quarter': [], 'half': []}
for n, s in placed:
    out['full'].append([n] + list(mesh(s)))
    for key, box in (('quarter', quarter), ('half', half)):
        c = cut(s, box)
        p, i = mesh(c)
        if i: out[key].append([n, p, i])
for k in out:
    json.dump(out[k], open(ROOT/f'render/mesh_{k}.json', 'w'))
    print(k, len(out[k]), sum(len(x[2]) for x in out[k]) // 3, 'tris')
