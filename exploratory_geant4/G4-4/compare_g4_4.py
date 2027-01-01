"""G4-4 comparison: Geant4 (independent computing environment, received 2026-12-27) vs toy reference g4_4_toy_reference.json
(md5 f4bfb79c74c0095be0ead00ab4e1de50, written before the Geant4 job). Exploratory, not registered."""
import sys, json, hashlib, numpy as np, pandas as pd
G4, REF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ref = json.load(open(REF)); PCT = [5, 16, 50, 84, 95]
pe = {int(round(r['photon_GeV'])): r for r in ref['per_energy']} if isinstance(ref['per_energy'], list) else {int(float(k)): v for k, v in ref['per_energy'].items()}
ray = [np.sqrt(-2*np.log(1-q/100)) for q in PCT]          # 3D deflection quantiles, unit per-plane sigma
toy_ms_theta_p = [1e3*ref['toy_parameters']['MS_TERM_rad_GeV']*r for r in ray]   # mrad*GeV
out = dict(reference_md5=hashlib.md5(open(REF,'rb').read()).hexdigest(), toy_ms_theta_times_p_mrad_GeV_pct=toy_ms_theta_p, lists={})
for pl in ['FTFP_BERT', 'FTFP_BERT_EMZ']:
    summ = pd.read_csv(f'{G4}/results/{pl}/summary.csv'); L = {}
    for _, s in summ.iterrows():
        c = int(s.config_id); E = int(s.energy_GeV); ang = float(s.angle_deg)
        f = f'{G4}/results/{pl}/first/c{c}.csv'; rp = f'{G4}/results/{pl}/repeat/c{c}.csv'
        same = hashlib.sha256(open(f,'rb').read()).hexdigest() == hashlib.sha256(open(rp,'rb').read()).hexdigest()
        d = pd.read_csv(f)
        toyp = ref['slab']['pconv_normal' if ang == 0 else 'pconv_eta2']['toy_formula']*100
        p = float(s.probability_percent); se = float(s.binomial_se_pp)
        epE = np.sqrt(d.ep_conv_px_GeV**2+d.ep_conv_py_GeV**2+d.ep_conv_pz_GeV**2)
        emE = np.sqrt(d.em_conv_px_GeV**2+d.em_conv_py_GeV**2+d.em_conv_pz_GeV**2)
        x = epE/(epE+emE); mx = np.minimum(x, 1-x)
        pex = np.sqrt(d.ep_exit_px_GeV**2+d.ep_exit_py_GeV**2+d.ep_exit_pz_GeV**2)
        pmx = np.sqrt(d.em_exit_px_GeV**2+d.em_exit_py_GeV**2+d.em_exit_pz_GeV**2)
        thp = np.concatenate([(d.ep_deflection_mrad*pex).dropna(), (d.em_deflection_mrad*pmx).dropna()])
        m = d.mass_exit_MeV.dropna(); oc = d.opening_conv_mrad.dropna(); oe = d.opening_exit_mrad.dropna()
        q = lambda v: np.percentile(v, PCT).tolist()
        t = pe[E]['ms_only']
        L[f'c{c}'] = dict(E_GeV=E, angle_deg=ang, n_conv=int(s.conversions), repeat_file_identical=bool(same),
            pconv_pct=p, pconv_se_pp=se, toy_pconv_pct=toyp, pull=(p-toyp)/se,
            min_x_pct=q(mx), toy_min_x_pct=ref['energy_sharing']['min_x_pct'],
            frac_min_x_below_0p1=float((mx < 0.1).mean()), toy_frac_min_x_below_0p1=ref['energy_sharing']['frac_min_x_below_0p1'],
            z_conv_mean_over_thickness=float(d.z_conv_mm.mean()/0.9),
            opening_conv_mrad_pct=q(oc), opening_conv_times_E_mrad_GeV_pct=q(oc*E),
            deflection_times_p_mrad_GeV_pct=q(thp), toy_deflection_times_p_mrad_GeV_pct=toy_ms_theta_p,
            opening_exit_mrad_pct=q(oe), toy_ms_only_opening_mrad_pct=t['opening_mrad_pct'],
            mass_exit_MeV_pct=q(m), toy_ms_only_mass_MeV_pct=t['mass_MeV_pct'],
            mass_frac_below_10=float((m < 10).mean()), toy_ms_only_frac_below_10=t['mass_frac_below_10MeV'],
            mass_frac_10_60=float(((m >= 10) & (m < 60)).mean()), toy_ms_only_frac_10_60=t['mass_frac_in_10_60MeV'])
    out['lists'][pl] = L
json.dump(out, open(OUT, 'w'), indent=1)
for pl, L in out['lists'].items():
    print('==', pl)
    for k, r in L.items():
        print(k, r['E_GeV'], r['angle_deg'], 'rep', r['repeat_file_identical'], f"p {r['pconv_pct']:.3f} toy {r['toy_pconv_pct']:.3f} pull {r['pull']:+.2f}",
              '| minx50', round(r['min_x_pct'][2],3), 'f<.1', round(r['frac_min_x_below_0p1'],3), 'zbar', round(r['z_conv_mean_over_thickness'],3))
        print('   open_conv', np.round(r['opening_conv_mrad_pct'],3), 'xE', np.round(r['opening_conv_times_E_mrad_GeV_pct'],2))
        print('   defl*p', np.round(r['deflection_times_p_mrad_GeV_pct'],3), 'toy', np.round(r['toy_deflection_times_p_mrad_GeV_pct'],3))
        print('   open_exit', np.round(r['opening_exit_mrad_pct'],3), 'toy', np.round(r['toy_ms_only_opening_mrad_pct'],3))
        print('   mass', np.round(r['mass_exit_MeV_pct'],2), 'toy', np.round(r['toy_ms_only_mass_MeV_pct'],2), 'f<10', round(r['mass_frac_below_10'],3), 'toy', round(r['toy_ms_only_frac_below_10'],3))
