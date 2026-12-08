# Python Script, API Version = V261
# -*- coding: utf-8 -*-
import hashlib
import json
import os
import shutil
import traceback
from System import Array
from SpaceClaim.Api.V261 import CoordinateSystem, DesignBody, IDocObject
from SpaceClaim.Api.V261.Geometry import Circle, CurveSegment, Direction, Frame, ITrimmedCurve, Plane, Point
from SpaceClaim.Api.V261.Modeler import Body

def build():
    doc = Window.ActiveWindow.Document
    base = os.path.dirname(doc.Path)
    if os.path.basename(doc.Path).lower() != 'hud_hoe_sobre_vidrio.scdocx':
        raise ValueError('Abre HUD_HOE_sobre_vidrio.scdocx.')
    data_dir = os.path.join(os.path.dirname(base),'PGU_calibrado')
    with open(os.path.join(data_dir,'calibracion.json')) as f:
        cfg = json.load(f)
    root = GetRootPart()
    iris, ball = [next(b for b in root.Bodies if b.Name==n)
                  for n in ['Diafragma_pupila_4mm','Lente_esferica_ojo_equivalente']]
    origin = next(c for c in root.CoordinateSystems if c.Name=='Referencia_PGU_global')
    retina = SpeosSim.SensorIrradiance.Find('^Imagen_retiniana_180$')
    if retina is None:
        raise ValueError('Falta Imagen_retiniana_180.')
    for filename, key in [('PGU_plano_550.ray','fuente_pgu'),('HOE_plano_550.ray','salida_hoe')]:
        target = os.path.join(base,'SPEOS input files',filename)
        ray = os.path.join(data_dir,filename)
        for path in [ray,target] if os.path.exists(target) else [ray]:
            with open(path,'rb') as f:
                if hashlib.sha256(f.read()).hexdigest() != cfg[key]:
                    raise IOError('Revisa el archivo '+path)
        if not os.path.exists(target):
            shutil.copyfile(ray,target)
    output = os.path.join(base,'HUD_HOE_PGU_calibrado.scdocx')
    if os.path.exists(output):
        raise IOError('Ya existe HUD_HOE_PGU_calibrado.scdocx. Abre esa copia para recalcular.')
    doc.SaveAs(output)
    vertex = Point.Create(*[v*.001 for v in cfg['centro_HOE_mm']])
    axes = cfg['ejes_HOE']
    frame = Frame.Create(vertex,Direction.Create(*axes[0]),Direction.Create(*axes[1]))
    rim = CurveSegment.Create(Circle.Create(frame,.014))
    DesignBody.Create(root,'HOE_calibrado_referencia',Body.CreatePlanarBody(Plane.Create(frame),Array[ITrimmedCurve]([rim])))
    eye_frame = Frame.Create(vertex,Direction.Create(*axes[0]),Direction.Create(*[-v for v in axes[1]]))
    cs = CoordinateSystem.Create(root,'Huella_HOE_calibrado',eye_frame)
    pgu = Point.Create(*[v*.001 for v in cfg['centro_emisor_mm']])
    px = cfg['plano_emisor'][1]
    py = cfg['plano_emisor'][2]
    px_dot = sum(v*v for v in px)
    proj = sum(a*b for a,b in zip(px,py))/px_dot
    frame_pgu = Frame.Create(pgu,Direction.Create(*px),Direction.Create(*[b-proj*a for a,b in zip(px,py)]))
    CoordinateSystem.Create(root,'Centro_PGU_calibrado',frame_pgu)
    footprint = SpeosSim.SensorIrradiance.Create()
    footprint.Name='Huella_incidente_calibrada'
    footprint.OriginPoint.Set(cs)
    footprint.XDirection.Set(cs.Axes[0])
    footprint.YDirection.Set(cs.Axes[1])
    footprint.XIsMirrored=footprint.YIsMirrored=True
    footprint.XEnd=footprint.YEnd=14
    footprint.XNbSamples=footprint.YNbSamples=101
    for name, filename, target in [('PGU_calibrado_a_HOE','PGU_plano_550.ray',footprint),
                                   ('HOE_calibrado_a_retina','HOE_plano_550.ray',retina)]:
        src=SpeosSim.SourceRayFile.Create()
        src.Name=os.path.splitext(filename)[0]
        src.RayFile='.\\'+os.path.join('SPEOS input files',filename)
        src.OriginPoint.Set(origin)
        src.XDirection.Set(origin.Axes[0])
        src.YDirection.Set(origin.Axes[1])
        sim=SpeosSim.SimulationDirect.Create()
        sim.Name=name
        if not sim.Geometries.Set(Array[IDocObject]([iris,ball])):
            raise RuntimeError('No se pudo asociar la geometria a '+name)
        sim.Sources.Set(src)
        sim.Sensors.Set(target)
        sim.HasRayNbLimit=True
        sim.NbRays=cfg['rayos']
        sim.UsesLXP=True
        sim.LXPMaxPath=2*cfg['rayos']
        sim.Sensors.List[0].IsLXP=True
        doc.SaveAs(output)
        sim.Compute()
        print(name+' '+str(sim.StatusInfo))
    doc.SaveAs(output)
    result=os.path.join(base,'SPEOS output files','HUD_HOE_PGU_calibrado','HOE_calibrado_a_retina.Imagen_retiniana_180.xmp')
    if os.path.isfile(result):
        from System.Diagnostics import Process
        Process.Start(result)

try:
    build()
except:
    print(traceback.format_exc())
    raise

