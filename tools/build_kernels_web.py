import json, math
D = json.load(open('/home/claude/kernels_data.json'))
RED, BLUE, GOLD, INK = '#ff5a4e', '#5cc8ff', '#ffc83d', '#2a1d10'
slides = []

def S(html, cls=''): slides.append(f'<section class="slide {cls}">{html}</section>')
def head(t, imp=None):
    b = {'must': '<span class="imp must">Must know</span>', 'good': '<span class="imp good">Good to know</span>'}.get(imp, '')
    return f'<header class="sh"><h2 class="a">{t}</h2>{b}</header>'
def bullets(items, d0=.4, step=.4):
    return '<ul class="pts">' + ''.join(f'<li class="a" style="--d:{d0+i*step:.2f}s">{t}</li>' for i, t in enumerate(items)) + '</ul>'

def panel_svg(p, title=None, sub=None, d=0.0, margins=True, region=True):
    s = f'<svg viewBox="0 0 500 380" class="fig pnl" aria-hidden="true"><rect x="0" y="0" width="500" height="380" rx="14" fill="#0a3a52"/>'
    if region: s += f'<path class="a" style="--d:{d+.6:.2f}s" d="{p["region"]}" fill="{RED}" fill-opacity="0.16"/>'
    for i, pt in enumerate(p['pts']):
        x, y, c = pt
        if c == 1: s += f'<circle class="pop" style="--d:{d+i*0.006:.2f}s" cx="{x}" cy="{y}" r="6" fill="{RED}" stroke="{INK}" stroke-width="1.5"/>'
        else: s += f'<rect class="pop" style="--d:{d+i*0.006:.2f}s" x="{x-5.5}" y="{y-5.5}" width="11" height="11" rx="2" fill="{BLUE}" stroke="{INK}" stroke-width="1.5"/>'
    if margins:
        for m in p['margins']:
            if m: s += f'<path class="a" style="--d:{d+1.4:.2f}s" d="{m}" fill="none" stroke="#e9f6fb" stroke-width="1.6" stroke-dasharray="6 6" opacity="0.6"/>'
    if p['zero']: s += f'<path class="a" style="--d:{d+1.0:.2f}s" d="{p["zero"]}" fill="none" stroke="{GOLD}" stroke-width="4"/>'
    s += '</svg>'
    cap = ''
    if title: cap += f'<b class="ptitle">{title}</b>'
    if sub: cap += f'<span class="psub">{sub}</span>'
    return f'<div class="pwrap a" style="--d:{d:.2f}s">{cap}{s}</div>'

# 1 cover
S(f'''<div class="cover">
 <div class="ctext">
  <span class="kick a">train.ashu · 100 Days of Machine Learning · Deep dive</span>
  <h1 class="a" style="--d:.2s">SVM Kernels</h1>
  <p class="sub a" style="--d:.5s">Bend the data, not the line.</p>
  <span class="imp must a" style="--d:.8s">Must know</span>
 </div>
 <div class="cfig">{panel_svg(D['cover'], d=.3)}</div>
</div>''', 'c-cover')

# 2 problem
lin = D['circ_linear']
pts2 = ''.join((f'<circle class="pop" style="--d:{i*0.008:.2f}s" cx="{x}" cy="{y}" r="7" fill="{RED}" stroke="{INK}" stroke-width="2"/>' if c == 1 else
                f'<rect class="pop" style="--d:{i*0.008:.2f}s" x="{x-6}" y="{y-6}" width="12" height="12" rx="2" fill="{BLUE}" stroke="{INK}" stroke-width="2"/>') for i, (x, y, c) in enumerate(lin['pts']))
tries = [((60, 60), (440, 330)), ((40, 250), (470, 150)), ((250, 10), (260, 370))]
tl = ''.join(f'<line class="draw" pathLength="1" style="--d:{1.2+i*0.9:.1f}s" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#a9cddd" stroke-width="4"/>'
             f'<text class="a lbl red-t big" style="--d:{1.7+i*0.9:.1f}s" x="{(a[0]+b[0])/2+14}" y="{(a[1]+b[1])/2-10}">✗</text>' for i, (a, b) in enumerate(tries))
S(head('The problem: no straight line works', 'must') + f'''
<div class="split">
 <div><svg viewBox="0 0 500 380" class="fig" aria-hidden="true"><rect x="0" y="0" width="500" height="380" rx="14" fill="#0a3a52"/>{pts2}{tl}</svg></div>
 <div>{bullets(["Red circles sit <b>inside</b> a ring of blue squares.", "Any straight line cuts through both classes.", f"A linear SVM on this data: only <mark>{lin['train']}% accuracy</mark>. Barely better than a coin toss.", "This is <b>non-linearly separable</b> data."], 1.0, 0.7)}</div>
</div>''')

