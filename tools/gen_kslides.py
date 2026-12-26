import json, math
D = json.load(open('/home/claude/kernels_data.json'))
OUT = '/home/claude/kdeck/project/slides/'
RED, BLUE, GOLD, INK = '#ff5a4e', '#5cc8ff', '#ffc83d', '#2a1d10'
extra_css = []

def t(sec): return f't{max(0, min(45, round(sec*10)))}'
def slide(sid, html, note, cls=''):
    c = f' class="{cls}"' if cls else ''
    open(OUT + sid + '.html', 'w').write(f'<section id="{sid}"{c}>\n{html}\n<aside>{note}</aside>\n</section>\n')
def title(txt, kind=None):
    tg = {'must': '<p class="tag must up d1">Must know</p>', 'good': '<p class="tag good up d1">Good to know</p>'}.get(kind, '')
    return f'<h2 class="up" style="width:1380px">{txt}</h2>{tg}'
def col(items, t0=.6, step=.45, size=None, top=300):
    st = f';font-size:{size}px' if size else ''
    return f'<div class="col" style="top:{top}px">' + ''.join(f'<p class="pt up" style="animation-delay:{t0+i*step:.2f}s{st}">{it}</p>' for i, it in enumerate(items)) + '</div>'
def lab(x, y, txt, color='#e9f6fb', w=220, d=1.0, size=30):
    return f'<p class="lbl up" style="left:{x-w/2:.0f}px;top:{y-size*0.65:.0f}px;width:{w}px;color:{color};font-size:{size}px;animation-delay:{d:.2f}s">{txt}</p>'
def pts_svg(p, k=1.0, d0=0.0, r=6, spread=0.9):
    s = ''; n = len(p['pts'])
    for i, (x, y, c) in enumerate(p['pts']):
        cl = 'pop ' + t(d0 + i/n*spread)
        if c == 1: s += f'<circle class="{cl}" cx="{x*k:.0f}" cy="{y*k:.0f}" r="{r}" fill="{RED}" stroke="{INK}" stroke-width="2"/>'
        else: s += f'<rect class="{cl}" x="{x*k-r+0.5:.0f}" y="{y*k-r+0.5:.0f}" width="{2*r-1}" height="{2*r-1}" rx="2" fill="{BLUE}" stroke="{INK}" stroke-width="2"/>'
    return s
def panel(p, k, d0, aria):
    W, H = round(500*k), round(380*k)
    s = f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-label="{aria}"><rect x="0" y="0" width="{W}" height="{H}" rx="14" fill="#0a3a52"/>'
    s += f'<g transform="scale({k})"><path class="fade {t(d0+.8)}" d="{p["region"]}" fill="{RED}" fill-opacity="0.16"/>'
    for m in p['margins']:
        if m: s += f'<path class="fade {t(d0+1.6)}" d="{m}" fill="none" stroke="#e9f6fb" stroke-width="1.6" stroke-dasharray="6 6" stroke-opacity="0.6"/>'
    if p['zero']: s += f'<path class="fade {t(d0+1.2)}" d="{p["zero"]}" fill="none" stroke="{GOLD}" stroke-width="4"/>'
    s += '</g>' + pts_svg(p, k, d0, r=round(6*min(k, 1.4)))
    return s + '</svg>'
def ptitle(a, b, d):
    return f'<p class="ptitle up" style="animation-delay:{d:.2f}s">{a}</p><p class="psub up" style="animation-delay:{d:.2f}s">{b}</p>'

