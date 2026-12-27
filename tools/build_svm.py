import math, json

M = 55  # half road width in scene units
POS = [(-200,-140),(-120,-95),(-40,-170),(40,-110),(130,-150),(205,-95),(-175,-75),(95,-55)]   # +1 class (above road)
NEG = [(-190,120),(-100,85),(-20,150),(60,100),(150,130),(210,80),(-60,55),(170,55)]          # -1 class (below road)
SV = [(95,-55),(-60,55),(170,55)]
ROT = -18

def pt(x, y, cls, extra='', d=0.0):
    style = f' style="--d:{d:.2f}s"'
    if cls > 0:
        return f'<circle class="pop pos {extra}" cx="{x}" cy="{y}" r="12"{style}/>'
    return f'<rect class="pop neg {extra}" x="{x-11}" y="{y-11}" width="22" height="22" rx="3"{style}/>'

def label(x, y, txt, cls='lbl', d=0.0, anchor='middle'):
    # counter-rotate so text stays upright inside the rotated frame
    return f'<text class="a {cls}" style="--d:{d:.2f}s" text-anchor="{anchor}" transform="translate({x},{y}) rotate({-ROT})">{txt}</text>'

def frame(inner, vb="0 0 700 520", cx=350, cy=260, extra_outside=''):
    return (f'<svg viewBox="{vb}" class="fig" aria-hidden="true">'
            f'<g transform="translate({cx},{cy}) rotate({ROT})">{inner}</g>{extra_outside}</svg>')

def points(dim_non_sv=False, ring=False, base_d=0.1, step=0.04, skip=()):
    out = []
    i = 0
    for (x, y) in POS:
        if (x, y) in skip: continue
        ex = 'dim' if dim_non_sv and (x, y) not in SV else ''
        out.append(pt(x, y, 1, ex, base_d + i*step)); i += 1
    for (x, y) in NEG:
        if (x, y) in skip: continue
        ex = 'dim' if dim_non_sv and (x, y) not in SV else ''
        out.append(pt(x, y, -1, ex, base_d + i*step)); i += 1
    if ring:
        for (x, y) in SV:
            out.append(f'<circle class="ring" cx="{x}" cy="{y}" r="22"/>')
    return ''.join(out)

def road(d=0.6, lines=True, band=True, m=M, labels=False):
    s = ''
    if band:
        s += f'<rect class="band grow" x="-320" y="{-m}" width="640" height="{2*m}" style="--d:{d:.2f}s"/>'
    if lines:
        s += f'<line class="edge pos-edge draw" pathLength="1" x1="-320" y1="{-m}" x2="320" y2="{-m}" style="--d:{d+0.5:.2f}s"/>'
        s += f'<line class="edge neg-edge draw" pathLength="1" x1="-320" y1="{m}" x2="320" y2="{m}" style="--d:{d+0.5:.2f}s"/>'
    s += f'<line class="boundary draw" pathLength="1" x1="-320" y1="0" x2="320" y2="0" style="--d:{d+0.2:.2f}s"/>'
    if labels:
        s += label(-290, -m-12, '+1', 'lbl big pos-t', d+1.0)
        s += label(-290, -12, '0', 'lbl big gold-t', d+1.2)
        s += label(-290, m+44, '−1', 'lbl big neg-t', d+1.4)
    return s

def legend():
    return ('<div class="legend a" style="--d:.2s"><span><i class="dot pos"></i>class +1</span>'
            '<span><i class="sq neg"></i>class −1</span></div>')

# ---------- candidate lines that separate the data ----------
def separates(a_deg, off):
    t = math.tan(math.radians(a_deg))
    return all(y < t*x+off for x, y in POS) and all(y > t*x+off for x, y in NEG)
cands = [c for c in [(10,-10),(-12,-5),(4,20),(-6,-20),(14,0)] if separates(*c)]
assert len(cands) >= 3, cands
cands = cands[:3]
def cand_lines():
    s = ''
    for i, (a, off) in enumerate(cands):
        t = math.tan(math.radians(a))
        s += (f'<line class="cand draw" pathLength="1" x1="-320" y1="{-320*t+off:.1f}" x2="320" y2="{320*t+off:.1f}" '
              f'style="--d:{0.9+i*0.7:.2f}s"/>')
    return s

