"""Geometric +1 order and equivalent spherical eye. Distances in mm."""
import csv
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.interpolate import BSpline
from scipy.optimize import root
from scipy.spatial.transform import Rotation

folder = Path(__file__).resolve().parent
project = folder.parent
pgu = np.array([475.0733932, 366.40101995, 741.56840526])
old_vertex = np.array([395.051829, 383.207152, 786.478282])
eye = np.array([334.419949, 383.207152, 93.452692])

def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)

def plane(origins, directions, point, normal):
    distance = ((point-origins) @ normal) / (directions @ normal)
    return origins + distance[:, None]*directions, distance

def inside_surface(line_start=pgu, line_through=old_vertex):
    step = project.parent/'Versiones_anteriores'/'CADsocio formador optica IFI.stp'
    data = step.read_text('latin1')
    entities = dict(re.findall(r'#(\d+)\s*=\s*(.*?);', data, re.S))
    face = entities['41070']
    assert 'HUD_Innenscheibe_TL957_Theorie' in face
    net = entities[re.findall(r'#(\d+)',face)[-1]]
    match = re.fullmatch(r"B_SPLINE_SURFACE_WITH_KNOTS\('',(\d+),(\d+),\((.*?)\),"
                         r"\.UNSPECIFIED\.,\.F\.,\.F\.,\.U\.,\((.*?)\),\((.*?)\),"
                         r"\((.*?)\),\((.*?)\),\.UNSPECIFIED\.\)", re.sub(r'\s+','',net))
    p,q,rows,mu,mv,ku,kv = match.groups()
    def axis(degree, mult, knots):
        k = np.repeat(np.fromstring(knots, sep=','),np.fromstring(mult, dtype=int, sep=','))
        return BSpline((k-k[0])/(k[-1]-k[0]), np.eye(len(k)-int(degree)-1), int(degree))
    u,v = axis(p,mu,ku),axis(q,mv,kv)
    grid = np.array([[np.fromstring(entities[i].split(',(')[1].split(')')[0],sep=',')
                      for i in re.findall(r'#(\d+)',row)] for row in re.findall(r'\(([^()]*)\)',rows)])
    def point(uv,du=0,dv=0):
        return np.einsum('i,j,ijk->k',u(uv[0],du),v(uv[1],dv),grid)
    incident = unit(line_through-line_start)
    sol = root(lambda a: point(a[:2])-line_start-a[2]*incident,[.5,.5,np.linalg.norm(line_through-line_start)])
    assert sol.success and max(abs(sol.fun))<1e-6 and all(0<sol.x[:2]) and all(sol.x[:2]<1)
    uv = sol.x[:2]
    return point(uv),unit(np.cross(point(uv,1,0),point(uv,0,1)))

def sphere(origins,directions,center,radius,far=False):
    rel=origins-center
    b=np.sum(rel*directions,axis=1)
    disc=b*b-np.sum(rel*rel,axis=1)+radius*radius
    if np.any(disc<0):
        raise ValueError('A pupil-accepted ray missed the eye lens')
    t=-b+(1 if far else -1)*np.sqrt(disc)
    assert np.all(t>=-1e-7)
    return origins+t[:,None]*directions

def refract(v,normal,ratio):
    n=np.where((np.sum(normal*v,axis=1)>0)[:,None],-normal,normal)
    ci=-np.sum(n*v,axis=1)
    disc=1-ratio**2*(1-ci*ci)
    assert np.all(disc>=0)
    return unit(ratio*v+(ratio*ci-np.sqrt(disc))[:,None]*n)

def retina(start,direction,valid):
    impact,t=plane(start,direction,eye,eye_axis)
    radius=np.linalg.norm(impact-eye,axis=1)
    accepted=valid&(t>0)&(radius<=2.)
    center=eye+12*eye_axis
    first=sphere(start[accepted],direction[accepted],center,12.)
    middle=refract(direction[accepted],unit(first-center),1/1.5)
    last=sphere(first,middle,center,12.,far=True)
    emergent=refract(middle,unit(last-center),1.5)
    sensor=center+eye_axis*(18.*2012./(2012.-18.))
    hit,t=plane(last,emergent,sensor,eye_axis)
    assert np.all(t>0)
    xy=np.full((len(start),2),np.nan)
    xy[accepted]=np.column_stack(((hit-sensor)@(-right),(hit-sensor)@(-up)))
    captured=accepted&(np.abs(xy[:,0])<=.25)&(np.abs(xy[:,1])<=.18)
    hist=np.histogram2d(xy[captured,1],xy[captured,0],bins=(73,101),
                        range=[[-.18,.18],[-.25,.25]])[0].astype(int)
    assert hist.sum()==captured.sum()
    return radius,accepted,xy,captured,hist