# problem
lin = D['circ_linear']; k = 1.6
tries = [((60, 60), (440, 330)), ((40, 250), (470, 150)), ((250, 10), (260, 370))]
tl = ''.join(f'<line class="growx {t(1.2+i*.9)}" x1="{a[0]*k:.0f}" y1="{a[1]*k:.0f}" x2="{b[0]*k:.0f}" y2="{b[1]*k:.0f}" stroke="#a9cddd" stroke-width="5"/>' for i, (a, b) in enumerate(tries))
svg = f'<svg viewBox="0 0 800 608" width="800" height="608" style="position:absolute;left:0;top:0" aria-label="Red circles inside a ring of blue squares; three straight lines each cut through both classes"><rect x="0" y="0" width="800" height="608" rx="16" fill="#0a3a52"/>{pts_svg(lin, k, 0, 9, 0.8)}{tl}</svg>'
fl = ''.join(lab(((a[0]+b[0])/2)*k+60, ((a[1]+b[1])/2)*k-50, 'fails', '#ff8a7a', 110, 1.7+i*.9) for i, (a, b) in enumerate(tries))
slide('problem', title('The problem: no straight line works', 'must') + f'<div class="fig" style="width:800px;height:608px">{svg}{fl}</div>'
  + col(['Red circles sit <b>inside</b> a ring of blue squares.', 'Any straight line cuts through both classes.', f'A linear SVM here scores only <b>{lin["train"]}%</b>, barely better than a coin toss.', 'This is <b>non-linearly separable</b> data.'], 1.0, .7, 38, 330),
  'Ring-shaped data: no straight line can split it. A linear SVM trained on exactly these points gets only about 59 percent right.')

# idea
slide('idea', title('The idea: go up a dimension', 'must') + '''
<div style="position:absolute;left:128px;top:290px;width:1664px;display:flex;gap:56px">
<div class="card up d2" style="flex:1"><p class="lead" style="font-size:72px">Flat view</p><p>Coins of two colours mixed on a table. No straight cut works.</p></div>
<div class="card up d3" style="flex:1"><p class="lead" style="font-size:72px">Lift it</p><p>Toss them up: the light ones fly higher. Now a flat sheet slides between them.</p></div>
</div>
<div style="position:absolute;left:128px;top:640px;width:1664px;display:flex;flex-direction:column;gap:22px">
<p class="pt up d5">A <b>kernel</b> transforms the data so it becomes <b>linearly separable</b> in a higher dimension.</p>
<p class="pt up d6">The transform is just a <b>formula</b>, like adding x² as a new feature.</p>
<p class="pt up d7">Same old SVM, same old straight cut, just in a bigger space.</p>
</div>''', 'The whole lecture in one idea: if you cannot cut the data straight where it is, move it somewhere you can.', 'alt')

# lift 1D
kr = [-1.0, -0.5, 0.0, 0.55, 1.05]; kb = [-3.0, -2.55, -2.1, 2.1, 2.55, 3.0]
def kX(x): return 450 + x*130
def kY(x): return 560 - x*x*52
li = ''; j = 0
for x, c in [(x, 1) for x in kr] + [(x, -1) for x in kb]:
    dy = 560 - kY(x)
    extra_css.append(f'@keyframes ka{j}{{from{{transform:translateY({dy:.0f}px)}}}}\n.ka{j}{{transform-box:fill-box;transform-origin:center;animation:pop .4s {0.2+j*0.05:.2f}s both,ka{j} 1.3s 1.3s cubic-bezier(.3,1.3,.5,1) both}}')
    if c > 0: li += f'<circle class="ka{j}" cx="{kX(x):.0f}" cy="{kY(x):.0f}" r="15" fill="{RED}" stroke="{INK}" stroke-width="3"/>'
    else: li += f'<rect class="ka{j}" x="{kX(x)-14:.0f}" y="{kY(x)-14:.0f}" width="28" height="28" rx="3" fill="{BLUE}" stroke="{INK}" stroke-width="3"/>'
    j += 1
cut = kY(1.6)
svg = (f'<svg viewBox="0 0 900 620" width="900" height="620" style="position:absolute;left:0;top:0" aria-label="Points on a line lift onto the curve y = x squared; a horizontal line then separates the middle circles from the outer squares">'
  f'<line x1="20" y1="560" x2="880" y2="560" stroke="#a9cddd" stroke-width="3"/>'
  f'<path class="fade t14" d="M {kX(-3.2):.0f} {kY(-3.2):.0f} Q {kX(0)} {560+(560-kY(3.2)):.0f} {kX(3.2):.0f} {kY(3.2):.0f}" fill="none" stroke="#a9cddd" stroke-width="3" stroke-dasharray="8 8"/>'
  f'<line class="growx t29" x1="30" y1="{cut:.0f}" x2="870" y2="{cut:.0f}" stroke="{GOLD}" stroke-width="7"/>{li}</svg>')