slides = []
def S(html, cls=''):
    slides.append(f'<section class="slide {cls}">{html}</section>')

def head(title, imp=None, kicker=None):
    b = ''
    if imp == 'must': b = '<span class="imp must">Must know</span>'
    if imp == 'good': b = '<span class="imp good">Good to know</span>'
    k = f'<span class="kick">{kicker}</span>' if kicker else ''
    return f'<header class="sh">{k}<h2 class="a">{title}</h2>{b}</header>'

def bullets(items, d0=0.4, step=0.35):
    return '<ul class="pts">' + ''.join(f'<li class="a" style="--d:{d0+i*step:.2f}s">{t}</li>' for i, t in enumerate(items)) + '</ul>'

# 1 cover
S(f'''<div class="cover">
 <div class="ctext">
  <span class="kick a">train.ashu · 100 Days of Machine Learning · Deep dive</span>
  <h1 class="a" style="--d:.2s">Support Vector Machines</h1>
  <p class="sub a" style="--d:.5s">The widest road wins.</p>
  <span class="imp must a" style="--d:.8s">Must know</span>
 </div>
 <div class="cfig">{frame(points(ring=True, base_d=.3) + road(d=1.2))}</div>
</div>''', 'c-cover')

# 2 what can it do
S(head('What can SVM do?', 'must') + '''
<div class="two">
 <div class="card a" style="--d:.4s"><b>SVC</b><span>Support Vector <em>Classifier</em></span><svg viewBox="0 0 400 200" class="ic"><rect x="0" y="80" width="400" height="44" fill="rgba(255,200,61,.45)" transform="rotate(-12 200 100)"/><line x1="0" y1="102" x2="400" y2="102" stroke="#2a1d10" stroke-width="5" transform="rotate(-12 200 100)"/><circle class="pop pos" cx="60" cy="60" r="11" style="--d:0.6s"/><circle class="pop pos" cx="130" cy="40" r="11" style="--d:0.65s"/><circle class="pop pos" cx="200" cy="30" r="11" style="--d:0.7s"/><circle class="pop pos" cx="300" cy="20" r="11" style="--d:0.75s"/><circle class="pop pos" cx="90" cy="95" r="11" style="--d:0.8s"/><rect class="pop neg" x="90" y="160" width="20" height="20" rx="3" style="--d:0.9s"/><rect class="pop neg" x="180" y="150" width="20" height="20" rx="3" style="--d:0.9500000000000001s"/><rect class="pop neg" x="270" y="140" width="20" height="20" rx="3" style="--d:1.0s"/><rect class="pop neg" x="340" y="110" width="20" height="20" rx="3" style="--d:1.05s"/><rect class="pop neg" x="220" y="175" width="20" height="20" rx="3" style="--d:1.1s"/></svg><p>Sorts points into classes.<br>Spam or not? Pass or fail?</p></div>
 <div class="card a" style="--d:.8s"><b>SVR</b><span>Support Vector <em>Regressor</em></span><svg viewBox="0 0 400 200" class="ic"><polygon points="0,190 400,70 400,20 0,140" fill="rgba(255,200,61,.45)"/><line x1="0" y1="165" x2="400" y2="45" stroke="#2a1d10" stroke-width="5"/><circle class="pop pos" cx="30" cy="164.0" r="11" style="--d:0.9s"/><circle class="pop pos" cx="90" cy="126.0" r="11" style="--d:0.9500000000000001s"/><circle class="pop pos" cx="150" cy="130.0" r="11" style="--d:1.0s"/><circle class="pop pos" cx="210" cy="96.0" r="11" style="--d:1.05s"/><circle class="pop pos" cx="270" cy="98.0" r="11" style="--d:1.1s"/><circle class="pop pos" cx="330" cy="56.0" r="11" style="--d:1.15s"/><circle class="pop pos" cx="380" cy="56.0" r="11" style="--d:1.2000000000000002s"/></svg><p>Predicts a number.<br>House price? Temperature?</p></div>
</div>
<p class="note a" style="--d:1.2s">This deck: mostly SVC (binary classification). SVR shows up near the end.</p>''')

