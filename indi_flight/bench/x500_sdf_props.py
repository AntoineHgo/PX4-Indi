#!/usr/bin/env python3
"""Vehicle mass, CoG, inertia about the CoG and motor-model constants from Gazebo SDF files.

Sums every <link><inertial> of the model (includes resolved from model://name next to the given file, or from
--models-dir) with the parallel-axis theorem and the link and inertial poses. Reads the
gz-sim-multicopter-motor-model-system plugins for motorConstant, momentConstant, maxRotVelocity,
rotorVelocitySlowdownSim.

Usage:
  python3 x500_sdf_props.py Tools/simulation/gz/models/x500/model.sdf [--g1y G1_Y] [--json]
Prints mass, CoG, inertia about the CoG, rotor data, hover fraction and the derive_g1.py arguments.
"""
import argparse
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

import numpy as np

GRAVITY = 9.81


def parse_pose(elem):
    """Return (R 3x3, p 3) of a <pose> child of elem (x y z roll pitch yaw, fixed-axis ZYX), identity if absent."""
    pe = elem.find('pose') if elem is not None else None
    if pe is None or not (pe.text or '').strip():
        return np.eye(3), np.zeros(3)
    v = [float(t) for t in pe.text.split()]
    v += [0.0] * (6 - len(v))
    r, p, y = v[3:6]
    rx = np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]])
    ry = np.array([[math.cos(p), 0, math.sin(p)], [0, 1, 0], [-math.sin(p), 0, math.cos(p)]])
    rz = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
    return rz @ ry @ rx, np.array(v[0:3])


def compose(Ra, pa, Rb, pb):
    return Ra @ Rb, pa + Ra @ pb


def inertia_tensor(inertia):
    g = lambda n: float(inertia.findtext(n, '0'))
    ixx, iyy, izz, ixy, ixz, iyz = g('ixx'), g('iyy'), g('izz'), g('ixy'), g('ixz'), g('iyz')
    return np.array([[ixx, ixy, ixz], [ixy, iyy, iyz], [ixz, iyz, izz]])


def collect(model_path, models_dir, R0=None, p0=None, links=None, plugins=None, seen=()):
    """Collect links (name, mass, I_link_frame_tensor_in_model_frame, com_in_model_frame) and motor plugins."""
    R0 = np.eye(3) if R0 is None else R0
    p0 = np.zeros(3) if p0 is None else p0
    links = [] if links is None else links
    plugins = [] if plugins is None else plugins
    real = os.path.realpath(model_path)
    if real in seen:
        raise SystemExit(f'include cycle at {model_path}')
    root = ET.parse(model_path).getroot()
    model = root.find('model') if root.tag == 'sdf' else root
    for inc in model.findall('include'):
        uri = inc.findtext('uri', '')
        if not uri.startswith('model://'):
            raise SystemExit(f'unsupported include uri {uri}')
        inc_path = os.path.join(models_dir, uri[len('model://'):], 'model.sdf')
        Ri, pi = parse_pose(inc)
        Rn, pn = compose(R0, p0, Ri, pi)
        collect(inc_path, models_dir, Rn, pn, links, plugins, seen + (real,))
    # the model's own <pose> is a common offset of all links, irrelevant for the CoG-relative inertia but composed
    Rm, pm = parse_pose(model)
    Rm, pm = compose(R0, p0, Rm, pm)
    for link in model.findall('link'):
        inertial = link.find('inertial')
        if inertial is None or inertial.find('mass') is None:
            continue
        Rl, pl = compose(Rm, pm, *parse_pose(link))
        Ri, pi = parse_pose(inertial)
        Rc, pc = compose(Rl, pl, Ri, pi)  # inertial frame in the common frame
        links.append({'name': link.get('name'), 'mass': float(inertial.findtext('mass')),
                      'I': Rc @ inertia_tensor(inertial.find('inertia')) @ Rc.T, 'com': pc,
                      'pos': pl, 'izz_own': float(inertial.findtext('inertia/izz', '0'))})
    for pl in model.findall('plugin'):
        if 'multicopter-motor-model' in (pl.get('filename') or ''):
            g = lambda n, d=None: float(pl.findtext(n)) if pl.findtext(n) is not None else d
            plugins.append({'link': pl.findtext('linkName'), 'motorConstant': g('motorConstant'),
                            'momentConstant': g('momentConstant'), 'maxRotVelocity': g('maxRotVelocity'),
                            'slowdown': g('rotorVelocitySlowdownSim', 1.0),
                            'tauUp': g('timeConstantUp'), 'tauDown': g('timeConstantDown'),
                            'turningDirection': pl.findtext('turningDirection')})
    return links, plugins