lbl = lab(220, cut-34, 'one straight cut!', GOLD, 320, 3.1) + lab(kX(2.5), kY(3.1)-20, 'new feature: x²', '#e9f6fb', 260, 1.6) + lab(860, 598, 'x', '#a9cddd', 40, .2)
slide('lift1d', title('Warm-up: 1D → 2D with x²', 'must') + f'<div class="fig">{svg}{lbl}</div>'
  + col(['On one line: <span class="pos-t">circles</span> in the middle, <span class="neg-t">squares</span> on both ends.', 'No single cut point separates them.', 'Map each x → <b>(x, x²)</b>. The ends shoot up, the middle stays low.', 'A flat line now splits them perfectly.'], .5, .6, 36),
  'Simplest possible kernel idea: one feature x becomes two features, x and x squared.')

# lift 3D (isometric)
raw = D['circ_raw']
def iso(x, y, z=0.0, s=145, cx=450, cy=380, kz=170):
    return cx + (x - y) * s * 0.866, cy + (x + y) * s * 0.5 - z * kz
cutz = 0.5
poly = lambda P: ' '.join(f'{a:.0f},{b:.0f}' for a, b in P)
base = [iso(-1.4, -1.4), iso(1.4, -1.4), iso(1.4, 1.4), iso(-1.4, 1.4)]
plane = [iso(-1.4, -1.4, cutz), iso(1.4, -1.4, cutz), iso(1.4, 1.4, cutz), iso(-1.4, 1.4, cutz)]
order = sorted(raw, key=lambda r: r[0] + r[1])
back = [r for r in order if r[2] == 0 and r[0] + r[1] < 0]
front = [r for r in order if not (r[2] == 0 and r[0] + r[1] < 0)]
dots = {}
def dot(r, j):
    x, y, c = r; z = x*x + y*y; X, Y = iso(x, y); _, Yz = iso(x, y, z)
    extra_css.append(f'@keyframes kb{j}{{from{{transform:translateY({Y-Yz:.0f}px)}}}}\n.kb{j}{{transform-box:fill-box;transform-origin:center;animation:pop .4s {0.1+j*0.004:.2f}s both,kb{j} 1.4s 1.4s cubic-bezier(.3,1.2,.5,1) both}}')
    if c == 1: return f'<circle class="kb{j}" cx="{X:.0f}" cy="{Yz:.0f}" r="9" fill="{RED}" stroke="{INK}" stroke-width="2"/>'
    return f'<rect class="kb{j}" x="{X-8:.0f}" y="{Yz-8:.0f}" width="16" height="16" rx="2" fill="{BLUE}" stroke="{INK}" stroke-width="2"/>'
j = 0; bk = ''; fr = ''
for r in back: bk += dot(r, j); j += 1
for r in [r for r in front if r[2] == 1] + [r for r in front if r[2] == 0]: fr += dot(r, j); j += 1
ax0 = iso(0, 0)
svg = (f'<svg viewBox="0 0 900 620" width="900" height="620" style="position:absolute;left:0;top:0" aria-label="Ring data lifted into 3D with z = x squared plus y squared: inner circles stay low, outer squares rise, and a flat plane separates them">'
  f'<polygon points="{poly(base)}" fill="#0a3a52" stroke="#a9cddd" stroke-width="2"/>'
  f'<line class="fade t14" x1="{ax0[0]:.0f}" y1="{ax0[1]:.0f}" x2="{ax0[0]:.0f}" y2="{ax0[1]-280:.0f}" stroke="#a9cddd" stroke-width="2" stroke-dasharray="6 6"/>'
  f'{bk}<polygon class="fade t30" points="{poly(plane)}" fill="{GOLD}" fill-opacity="0.35" stroke="{GOLD}" stroke-width="3"/>{fr}</svg>')
