import random, os, json
RED, BLUE, GOLD, INK = '#ff5a4e', '#5cc8ff', '#ffc83d', '#2a1d10'
slides = []
def S(html, cls=''): slides.append(f'<section class="slide {cls}">{html}</section>')
def head(t, imp=None):
    b = {'must': '<span class="imp must">Must know</span>', 'good': '<span class="imp good">Good to know</span>'}.get(imp, '')
    return f'<header class="sh"><h2 class="a">{t}</h2>{b}</header>'
def bullets(items, d0=.4, step=.4):
    return '<ul class="pts">' + ''.join(f'<li class="a" style="--d:{d0+i*step:.2f}s">{t}</li>' for i, t in enumerate(items)) + '</ul>'

# a mini decision tree drawing; different seed -> different shape
SHAPES = [
    [(0, None), (1, 0), (2, 0), (3, 1), (4, 1), (5, 2), (6, 2)],
    [(0, None), (1, 0), (2, 0), (3, 2), (4, 2)],
    [(0, None), (1, 0), (2, 0), (3, 1), (4, 1), (5, 4), (6, 4)],
    [(0, None), (1, 0), (2, 0), (3, 1), (4, 1)],
    [(0, None), (1, 0), (2, 0), (3, 2), (4, 2), (5, 3), (6, 3)],
]
def tree_svg(shape, d0=0.0, w=200, h=170, leafcols=None, aria='A small decision tree'):
    kids = {}
    for n, p in shape:
        if p is not None: kids.setdefault(p, []).append(n)
    pos = {}
    def place(n, x0, x1, depth):
        pos[n] = ((x0 + x1) / 2, 22 + depth * 50)
        ch = kids.get(n, [])
        for i, c in enumerate(ch):
            place(c, x0 + (x1 - x0) * i / len(ch), x0 + (x1 - x0) * (i + 1) / len(ch), depth + 1)
    place(0, 10, w - 10, 0)
    h = int(max(y for _, y in pos.values()) + 16)
    s = f'<svg viewBox="0 0 {w} {h}" class="tree" role="img" aria-label="{aria}">'
    for n, p in shape:
        if p is not None:
            (x1, y1), (x2, y2) = pos[p], pos[n]
            s += f'<line class="a" style="--d:{d0+.1:.2f}s" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#a9cddd" stroke-width="3"/>'
    li = 0
    for n, p in shape:
        x, y = pos[n]
        if n in kids:
            s += f'<rect class="pop" style="--d:{d0:.2f}s" x="{x-11:.0f}" y="{y-11:.0f}" width="22" height="22" rx="5" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
        else:
            c = (leafcols or [RED, BLUE])[li % 2]; li += 1
            s += f'<circle class="pop" style="--d:{d0+.2:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="11" fill="{c}" stroke="{INK}" stroke-width="2"/>'
    return s + '</svg>'

# data table with highlighted cells
COLS = ['F1', 'F2', 'F3', 'F4', 'Target']
def table(rows_on, cols_on, d=0.0, n=8):
    h = '<div class="dt a" style="--d:%.2fs">' % d
    h += '<span class="hc"></span>' + ''.join(f'<span class="hc{" on" if c in cols_on or c == "Target" else ""}">{c}</span>' for c in COLS)
    for r in range(1, n + 1):
        h += f'<span class="rc{" on" if r in rows_on else ""}">R{r}</span>'
        for c in COLS:
            on = r in rows_on and (c in cols_on or c == 'Target')
            h += f'<span class="cell{" on" if on else ""}"></span>'
    return h + '</div>'

# 1 cover
forest = ''.join(f'<div class="ftree a" style="--d:{.3+i*.25:.2f}s">{tree_svg(SHAPES[i], .3+i*.25, aria="Decision tree " + str(i+1))}</div>' for i in range(5))
S(f'''<div class="cover">
 <div class="ctext">
  <span class="kick a">train.ashu · 100 Days of Machine Learning · Deep dive</span>
  <h1 class="a" style="--d:.2s">Random Forest</h1>
  <p class="sub a" style="--d:.5s">Many trees. One wise answer.</p>
  <span class="imp must a" style="--d:.8s">Must know</span>
 </div>
 <div class="forest">{forest}</div>
</div>''', 'c-cover')