def total_inertia(links):
    m = sum(l['mass'] for l in links)
    cog = sum(l['mass'] * l['com'] for l in links) / m
    I = np.zeros((3, 3))
    for l in links:
        d = l['com'] - cog
        I += l['I'] + l['mass'] * (np.dot(d, d) * np.eye(3) - np.outer(d, d))
    return m, cog, I


def props(model_path, models_dir=None):
    models_dir = models_dir or os.path.dirname(os.path.dirname(os.path.abspath(model_path)))
    links, plugins = collect(model_path, models_dir)
    m, cog, I = total_inertia(links)
    out = {'mass': m, 'cog_model_frame': cog.tolist(), 'inertia_cog': I.tolist(),
           'ixx': I[0, 0], 'iyy': I[1, 1], 'izz': I[2, 2], 'links': [(l['name'], l['mass']) for l in links]}
    if plugins:
        by = {l['name']: l for l in links}
        rot = []
        for pg in plugins:
            lk = by[pg['link']]
            d = lk['pos'] - cog
            rot.append({**pg, 'arm_xyz': d.tolist(), 'arm_xy': math.hypot(d[0], d[1]),
                        'izz_own': lk['izz_own'], 'J_r_eff': lk['izz_own'] / pg['slowdown']})
        out['rotors'] = rot
        kt, km, wmax = rot[0]['motorConstant'], rot[0]['momentConstant'], rot[0]['maxRotVelocity']
        n = len(rot)
        out['n_rotors'] = n
        out['w_hover'] = math.sqrt(m * GRAVITY / (n * kt))
        out['hover_thrust_linear'] = m * GRAVITY / (n * kt * wmax ** 2)  # x_hover, command linear in thrust
        out['k_m'] = kt * km  # reaction torque coefficient Q = k_m w^2 [N m s^2]
        out['J_r_eff'] = rot[0]['J_r_eff']
        out['tau_spin_yaw'] = out['J_r_eff'] / (2.0 * out['k_m'] * out['w_hover'])  # G2_Y / G1_Y [s]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sdf')
    ap.add_argument('--models-dir', help='directory containing model://<name>/model.sdf (default: parent of sdf dir)')
    ap.add_argument('--g1y', type=float, help='G1_Y to scale G2_Y = G1_Y J_r / (2 k_m w_h)')
    ap.add_argument('--ca-km', type=float, help='|CA_ROTORn_KM| of the airframe; derive_g1 uses it for the physical yaw '
                    'torque, the plant has momentConstant: G1_Y is rescaled by momentConstant / ca_km before G2_Y')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    o = props(a.sdf, a.models_dir)
    if a.g1y is not None and 'tau_spin_yaw' in o:
        g1y = a.g1y
        if a.ca_km:
            g1y = a.g1y * o['rotors'][0]['momentConstant'] / a.ca_km
            o['g1_y_plant'] = g1y
        o['g2_y'] = g1y * o['tau_spin_yaw']
    if a.json:
        json.dump(o, sys.stdout, indent=1)
        print()
        return
    print(f"mass {o['mass']:.6f} kg  links {o['links']}")
    print('cog (model frame)', np.round(o['cog_model_frame'], 6).tolist())
    print(f"Ixx {o['ixx']:.6e} Iyy {o['iyy']:.6e} Izz {o['izz']:.6e} kg m^2")
    for r in o.get('rotors', []):
        print(f"{r['link']}: arm xyz {np.round(r['arm_xyz'], 5).tolist()} |xy| {r['arm_xy']:.5f} kT {r['motorConstant']} "
              f"kQ/kT {r['momentConstant']} wmax {r['maxRotVelocity']} slowdown {r['slowdown']} "
              f"izz {r['izz_own']:.4e} J_r_eff {r['J_r_eff']:.4e} tau {r['tauUp']}/{r['tauDown']}")
    if 'w_hover' in o:
        print(f"w_hover {o['w_hover']:.3f} rad/s  hover_thrust_linear {o['hover_thrust_linear']:.5f}  "
              f"k_m {o['k_m']:.4e}  J_r_eff {o['J_r_eff']:.4e}  G2_Y/G1_Y {o['tau_spin_yaw']:.5f} s")
        if 'g1_y_plant' in o:
            print(f"G1_Y rescaled to plant momentConstant {o['g1_y_plant']:.4f}")
        if 'g2_y' in o:
            print(f"G2_Y {o['g2_y']:.4f}")
        print(f"derive_g1: --mass {o['mass']:.6f} --ixx {o['ixx']:.6e} --iyy {o['iyy']:.6e} --izz {o['izz']:.6e} "
              f"--hover {o['hover_thrust_linear']:.5f}")


if __name__ == '__main__':
    main()