lbl = lab(ax0[0]+110, ax0[1]-290, 'z = x² + y²', '#e9f6fb', 220, 1.6) + lab(plane[1][0]-60, plane[1][1]-30, 'flat plane z = 0.5', GOLD, 280, 3.1)
slide('lift3d', title('The real trick: 2D → 3D', 'must') + f'<div class="fig">{svg}{lbl}</div>'
  + col(['Start with the ring data, lying flat.', 'Add a third feature: <b>z = x² + y²</b>, the squared distance from the centre.', 'Inner circles have small z and stay low. Outer squares have big z and rise high.', 'A <b>flat plane</b> slides between them. Linearly separable!'], .5, .6, 36),
  'This is exactly what the lecture showed: mixed 2D data becomes cleanly separable when viewed in 3D.')

# back to 2D
cp = D['circ_poly']
slide('back2d', title('Back in 2D, the flat cut is a circle', 'must') + f'<div class="fig" style="width:800px;height:680px;top:280px"><div style="display:flex;flex-direction:column;gap:6px">{ptitle("What the SVM learned", f"polynomial kernel, degree 2 · {cp["train"]}% accuracy", .2)}{panel(cp, 1.55, .2, "The SVM boundary on the ring data is a yellow circle between the classes")}</div></div>'
  + col(['The plane z = 0.5 means x² + y² = 0.5.', 'Drop it back to the flat view: that is a <b>circle</b> of radius √0.5 ≈ 0.71.', '<b>Straight in the high dimension = curved in the original.</b>', 'That is how a linear classifier draws curvy boundaries.'], 1.2, .6, 36, 330),
  'Yellow line: decision boundary. Dashed lines: margin edges. Trained with scikit-learn on these exact points.')

# cost
bars = [('2 features, degree 2', 6, '6'), ('100 features, degree 2', 5151, '5,151'), ('100 features, degree 3', 176851, '176,851'), ('RBF kernel', None, 'infinite')]
bh = ''
for i, (lb, n, txt) in enumerate(bars):
    w = 100 if n is None else max(3, math.log10(n) / math.log10(176851) * 88)
    fill = 'background:repeating-linear-gradient(90deg,#ff5a4e 0px,#ff5a4e 30px,#ff8a7a 30px,#ff8a7a 60px)' if n is None else 'background:#ffc83d'
    bh += (f'<div style="display:flex;align-items:center;gap:24px"><p class="up" style="margin:0;width:440px;font-size:34px;font-weight:800;animation-delay:{.3+i*.5:.1f}s">{lb}</p>'
           f'<div style="flex:1;height:48px;background:#0a3a52;border-radius:10px"><div class="growx" style="width:{w:.0f}%;height:48px;border-radius:10px;{fill};animation-delay:{.4+i*.5:.1f}s"></div></div>'
           f'<p class="up" style="margin:0;width:240px;font-family:Bangers,Impact,sans-serif;font-size:52px;color:#ffc83d;animation-delay:{.6+i*.5:.1f}s">{txt}</p></div>')
slide('cost', title('The catch: the new space gets HUGE', 'must') + f'<div style="position:absolute;left:128px;top:290px;width:1664px;display:flex;flex-direction:column;gap:22px">{bh}</div>'
  + '<div style="position:absolute;left:128px;top:640px;width:1664px;display:flex;flex-direction:column;gap:20px"><p class="pt up" style="animation-delay:2.6s">Building every polynomial term by hand = slow and memory-hungry.</p><p class="pt up" style="animation-delay:3.1s">So how does SVM afford <b>infinite</b> dimensions? Next slide.</p><p class="note up" style="animation-delay:3.6s;font-size:26px">Counts = number of polynomial terms up to that degree, including the constant.</p></div>',
  'The feature count explodes with degree. RBF corresponds to infinitely many features, which you could never build directly.')

