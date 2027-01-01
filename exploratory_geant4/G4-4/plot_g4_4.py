import sys, json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
G4, CMP, OUT = sys.argv[1:4]; c = json.load(open(CMP))
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
col = {'FTFP_BERT': '#2a6fdb', 'FTFP_BERT_EMZ': '#d9534f'}
bins = np.logspace(0, 2.3, 50)
for pl in col:
    d = pd.read_csv(f'{G4}/results/{pl}/first/c5.csv').mass_exit_MeV.dropna()
    ax[0].hist(d, bins=bins, histtype='step', lw=2, color=col[pl], density=True, label=f'Geant4 {pl} (n={len(d)})')
tq = c['lists']['FTFP_BERT']['c5']['toy_ms_only_mass_MeV_pct']
ax[0].axvspan(tq[1], tq[3], color='0.85', zorder=0, label='toy MS-only 16–84%')
ax[0].axvline(tq[2], color='0.4', ls='--', lw=1.2, label=f'toy MS-only median {tq[2]:.1f} MeV')
ax[0].axvspan(10, 60, ymax=0.04, color='#e8a33d', label='fit window 10–60 MeV')
ax[0].set_xscale('log'); ax[0].set_xlabel('pair mass after slab (MeV), 100 GeV γ, normal incidence'); ax[0].set_ylabel('density (1/MeV)')
ax[0].legend(frameon=False, fontsize=7.5); ax[0].set_title('(a) mass, no detector response', loc='left')
for pl in col:
    for ang, mk in ((0.0, 'o'), (15.4, 's')):
        L = [r for r in c['lists'][pl].values() if r['angle_deg'] == ang]
        E = [r['E_GeV'] for r in L]; med = [r['mass_exit_MeV_pct'][2] for r in L]
        lo = [r['mass_exit_MeV_pct'][1] for r in L]; hi = [r['mass_exit_MeV_pct'][3] for r in L]
        off = 1.03 if ang else 0.97
        ax[1].errorbar(np.array(E)*off, med, yerr=[np.subtract(med, lo), np.subtract(hi, med)], fmt=mk, color=col[pl], ms=5, capsize=2,
                       mfc=col[pl] if ang == 0 else 'white', label=f'{pl}, {ang:g}°')
L = c['lists']['FTFP_BERT']; E = [r['E_GeV'] for r in L.values() if r['angle_deg'] == 0]
ax[1].plot(E, [r['toy_ms_only_mass_MeV_pct'][2] for r in L.values() if r['angle_deg'] == 0], '--', color='0.4', label='toy MS-only median')
ax[1].axhspan(10, 60, color='#e8a33d', alpha=0.15, lw=0, label='fit window 10–60 MeV')
ax[1].set_xscale('log'); ax[1].set_yscale('log'); from matplotlib.ticker import ScalarFormatter, NullFormatter
for a in (ax[1].xaxis, ax[1].yaxis): a.set_major_formatter(ScalarFormatter()); a.set_minor_formatter(NullFormatter())
ax[1].set_xticks([5,10,20,50,100,200]); ax[1].set_yticks([2,5,10,20,50]); ax[1].set_ylim(1.5,70); ax[1].set_xlabel('photon energy (GeV)'); ax[1].set_ylabel('pair mass median, 16–84% (MeV)')
ax[1].legend(frameon=False, fontsize=7.5, loc='upper left'); ax[1].set_title('(b) energy dependence', loc='left')
fig.tight_layout(); fig.savefig(OUT, dpi=200)