# 3 idea
S(head('The idea: go up a dimension', 'must') + '''
<div class="two">
 <div class="card a" style="--d:.4s"><b>Flat view</b><p>Coins of two colours mixed on a table. No straight cut works.</p></div>
 <div class="card a" style="--d:.9s"><b>Lift it</b><p>Toss the coins up: the light ones fly higher. Now a flat sheet slides between them.</p></div>
</div>''' + bullets(["A <b>kernel</b> transforms the data so it becomes <mark>linearly separable</mark> in a higher dimension.", "The transform is just a <b>formula</b>, like adding x² as a new feature.", "Same old SVM, same old straight cut, just in a bigger space."], 1.4, 0.5))

# 4 1D lift
kr = [-1.0, -0.5, 0.0, 0.55, 1.05]; kb = [-3.0, -2.55, -2.1, 2.1, 2.55, 3.0]
def kX(x): return 350 + x*95
def kY(x): return 420 - (x*x)*34
kl = '<svg viewBox="0 0 700 520" class="fig" aria-hidden="true"><line class="axis" x1="40" y1="420" x2="660" y2="420"/><text class="lbl a" x="650" y="460" text-anchor="end">x</text>'
kl += f'<path class="parab kshow" d="M {kX(-3.25)} {kY(-3.25)} Q {kX(0)} {420 + (420-kY(3.25))} {kX(3.25)} {kY(3.25)}"/>'
kl += f'<line class="boundary kshow2" x1="60" y1="{kY(1.6):.0f}" x2="640" y2="{kY(1.6):.0f}"/><text class="lbl gold-t kshow2" x="70" y="{kY(1.6)-14:.0f}">one straight cut!</text>'
for x in kr: kl += f'<circle class="pos klift" cx="{kX(x):.0f}" cy="420" r="12" style="--ty:{kY(x)-420:.0f}px"/>'
for x in kb: kl += f'<rect class="neg klift" x="{kX(x)-11:.0f}" y="409" width="22" height="22" rx="3" style="--ty:{kY(x)-420:.0f}px"/>'
kl += f'<text class="lbl kshow" x="{kX(2.2)}" y="{kY(3.0)-6:.0f}">new feature: x²</text></svg>'
S(head('Warm-up: 1D → 2D with x²', 'must') + f'''
<div class="split"><div>{kl}</div>
<div>{bullets(["On one line: <span class='pos-t'>circles</span> in the middle, <span class='neg-t'>squares</span> on both ends.", "No single cut point separates them.", "Map each x → <b>(x, x²)</b>. The ends shoot up, the middle stays low.", "A flat line now splits them perfectly."], .4, .6)}</div></div>''', 'c-kernel')

# 5 2D -> 3D lift (isometric)
raw = D['circ_raw']
def iso(x, y, z=0.0, s=120, cx=350, cy=300, k=150):
    return cx + (x - y) * s * 0.866, cy + (x + y) * s * 0.5 - z * k
base = [iso(-1.4, -1.4), iso(1.4, -1.4), iso(1.4, 1.4), iso(-1.4, 1.4)]
cut = 0.5
plane = [iso(-1.4, -1.4, cut), iso(1.4, -1.4, cut), iso(1.4, 1.4, cut), iso(-1.4, 1.4, cut)]
poly = lambda P: ' '.join(f'{a:.0f},{b:.0f}' for a, b in P)
lz = '<svg viewBox="0 0 700 560" class="fig" aria-hidden="true">'
lz += f'<polygon points="{poly(base)}" fill="#0a3a52" stroke="#a9cddd" stroke-width="2"/>'
ax0 = iso(0, 0); lz += f'<line x1="{ax0[0]:.0f}" y1="{ax0[1]:.0f}" x2="{ax0[0]:.0f}" y2="{ax0[1]-240:.0f}" stroke="#a9cddd" stroke-width="2" stroke-dasharray="6 6" class="kshow"/>'
lz += f'<text class="lbl kshow" x="{ax0[0]+10:.0f}" y="{ax0[1]-245:.0f}">z = x² + y²</text>'
order = sorted(raw, key=lambda r: r[0] + r[1])  # paint back to front
back = [r for r in order if r[2] == 0 and r[0] + r[1] < 0]
front = [r for r in order if not (r[2] == 0 and r[0] + r[1] < 0)]
def dot(r):
    x, y, c = r; z = x*x + y*y; X, Y = iso(x, y); _, Yz = iso(x, y, z)
    if c == 1: return f'<circle class="pos klift" cx="{X:.0f}" cy="{Y:.0f}" r="8" style="--ty:{Yz-Y:.0f}px"/>'
    return f'<rect class="neg klift" x="{X-7:.0f}" y="{Y-7:.0f}" width="14" height="14" rx="2" style="--ty:{Yz-Y:.0f}px"/>'