# dot products
slide('dot', title('The secret: SVM only needs dot products', 'must') + '''
<div style="position:absolute;left:128px;top:280px;width:1664px;display:flex;flex-direction:column;align-items:center;gap:18px">
<p class="note up d1">Training (the dual form) only uses pairs of points as</p>
<p class="eq up d2">xᵢ · xⱼ</p>
<p class="note up d3">Prediction for a new point x</p>
<p class="eq up d4">f(x) = Σ αᵢ yᵢ (xᵢ · x) + b</p>
</div>
<div style="position:absolute;left:128px;top:700px;width:1664px;display:flex;flex-direction:column;gap:18px">
<p class="pt up d6" style="font-size:34px">αᵢ is non-zero only for <b>support vectors</b>, so the sum is short.</p>
<p class="pt up d7" style="font-size:34px">If we get the dot product in the big space directly, we never build the big space.</p>
</div>''', 'In the dual form of the SVM optimisation, data points only ever appear inside dot products. That is the door the kernel trick walks through.')

# trick
slide('trick', title('The kernel trick, with real numbers', 'must') + '''
<div style="position:absolute;left:128px;top:270px;width:1664px;display:flex;gap:48px">
<div class="card up d2" style="flex:1;gap:8px"><p class="lead" style="font-size:64px">Long way</p>
<p style="font-family:'JetBrains Mono',monospace;font-size:30px">φ(x) = (x₁², √2·x₁x₂, x₂²)</p>
<p style="font-family:'JetBrains Mono',monospace;font-size:30px">a = (1, 2) → φ(a) = (1, 2.83, 4)</p>
<p style="font-family:'JetBrains Mono',monospace;font-size:30px">b = (3, 4) → φ(b) = (9, 16.97, 16)</p>
<p style="font-family:'JetBrains Mono',monospace;font-size:30px">φ(a)·φ(b) = 9 + 48 + 64 = <b>121</b></p>
<p class="small">build 3D vectors, then multiply</p></div>
<div class="card up d4" style="flex:1;gap:8px;background:#ffc83d"><p class="lead" style="font-size:64px">Kernel way</p>
<p style="font-family:'JetBrains Mono',monospace;font-size:30px">K(a, b) = (a · b)²</p>
<p style="font-family:'JetBrains Mono',monospace;font-size:30px">a · b = 1·3 + 2·4 = 11</p>
<p style="font-family:'JetBrains Mono',monospace;font-size:30px">11² = <b>121</b></p>
<p class="small">stay in 2D, one tiny calculation</p></div>
</div>
<div style="position:absolute;left:128px;top:720px;width:1664px;display:flex;flex-direction:column;align-items:center;gap:16px">
<p class="box up d6">K(xᵢ, xⱼ) = φ(xᵢ) · φ(xⱼ)</p>
<p class="note up d7">Same answer, no φ needed. Swapping every xᵢ · xⱼ for K(xᵢ, xⱼ) is the <b class="hl">kernel trick</b>.</p>
</div>''', 'Check it yourself: both routes give 121. The kernel route never builds the 3D vectors.', 'alt')

# similarity
slide('similar', title('Think of a kernel as a similarity score', 'must') + '''
<div style="position:absolute;left:128px;top:280px;width:1664px;display:flex;gap:56px">
<div class="card up d2" style="flex:1"><p class="lead" style="font-size:64px">Close points</p><p style="font-family:'JetBrains Mono',monospace">distance = 0.5</p><p style="font-family:'JetBrains Mono',monospace">K = e^(−0.5²) = <b>0.78</b></p><p class="small">very similar</p></div>
<div class="card up d3" style="flex:1"><p class="lead" style="font-size:64px">Far points</p><p style="font-family:'JetBrains Mono',monospace">distance = 2</p><p style="font-family:'JetBrains Mono',monospace">K = e^(−2²) = <b>0.02</b></p><p class="small">basically strangers</p></div>
</div>
<div style="position:absolute;left:128px;top:680px;width:1664px;display:flex;flex-direction:column;gap:18px">
<p class="pt up d5" style="font-size:34px">RBF kernel with γ = 1: K = exp(−γ · distance²). Same point → 1, far apart → 0.</p>
<p class="pt up d6" style="font-size:34px">The SVM classifies a new point by its <b>similarity to the support vectors</b>.</p>
</div>''', 'A kernel value is a similarity: one for identical points, near zero for far-apart ones.')

