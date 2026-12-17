from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # repository root
import sys, json, math
exec(open(ROOT/'cad/scripts/build.py').read())
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def bbox(s):
    b=Bnd_Box(); BRepBndLib.Add_s(s,b); return b
B=[(n,s,bbox(s)) for n,s in placed]
clash=[]
for i in range(len(B)):
    for j in range(i+1,len(B)):
        if B[i][2].IsOut(B[j][2]): continue
        v=vol(BRepAlgoAPI_Common(B[i][1],B[j][1]).Shape())
        if v>1e-3: clash.append((B[i][0],B[j][0],round(v,3)))
D=dict(placed)
gaps={}
for a,b in [('04_sun_shaft','07_planet_gear_30T_1'),('06_ring_gear_75T','07_planet_gear_30T_2'),('07_planet_gear_30T_1','07_planet_gear_30T_2'),('05_rotor_bell','02_rear_cover'),('05_rotor_bell','B02_stator_coils_x12_1'),('B03_magnet_arc_x14_1','B01_stator_5010_12N_1'),('08_carrier','B06_bearing_61806_1'),('10_shaft_spacer','01_mid_housing'),('05_rotor_bell','01_mid_housing'),('04_sun_shaft','01_mid_housing'),('04_sun_shaft','02_rear_cover'),('05_rotor_bell','B04_bearing_686ZZ_1'),('10_shaft_spacer','B04_bearing_686ZZ_2')]:
    d=BRepExtrema_DistShapeShape(D[a],D[b]); d.Perform(); gaps[f'{a} | {b}']=round(d.Value(),4)
mass={n:round(vol(s)/1000*d,1) for n,(s,d,mat) in custom.items()}
mass.update({n:round(vol(s)/1000*d,1) for n,(s,d,mat,l) in bought.items()})
json.dump({'clashes':clash,'gaps':gaps,'mass':mass},open(ROOT/'cad/interference_report.json','w'),indent=1)
print(json.dumps({'clashes':clash,'gaps':gaps},indent=1))
