"""Train real SVMs on toy data and export decision regions/boundaries as SVG path data."""
import json, numpy as np
from sklearn.datasets import make_circles, make_moons
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

W, H, PAD = 500, 380, 14

def panel(X, y, model, Xte=None, yte=None):
    model.fit(X, y)
    x0, x1 = X[:, 0].min() - .3, X[:, 0].max() + .3
    y0, y1 = X[:, 1].min() - .3, X[:, 1].max() + .3
    sx = lambda v: PAD + (v - x0) / (x1 - x0) * (W - 2 * PAD)
    sy = lambda v: H - PAD - (v - y0) / (y1 - y0) * (H - 2 * PAD)
    gx, gy = np.meshgrid(np.linspace(x0, x1, 260), np.linspace(y0, y1, 200))
    Z = model.decision_function(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    fig, ax = plt.subplots()
    def segs(levels, filled=False):
        cs = (ax.contourf if filled else ax.contour)(gx, gy, Z, levels=levels)
        out = []
        for lvl in cs.allsegs:
            ds = []
            for s in lvl:
                if len(s) < 3: continue
                ds.append('M' + ' L'.join(f'{sx(a):.1f} {sy(b):.1f}' for a, b in s) + (' Z' if filled else ''))
            out.append(' '.join(ds))
        return out
    pos_region = segs([0, max(Z.max(), 0.01) + 1], True)[0]
    zero = segs([0])[0]
    margins = segs([-1, 1])
    plt.close(fig)
    pts = [(round(sx(a), 1), round(sy(b), 1), int(c)) for (a, b), c in zip(X, y)]
    tr = model.score(X, y)
    te = model.score(Xte, yte) if Xte is not None else None
    return dict(region=pos_region, zero=zero, margins=margins, pts=pts, train=round(tr * 100), test=None if te is None else round(te * 100))

out = {}
Xc, yc = make_circles(n_samples=110, factor=0.4, noise=0.08, random_state=1)
out['circ_linear'] = panel(Xc, yc, SVC(kernel='linear', C=1))
out['circ_poly'] = panel(Xc, yc, SVC(kernel='poly', degree=2, coef0=0, gamma='scale', C=1))
out['circ_rbf'] = panel(Xc, yc, SVC(kernel='rbf', gamma=1, C=1))
Xm, ym = make_moons(n_samples=200, noise=0.25, random_state=3)
Xm = StandardScaler().fit_transform(Xm)
Xtr, Xte, ytr, yte = train_test_split(Xm, ym, test_size=0.35, random_state=0)
for g in (0.05, 1, 50):
    out[f'moon_g{g}'] = panel(Xtr, ytr, SVC(kernel='rbf', gamma=g, C=1), Xte, yte)
out['cover'] = panel(Xtr, ytr, SVC(kernel='rbf', gamma=1, C=1))
# raw circle data for the 3D lift
out['circ_raw'] = [(round(float(a), 3), round(float(b), 3), int(c)) for (a, b), c in zip(Xc, yc)]
json.dump(out, open('/home/claude/kernels_data.json', 'w'))
for k, v in out.items():
    if isinstance(v, dict): print(k, 'train', v['train'], 'test', v['test'], 'region len', len(v['region']))