# 2 what is it
S(head('What is a Random Forest?', 'must') + f'''
<div class="box a" style="--d:.3s;font-family:Nunito;font-weight:800;font-size:44px">A team of decision trees. Each tree learns from a slightly different slice of the data, then they <u>vote</u>.</div>
<div class="forest wide">{''.join(f'<div class="ftree a" style="--d:{.9+i*.2:.2f}s">{tree_svg(SHAPES[i], .9+i*.2, aria="Decision tree " + str(i+1))}</div>' for i in range(5))}</div>
<div class="tags3">
 <p class="a" style="--d:2.2s"><b>Ensemble</b> many models, one answer</p>
 <p class="a" style="--d:2.5s"><b>Both jobs</b> classification and regression</p>
 <p class="a" style="--d:2.8s"><b>Easy</b> works well with little tuning</p>
</div>''')

# 3 why
one = tree_svg(SHAPES[2], .5, 260, 200, aria='One deep decision tree')
S(head('Why not just one tree?', 'must') + f'''
<div class="two">
 <div class="card a" style="--d:.3s"><b>One tree</b>{one}<p>Learns the training data <em>too</em> well. Change the data a little and you get a very different tree.</p><span>one opinion, easily fooled</span></div>
 <div class="card a" style="--d:1.0s;background:#ffc83d"><b>A forest</b><div class="mini-forest">{''.join(tree_svg(SHAPES[i], 1.1+i*.12, 200, 110, aria="small tree") for i in range(4))}</div><p>Each tree makes <em>different</em> mistakes. When they vote, the mistakes cancel out.</p><span>wisdom of the crowd</span></div>
</div>
<p class="note a" style="--d:2s">Like guessing the sweets in a jar: one guess can be way off, but the average of 100 guesses lands close.</p>''', 'c-why')

# 4 name
S(head('Where the name comes from') + '''
<div class="eqrow">
 <div class="card a" style="--d:.3s;align-items:center"><b>Bagging</b><p>each model gets a<br><em>random</em> sample of data</p></div>
 <p class="arrow a" style="--d:.7s;font-size:80px">+</p>
 <div class="card a" style="--d:1.0s;align-items:center"><b>Decision Trees</b><p>the models are<br>all <em>trees</em></p></div>
 <p class="arrow a" style="--d:1.4s;font-size:80px">=</p>
 <div class="card a" style="--d:1.8s;align-items:center;background:#ffc83d"><b>Random Forest</b><p><em>random</em> data +<br>many trees = a <em>forest</em></p></div>
</div>''' + bullets(['Bagging = <b>B</b>ootstrap <b>Agg</b>regat<b>ing</b>: train many models on random samples, then combine their answers.'], 2.4))

# 5 sampling
S(head('How each tree gets its own data', 'must') + f'''
<div class="three">
 <div class="pwrap a" style="--d:.2s"><b class="ptitle">Row sampling</b><span class="psub">random rows, all columns</span>{table({1,3,4,6,7}, set(COLS), .3)}</div>
 <div class="pwrap a" style="--d:1.0s"><b class="ptitle">Column sampling</b><span class="psub">all rows, random columns</span>{table(set(range(1,9)), {'F1','F3'}, 1.1)}</div>
 <div class="pwrap a" style="--d:1.8s"><b class="ptitle">Both together</b><span class="psub">random rows and random columns</span>{table({2,3,5,8}, {'F2','F4'}, 1.9)}</div>
</div>
<p class="note a" style="--d:2.6s">Gold = what one tree gets to see. Every tree gets a different random pick, so every tree turns out different.</p>''')

# 6 replacement
def chips(seq, d0, dup=()):
    return ''.join(f'<span class="chip a{" dup" if r in dup else ""}" style="--d:{d0+i*.15:.2f}s">R{r}</span>' for i, r in enumerate(seq))