# 3 problem
S(head('The problem: many lines work') + f'''
<div class="split">
 <div>{frame(points() + cand_lines())}</div>
 <div>{bullets(["All these lines separate the two classes.", "Zero training errors for each one.", "So… <mark>which line is the best?</mark>"], 1.0, 0.8)}</div>
</div>''')

# 4 idea: widest road
S(head('The idea: build the widest road', 'must') + f'''
<div class="split">
 <div>{frame(points() + road(d=.6))}</div>
 <div>{bullets(["Draw a <mark>road</mark> between the classes, not just a line.", "Road width = <b>margin</b>.", "Widen it until it touches points on both sides.", "Wider road → more room for new points → <b>better generalisation</b>."], 1.2, 0.5)}</div>
</div>''')

# 5 support vectors
S(head('Support vectors: the only points that matter', 'must') + f'''
<div class="split">
 <div>{frame(points(dim_non_sv=True, ring=True) + road(d=.2))}</div>
 <div>{bullets(["Points sitting <mark>on the road's edges</mark> = support vectors.", "They <b>support</b> (hold up) the road.", "Delete any other point → road doesn't move.", "Move a support vector → the whole road shifts."], 1.0, 0.5)}</div>
</div>''')

# 6 line equation
eq = ['y = mx + c', 'ax + by + c = 0', 'w₁x₁ + w₂x₂ + b = 0', 'wᵀx + b = 0']
S(head('One line, four outfits') + '<div class="eqs">' + ''.join(
    f'<div class="eq a" style="--d:{0.4+i*0.6:.1f}s">{e}</div>' + (f'<div class="arrow a" style="--d:{0.7+i*0.6:.1f}s">↓</div>' if i < 3 else '')
    for i, e in enumerate(eq)) + '''</div>
<p class="note a" style="--d:2.6s"><b>w</b> = weights (direction of the line's normal) · <b>b</b> = bias (shift).<br>Last form works in any dimension: line (2D) → plane (3D) → <mark>hyperplane</mark> (nD).</p>''', 'c-eq')

# 7 which side (3x+2y+4=0)
def mx(x): return 60 + (x+6)*55          # x in [-6,5]
def my(y): return 260 - y*42             # y in [-5,5]
x1, x2 = -6, 5
side_svg = f'''<svg viewBox="0 0 700 520" class="fig" aria-hidden="true">
 <defs><clipPath id="cl"><rect x="40" y="30" width="640" height="460"/></clipPath></defs>
 <line class="axis" x1="{mx(-6)}" y1="{my(0)}" x2="{mx(5)}" y2="{my(0)}"/><line class="axis" x1="{mx(0)}" y1="{my(5.3)}" x2="{mx(0)}" y2="{my(-5.3)}"/>
 <g clip-path="url(#cl)">
  <polygon class="half pos-half a" style="--d:1.6s" points="{mx(x1)},{my((-3*x1-4)/2)} {mx(x2)},{my((-3*x2-4)/2)} {mx(x2)},{my(6)} {mx(x1)},{my(6)}"/>
  <polygon class="half neg-half a" style="--d:1.6s" points="{mx(x1)},{my((-3*x1-4)/2)} {mx(x2)},{my((-3*x2-4)/2)} {mx(x2)},{my(-6)} {mx(x1)},{my(-6)}"/>
  <line class="boundary draw" pathLength="1" x1="{mx(x1)}" y1="{my((-3*x1-4)/2)}" x2="{mx(x2)}" y2="{my((-3*x2-4)/2)}" style="--d:.4s"/>
 </g>
 <text class="lbl gold-t a" style="--d:.9s" x="{mx(0.4)}" y="{my(4.2)}">3x + 2y + 4 = 0</text>
 <rect class="pop neg" x="{mx(-4)-11}" y="{my(0)-11}" width="22" height="22" rx="3" style="--d:1.1s"/>
 <text class="lbl neg-t a" style="--d:1.2s" x="{mx(-4)}" y="{my(0)+44}" text-anchor="middle">(−4, 0)</text>
 <circle class="pop pos" cx="{mx(0)}" cy="{my(0)}" r="12" style="--d:1.3s"/>
 <text class="lbl pos-t a" style="--d:1.4s" x="{mx(0)+18}" y="{my(0)-18}">(0, 0)</text>
</svg>'''
S(head('Which side is a point on?', 'must') + f'''
<div class="split">
 <div>{side_svg}</div>
 <div class="calc">
  <p class="a" style="--d:.6s">Plug the point into the line's equation and check the <b>sign</b>.</p>
  <div class="eq sm a neg-t" style="--d:1.8s">(−4, 0) → 3(−4) + 0 + 4 = <b>−8</b><br><span>negative side</span></div>
  <div class="eq sm a pos-t" style="--d:2.4s">(0, 0) → 0 + 0 + 4 = <b>+4</b><br><span>positive side</span></div>
  <p class="a" style="--d:3s">Same trick in SVM: sign of <mark>wᵀx + b</mark> decides the class.</p>
 </div>
</div>''')