lz += ''.join(dot(r) for r in back)
lz += f'<polygon class="kshow2" points="{poly(plane)}" fill="{GOLD}" fill-opacity="0.35" stroke="{GOLD}" stroke-width="3"/>'
lz += ''.join(dot(r) for r in front if r[2] == 1) + ''.join(dot(r) for r in front if r[2] == 0)
lz += f'<text class="lbl gold-t kshow2" x="{plane[1][0]-10:.0f}" y="{plane[1][1]-12:.0f}" text-anchor="end">flat plane z = 0.5</text></svg>'
S(head('The real trick: 2D → 3D', 'must') + f'''
<div class="split"><div>{lz}</div>
<div>{bullets(["Start with the ring data, lying flat.", "Add a third feature: <b>z = x² + y²</b> (squared distance from the centre).", "Inner circles have small z → stay low. Outer squares have big z → rise high.", "Now a <mark>flat plane</mark> slides between them. Linearly separable!"], .4, .6)}</div></div>''', 'c-kernel')

# 6 back to 2D
r0 = math.sqrt(cut)
cp = D['circ_poly']
S(head('Back in 2D, the flat cut is a circle', 'must') + f'''
<div class="split"><div>{panel_svg(cp, 'What the SVM learned', f'polynomial kernel, degree 2 · {cp["train"]}% accuracy', .2)}</div>
<div>{bullets(["The plane z = 0.5 means x² + y² = 0.5.", "Drop it back to the flat view: that's a <b>circle</b> of radius √0.5 ≈ 0.71.", "<b>Straight in the high dimension = curved in the original.</b>", "That's how a <i>linear</i> classifier draws curvy boundaries."], 1.2, .6)}</div></div>''')

# 7 cost explosion
bars = [('2 features, degree 2', 6, '6'), ('100 features, degree 2', 5151, '5,151'), ('100 features, degree 3', 176851, '176,851'), ('RBF kernel', None, '∞ (infinite!)')]
bh = ''
for i, (lab, n, txt) in enumerate(bars):
    w = 100 if n is None else max(3, math.log10(n) / math.log10(176851) * 88)
    bh += f'<div class="brow a" style="--d:{.4+i*.5:.1f}s"><span class="blab">{lab}</span><div class="btrack"><div class="bfill{" inf" if n is None else ""}" style="width:{w:.0f}%"></div></div><b class="bval">{txt}</b></div>'
S(head('The catch: the new space gets HUGE', 'must') + f'<div class="bars">{bh}</div>' + bullets(["Count of new features if you build every polynomial term by hand.", "Computing and storing all of them = slow and memory-hungry.", "So how does SVM afford <b>infinite</b> dimensions? Next slide."], 2.6, .5) + '<p class="note a" style="--d:4s">Counts = number of polynomial terms up to that degree, including the constant.</p>')

# 8 dot products
S(head('SVM only needs dot products', 'must') + '''
<div class="eqs">
 <div class="dstep a" style="--d:.3s"><span>Training (the dual form) only uses pairs of points as</span><div class="eq sm">xᵢ · xⱼ</div></div>
 <div class="dstep a" style="--d:.9s"><span>Prediction for a new point x</span><div class="eq sm">f(x) = Σ αᵢ yᵢ (xᵢ · x) + b</div></div>
</div>''' + bullets(["αᵢ is non-zero only for <b>support vectors</b>, so the sum is short.", "SVM never needs the points themselves, only <mark>how they pair up</mark> (dot products).", "If we can get the dot product in the big space directly, we never have to build the big space."], 1.6, .6))