S(head('With vs without replacement', 'must') + f'''
<div class="bag a" style="--d:.2s"><span class="psub">The bag of rows</span><div class="chips">{chips(range(1,9), .2)}</div></div>
<div class="two">
 <div class="card a" style="--d:1.2s"><b>With replacement</b><p>Pick a row, <em>put it back</em>, pick again. The same row can show up twice.</p><div class="chips">{chips([3,1,3,7,5,1], 1.5, dup=(3,1))}</div><span>this is the classic “bootstrap” in bagging</span></div>
 <div class="card a" style="--d:2.4s"><b>Without replacement</b><p>Pick a row and <em>keep it out</em>. Every row appears at most once.</p><div class="chips">{chips([2,6,4,8,1], 2.7)}</div><span>also called pasting</span></div>
</div>''')

# 7 predict classification
outs = ['Spam', 'Spam', 'Not spam', 'Spam', 'Not spam']
pf = ''.join(f'<div class="ptree a" style="--d:{.8+i*.3:.2f}s">{tree_svg(SHAPES[i], .8+i*.3, 150, 130, aria="tree " + str(i+1))}<span class="vote a {"yes" if o=="Spam" else "no"}" style="--d:{2.4+i*.3:.2f}s">{o}</span></div>' for i, o in enumerate(outs))
S(head('Predicting: the trees vote', 'must') + f'''
<div class="flow">
 <div class="inbox a" style="--d:.2s">New email</div>
 <p class="arrow a" style="--d:.5s">↓ sent to every tree ↓</p>
 <div class="trees5">{pf}</div>
 <p class="arrow a" style="--d:4s">↓ count the votes: Spam 3, Not spam 2 ↓</p>
 <div class="box a" style="--d:4.4s">Final answer: Spam</div>
</div>''', 'c-vote')

# 8 regression
vals = [52, 48, 55, 50, 45]
pr = ''.join(f'<div class="ptree a" style="--d:{.6+i*.3:.2f}s">{tree_svg(SHAPES[i], .6+i*.3, 150, 130, aria="tree " + str(i+1))}<span class="vote num a" style="--d:{2.0+i*.3:.2f}s">₹{v} L</span></div>' for i, v in enumerate(vals))
S(head('Regression: the trees average', 'must') + f'''
<div class="flow">
 <div class="inbox a" style="--d:.2s">House: 3 BHK, 1,200 sq ft</div>
 <div class="trees5">{pr}</div>
 <div class="eq sm a" style="--d:3.8s">(52 + 48 + 55 + 50 + 45) / 5 = 250 / 5 = <b>₹50 L</b></div>
</div>''' + bullets(['Classification → <b>majority vote</b>. Regression → <b>average</b> of the trees.'], 4.3), 'c-vote')

# 9 cheat sheet
S(head('Cheat sheet: screenshot this') + '''
<div class="cheat">
 <div class="a" style="--d:.2s"><b>What</b>many decision trees that vote</div>
 <div class="a" style="--d:.35s"><b>Type</b>ensemble (bagging + decision trees)</div>
 <div class="a" style="--d:.5s"><b>Why</b>one tree overfits; a crowd cancels mistakes</div>
 <div class="a" style="--d:.65s"><b>Works for</b>classification and regression</div>
 <div class="a" style="--d:.8s"><b>Row sampling</b>each tree gets random rows</div>
 <div class="a" style="--d:.95s"><b>Column sampling</b>each tree gets random features</div>
 <div class="a" style="--d:1.1s"><b>With replacement</b>rows can repeat (bootstrap)</div>
 <div class="a" style="--d:1.25s"><b>Without</b>each row at most once (pasting)</div>
 <div class="a" style="--d:1.4s"><b>Classify</b>majority vote</div>
 <div class="a" style="--d:1.55s"><b>Regress</b>average the predictions</div>
</div>''', 'c-cheat')

S('''<div class="end">
 <h1 class="a">Into the forest.</h1>
 <p class="sub a" style="--d:.4s">No talent montage. Just showing up daily.</p>
 <p class="a" style="--d:.8s">More decks → <b>train.ashu</b> on Instagram</p>
 <a class="btn a" style="--d:1.1s" href="../../">← Back to the Slide Log</a>
 <a class="btn a" style="--d:1.3s;background:#ffc83d;color:#2a1d10" href="https://buymeacoffee.com/ashu18" target="_blank" rel="noopener">☕ Buy me a coffee</a>
</div>''', 'c-end')

