OUT = '/home/claude/rfdeck/project/slides/'
RED, BLUE, GOLD, INK = '#ff5a4e', '#5cc8ff', '#ffc83d', '#2a1d10'
SHAPES = [
    [(0, None), (1, 0), (2, 0), (3, 1), (4, 1), (5, 2), (6, 2)],
    [(0, None), (1, 0), (2, 0), (3, 2), (4, 2)],
    [(0, None), (1, 0), (2, 0), (3, 1), (4, 1), (5, 4), (6, 4)],
    [(0, None), (1, 0), (2, 0), (3, 1), (4, 1)],
    [(0, None), (1, 0), (2, 0), (3, 2), (4, 2), (5, 3), (6, 3)],
]
def t(sec): return f't{max(0, min(45, round(sec*10)))}'
def slide(sid, html, note, cls=''):
    c = f' class="{cls}"' if cls else ''
    open(OUT + sid + '.html', 'w').write(f'<section id="{sid}"{c}>\n{html}\n<aside>{note}</aside>\n</section>\n')
def title(txt, kind=None):
    tg = {'must': '<p class="tag must up d1">Must know</p>', 'good': '<p class="tag good up d1">Good to know</p>'}.get(kind, '')
    return f'<h2 class="up" style="width:1380px">{txt}</h2>{tg}'
def dl(s): return f'animation-delay:{s:.2f}s'

def tree(shape, d0, w=240, step=56, r=14, aria='A small decision tree'):
    kids = {}
    for n, p in shape:
        if p is not None: kids.setdefault(p, []).append(n)
    pos = {}
    def place(n, x0, x1, depth):
        pos[n] = ((x0 + x1) / 2, r + 6 + depth * step)
        ch = kids.get(n, [])
        for i, c in enumerate(ch): place(c, x0 + (x1 - x0) * i / len(ch), x0 + (x1 - x0) * (i + 1) / len(ch), depth + 1)
    place(0, r + 4, w - r - 4, 0)
    h = int(max(y for _, y in pos.values()) + r + 6)
    s = f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-label="{aria}">'
    for n, p in shape:
        if p is not None:
            (x1, y1), (x2, y2) = pos[p], pos[n]
            s += f'<line class="fade {t(d0+.1)}" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#a9cddd" stroke-width="4"/>'
    li = 0
    for n, p in shape:
        x, y = pos[n]
        if n in kids: s += f'<rect class="pop {t(d0)}" x="{x-r:.0f}" y="{y-r:.0f}" width="{2*r}" height="{2*r}" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
        else:
            s += f'<circle class="pop {t(d0+.2)}" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{[RED, BLUE][li % 2]}" stroke="{INK}" stroke-width="3"/>'; li += 1
    return s + '</svg>', h

# what
trees = ''.join(f'<div style="display:flex;justify-content:center">{tree(SHAPES[i], .9+i*.2, 280, aria="Decision tree " + str(i+1))[0]}</div>' for i in range(5))
tags = [('Ensemble', 'many models, one answer'), ('Both jobs', 'classification and regression'), ('Easy', 'works well with little tuning')]
tg = ''.join(f'<div class="up" style="{dl(2.2+i*.3)};flex:1;border:4px solid #a9cddd;border-radius:18px;padding:18px 24px;background:#0b3550;box-sizing:border-box"><p style="margin:0;font-family:Bangers,Impact,sans-serif;font-size:52px;color:#ffc83d">{a}</p><p style="margin:0;font-size:30px;font-weight:700">{b}</p></div>' for i, (a, b) in enumerate(tags))
slide('what', title('What is a Random Forest?', 'must') + f'''
<p class="box up d1" style="position:absolute;left:128px;top:270px;width:1664px;box-sizing:border-box;font-family:Nunito,Arial,sans-serif;font-weight:800;font-size:44px">A team of decision trees. Each tree learns from a slightly different slice of the data, then they <u>vote</u>.</p>
<div style="position:absolute;left:128px;top:440px;width:1664px;display:grid;grid-template-columns:repeat(5,1fr);gap:20px;align-items:end">{trees}</div>
<div style="position:absolute;left:128px;top:740px;width:1664px;display:flex;gap:28px">{tg}</div>''',
  'The one-line definition: many decision trees, each trained on a slightly different slice of data, voting together.')