# 9 worked example
S(head('The kernel trick, with real numbers', 'must') + '''
<div class="two">
 <div class="card a" style="--d:.3s"><b class="small-b">Long way</b>
  <p class="mono">φ(x) = (x₁², √2·x₁x₂, x₂²)</p>
  <p class="mono">a = (1, 2) → φ(a) = (1, 2.83, 4)</p>
  <p class="mono">b = (3, 4) → φ(b) = (9, 16.97, 16)</p>
  <p class="mono">φ(a)·φ(b) = 9 + 48 + 64 = <b>121</b></p>
  <span>build 3D vectors, then multiply</span></div>
 <div class="card a" style="--d:1.2s;background:#ffc83d"><b class="small-b">Kernel way</b>
  <p class="mono">K(a, b) = (a · b)²</p>
  <p class="mono">a · b = 1·3 + 2·4 = 11</p>
  <p class="mono">11² = <b>121</b></p>
  <p class="mono">&nbsp;</p>
  <span>stay in 2D, one tiny calculation</span></div>
</div>
<div class="box a" style="--d:2.2s">K(xᵢ, xⱼ) = φ(xᵢ) · φ(xⱼ)</div>
<p class="note a" style="--d:2.6s">Same answer, without ever building φ. Swap every xᵢ · xⱼ in SVM for K(xᵢ, xⱼ): that swap is the <b>kernel trick</b>.</p>''')

# 10 similarity
S(head('A kernel = a similarity score', 'must') + '''
<div class="two">
 <div class="card a" style="--d:.3s"><b class="small-b">Close points</b><p class="mono">distance = 0.5</p><p class="mono">K = e^(−0.5²) = <b>0.78</b></p><span>very similar</span></div>
 <div class="card a" style="--d:.8s"><b class="small-b">Far points</b><p class="mono">distance = 2</p><p class="mono">K = e^(−2²) = <b>0.02</b></p><span>basically strangers</span></div>
</div>''' + bullets(["RBF kernel with γ = 1: K = exp(−γ · distance²).", "Same point → K = 1. Far apart → K → 0.", "The SVM decides a new point's class from its <mark>similarity to the support vectors</mark>."], 1.3, .5))

# 11 four kernels
S(head('The four kernels you will meet', 'must') + '''
<div class="kt">
 <div class="a" style="--d:.3s"><b>Linear</b><span>xᵢ · xⱼ</span><p>No transform. Data already nearly separable, or lots of features (text).</p></div>
 <div class="a" style="--d:.6s"><b>Polynomial</b><span>(γ xᵢ · xⱼ + r)ᵈ</span><p>Curved boundaries of degree d. d = 2 gave our circle.</p></div>
 <div class="a star" style="--d:.9s"><b>RBF ⭐</b><span>exp(−γ‖xᵢ − xⱼ‖²)</span><p>Default go-to. Infinite dimensions. Fits almost any shape.</p></div>
 <div class="a" style="--d:1.2s"><b>Sigmoid</b><span>tanh(γ xᵢ · xⱼ + r)</span><p>Neural-net flavour. Rarely the best pick.</p></div>
</div>''' + bullets(["d = degree, r = constant shift (coef0), γ = gamma (how far influence reaches).", "RBF = Radial Basis Function, also called the Gaussian kernel."], 1.6, .5))

# 12 same data three kernels
c1, c2, c3 = D['circ_linear'], D['circ_poly'], D['circ_rbf']
S(head('Three kernels, same data', 'must') + f'''
<div class="three">
{panel_svg(c1, 'Linear', f'{c1["train"]}% accuracy', .2)}
{panel_svg(c2, 'Polynomial, d = 2', f'{c2["train"]}% accuracy', .7)}
{panel_svg(c3, 'RBF, γ = 1', f'{c3["train"]}% accuracy', 1.2)}
</div>
<p class="note a" style="--d:2.4s">Yellow = decision boundary · dashed = margin edges · red tint = region predicted as circles. Trained with scikit-learn on these exact points.</p>''')

# 13 RBF hills
def gx(x): return 60 + (x + 3) * 96
def gy(v): return 400 - v * 300
svs = [-1.6, 0.2, 1.5]
def bump(c, g):
    return 'M' + ' L'.join(f'{gx(x):.1f} {gy(math.exp(-g*(x-c)**2)):.1f}' for x in [ -3 + i*0.03 for i in range(201)])
def hills(g, d0):
    s = f'<svg viewBox="0 0 700 440" class="fig" aria-hidden="true"><line class="axis" x1="40" y1="400" x2="660" y2="400"/>'
    for i, c in enumerate(svs):
        s += f'<path class="draw" pathLength="1" style="--d:{d0+.3+i*.4:.1f}s" d="{bump(c, g)}" fill="none" stroke="{GOLD}" stroke-width="5"/>'
        s += f'<circle class="pop" style="--d:{d0+i*.2:.1f}s" cx="{gx(c):.0f}" cy="400" r="11" fill="{RED}" stroke="{INK}" stroke-width="3"/>'
    return s + '</svg>'
