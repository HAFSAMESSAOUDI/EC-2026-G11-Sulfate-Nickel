"""Windows DWSIM automation: independent water-only sensible heating benchmark. Not a salt flowsheet."""
import sys,os,json
from pathlib import Path
root=Path(__file__).resolve().parent
install=Path(sys.argv[1]).resolve()
os.chdir(install);sys.path.insert(0,str(install))
import pythoncom
pythoncom.CoInitialize()
import clr
for name in ['CapeOpen','DWSIM.Automation','DWSIM.Interfaces','DWSIM.GlobalSettings','DWSIM.SharedClasses','DWSIM.Thermodynamics','DWSIM.UnitOperations']:
    clr.AddReference(str(install/(name+'.dll')))
from DWSIM.Interfaces.Enums.GraphicObjects import ObjectType
from DWSIM.Thermodynamics import PropertyPackages
from DWSIM.UnitOperations import UnitOperations
from DWSIM.Automation import Automation2
from DWSIM.GlobalSettings import Settings
interf=Automation2();sim=interf.CreateFlowsheet()
water=sim.AvailableCompounds['Water'];sim.SelectedCompounds.Add(water.Name,water)
a=sim.AddObject(ObjectType.MaterialStream,50,50,'Water-in');b=sim.AddObject(ObjectType.MaterialStream,250,50,'Water-out');e=sim.AddObject(ObjectType.EnergyStream,150,150,'Heat');h=sim.AddObject(ObjectType.Heater,150,50,'Heater')
for x,y in [(a,h),(h,b),(e,h)]:sim.ConnectObjects(x.GraphicObject,y.GraphicObject,-1,-1)
sim.AddPropertyPackage(PropertyPackages.SteamTablesPropertyPackage())
a.SetTemperature(298.15);a.SetMassFlow(1.0)
h.CalcMode=UnitOperations.Heater.CalculationMode.OutletTemperature;h.OutletTemperature=323.15
Settings.SolverMode=0
errors=interf.CalculateFlowsheet2(sim)
if errors is not None and len(list(errors)): raise RuntimeError(str(list(errors)))
interf.SaveFlowsheet(sim,str(root/'water_benchmark.dwxmz'),True)
q=float(h.DeltaQ);ref=4.18*25
(root/'water_benchmark.json').write_text(json.dumps({'dwsim_kW':q,'python_kW':ref,'relative_error_pct':abs(q-ref)/abs(q)*100},indent=2))