# 8 three lines
S(head('Three parallel lines', 'must') + f'''
<div class="split">
 <div>{frame(points(ring=True) + road(d=.3, labels=True))}</div>
 <div>{bullets(["<span class='gold-t'>wᵀx + b = 0</span> → the decision boundary (middle line).", "<span class='pos-t'>wᵀx + b = +1</span> → edge touching +1 support vectors.", "<span class='neg-t'>wᵀx + b = −1</span> → edge touching −1 support vectors.", "Why ±1? Any number works; we scale w and b so it's 1. Keeps the math clean."], 1.6, 0.6)}</div>
</div>''')

# 9 derivation
steps = [
 ('Point x₁ on the + edge:', 'wᵀx₁ + b = +1'),
 ('Point x₂ on the − edge:', 'wᵀx₂ + b = −1'),
 ('Subtract (b cancels):', 'wᵀ(x₁ − x₂) = 2'),
 ('Divide both sides by ‖w‖:', '(wᵀ/‖w‖)(x₁ − x₂) = 2/‖w‖'),
]
der = ''.join(f'<div class="dstep a" style="--d:{0.4+i*0.8:.1f}s"><span>{a}</span><div class="eq sm">{b}</div></div>' for i, (a, b) in enumerate(steps))
mvec = f'''<svg viewBox="0 0 700 520" class="fig" aria-hidden="true"><g transform="translate(350,260) rotate({ROT})">
 {road(d=.2, band=True)}
 <circle class="pop pos" cx="40" cy="{-M}" r="12" style="--d:.5s"/><circle class="pop neg" cx="-120" cy="{M}" r="12" style="--d:.5s"/>
 <line class="vec draw" pathLength="1" x1="-120" y1="{M}" x2="40" y2="{-M}" style="--d:2.4s"/>
 <line class="width draw" pathLength="1" x1="140" y1="{M}" x2="140" y2="{-M}" style="--d:3.4s"/>
 {label(40, -M-26, 'x₁', 'lbl pos-t', .6)}{label(-120, M+44, 'x₂', 'lbl neg-t', .6)}
 {label(150, -M-34, '2/‖w‖', 'lbl gold-t big', 3.8)}
</g></svg>'''
S(head('How wide is the road?', 'must') + f'''
<div class="split">
 <div>{mvec}</div>
 <div>{der}<p class="note a" style="--d:3.6s">w/‖w‖ = unit arrow ⟂ to the road, so the left side is the road's width:</p>
 <div class="box a" style="--d:4.2s">margin = 2 / ‖w‖</div></div>
</div>''')

# 10 goal
S(head('The goal in one line', 'must') + '''
<div class="eqs">
 <div class="eq a" style="--d:.4s">maximise<sub>(w, b)</sub> &nbsp;2 / ‖w‖</div>
 <div class="arrow a" style="--d:.9s">⇕ same thing</div>
 <div class="eq a" style="--d:1.3s">minimise<sub>(w, b)</sub> &nbsp;‖w‖ / 2</div>
</div>
<div class="knob a" style="--d:1.8s"><span>‖w‖ shrinks</span><div class="mini"><div class="mband"></div></div><span>road grows</span></div>
<p class="note a" style="--d:2.2s">Libraries actually minimise ‖w‖²/2: same answer, but smooth and easy to differentiate.</p>''')