# why
one, _ = tree(SHAPES[2], .5, 320, 60, 16, 'One deep decision tree')
mini = ''.join(tree(SHAPES[i], 1.2+i*.15, 160, 42, 10, 'Small tree')[0] for i in range(4))
slide('why', title('Why not just one tree?', 'must') + f'''
<div style="position:absolute;left:128px;top:270px;width:1664px;display:flex;gap:56px">
<div class="card up d2" style="flex:1;gap:10px"><p class="lead" style="font-size:72px">One tree</p><div style="display:flex;justify-content:center">{one}</div><p style="font-size:34px">Learns the training data <i>too</i> well. Change the data a little and you get a very different tree.</p><p class="small">one opinion, easily fooled</p></div>
<div class="card up d4" style="flex:1;gap:10px;background:#ffc83d"><p class="lead" style="font-size:72px">A forest</p><div style="display:flex;justify-content:space-between">{mini}</div><p style="font-size:34px">Each tree makes <i>different</i> mistakes. When they vote, the mistakes cancel out.</p><p class="small">wisdom of the crowd</p></div>
</div>
<p class="note up d7" style="position:absolute;left:128px;top:870px;width:1664px">Like guessing the sweets in a jar: one guess can be way off, but the average of 100 guesses lands close.</p>''',
  'One tree is a single, easily fooled opinion. Many trees trained differently make different mistakes, and voting cancels them out.', 'alt')

# name
def nc(a, b, d, bg='#f4e4bf'):
    return f'<div class="card up" style="{dl(d)};flex:1;align-items:center;text-align:center;background:{bg}"><p class="lead" style="font-size:64px">{a}</p><p style="font-size:34px">{b}</p></div>'
slide('name', title('Where the name comes from') + f'''
<div style="position:absolute;left:128px;top:300px;width:1664px;display:flex;align-items:center;gap:28px">
{nc('Bagging', 'each model gets a <b style="color:#b0322a">random</b> sample of data', .3)}
<p class="up" style="{dl(.7)};margin:0;font-size:96px;font-weight:900;color:#ffc83d">+</p>
{nc('Decision Trees', 'the models are all <b style="color:#b0322a">trees</b>', 1.0)}
<p class="up" style="{dl(1.4)};margin:0;font-size:96px;font-weight:900;color:#ffc83d">=</p>
{nc('Random Forest', '<b style="color:#b0322a">random</b> data + many trees = a <b style="color:#b0322a">forest</b>', 1.8, '#ffc83d')}
</div>
<p class="pt up" style="{dl(2.4)};position:absolute;left:128px;top:720px;width:1664px;box-sizing:border-box">Bagging = <b>B</b>ootstrap <b>Agg</b>regat<b>ing</b>: train many models on random samples, then combine their answers.</p>''',
  'Random comes from the random samples each tree gets; forest because there are many trees.')

# sampling tables
COLS = ['F1', 'F2', 'F3', 'F4', 'Target']
def table(rows_on, cols_on, d):
    h = '<div style="display:grid;grid-template-columns:64px repeat(5,1fr);gap:6px;margin-top:8px">'
    h += '<p style="margin:0"></p>' + ''.join(f'<p style="margin:0;font-size:24px;font-weight:900;text-align:center;color:{"#ffc83d" if (c in cols_on or c=="Target") else "#a9cddd"}">{c}</p>' for c in COLS)
    for r in range(1, 9):
        h += f'<p style="margin:0;font-size:24px;font-weight:900;color:{"#ffc83d" if r in rows_on else "#a9cddd"}">R{r}</p>'
        for c in COLS:
            on = r in rows_on and (c in cols_on or c == 'Target')
            h += f'<div class="{"pop" if on else ""}" style="height:44px;border-radius:7px;background:{"#ffc83d" if on else "#0a3a52"};{dl(d + r*0.06) if on else ""}"></div>'
    return h + '</div>'
