"""Calibrate a planar emitting PGU for the tangent mounted HOE, 550 nm, central pupil.

The positive control supplies the 2 m field coordinates and nominal pupil sampling.
Only the common emitting plane, chief-ray mapping and shared pupil stencil enter the
forward model. Each field point emits a divergent pencil from one physical location.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent / 'HOE_sobre_vidrio'))
import Trazar_retina as hud


def tangent(v):
    return v - (v @ hud.normal)[:, None] * hud.normal


def normal_component(v, sign):
    disc = 1 - (v*v).sum(axis=1)
    if np.any(disc < 0):
        raise ValueError('Evanescent order in calibrated field')
    return v + sign * np.sqrt(disc)[:, None] * hud.normal


def recording_gradient(hits):
    return (hud.unit(hits-hud.c1) - hud.unit(hits-hud.c2)) * hud.par[8] * .550 / hud.par[7]


def write_ray(name, start, direction):
    batch = hud.records.copy()
    batch[:, :3] = start
    batch[:, 3:6] = direction
    payload = hud.raw[:28] + batch.astype('<f4').tobytes()
    (folder / name).write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def main():
    # Place the film on the inner glass at the intersection with the fixed gaze axis.
    initial_vertex = hud.vertex.copy()
    vertex, normal = hud.inside_surface(hud.eye, hud.old_vertex)
    if normal @ hud.old_z < 0:
        normal = -normal
    axis = np.cross(hud.old_z, normal)
    angle = np.arctan2(np.linalg.norm(axis), hud.old_z @ normal)
    basis = hud.Rotation.from_rotvec(hud.unit(axis)*angle).apply([hud.old_x,hud.old_y,hud.old_z])
    hud.vertex, hud.normal = vertex, normal
    hud.c1, hud.c2 = [vertex + np.array([hud.par[i] for i in range(j,j+3)]) @ basis for j in [1,4]]
    # The source contains 16 pupil rays for each of 1050 emitting field points.
    n = 16
    virtual_plane = hud.eye - 2000 * hud.eye_axis
    reference, _ = hud.plane(hud.mirror_spot, hud.mirror_dir, virtual_plane, hud.eye_axis)
    field = np.column_stack(((reference-hud.eye) @ hud.right, (reference-hud.eye) @ hud.up))
    groups = field.reshape(-1, n, 2)
    assert np.max(np.ptp(groups, axis=1)) < .001
    grid = np.column_stack((np.ones(len(groups)), groups.mean(axis=1)))

    ideal_hits, _ = hud.plane(hud.mirror_spot, hud.mirror_dir, hud.vertex, hud.normal)
    ideal_in = normal_component(tangent(hud.mirror_dir - recording_gradient(ideal_hits)), 1)
    perpendicular = np.eye(3) - ideal_in[:, :, None] * ideal_in[:, None, :]
    rhs = np.einsum('nij,nj->ni', perpendicular, ideal_hits)
    emitter_points = np.linalg.solve(perpendicular.reshape(-1,n,3,3).sum(1),
                                     rhs.reshape(-1,n,3).sum(1)[...,None])[...,0]
    plane_fit = np.linalg.lstsq(grid, emitter_points, rcond=None)[0]
    patches = ideal_hits.reshape(-1, n, 3)
    patch_fit = np.linalg.lstsq(grid, patches.mean(1), rcond=None)[0]
    stencil = (patches - patches.mean(1)[:,None,:]).mean(0)

    aim = ((grid @ patch_fit)[:,None,:] + stencil).reshape(-1,3)
    # Adjust a single conjugate distance. Scaling about each chief-ray intersection
    # preserves a planar source and its field angles.
    from scipy.optimize import brentq
    def focus_slope(scale):
        trial = plane_fit + scale*(plane_fit-patch_fit)
        incoming = hud.unit(aim-np.repeat(grid @ trial,n,axis=0))
        d = normal_component(tangent(incoming+recording_gradient(aim)), -1)
        points,_ = hud.plane(aim,d,virtual_plane,hud.eye_axis)
        pts = points.reshape(-1,n,3)
        slopes = (-d/(d @ hud.eye_axis)[:,None]).reshape(-1,n,3)
        return np.mean(np.sum((pts-pts.mean(1)[:,None,:])*(slopes-slopes.mean(1)[:,None,:]),axis=2))
    scale = brentq(focus_slope, -.03, .03, xtol=1e-12)
    plane_fit += scale*(plane_fit-patch_fit)
    start = np.repeat(grid @ plane_fit,n,axis=0)
    incident = hud.unit(aim-start)
    hit, t = hud.plane(start, incident, hud.vertex, hud.normal)
    assert np.all(t > 0) and np.all(np.linalg.norm(hit-hud.vertex, axis=1) <= hud.rad)
    outgoing = normal_component(tangent(incident + recording_gradient(hit)), -1)
    radius, arrived, xy, captured, counts = hud.retina(hit, outgoing, np.ones(len(hit), bool))
    virtual, _ = hud.plane(hit, outgoing, virtual_plane, hud.eye_axis)
    error = np.linalg.norm(virtual-reference, axis=1)
    _, _, old_xy, _, _ = hud.retina(hud.mirror_spot, hud.mirror_dir, np.ones(len(hit),bool))
    # Report spread of each pencil and best common depth (geometric RMS over fields).
    def field_spot_rms(depth):
        v, _ = hud.plane(hit, outgoing, hud.eye-depth*hud.eye_axis, hud.eye_axis)
        cloud = v.reshape(-1,n,3)
        return np.sqrt(np.mean(np.sum((cloud-cloud.mean(1)[:,None,:])**2,axis=2)))
    from scipy.optimize import minimize_scalar
    focus = minimize_scalar(field_spot_rms, bounds=(500,4000), method='bounded')
    result = dict(centro_emisor_mm=plane_fit[0].tolist(), plano_emisor=plane_fit.tolist(),
                  huella_central=patch_fit.tolist(), stencil_mm=stencil.tolist(),
                  distancia_centro_emisor_a_HOE_mm=np.linalg.norm(plane_fit[0]-hud.vertex),
                  centro_HOE_mm=hud.vertex.tolist(), ejes_HOE=basis.tolist(), desplazamiento_HOE_mm=float(np.linalg.norm(vertex-initial_vertex)), ojo_mm=hud.eye.tolist(),
                  rayos=len(hit), llegan_pupila=int(arrived.sum()), llegan_retina=int(captured.sum()),
                  max_radio_pupila_mm=float(radius.max()),
                  error_en_plano_2m_p95_mm=float(np.percentile(error,95)),
                  rms_mancha_a_2m_mm=field_spot_rms(2000), profundidad_minima_mancha_mm=focus.x,
                  por_digito={str(d):int(np.sum(captured & (hud.digits==d))) for d in (1,8,0)},
                  error_retina_p95_mm=float(np.nanpercentile(np.linalg.norm(xy-old_xy,axis=1),95)),
                  fuente_pgu=write_ray('PGU_plano_550.ray',start,incident),
                  salida_hoe=write_ray('HOE_plano_550.ray',hit+.001*outgoing,outgoing))
    (folder/'calibracion.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(result)
    fig, ax = hud.plt.subplots(figsize=(6,4),layout='constrained')
    im = ax.imshow(counts, origin='lower', extent=(-.25,.25,-.18,.18), cmap='viridis',
                   interpolation='nearest')
    ax.set(xlabel='X en retina (mm)',ylabel='Y en retina (mm)',title='PGU calibrado y HOE sobre el vidrio Â· 550 nm')
    fig.colorbar(im,ax=ax,label='Rayos por pÃ­xel')
    fig.savefig(folder/'Retina_180.png',dpi=180)
    hud.plt.close(fig)

if __name__ == '__main__':
    main()