# 11 constraint
S(head('The rule every point must obey', 'must') + '''
<div class="two">
 <div class="card pos-card a" style="--d:.4s"><b>yᵢ = +1</b><p>wᵀxᵢ + b ≥ +1</p><span>stay above the + edge</span></div>
 <div class="card neg-card a" style="--d:.8s"><b>yᵢ = −1</b><p>wᵀxᵢ + b ≤ −1</p><span>stay below the − edge</span></div>
</div>
<div class="arrow a" style="--d:1.3s">multiply by the label → one rule for both teams</div>
<div class="box a" style="--d:1.7s">yᵢ (wᵀxᵢ + b) ≥ 1 &nbsp;for every point</div>
<p class="note a" style="--d:2.3s">Check: yᵢ = −1, wᵀxᵢ + b = −3 → (−1)(−3) = 3 ≥ 1 ✓</p>''')

# 12 hard margin + outlier
S(head('Hard margin: zero mistakes allowed') + f'''
<div class="split">
 <div>{frame(points() + road(d=.2) + '<circle class="pos outlier" cx="10" cy="95" r="12"/>' + label(10, 150, 'one rebel point', 'lbl red-t', 1.6) + '<line class="xmark a" style="--d:2.4s" x1="-60" y1="-70" x2="80" y2="70"/><line class="xmark a" style="--d:2.4s" x1="80" y1="-70" x2="-60" y2="70"/>')}</div>
 <div>
  <div class="eq sm a" style="--d:.4s">min ‖w‖/2<br>such that yᵢ(wᵀxᵢ + b) ≥ 1</div>
  {bullets(["Every point must be outside the road, on its correct side.", "Works only if data is perfectly separable.", "One outlier → <mark>no road fits</mark> (or a dangerously thin one).", "Real data is messy → we need some flexibility."], 1.0, 0.5)}
 </div>
</div>''')

# 13 soft margin: slack
slack_pts = (pt(-150, -30, 1, 'hl', .8) + pt(70, 28, 1, 'hl', 1.2) + pt(-40, -150, 1, '', .4) + pt(100, 110, -1, '', .4) + pt(-200, 100, -1, '', .4) + pt(200, -130, 1, '', .4))
slack_lbl = (label(-150, -62, 'ξ ≈ 0.5', 'lbl gold-t', 1.0) + label(15, 40, 'ξ ≈ 1.5', 'lbl red-t', 1.4) + label(-40, -205, 'ξ = 0', 'lbl', .6)
             + f'<line class="slack draw" pathLength="1" x1="-150" y1="-30" x2="-150" y2="{-M}" style="--d:1.0s"/>'
             + f'<line class="slack draw" pathLength="1" x1="70" y1="28" x2="70" y2="{-M}" style="--d:1.4s"/>')
S(head('Soft margin: allow a few mistakes', 'must') + f'''
<div class="split">
 <div>{frame(road(d=.1) + points(skip=[(95,-55),(-175,-75)]) + slack_pts + slack_lbl)}</div>
 <div>{bullets(["Give each point a <b>slack</b> ξᵢ (xi) = how badly it breaks the rule.", "<b>ξ = 0</b> → outside the road, correct side. Perfect.", "<b>0 &lt; ξ ≤ 1</b> → inside the road, still correct side.", "<b>ξ &gt; 1</b> → wrong side: misclassified.", "New rule: yᵢ(wᵀxᵢ + b) ≥ 1 − ξᵢ"], 1.6, 0.5)}</div>
</div>''')

# 14 cost function
S(head('The SVC cost function', 'must') + '''
<div class="box big a" style="--d:.4s">min<sub>(w, b)</sub> &nbsp; ‖w‖/2 &nbsp;+&nbsp; C · Σ ξᵢ</div>
<div class="tug">
 <div class="side a" style="--d:1.0s"><b>‖w‖/2</b><span>wants a <mark>wide road</mark></span></div>
 <div class="rope a" style="--d:1.4s"><i></i></div>
 <div class="side a" style="--d:1.0s"><b>C · Σ ξᵢ</b><span>wants <mark>few violations</mark></span></div>
</div>
<p class="note a" style="--d:1.8s">Σ ξᵢ = total amount of rule-breaking. <b>C</b> decides who wins the tug of war.</p>''')