def tcol(ttl, sub, rows_on, cols_on, d):
    return f'<div class="up" style="{dl(d)};display:flex;flex-direction:column;gap:6px"><p class="ptitle">{ttl}</p><p class="psub">{sub}</p>{table(rows_on, cols_on, d+.2)}</div>'
slide('sampling', title('How each tree gets its own data', 'must') + f'''
<div style="position:absolute;left:128px;top:260px;width:1664px;display:grid;grid-template-columns:repeat(3,1fr);gap:48px">
{tcol('Row sampling', 'random rows, all columns', {1,3,4,6,7}, set(COLS), .3)}
{tcol('Column sampling', 'all rows, random columns', set(range(1,9)), {'F1','F3'}, 1.2)}
{tcol('Both together', 'random rows and random columns', {2,3,5,8}, {'F2','F4'}, 2.1)}
</div>
<p class="note up" style="{dl(2.9)};position:absolute;left:128px;top:880px;width:1664px">Gold = what one tree gets to see. Every tree gets a different random pick, so every tree turns out different.</p>''',
  'Three ways to hand each tree its own data: random rows, random columns, or both.')

# replacement
def chips(seq, d0, dup=(), dark=False):
    out = ''
    for i, r in enumerate(seq):
        bg = '#c8322a' if r in dup else ('#fff8e6' if dark else '#0a3a52')
        col = '#fbf7ee' if r in dup else ('#2a1d10' if dark else '#e9f6fb')
        out += f'<p class="pop" style="{dl(d0+i*.15)};margin:0;font-family:\'JetBrains Mono\',monospace;font-size:32px;padding:8px 16px;border-radius:12px;background:{bg};color:{col};border:3px solid {"#2a1d10" if dark else "#a9cddd"}">R{r}</p>'
    return out
slide('replace', title('With vs without replacement', 'must') + f'''
<div style="position:absolute;left:128px;top:250px;width:1664px;display:flex;align-items:center;gap:20px">
<p class="psub up d1" style="width:240px">The bag of rows</p><div style="display:flex;gap:12px">{chips(range(1,9), .2)}</div></div>
<div style="position:absolute;left:128px;top:360px;width:1664px;display:flex;gap:56px">
<div class="card up" style="{dl(1.2)};flex:1;gap:14px"><p class="lead" style="font-size:64px">With replacement</p><p style="font-size:34px">Pick a row, <b style="color:#b0322a">put it back</b>, pick again. The same row can show up twice.</p><div style="display:flex;gap:10px;flex-wrap:wrap">{chips([3,1,3,7,5,1], 1.5, (3,1), True)}</div><p class="small">the classic “bootstrap” in bagging · red = repeated</p></div>
<div class="card up" style="{dl(2.4)};flex:1;gap:14px"><p class="lead" style="font-size:64px">Without replacement</p><p style="font-size:34px">Pick a row and <b style="color:#b0322a">keep it out</b>. Every row appears at most once.</p><div style="display:flex;gap:10px;flex-wrap:wrap">{chips([2,6,4,8,1], 2.7, (), True)}</div><p class="small">also called pasting</p></div>
</div>''', 'With replacement, rows can repeat inside one tree’s sample. Without replacement, each row appears at most once.')

# vote
outs = ['Spam', 'Spam', 'Not spam', 'Spam', 'Not spam']
pf = ''
for i, o in enumerate(outs):
    sv, h = tree(SHAPES[i], .8+i*.3, 200, 44, 11, f'Tree {i+1}')
    yes = o == 'Spam'
    pf += f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">{sv}<p class="pop" style="{dl(2.4+i*.3)};margin:0;font-size:32px;font-weight:900;padding:6px 20px;border-radius:999px;border:3px solid #2a1d10;background:{"#c8322a" if yes else "#5cc8ff"};color:{"#fbf7ee" if yes else "#2a1d10"}">{o}</p></div>'
