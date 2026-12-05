"""Reads lab/results/magicL/M3/3b_*.json and prints the numbers used in 3b_report.md (no new physics)."""
import json, glob, os, numpy as np
D = os.path.join(os.path.dirname(__file__), '..', 'results', 'magicL', 'M3')
J = lambda n: json.load(open(os.path.join(D, f'3b_{n}.json')))
KB = 1 / np.sqrt(2)

def a4():
    for fn in ('a4', 'a4_k10'):
        if not os.path.exists(os.path.join(D, f'3b_{fn}.json')): continue
        for k, row in J(fn).items():
            e = [l['eps'] for l in row['levels']]; hs = [l['h'] for l in row['levels']]
            order = np.log2((e[0] - e[1]) / (e[1] - e[2])) if len(e) == 3 else None
            print('A4 kappa', k, 'radial', row['radial_eps'], 'tol', row['radial_tol'], 'h', hs, 'eps', [round(x, 6) for x in e],
                  'rel err finest', (e[-1] - row['radial_eps']) / row['radial_eps'], 'order', order,
                  'sup', [round(l['sup'], 5) for l in row['levels']], 'flux', [l['flux'] for l in row['levels']], 'grad', [l['grad'] for l in row['levels']])

def a7():
    d = J('a7'); d.update(J('a7_48')) if os.path.exists(os.path.join(D, '3b_a7_48.json')) else None; bs = np.array([0.90, 0.94, 0.97, 0.99])
    for kappa in (1.0, 2.0, 5.0):
        res = {}
        for kind in ('sq', 'tri'):
            rows = {n: d[f'{kappa}_{kind}_{n}'] for n in (12, 24, 48) if f'{kappa}_{kind}_{n}' in d}
            if 48 in rows: rows.pop(12)
            n1, n2 = sorted(rows)
            beta = {n: np.array([r['beta'] for r in rows[n]]) for n in rows}
            bR = (4 * beta[n2] - beta[n1]) / 3            # Richardson in h^2 (N=12 -> 24)
            p = np.polyfit(1 - bs, bR, 1); b1 = p[-1]; b1_raw = np.polyfit(1 - bs, beta[n2], 1)[-1]
            c = {n: np.array([r['c'] for r in rows[n]]) for n in rows}
            cR = (4 * c[n2] - c[n1]) / 3
            c1 = np.polyfit(1 - bs, cR, 1)[-1]; c1_24 = np.polyfit(1 - bs, c[n2], 1)[-1]
            f = {n: np.array([r['f'] for r in rows[n]]) for n in rows}
            res[kind] = dict(beta1=b1, beta1_raw24=b1_raw, c1=c1, c1_24=c1_24, fa=f[n1], fb=f[n2], n=(n1, n2))
            print('A7', kappa, kind, 'beta(b->1) Richardson', round(b1, 5), 'N=24 only', round(b1_raw, 5), 'c(b->1) Richardson', round(c1, 4), 'N=24', round(c1_24, 4))
            beta1 = b1; c_exp = kappa ** 2 / (1 + (2 * kappa ** 2 - 1) * beta1)
            slope_num = 1 / (1 - c1 / kappa ** 2); slope_std = 1 + 1 / ((2 * kappa ** 2 - 1) * beta1); slope_rule = 1 - 1 / ((2 * kappa ** 2 - 1) * beta1)
            print('   slope dB/dH numeric', round(slope_num, 4), 'standard Abrikosov', round(slope_std, 4), 'rule-as-written', round(slope_rule, 4), 'rel diff to standard', (slope_num - slope_std) / slope_std)
        for n in ('fa', 'fb'):
            fs = res['sq'][n]; ft = res['tri'][n]
            cond_s = fs - kappa ** 2 * bs ** 2; cond_t = ft - kappa ** 2 * bs ** 2
            print('   N', n, 'tri below sq: total rel', (fs - ft) / np.abs(fs), 'condensation-part rel', (cond_s - cond_t) / np.abs(cond_s))

def a5():
    d = J('a5'); print('A5', {k: v for k, v in d.items() if k != 'two'})
    for k, v in d['two'].items(): print('   two', k, v)

def a6():
    d = J('a6'); print('A6 kappa_c', d['kappa_c'], 'sigma0 extrap (poly kappa)', d['sigma0_extrap'], 'sqrt form', d['sigma0_extrap_sqrt_kappa'], 'exact', d['sigma0_exact'])
    for k, v in d.items():
        if k[0].isdigit(): print('   ', k, [round(r['sigma'], 7) for r in v], 'H/Hc', v[1]['H'] / v[1]['Hc'])