# 15 C slider (interactive)
cpts = POS + NEG + [(-150, -30), (70, 28), (110, -22), (-120, 20), (20, 40)]
ccls = [1]*len(POS) + [-1]*len(NEG) + [1, 1, -1, -1, 1]
cpts_svg = ''.join(pt(x, y, c, 'cp', 0.1) .replace('class="pop', f'data-y="{y}" data-c="{c}" class="pop') for (x, y), c in zip(cpts, ccls))
S(head('C: the strictness knob', 'must') + f'''
<div class="split">
 <div><svg viewBox="0 0 700 520" class="fig" aria-hidden="true"><g transform="translate(350,260) rotate({ROT})">
  <rect id="cband" class="band" x="-320" y="-60" width="640" height="120"/>
  <line id="ce1" class="edge pos-edge" x1="-320" y1="-60" x2="320" y2="-60"/><line id="ce2" class="edge neg-edge" x1="-320" y1="60" x2="320" y2="60"/>
  <line class="boundary" x1="-320" y1="0" x2="320" y2="0"/>{cpts_svg}</g></svg></div>
 <div class="ctl">
  <label for="cslide" class="a" style="--d:.3s">Slide C → <b id="cval">C = 1</b></label>
  <input id="cslide" type="range" min="0" max="100" value="50" class="a" style="--d:.3s">
  <div class="cread a" style="--d:.5s"><span id="cviol">0</span> points breaking the rule</div>
  <p id="cmsg" class="cmsg a" style="--d:.6s"></p>
  <div class="two sm a" style="--d:.8s"><div><b>Small C</b><span>wide road, tolerant → may underfit</span></div><div><b>Big C</b><span>narrow road, strict → may overfit</span></div></div>
 </div>
</div>''', 'c-knob')

# 16 hinge loss
def hx(z): return 90 + (z+2.2)*150    # z in [-2.2, 2.2]
def hy(l): return 440 - l*110          # l in [0, 3.4]
hinge = f'''<svg viewBox="0 0 700 520" class="fig" aria-hidden="true">
 <line class="axis" x1="{hx(-2.2)}" y1="{hy(0)}" x2="{hx(2.2)}" y2="{hy(0)}"/><line class="axis" x1="{hx(0)}" y1="{hy(0)}" x2="{hx(0)}" y2="{hy(3.4)}"/>
 <polyline class="hinge draw" pathLength="1" points="{hx(-2)},{hy(3)} {hx(1)},{hy(0)} {hx(2.2)},{hy(0)}" style="--d:.5s"/>
 <text class="lbl a" style="--d:.3s" x="{hx(2.1)}" y="{hy(0)+40}" text-anchor="end">y · f(x)</text>
 <text class="lbl a" style="--d:.3s" x="{hx(0)+14}" y="{hy(3.2)}">loss</text>
 <text class="lbl gold-t a" style="--d:1.4s" x="{hx(1)}" y="{hy(0)+40}" text-anchor="middle">1</text>
 <text class="lbl red-t a" style="--d:1.6s" x="{hx(-2.1)}" y="{hy(0.9)}">wrong side: big loss</text>
 <text class="lbl pos-t a" style="--d:1.9s" x="{hx(1.15)}" y="{hy(0.35)}">safe: 0 loss</text>
</svg>'''
S(head('Hinge loss: same idea, ML style', 'good') + f'''
<div class="split">
 <div>{hinge}</div>
 <div><div class="box sm a" style="--d:.4s">loss = max(0, 1 − y·f(x))</div>
 {bullets(["f(x) = wᵀx + b.", "Outside the road on the correct side → loss 0.", "Inside the road or wrong side → loss grows in a straight line.", "This is exactly the slack ξᵢ. So cost = ‖w‖/2 + C·Σ hinge."], 1.0, 0.5)}</div>
</div>''')