extra_css = '''
.forest{display:grid;grid-template-columns:repeat(3,1fr);gap:10px 20px;align-items:end}
.forest.wide{grid-template-columns:repeat(5,1fr);margin:10px 0}
.ftree,.ptree{min-width:0}
.tree{width:100%;height:auto;display:block;overflow:visible}
.card .tree{max-height:200px}
.mini-forest{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.tags3{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.tags3 p{margin:0;background:rgba(0,0,0,.25);border:3px solid var(--mute);border-radius:16px;padding:18px 22px;font-size:30px;font-weight:700}
.tags3 b{display:block;font-family:Bangers,Impact,sans-serif;font-weight:400;font-size:44px;color:var(--gold)}
.eqrow{display:flex;align-items:center;gap:24px}
.eqrow .card{flex:1}
.eqrow .card b{font-size:60px}
.eqrow .card p{font-size:32px}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:36px}
.pwrap{display:flex;flex-direction:column;gap:8px}
.ptitle{font-family:Bangers,Impact,sans-serif;font-weight:400;font-size:46px;color:var(--gold);line-height:1}
.psub{font-size:26px;font-weight:800;color:var(--mute)}
.dt{display:grid;grid-template-columns:60px repeat(5,1fr);gap:5px;margin-top:6px}
.dt span{height:46px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:900}
.dt .hc,.dt .rc{color:var(--mute);background:transparent}
.dt .hc.on,.dt .rc.on{color:var(--gold)}
.dt .cell{background:#0a3a52}
.dt .cell.on{background:var(--gold)}
.on .dt .cell.on{animation:pop .4s both;animation-delay:inherit}
.bag{display:flex;flex-direction:column;gap:8px;margin-bottom:6px}
.chips{display:flex;flex-wrap:wrap;gap:12px}
.chip{font-family:"JetBrains Mono",monospace;font-size:32px;padding:8px 18px;border-radius:12px;background:#0a3a52;color:var(--foam);border:3px solid var(--mute)}
.card .chip{background:#fff8e6;color:var(--ink);border-color:var(--ink)}
.card .chip.dup{background:#c8322a;color:#fff}
.flow{display:flex;flex-direction:column;align-items:center;gap:12px}
.inbox{background:var(--paper);color:var(--ink);font-weight:900;font-size:38px;padding:14px 34px;border-radius:16px;border:4px solid var(--ink)}
.trees5{display:grid;grid-template-columns:repeat(5,1fr);gap:28px;width:100%}
.ptree{display:flex;flex-direction:column;align-items:center;gap:6px}
.ptree .tree{max-height:150px}
.vote{font-weight:900;font-size:30px;padding:6px 18px;border-radius:999px;border:3px solid var(--ink)}
.vote.yes{background:#c8322a;color:#fff}
.vote.no{background:var(--blue);color:var(--ink)}
.vote.num{background:var(--gold);color:var(--ink)}
.c-vote .arrow{font-size:34px}
.c-why .card p{font-size:34px}
.c-why .card{padding:24px 32px;gap:8px}
.c-why .card .tree{max-height:180px;margin:0 auto}
.c-why .mini-forest .tree{max-height:120px}
.eq b{color:#b0322a}
'''
tpl = open('/home/claude/trainashu-slides/tools/svm_template.html').read()
tpl = tpl.replace('<title>Support Vector Machines · train.ashu</title>', '<title>Random Forest · train.ashu</title>')
tpl = tpl.replace('content="An animated, beginner-friendly deck on Support Vector Machines: margin, support vectors, hard and soft margin, C, hinge loss, kernels, SVR and code."',
                  'content="An animated, beginner-friendly introduction to Random Forest: what it is, why many trees beat one, bagging, row and column sampling, and voting or averaging to predict."')
tpl = tpl.replace('SVM-train.ashu.pdf', 'Random-Forest-train.ashu.pdf').replace('</style>', extra_css + '</style>', 1)
os.makedirs('/home/claude/trainashu-slides/decks/random-forest', exist_ok=True)
html = tpl.replace('%%SLIDES%%', '\n'.join(slides)).replace('%%COUNT%%', str(len(slides)))
open('/home/claude/trainashu-slides/decks/random-forest/index.html', 'w').write(html)
print('slides', len(slides))