def b1():
    d = J('b1')
    for k, row in d.items():
        kk = float(k)
        for tag in ('step', 'vac'):
            r = row[tag]; a, b, c = r
            print('B1', k, tag, 'w_psi', round(b['w_psi'], 5), 'conv(tol)', abs(a['w_psi'] - b['w_psi']), 'conv(domain)', abs(c['w_psi'] - b['w_psi']),
                  'lamB', round(b['lamB'], 5), 'lamB/lam', round(b['lamB'] / kk, 5), 'conv', abs(c['lamB'] - b['lamB']) / b['lamB'], 'psi_surf', round(b['psi_surface'], 4),
                  'CR7 w/lam', round(b['w_psi'] / kk, 4), 'max(w,lamB)/lam', round(max(b['w_psi'], b['lamB']) / kk, 4))

def b2():
    d = J('a8_b2'); print('B2 London r99/lambda', d['london_r99_over_lambda'])
    for k, row in d.items():
        if not k[0].isdigit(): continue
        kk = float(k); e1 = row['1']['eps']
        print('B2', k, 'eps1', round(e1, 5), 'eps1/(8pi^2)', round(row['1']['eps_units_phi2_mu_lam2'], 5) if 'eps_units_phi2_mu_lam2' in row['1'] else None,
              'r99/lam', round(row['1'].get('r99_over_lam', np.nan), 4), 'R_W', {w: round(row[w]['eps'] / (int(w) * e1), 4) for w in row if w != '1' and 'eps' in row[w]})
        if kk >= 10: print('   London 2pi(ln k+0.497)=', 2 * np.pi * (np.log(kk) + 0.497), 'eps-2pi ln k', e1 - 2 * np.pi * np.log(kk), 'vs', 2 * np.pi * 0.497)

def b3():
    for fn in sorted(glob.glob(os.path.join(D, '3b_b3_*.json'))):
        print('B3', os.path.basename(fn))
        for n, r in json.load(open(fn)).items():
            E = np.array(r['E']); dd = np.array(r['d']); dE = np.diff(E)
            jmp = int(np.argmax(dE)); big = dE[jmp] > 5 * np.median(np.abs(dE[dE != 0])) and dE[jmp] > 1.0 if (dE != 0).any() else False
            line = f"   {n} fp(all) {r['fp']:.4f} U {r['U']:.4f} amp {r['amp']:.2e} t {r['t']:.0f}s"
            if n.startswith('hole') and big:
                tail = np.diff(E[jmp + 1:]) / np.diff(dd[jmp + 1:])
                line += f"  | JUMP {dE[jmp]:.3f} between d={dd[jmp]:.2f} and {dd[jmp+1]:.2f} (capture radius ~{(dd[jmp]+dd[jmp+1])/2:.2f}); max slope beyond jump {np.abs(tail).max() if tail.size else float('nan'):.4f}"
            print(line)
            print('      E', [round(x, 3) for x in E])

def b4():
    allr = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(D, '3b_ring_*.json')))]
    rows = [r for r in allr if abs(r['T'] - 0.05) < 1e-9]
    for r in allr: print('B4', r['L'], r['tauQ'], 'varW', round(r['varW'], 4), '+-', round(r['se_var'], 4), 'xi_hat', round(r['xi_hat'], 3), 'C', round(r['C'], 4), 'amp2', round(r['amp2'], 3))
    if len(rows) == 9:
        L = np.array([r['L'] for r in rows]); t = np.array([r['tauQ'] for r in rows]); v = np.array([r['varW'] for r in rows]); se = np.array([r['se_var'] for r in rows])
        for tq in (20, 80, 320):
            m = t == tq; p = np.polyfit(np.log(L[m]), np.log(v[m]), 1); print('   slope ln var vs ln L at tauQ', tq, round(p[0], 3))
        for l in (64, 128, 256):
            m = L == l; p = np.polyfit(np.log(t[m]), np.log(v[m]), 1); print('   slope ln var vs ln tauQ at L', l, round(p[0], 3))
        print('   mean C', np.mean([r['C'] for r in rows]))

if __name__ == '__main__':
    import sys
    for n in (sys.argv[1:] or ['a4', 'a5', 'a6', 'a7', 'b1', 'b2', 'b3', 'b4']):
        try: globals()[n]()
        except Exception as e: print('ERR', n, e)