# 17 kernel lift
kx_red = [-1.0, -0.5, 0.0, 0.55, 1.05]
kx_blue = [-3.0, -2.55, -2.1, 2.1, 2.55, 3.0]
def kX(x): return 350 + x*95
def kY(x): return 420 - (x*x)*34
klift = '<svg viewBox="0 0 700 520" class="fig" aria-hidden="true">'
klift += f'<line class="axis" x1="40" y1="420" x2="660" y2="420"/><text class="lbl a" x="650" y="460" text-anchor="end">x</text>'
klift += f'<path class="parab kshow" d="M {kX(-3.25)} {kY(-3.25)} Q {kX(0)} {420 + (420-kY(3.25))} {kX(3.25)} {kY(3.25)}"/>'
klift += f'<line class="boundary kshow2" x1="60" y1="{kY(1.6):.0f}" x2="640" y2="{kY(1.6):.0f}"/>'
klift += f'<text class="lbl gold-t kshow2" x="70" y="{kY(1.6)-14:.0f}">straight cut works now!</text>'
for x in kx_red:
    klift += f'<circle class="pos klift" cx="{kX(x):.0f}" cy="420" r="12" style="--ty:{kY(x)-420:.0f}px"/>'
for x in kx_blue:
    klift += f'<rect class="neg klift" x="{kX(x)-11:.0f}" y="409" width="22" height="22" rx="3" style="--ty:{kY(x)-420:.0f}px"/>'
klift += f'<text class="lbl kshow" x="{kX(2.2)}" y="{kY(3.0)-6:.0f}">y = x²</text></svg>'
S(head('When no straight line can separate', 'must') + f'''
<div class="split">
 <div>{klift}</div>
 <div>{bullets(["1D data: <span class='pos-t'>circles</span> in the middle, <span class='neg-t'>squares</span> on both sides.", "No single cut on the x-axis works.", "Add a new feature: <b>x²</b>. Points lift onto a curve.", "In 2D, a straight line splits them cleanly.", "<mark>Go up a dimension → curves become straight cuts.</mark>"], 0.4, 0.5)}</div>
</div>''', 'c-kernel')

# 18 kernel trick
S(head('The kernel trick', 'must') + '''
<div class="kt">
 <div class="a" style="--d:.3s"><b>Linear</b><span>xᵢ · xⱼ</span><p>Data already ~separable, lots of features (text).</p></div>
 <div class="a" style="--d:.6s"><b>Polynomial</b><span>(xᵢ · xⱼ + r)ᵈ</span><p>Curvy boundaries of degree d.</p></div>
 <div class="a star" style="--d:.9s"><b>RBF ⭐</b><span>exp(−γ‖xᵢ − xⱼ‖²)</span><p>Default go-to. Handles most shapes.</p></div>
 <div class="a" style="--d:1.2s"><b>Sigmoid</b><span>tanh(γ xᵢ · xⱼ + r)</span><p>Rarely used. Neural-net flavour.</p></div>
</div>''' + bullets(["Kernel = a shortcut that gives the <b>similarity</b> of two points <mark>as if</mark> they were in the higher dimension, without ever going there.", "<b>γ (gamma)</b> in RBF: how far one point's influence reaches. Big γ → wiggly boundary (overfit). Small γ → smooth (underfit)."], 1.6, 0.6))

# 19 SVR
svr_pts = ''
import random
random.seed(4)
for i in range(14):
    x = -280 + i*43
    y = -0.45*x + random.uniform(-38, 38)
    out = i in (3, 9)
    if out: y += 75 if i == 3 else -80
    svr_pts += f'<circle class="pop {"neg" if out else "pos"}" cx="{x:.0f}" cy="{y:.0f}" r="10" style="--d:{0.2+i*0.05:.2f}s"/>'
svr = f'''<svg viewBox="0 0 700 520" class="fig" aria-hidden="true"><g transform="translate(350,260)">
 <polygon class="band grow" style="--d:.9s" points="-320,{0.45*320-48} 320,{-0.45*320-48} 320,{-0.45*320+48} -320,{0.45*320+48}"/>
 <line class="boundary draw" pathLength="1" x1="-320" y1="{0.45*320}" x2="320" y2="{-0.45*320}" style="--d:.7s"/>
 {svr_pts}
 <text class="lbl gold-t a" style="--d:1.4s" x="130" y="-170">tube width ε</text>
</g></svg>'''
S(head('SVR: SVM for numbers', 'good') + f'''
<div class="split">
 <div>{svr}</div>
 <div>{bullets(["Flip the idea: fit a <b>tube</b> of width ε around the line.", "Points <span class='pos-t'>inside the tube</span> → no penalty.", "Points <span class='neg-t'>outside</span> → penalised (slack again).", "Same knobs: C, kernel, γ, plus ε."], 1.2, 0.5)}</div>
</div>''')