S(head('What γ (gamma) really does', 'must') + f'''
<div class="three two-up">
 <div class="pwrap a" style="--d:.2s"><b class="ptitle">Small γ = 0.5</b><span class="psub">wide hills: each point influences far away</span>{hills(0.5, .3)}</div>
 <div class="pwrap a" style="--d:1.4s"><b class="ptitle">Big γ = 8</b><span class="psub">narrow spikes: influence only right next to it</span>{hills(8, 1.5)}</div>
</div>
{bullets(["RBF puts a <b>hill</b> on every support vector. The boundary comes from adding the hills up.", "Wide hills → smooth, simple boundary. Spiky hills → boundary hugs every single point."], 2.8, .5)}''')

# 14 gamma in action
g1, g2, g3 = D['moon_g0.05'], D['moon_g1'], D['moon_g50']
S(head('γ in action (real results)', 'must') + f'''
<div class="three">
{panel_svg(g1, 'γ = 0.05 · underfit', f'train {g1["train"]}% · test {g1["test"]}%', .2)}
{panel_svg(g2, 'γ = 1 · just right', f'train {g2["train"]}% · test {g2["test"]}%', .7)}
{panel_svg(g3, 'γ = 50 · overfit', f'train {g3["train"]}% · test {g3["test"]}%', 1.2)}
</div>
{bullets(["γ = 50 nails the training data but <mark>drops on new data</mark>: classic overfitting.", "C works alongside γ: big C + big γ = maximum overfit risk. Tune both together."], 2.4, .5)}''')

# 15 how to choose
steps = [('1', 'Scale your features', 'StandardScaler. Kernels measure distances.'), ('2', 'Try linear first', 'Many features or text? It may already be enough, and it\'s fast.'),
         ('3', 'Then RBF', 'The default for curvy data.'), ('4', 'Tune C and γ together', 'GridSearchCV with cross-validation.')]
fl = ''.join(f'<div class="step a" style="--d:{.3+i*.45:.2f}s"><i>{n}</i><b>{t}</b><span>{d}</span></div>' for i, (n, t, d) in enumerate(steps))
S(head('How to pick a kernel') + f'<div class="flow">{fl}</div>' + '<p class="note a" style="--d:2.4s">Polynomial is worth a try when you know the relationship is roughly polynomial. Sigmoid: rarely.</p>')

# 16 code
S(head('In code (scikit-learn)', 'must') + '''
<pre class="code a" style="--d:.3s"><code><span class="k">from</span> sklearn.pipeline <span class="k">import</span> make_pipeline
<span class="k">from</span> sklearn.preprocessing <span class="k">import</span> StandardScaler
<span class="k">from</span> sklearn.svm <span class="k">import</span> SVC
<span class="k">from</span> sklearn.model_selection <span class="k">import</span> GridSearchCV

pipe = make_pipeline(StandardScaler(), SVC(kernel=<span class="s">"rbf"</span>))
grid = {<span class="s">"svc__C"</span>: [<span class="n">0.1</span>, <span class="n">1</span>, <span class="n">10</span>, <span class="n">100</span>],
        <span class="s">"svc__gamma"</span>: [<span class="n">0.01</span>, <span class="n">0.1</span>, <span class="n">1</span>, <span class="n">10</span>]}
search = GridSearchCV(pipe, grid, cv=<span class="n">5</span>).fit(X_train, y_train)
search.best_params_, search.score(X_test, y_test)</code></pre>''' + bullets(["Other kernels: <b>kernel=\"poly\", degree=3</b> or <b>kernel=\"linear\"</b>.", "gamma=\"scale\" (the default) is a sensible starting point."], .9, .5), 'c-code')

