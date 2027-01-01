#!/usr/bin/env python3
"""G4-4 toy reference values (parallel Geant4 track, v4.3 §9.2). Written BEFORE any Geant4 job for G4-4.

Records what the toy assumes for photon conversions in silicon, for comparison with a later Geant4 job:
  1. conversion probability: toy formula P = 1 - exp(-7/9 X/X0) for the G4-4 slab (0.9 mm Si);
  2. energy sharing x = E(e-)/E(gamma): toy Bethe-Heitler sampling 1 - 4/3 x(1-x);
  3. true opening angle: exactly 0 in the toy (collinear pair);
  4. per-track multiple-scattering term of the toy (MS_TERM / p) and the Highland value for the slab;
  5. reconstructed opening angle and pair mass from the toy smearing at fixed photon energy, at eta = 2,
     (a) multiple-scattering term only (detector angular resolution set to 0) and (b) full toy smearing;
  6. the photon-energy spectrum of toy conversions that pass the base selection (unregistered seed 0).
Unregistered seeds only (0 and 4401-4404). Writes g4_4_toy_reference.json.
"""
import os, sys, json, hashlib
import numpy as np

_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _DIR)
import run_v43_prereg as R
from run_v43_prereg import B, R33, set_state

ES = B.endcap_sim
ETA = 2.0
THETA_DEG = float(np.degrees(2 * np.arctan(np.exp(-ETA))))
T_MM, X0_SI = 0.9, 93.7
ENERGIES = (5.0, 75.0, 100.0, 200.0)        # GeV
N = 200_000
PCT = [5, 16, 50, 84, 95]


def pconv(t_mm, angle_deg):
    x = t_mm / X0_SI / np.cos(np.radians(angle_deg))
    return dict(path_X0=x, toy_formula=float(1 - np.exp(-7 / 9 * x)), high_energy_limit=float(7 / 9 * x))


def highland(p_gev, x):
    return 13.6e-3 / p_gev * np.sqrt(x) * (1 + 0.038 * np.log(x))


def sharing(rng, n):
    x = rng.uniform(0, 1, 4 * n)
    acc = rng.uniform(0, 1, 4 * n) < 1 - 4.0 / 3.0 * x * (1 - x)
    return x[acc][:n]


def reco(E, seed, ms_only):
    rng = np.random.default_rng(seed)
    x = sharing(rng, N)
    phi = rng.uniform(0, 2 * np.pi, N)
    d = np.stack([np.cos(phi), np.sin(phi), np.full(N, np.sinh(ETA))], 1) / np.cosh(ETA)
    e1, e2 = d * (x * E)[:, None], d * ((1 - x) * E)[:, None]
    z = np.full(N, 100.0)                      # module at z = 100 mm (pixel-quality region)
    r = z / np.sinh(ETA)
    saved = (ES.ANG_RES_PIXEL, ES.ANG_RES_STRIP, ES.P_RES)
    try:
        if ms_only:
            ES.ANG_RES_PIXEL, ES.ANG_RES_STRIP, ES.P_RES = 0.0, 0.0, 0.0
        # opening angle: re-run the toy's direction smearing (same algorithm as _measure_endcap)
        mm, zm, sz = ES._measure_endcap(z, r, e1, e2, np.random.default_rng(seed + 1000), ETA, 'E2')
        rng2 = np.random.default_rng(seed + 1000)
        _ = rng2.normal(0, 1, N)               # z smearing draw inside _measure_endcap
        ang = []
        out = []
        pix = np.ones(N, bool)
        for e in (e1, e2):
            p = np.linalg.norm(e, axis=1)
            s = np.sqrt(np.where(pix, ES.ANG_RES_PIXEL, ES.ANG_RES_STRIP) ** 2 + (ES.MS_TERM / p) ** 2)
            u = ES._unit(e)
            a = ES._unit(np.cross(u, np.array([0, 0, 1.0])[None, :] + 1e-9))
            bb = np.cross(u, a)
            u2 = ES._unit(u + a * rng2.normal(0, 1, N)[:, None] * s[:, None] + bb * rng2.normal(0, 1, N)[:, None] * s[:, None])
            _ = rng2.normal(0, 1, N)           # momentum smearing draw
            out.append(u2)
        open_ang = np.arccos(np.clip((out[0] * out[1]).sum(1), -1, 1))
    finally:
        ES.ANG_RES_PIXEL, ES.ANG_RES_STRIP, ES.P_RES = saved
    return dict(opening_mrad_pct=(1e3 * np.percentile(open_ang, PCT)).tolist(),
                mass_MeV_pct=(1e3 * np.percentile(mm, PCT)).tolist(),
                mass_frac_below_10MeV=float((mm < 0.010).mean()),
                mass_frac_in_10_60MeV=float(((mm >= 0.010) & (mm < 0.060)).mean()))


def main():
    set_state('L0')
    out = dict(note='G4-4 toy reference, written before any G4-4 Geant4 job; unregistered seeds only',
               toy_parameters=dict(MS_TERM_rad_GeV=float(ES.MS_TERM), ANG_RES_PIXEL_rad=float(ES.ANG_RES_PIXEL),
                                   P_RES=float(ES.P_RES), VTX_RES_PIXEL_mm=float(ES.VTX_RES_PIXEL), F_MAT=float(ES.F_MAT),
                                   true_opening_angle='exactly 0 (collinear e+e-)',
                                   conversion_formula='P = 1 - exp(-7/9 X_eff/X0) per band, X_eff = X/X0 / tanh(eta)'),
               slab=dict(material='G4_Si', thickness_mm=T_MM, X0_mm=X0_SI, eta=ETA, theta_to_beam_deg=THETA_DEG,
                         pconv_normal=pconv(T_MM, 0.0), pconv_eta2=pconv(T_MM, THETA_DEG)),
               energy_sharing={}, per_energy={})
    xs = sharing(np.random.default_rng(4400), N)
    out['energy_sharing'] = dict(x_pct=np.percentile(xs, PCT).tolist(),
                                 min_x_pct=np.percentile(np.minimum(xs, 1 - xs), PCT).tolist(),
                                 frac_min_x_below_0p1=float((np.minimum(xs, 1 - xs) < 0.1).mean()))
    x_slab = T_MM / X0_SI
    for j, E in enumerate(ENERGIES):
        half = E / 2
        out['per_energy'][f'{E:g}'] = dict(
            photon_GeV=E,
            toy_ms_sigma_per_track_mrad_at_half_energy=1e3 * float(ES.MS_TERM / half),
            highland_theta0_mrad_full_slab_at_half_energy=1e3 * float(highland(half, x_slab)),
            highland_theta0_mrad_half_slab_at_half_energy=1e3 * float(highland(half, x_slab / 2)),
            ms_only=reco(E, 4401 + j, True), full_toy=reco(E, 4401 + j, False))
    ctx = R33.make_context(0)
    c = ctx['conv']; b = c['base']
    Eg = np.linalg.norm(c['e1'] + c['e2'], axis=1)[b]
    out['toy_conversion_spectrum_seed0'] = dict(n=int(b.sum()), photon_GeV_pct=np.percentile(Eg, PCT).tolist(),
                                                min_photon_GeV=float(Eg.min()),
                                                mass_MeV_pct=(1e3 * np.percentile(c['m'][b], PCT)).tolist())
    p = os.path.join(_DIR, 'g4_4_toy_reference.json')
    json.dump(out, open(p, 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'per_energy'}, indent=1))
    for E, v in out['per_energy'].items():
        print(E, json.dumps(v))
    print('md5', hashlib.md5(open(p, 'rb').read()).hexdigest())


if __name__ == '__main__':
    main()