slide('vote', title('Predicting: the trees vote', 'must') + f'''
<div style="position:absolute;left:128px;top:250px;width:1664px;display:flex;flex-direction:column;align-items:center;gap:16px">
<p class="up d1" style="margin:0;background:#f4e4bf;color:#2a1d10;font-size:40px;font-weight:900;padding:12px 36px;border-radius:16px;border:4px solid #2a1d10">New email</p>
<p class="arrow up d2" style="font-size:34px">↓ sent to every tree ↓</p>
<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:28px;width:1664px;align-items:end">{pf}</div>
<p class="arrow up" style="{dl(4.0)};font-size:34px">↓ count the votes: Spam 3, Not spam 2 ↓</p>
<p class="box up" style="{dl(4.4)}">Final answer: Spam</p>
</div>''', 'For classification, every tree predicts and the majority wins.')

# average
vals = [52, 48, 55, 50, 45]
pr = ''
for i, v in enumerate(vals):
    sv, h = tree(SHAPES[i], .6+i*.3, 200, 44, 11, f'Tree {i+1}')
    pr += f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">{sv}<p class="pop" style="{dl(2.0+i*.3)};margin:0;font-size:32px;font-weight:900;padding:6px 20px;border-radius:999px;border:3px solid #2a1d10;background:#ffc83d;color:#2a1d10">₹{v} L</p></div>'
slide('average', title('Regression: the trees average', 'must') + f'''
<div style="position:absolute;left:128px;top:250px;width:1664px;display:flex;flex-direction:column;align-items:center;gap:22px">
<p class="up d1" style="margin:0;background:#f4e4bf;color:#2a1d10;font-size:40px;font-weight:900;padding:12px 36px;border-radius:16px;border:4px solid #2a1d10">House: 3 BHK, 1,200 sq ft</p>
<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:28px;width:1664px;align-items:end">{pr}</div>
<p class="eq sm up" style="{dl(3.8)}">(52 + 48 + 55 + 50 + 45) / 5 = 250 / 5 = <b style="color:#b0322a">₹50 L</b></p>
<p class="pt up" style="{dl(4.3)}">Classification → <b>majority vote</b>. Regression → <b>average</b> of the trees.</p>
</div>''', 'For regression, the trees each predict a number and the forest takes their average.')

cheat = [('What', 'many decision trees that vote'), ('Type', 'ensemble (bagging + decision trees)'), ('Why', 'one tree overfits; a crowd cancels mistakes'),
         ('Works for', 'classification and regression'), ('Row sampling', 'each tree gets random rows'), ('Column sampling', 'each tree gets random features'),
         ('With replacement', 'rows can repeat (bootstrap)'), ('Without', 'each row at most once (pasting)'), ('Classify', 'majority vote'), ('Regress', 'average the predictions')]
ch = ''.join(f'<div class="up" style="animation-delay:{0.2+i*0.12:.2f}s;background:#f4e4bf;color:#2a1d10;border-left:14px solid {RED if i%2==0 else BLUE};border-radius:12px;padding:14px 24px;display:flex;gap:20px;align-items:baseline"><p style="margin:0;font-size:30px;font-weight:900;width:270px;flex:none">{a}</p><p style="margin:0;font-size:30px;font-weight:700">{b}</p></div>' for i, (a, b) in enumerate(cheat))
slide('cheat', title('Cheat sheet: screenshot this') + f'<div style="position:absolute;left:128px;top:270px;width:1664px;display:grid;grid-template-columns:1fr 1fr;gap:18px 36px">{ch}</div>', 'Everything from the deck on one slide.', 'alt')

slide('end', '''<div style="position:absolute;left:128px;top:260px;width:1500px;display:flex;flex-direction:column;gap:40px">
<h1 class="up d1" style="color:#2a1d10">Into the forest.</h1>
<p class="up d2" style="margin:0;font-size:56px;font-weight:900;color:#2a1d10">No talent montage. Just showing up daily.</p>
<p class="up d3" style="margin:0;font-size:40px;font-weight:700;color:#2a1d10">More animated decks → train.ashu on Instagram</p>
</div>''', 'Thanks for learning along.', 'gold')
import os; print(sorted(os.listdir(OUT)))