# 17 cheat sheet
S(head('Cheat sheet: screenshot this') + '''
<div class="cheat">
 <div class="a" style="--d:.2s"><b>Why kernels</b>data not linearly separable</div>
 <div class="a" style="--d:.35s"><b>Idea</b>map to a higher dimension, cut straight there</div>
 <div class="a" style="--d:.5s"><b>Example</b>z = x² + y² turns rings into layers</div>
 <div class="a" style="--d:.65s"><b>Trick</b>K(xᵢ, xⱼ) = φ(xᵢ)·φ(xⱼ), never build φ</div>
 <div class="a" style="--d:.8s"><b>Works because</b>SVM only needs dot products</div>
 <div class="a" style="--d:.95s"><b>Meaning</b>kernel = similarity score</div>
 <div class="a" style="--d:1.1s"><b>Kernels</b>linear · poly · RBF ⭐ · sigmoid</div>
 <div class="a" style="--d:1.25s"><b>γ</b>small = smooth · big = wiggly</div>
 <div class="a" style="--d:1.4s"><b>Tune</b>C and γ together (GridSearchCV)</div>
 <div class="a" style="--d:1.55s"><b>Must do</b>scale your features</div>
</div>''', 'c-cheat')

# 18 end
S('''<div class="end">
 <h1 class="a">Kernels: unlocked.</h1>
 <p class="sub a" style="--d:.4s">No talent montage. Just showing up daily.</p>
 <p class="a" style="--d:.8s">More decks → <b>train.ashu</b> on Instagram</p>
 <a class="btn a" style="--d:1.1s" href="../../">← Back to the Slide Log</a>
 <a class="btn a" style="--d:1.3s;background:#ffc83d;color:#2a1d10" href="https://buymeacoffee.com/ashu18" target="_blank" rel="noopener">☕ Buy me a coffee</a>
</div>''', 'c-end')

extra_css = '''
.pwrap{display:flex;flex-direction:column;gap:6px;min-width:0}
.ptitle{font-family:Bangers,Impact,sans-serif;font-weight:400;font-size:40px;color:var(--gold);line-height:1}
.psub{font-size:24px;font-weight:800;color:var(--mute)}
.pnl{max-height:none}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:30px;align-items:start}
.three.two-up{grid-template-columns:1fr 1fr}
.two-up .fig{max-height:300px}
.three .pnl{max-height:330px}
.c-code .code{font-size:28px;padding:22px 34px}
.mono{font-size:28px!important}
.c-cover .pwrap{max-width:700px}
.small-b{font-size:56px!important}
.mono{font-family:"JetBrains Mono",monospace!important;font-size:30px!important;line-height:1.4!important}
.card .mono b{color:#b0322a;font-size:34px}
.bars{display:flex;flex-direction:column;gap:18px}
.brow{display:grid;grid-template-columns:420px 1fr 260px;gap:20px;align-items:center;font-size:32px;font-weight:800}
.btrack{height:44px;background:#0a3a52;border-radius:10px;overflow:hidden}
.bfill{height:100%;background:var(--gold);border-radius:10px}
.bfill.inf{background:repeating-linear-gradient(90deg,var(--red) 0 30px,#ff8a7a 30px 60px)}
.bval{font-family:Bangers,Impact,sans-serif;font-weight:400;font-size:44px;color:var(--gold)}
.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:24px}
.step{background:var(--paper);color:var(--ink);border:4px solid var(--ink);border-radius:18px;padding:24px;display:flex;flex-direction:column;gap:10px;box-shadow:6px 6px 0 rgba(0,0,0,.5)}
.step i{font-style:normal;font-family:Bangers,Impact,sans-serif;font-size:64px;color:#b0322a;line-height:1}
.step b{font-size:36px;color:var(--ink)}
.step span{font-size:28px;font-weight:700}
'''
tpl = open('/home/claude/trainashu-slides/tools/svm_template.html').read()
tpl = tpl.replace('<title>Support Vector Machines · train.ashu</title>', '<title>SVM Kernels · train.ashu</title>')
tpl = tpl.replace('content="An animated, beginner-friendly deck on Support Vector Machines: margin, support vectors, hard and soft margin, C, hinge loss, kernels, SVR and code."',
                  'content="An animated, beginner-friendly deck on SVM kernels: lifting data to higher dimensions, the kernel trick, linear, polynomial, RBF and sigmoid kernels, and gamma, with real decision boundaries."')
tpl = tpl.replace('SVM-train.ashu.pdf', 'SVM-Kernels-train.ashu.pdf')
tpl = tpl.replace('</style>', extra_css + '</style>', 1)
import os
os.makedirs('/home/claude/trainashu-slides/decks/svm-kernels', exist_ok=True)
html = tpl.replace('%%SLIDES%%', '\n'.join(slides)).replace('%%COUNT%%', str(len(slides)))
open('/home/claude/trainashu-slides/decks/svm-kernels/index.html', 'w').write(html)
print('slides', len(slides), 'bytes', len(html))