# four kernels
kc = [('Linear', 'xᵢ · xⱼ', 'No transform. Nearly separable data, or lots of features like text.', '#f4e4bf'),
      ('Polynomial', '(γ xᵢ·xⱼ + r)ᵈ', 'Curved boundaries of degree d. d = 2 gave our circle.', '#f4e4bf'),
      ('RBF', 'exp(−γ‖xᵢ − xⱼ‖²)', 'The default. Infinite dimensions. Fits almost any shape.', '#ffc83d'),
      ('Sigmoid', 'tanh(γ xᵢ·xⱼ + r)', 'Neural-net flavour. Rarely the best pick.', '#f4e4bf')]
cards = ''.join(f'<div class="card up" style="flex:1;background:{bg};padding:26px;gap:10px;animation-delay:{.3+i*.35:.2f}s"><p class="lead" style="font-size:60px">{n}</p><p style="font-family:\'JetBrains Mono\',monospace;font-size:26px;color:#1d6c98">{f}</p><p style="font-size:30px;font-weight:700">{d}</p></div>' for i, (n, f, d, bg) in enumerate(kc))
slide('four', title('The four kernels you will meet', 'must') + f'<div style="position:absolute;left:128px;top:280px;width:1664px;display:flex;gap:28px">{cards}</div>'
  + '<div style="position:absolute;left:128px;top:740px;width:1664px;display:flex;flex-direction:column;gap:16px"><p class="pt up" style="animation-delay:1.8s;font-size:32px">d = degree · r = constant shift (coef0) · γ = gamma, how far influence reaches.</p><p class="pt up" style="animation-delay:2.2s;font-size:32px">RBF = Radial Basis Function, also called the Gaussian kernel.</p></div>',
  'Start with RBF unless you have a reason not to. Linear is the fast choice for high-dimensional data like text.')

# three kernels real
c1, c2, c3 = D['circ_linear'], D['circ_poly'], D['circ_rbf']
def trio(ps, labels, d0s, arias):
    return '<div style="position:absolute;left:128px;top:270px;width:1664px;display:flex;gap:40px">' + ''.join(
        f'<div style="display:flex;flex-direction:column;gap:6px">{ptitle(a, b, d)}{panel(p, 1.0, d, ar)}</div>' for p, (a, b), d, ar in zip(ps, labels, d0s, arias)) + '</div>'
slide('three', title('Same data, three kernels (real results)', 'must') + trio([c1, c2, c3], [('Linear', f'{c1["train"]}% accuracy'), ('Polynomial, d = 2', f'{c2["train"]}% accuracy'), ('RBF, γ = 1', f'{c3["train"]}% accuracy')], [.2, .8, 1.4],
  ['Linear kernel: a straight boundary that misclassifies many points', 'Polynomial kernel: a circular boundary separating the classes', 'RBF kernel: a rounded boundary separating the classes'])
  + '<p class="note up" style="position:absolute;left:128px;top:790px;width:1664px;font-size:28px;animation-delay:2.6s">Yellow = decision boundary · dashed = margin edges · red tint = region predicted as circles. Trained with scikit-learn on these exact points.</p>',
  'Real scikit-learn fits on the same ring data. Linear fails; polynomial degree 2 and RBF both find the circle.')

# gamma hills
def gx(x): return 30 + (x + 3) * 120
def gy(v): return 360 - v * 300
svs = [-1.6, 0.2, 1.5]
def bump(c, g): return 'M' + ' L'.join(f'{gx(x):.1f} {gy(math.exp(-g*(x-c)**2)):.1f}' for x in [-3 + i*0.03 for i in range(201)])
def hills(g, d0, aria):
    s = f'<svg viewBox="0 0 780 390" width="780" height="390" aria-label="{aria}"><line x1="20" y1="360" x2="760" y2="360" stroke="#a9cddd" stroke-width="3"/>'
    for i, c in enumerate(svs):
        s += f'<path class="growx {t(d0+.3+i*.4)}" d="{bump(c, g)}" fill="none" stroke="{GOLD}" stroke-width="5"/>'
        s += f'<circle class="pop {t(d0+i*.2)}" cx="{gx(c):.0f}" cy="360" r="12" fill="{RED}" stroke="{INK}" stroke-width="3"/>'
    return s + '</svg>'