file=project/'Speos/SPEOS input files/PGU_180_precalculado.ray'
raw=file.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='1fc8768b74bdef270fe35dd36e1e575a61ac06911f4c9835656327ee564607a5'
records=np.frombuffer(raw, dtype='<f4',offset=28).reshape(-1,8).astype(float)
assert len(records)==16800 and np.all(records[:,6]==550.)
origins=records[:,:3]
directions=unit(records[:,3:6])
zraw=(project/'Diseno_PGU_550nm/HUD_PGU_550nm.zmx').read_bytes()
zmx=zraw.decode('utf-16' if zraw.startswith(b'\xff\xfe') else 'latin1')
surface=re.search(r'(?ms)^SURF 4\s+(.*?)^SURF 5',zmx)[1]
par={int(i):float(v) for i,v in re.findall(r'(?m)^  PARM (\d+) (\S+)',surface)}
rad=float(re.search(r'  DIAM (\S+)',surface)[1])
assert 'TYPE HOLOGRM1' in surface and 'GLAS MIRROR' in surface and par[8]==1 and rad==14
vertex,normal=inside_surface()
incident=unit(old_vertex-pgu)
eye_axis=unit(eye-old_vertex)
right=unit(np.cross([1,0,0],eye_axis))
up=unit(np.cross(-eye_axis,right))
old_z=unit(incident-eye_axis)
old_y=unit(incident-incident.dot(old_z)*old_z)
old_x=np.cross(old_y,old_z)
if normal@old_z<0:
    normal=-normal
axis=np.cross(old_z,normal)
angle=np.arctan2(np.linalg.norm(axis),old_z@normal)
rotation=Rotation.from_rotvec(unit(axis)*angle)
basis=rotation.apply([old_x,old_y,old_z])
assert np.allclose(basis[2],normal)
spot,t=plane(origins,directions,vertex,normal)
valid=(t>0)&(np.linalg.norm(spot-vertex,axis=1)<=rad)
c1,c2=[vertex+np.array([par[i] for i in range(j,j+3)])@basis for j in [1,4]]
trial=directions+(unit(spot-c1)-unit(spot-c2))*par[8]*.550/par[7]
tangent=trial-(trial@normal)[:,None]*normal
disc=1-np.sum(tangent*tangent,axis=1)
valid &= disc>=0
out=tangent-np.sqrt(np.maximum(0,disc))[:,None]*normal
assert np.allclose(np.linalg.norm(out[valid],axis=1),1)
radeye,arrive,xy,onmap,image=retina(spot,out,valid)

# Positive control uses exactly the previous mirror and the same eye and binning.
mirror_spot,_=plane(origins,directions,old_vertex,old_z)
mirror_dir=directions-2*(directions@old_z)[:,None]*old_z
_,_,_,mirror_on,mirror_image=retina(mirror_spot,mirror_dir,np.ones(len(records),bool))
assert mirror_on.all() and np.count_nonzero(mirror_image)>100
digits=np.repeat([1,8,0],[3600,6800,6400])
if __name__ == '__main__':
    with (folder/'conteos.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['digito','PGU','apertura_HOE','pupila_4mm','mapa_retina','control_espejo_mapa'])
        for d in [1,8,0]:
            mask=digits==d
            row=[d,int(mask.sum()),int(sum(mask&valid)),int(sum(mask&arrive)),int(sum(mask&onmap)),int(sum(mask&mirror_on))]
            w.writerow(row)
            print(row)
    np.savetxt(folder/'mapa_retina.csv',image,fmt='%d',delimiter=',')
    np.savetxt(folder/'mapa_control.csv',mirror_image,fmt='%d',delimiter=',')
    config={'centro_mm':vertex.tolist(),'x':basis[0].tolist(),'y':basis[1].tolist(),'z':normal.tolist(),
            'radio_mm':rad,'rotacion_grados':float(np.degrees(angle)),
            'radio_minimo_en_ojo_mm':float(radeye[valid].min()),'rayos_salida':int(sum(valid))}
    # Retain the original normalization and per-record weight for geometric tracing.
    subset=records[valid].copy()
    subset[:,:3]=spot[valid]+.001*out[valid]
    subset[:,3:6]=out[valid]
    exit_bytes=raw[:28]+subset.astype('<f4').tobytes()
    (folder/'HOE_salida_550.ray').write_bytes(exit_bytes)
    config['ray_sha256']=hashlib.sha256(exit_bytes).hexdigest()
    (folder/'montaje.json').write_text(json.dumps(config,indent=2))
    print(config)

    fig,axes=plt.subplots(1,2,figsize=(9.0,4.0),layout='constrained',sharey=True)
    for ax,values,title in zip(axes,[mirror_image,image],['Espejo ideal · control','HOE sobre la cara interior']):
        im=ax.imshow(values,extent=(-.25,.25,-.18,.18),origin='lower',vmin=0,
                     vmax=mirror_image.max(),cmap='viridis',interpolation='nearest')
        ax.set(xlabel='X en retina (mm)',title=title)
    axes[0].set_ylabel('Y en retina (mm)')
    fig.colorbar(im,ax=axes,label='Rayos por píxel',shrink=.75)
    fig.savefig(folder/'Retina_HOE_y_control.png',dpi=190)
    plt.close(fig)