# 20 code
S(head('In code (scikit-learn)', 'must') + '''
<pre class="code a" style="--d:.3s"><code><span class="k">from</span> sklearn.pipeline <span class="k">import</span> make_pipeline
<span class="k">from</span> sklearn.preprocessing <span class="k">import</span> StandardScaler
<span class="k">from</span> sklearn.svm <span class="k">import</span> SVC

model = make_pipeline(
    StandardScaler(),                     <span class="c"># scale first!</span>
    SVC(kernel=<span class="s">"rbf"</span>, C=<span class="n">1.0</span>, gamma=<span class="s">"scale"</span>)
)
model.fit(X_train, y_train)
model.score(X_test, y_test)</code></pre>''' + bullets(["<mark>Always scale features.</mark> SVM measures distances; one big-valued feature would bully the rest.", "Tune <b>C</b> and <b>γ</b> together with GridSearchCV."], 0.9, 0.5), 'c-code')

# 21 pros/cons
S(head('Use it or skip it?') + '''
<div class="two">
 <div class="card pos-card a" style="--d:.3s"><b>Use SVM when</b><ul><li>Small to medium data</li><li>Many features (even more than rows)</li><li>Clear gap between classes</li><li>Curvy boundary → RBF kernel</li></ul></div>
 <div class="card neg-card a" style="--d:.7s"><b>Think twice when</b><ul><li>Huge data (100k+ rows): slow</li><li>Very noisy, overlapping classes</li><li>You need probabilities out of the box</li><li>No time to tune C and γ</li></ul></div>
</div>''')

# 22 cheat sheet
S(head('Cheat sheet: screenshot this') + '''
<div class="cheat">
 <div class="a" style="--d:.2s"><b>Goal</b>widest road (max margin)</div>
 <div class="a" style="--d:.35s"><b>Boundary</b>wᵀx + b = 0</div>
 <div class="a" style="--d:.5s"><b>Margin</b>2 / ‖w‖</div>
 <div class="a" style="--d:.65s"><b>Hard margin</b>min ‖w‖/2 s.t. yᵢ(wᵀxᵢ+b) ≥ 1</div>
 <div class="a" style="--d:.8s"><b>Soft margin</b>min ‖w‖/2 + C Σ ξᵢ</div>
 <div class="a" style="--d:.95s"><b>Support vectors</b>points on the edges; only they matter</div>
 <div class="a" style="--d:1.1s"><b>C</b>big = strict/narrow · small = relaxed/wide</div>
 <div class="a" style="--d:1.25s"><b>Kernels</b>linear · poly · RBF ⭐ · sigmoid</div>
 <div class="a" style="--d:1.4s"><b>γ</b>big = wiggly · small = smooth</div>
 <div class="a" style="--d:1.55s"><b>Must do</b>scale your features</div>
</div>''', 'c-cheat')

# 23 end
S('''<div class="end">
 <h1 class="a">One more topic down.</h1>
 <p class="sub a" style="--d:.4s">No talent montage. Just showing up daily.</p>
 <p class="a" style="--d:.8s">More decks → <b>train.ashu</b> on Instagram</p>
 <a class="btn a" style="--d:1.1s" href="../../">← Back to the Slide Log</a>
 <a class="btn a" style="--d:1.3s;background:#ffc83d;color:#2a1d10" href="https://buymeacoffee.com/ashu18" target="_blank" rel="noopener">☕ Buy me a coffee</a>
</div>''', 'c-end')

tpl = open('/home/claude/svm_template.html').read()
html = tpl.replace('%%SLIDES%%', '\n'.join(slides)).replace('%%COUNT%%', str(len(slides)))
open('/home/claude/trainashu-slides/decks/svm/index.html', 'w').write(html)
print('slides:', len(slides), 'candidates:', cands)