slide('gamma', title('What γ (gamma) really does', 'must') + f'''
<div style="position:absolute;left:128px;top:270px;width:1664px;display:flex;gap:100px">
<div style="display:flex;flex-direction:column;gap:6px">{ptitle('Small γ = 0.5', 'wide hills: each point influences far away', .2)}{hills(0.5, .3, 'Three wide bell curves over three support vectors')}</div>
<div style="display:flex;flex-direction:column;gap:6px">{ptitle('Big γ = 8', 'narrow spikes: influence only right next to it', 1.4)}{hills(8, 1.5, 'Three narrow spikes over the same three support vectors')}</div>
</div>
<div style="position:absolute;left:128px;top:760px;width:1664px;display:flex;flex-direction:column;gap:14px">
<p class="pt up" style="animation-delay:2.8s;font-size:32px">RBF puts a <b>hill</b> on every support vector; the boundary comes from adding the hills up.</p>
<p class="pt up" style="animation-delay:3.2s;font-size:32px">Wide hills → smooth boundary. Spiky hills → boundary hugs every single point.</p>
</div>''', 'Gamma sets the width of each support vector’s hill of influence.')

# gamma real
g1, g2, g3 = D['moon_g0.05'], D['moon_g1'], D['moon_g50']
slide('gammareal', title('γ in action (real results)', 'must') + trio([g1, g2, g3], [('γ = 0.05 · underfit', f'train {g1["train"]}% · test {g1["test"]}%'), ('γ = 1 · just right', f'train {g2["train"]}% · test {g2["test"]}%'), ('γ = 50 · overfit', f'train {g3["train"]}% · test {g3["test"]}%')], [.2, .8, 1.4],
  ['Small gamma: an almost straight boundary that underfits the moons', 'Medium gamma: a smooth curve that follows the moons', 'Large gamma: a wiggly boundary wrapped around individual points'])
  + '<div style="position:absolute;left:128px;top:780px;width:1664px;display:flex;flex-direction:column;gap:12px"><p class="pt up" style="animation-delay:2.6s;font-size:32px">γ = 50 nails the training data but <b>drops on new data</b>: classic overfitting.</p><p class="pt up" style="animation-delay:3s;font-size:32px">C works alongside γ: big C + big γ = maximum overfit risk. Tune both together.</p></div>',
  'Same moons data, three gamma values. Train and test accuracies are real scikit-learn results.')

# pick
steps = [('1', 'Scale your features', 'StandardScaler. Kernels measure distances.'), ('2', 'Try linear first', 'Many features or text? It may be enough, and it is fast.'),
         ('3', 'Then RBF', 'The default for curvy data.'), ('4', 'Tune C and γ', 'Together, with GridSearchCV and cross-validation.')]
st = ''.join(f'<div class="card up" style="flex:1;padding:26px;gap:10px;animation-delay:{.3+i*.45:.2f}s"><p class="lead" style="font-size:80px;color:#b0322a">{n}</p><p style="font-size:38px;font-weight:900">{tt}</p><p style="font-size:30px;font-weight:700">{d}</p></div>' for i, (n, tt, d) in enumerate(steps))
slide('pick', title('How to pick a kernel') + f'<div style="position:absolute;left:128px;top:290px;width:1664px;display:flex;gap:28px">{st}</div>'
  + '<p class="note up" style="position:absolute;left:128px;top:760px;width:1664px;animation-delay:2.4s">Polynomial is worth a try when you know the relationship is roughly polynomial. Sigmoid: rarely.</p>',
  'A practical recipe: scale, try linear, then RBF, then tune.', 'alt')

# code
code = ('<span style="color:#ff8a7a">from</span> sklearn.pipeline <span style="color:#ff8a7a">import</span> make_pipeline<br>'
        '<span style="color:#ff8a7a">from</span> sklearn.preprocessing <span style="color:#ff8a7a">import</span> StandardScaler<br>'
        '<span style="color:#ff8a7a">from</span> sklearn.svm <span style="color:#ff8a7a">import</span> SVC<br>'
        '<span style="color:#ff8a7a">from</span> sklearn.model_selection <span style="color:#ff8a7a">import</span> GridSearchCV<br><br>'
        'pipe = make_pipeline(StandardScaler(), SVC(kernel=<span style="color:#9be39b">"rbf"</span>))<br>'
        'grid = {<span style="color:#9be39b">"svc__C"</span>: [<span style="color:#ffc83d">0.1, 1, 10, 100</span>],<br>'
        '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:#9be39b">"svc__gamma"</span>: [<span style="color:#ffc83d">0.01, 0.1, 1, 10</span>]}<br>'
        'search = GridSearchCV(pipe, grid, cv=<span style="color:#ffc83d">5</span>).fit(X_train, y_train)<br>'
        'search.best_params_, search.score(X_test, y_test)')
slide('code', title('In code (scikit-learn)', 'must') + f'''
<div class="up d1" style="position:absolute;left:128px;top:270px;width:1664px;background:#021018;border:5px solid #a9cddd;border-radius:22px;padding:30px 40px;box-sizing:border-box">
<p style="margin:0;font-family:'JetBrains Mono',monospace;font-size:30px;line-height:1.5;color:#e9f6fb">{code}</p></div>
<div style="position:absolute;left:128px;top:800px;width:1664px;display:flex;gap:40px">
<p class="pt up d4" style="font-size:32px;flex:1">Other kernels: <b>kernel="poly", degree=3</b> or <b>kernel="linear"</b>.</p>
<p class="pt up d5" style="font-size:32px;flex:1">gamma="scale" (the default) is a sensible start.</p>
</div>''', 'Grid search tries every combination of C and gamma with 5-fold cross-validation and keeps the best.')

# cheat
cheat = [('Why kernels', 'data not linearly separable'), ('Idea', 'map up a dimension, cut straight there'), ('Example', 'z = x² + y² turns rings into layers'),
         ('Trick', 'K(xᵢ, xⱼ) = φ(xᵢ)·φ(xⱼ), never build φ'), ('Works because', 'SVM only needs dot products'), ('Meaning', 'kernel = similarity score'),
         ('Kernels', 'linear · poly · RBF · sigmoid'), ('γ', 'small = smooth · big = wiggly'), ('Tune', 'C and γ together (GridSearchCV)'), ('Must do', 'scale your features')]
ch = ''.join(f'<div class="up" style="animation-delay:{0.2+i*0.12:.2f}s;background:#f4e4bf;color:#2a1d10;border-left:14px solid {RED if i%2==0 else BLUE};border-radius:12px;padding:14px 24px;display:flex;gap:20px;align-items:baseline"><p style="margin:0;font-size:30px;font-weight:900;width:240px;flex:none">{a}</p><p style="margin:0;font-size:30px;font-weight:700">{b}</p></div>' for i, (a, b) in enumerate(cheat))
slide('cheat', title('Cheat sheet: screenshot this') + f'<div style="position:absolute;left:128px;top:270px;width:1664px;display:grid;grid-template-columns:1fr 1fr;gap:18px 36px">{ch}</div>', 'Everything from the deck on one slide.', 'alt')

slide('end', '''<div style="position:absolute;left:128px;top:260px;width:1500px;display:flex;flex-direction:column;gap:40px">
<h1 class="up d1" style="color:#2a1d10">Kernels: unlocked.</h1>
<p class="up d2" style="margin:0;font-size:56px;font-weight:900;color:#2a1d10">No talent montage. Just showing up daily.</p>
<p class="up d3" style="margin:0;font-size:40px;font-weight:700;color:#2a1d10">More animated decks → train.ashu on Instagram</p>
</div>''', 'Thanks for learning along.', 'gold')

css = open('/home/claude/kdeck/project/deck.css').read()
css += '\n.ptitle{margin:0;font-family:Bangers,Impact,sans-serif;font-size:44px;color:#ffc83d;line-height:1}\n.psub{margin:0;font-size:26px;font-weight:800;color:#a9cddd}\n' + '\n'.join(extra_css) + '\n'
open('/home/claude/kdeck/project/deck.css', 'w').write(css)
import os
print(sorted(os.listdir(OUT)), len(css))
