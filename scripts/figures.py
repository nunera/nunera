"""Draw the header, activity, foxpaw, CRAM, hackathon-mark and footer figures in assets/.

Run `python3 scripts/figures.py` with an authenticated `gh`. To refresh, set ASOF (and the
2026 dates below), then update the alt text and ?v= values in README.md. The remaining
figures have no generator. Fonts and the name block are reused from assets/header.svg.
"""
import datetime as dt, html, json, re, subprocess
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

OUT = Path(__file__).resolve().parent.parent / 'assets'
CT = ZoneInfo('America/Chicago')
ASOF = dt.date(2026, 12, 27)


def gh(*args):
    return subprocess.run(['gh', 'api', *args], check=True, capture_output=True, text=True).stdout


old = (OUT / 'header.svg').read_text()
STYLE = re.search(r'<style>.*?</style>', old, re.S).group(0)

INK, MID, DIM, LINE, GRID = '#e8ecef', '#a3adb7', '#7d8894', '#5b6674', '#3a4450'
BLUE, PINK, GREEN, AMBER = '#4fc8ec', '#f062d8', '#52dc66', '#f2ab1d'
LIGHT = {INK: '#15171a', MID: '#38393c', DIM: '#5a5b55', LINE: '#15171a', GRID: '#c3ccd6',
         BLUE: '#1b4d96', PINK: '#9c1f78', GREEN: '#1a6a33', AMBER: '#964f00'}


def T(x, y, s, size=11, fill=DIM, bold=False, anchor=None, ls=None):
    a = f' font-weight="700"' if bold else ''
    a += f' fill="{fill}"'
    a += f' text-anchor="{anchor}"' if anchor else ''
    a += f' letter-spacing="{ls}"' if ls else ''
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}"{a}>{html.escape(s, quote=False)}</text>'


def label(x, y, s, **k):
    return T(x, y, s, ls=0.4, **k)


def L(x1, y1, x2, y2, stroke=LINE, w=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{w}"{d}/>'


def R(x, y, w, h, fill='none', stroke=None, op=None, dash=None):
    a = f' fill-opacity="{op}"' if op else ''
    a += f' stroke="{stroke}" stroke-width="1"' if stroke else ''
    a += f' stroke-dasharray="{dash}"' if dash else ''
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{a}/>'


def save(name, h, alt, parts):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="846" height="{h}" viewBox="0 0 846 {h}" role="img" '
           f'aria-label="{html.escape(alt)}">\n{STYLE}\n' + '\n'.join(parts) + '\n</svg>\n')
    (OUT / f'{name}.svg').write_text(svg)
    light = re.sub('|'.join(LIGHT), lambda m: LIGHT[m.group(0)], svg)
    light = light.replace('fill-opacity="0.2"', 'fill-opacity="0.18"').replace('fill-opacity="0.26"', 'fill-opacity="0.2"')
    (OUT / f'{name}.light.svg').write_text(light)


# --- section marks
def mark(name, title, right):
    w = 24 + len(title) * 14
    save(name, 38, f'{title} {right}', [
        R(.5, .5, w - 1, 37, stroke=INK), T(12, 27, title, 22, INK, True, ls=.8),
        L(w + 10, 19.5, 845 - len(right) * 7.2 - 12, 19.5, GRID, dash='1 3'),
        T(845, 23, right, 12, MID, anchor='end')])

mark('mark-hackathons', 'HACKATHONS', '2')
mark('mark-activity', 'ACTIVITY', '8 PROJECTS')

# --- flight strips
def strip(name, alt, call, who, head, top, sub, stats, lamps, stack):
    p = [R(.5, .5, 845, 95, stroke=LINE), L(0, 64.5, 846, 64.5)]
    p += [L(x + .5, 0, x + .5, 64) for x in (184, 372, 530, 688)]
    p += [label(12, 18, 'CALLSIGN'), T(12, 45, call, 24, INK, True, ls=.9), T(12, 58, who, 11, MID),
          label(196, 18, head), T(196, 40, top, 14, INK, True), T(196, 56, sub, 11.5, MID)]
    for x, (k, v) in zip((384, 542, 700), stats):
        p += [label(x, 18, k), T(x, 51, v, 20, INK, True)]
    x = 12
    for s, c in lamps:
        w = len(s) * 7 + 18
        p += [R(x + .5, 70.5, w - 1, 19, stroke=c), label(x + w / 2 + .2, 84, s, fill=c, bold=True, anchor='middle')]
        x += w + 8
    p += [T(834, 84, stack, 12, BLUE, True, 'end'), label(834 - len(stack) * 7.2 - 12, 84, 'STACK', anchor='end')]
    save(name, 96, alt, p)

strip('strip-foxpaw',
      'Flight strip: foxpaw, since Oct 2026, on npm, MIT license. 16 of 16 scripted browser tasks passed, 33 of 33 agent '
      'tasks passed, 0 unintended side effects. Solo project.',
      'FOXPAW', '@nunera/foxpaw', 'SINCE', 'Oct 2026', 'npm · MIT license',
      [('SCRIPTED TASKS', '16/16'), ('AGENT TASKS', '33/33'), ('SIDE EFFECTS', '0')],
      [('SOLO', DIM), ('RELEASED', GREEN)], 'TypeScript · WebDriver BiDi · MCP')
strip('strip-cram',
      'Flight strip: CRAM, since Dec 2026, for Windows and Linux. FSRS-7 scheduler, 90 percent target recall, 80 percent '
      'pass mark. Team project with ZacharySF and kalebtkim.',
      'CRAM', '@ZacharySF @kalebtkim', 'SINCE', 'Dec 2026', 'Windows · Linux',
      [('SCHEDULER', 'FSRS-7'), ('TARGET RECALL', '90%'), ('PASS MARK', '80%')],
      [('TEAM', BLUE), ('RELEASED', GREEN)], 'Rust · Svelte · SQLite')

# --- synoptics
def box(x, y, w, h, stroke=LINE, dash=None):
    return R(x + .5, y + .5, w - 1, h - 1, fill=INK, stroke=stroke, op='0.04') if not dash else \
        R(x + .5, y + .5, w - 1, h - 1, stroke=stroke, dash=dash)

def arrow(x1, x2, y, c=GREEN):
    return [L(x1, y, x2 - 6, y, c, 1.5), f'<path d="M{x2} {y}L{x2-8} {y-3.5}L{x2-8} {y+3.5}Z" fill="{c}"/>']

def frame(h):
    return [L(0, h - .5, 846, h - .5), L(.5, 0, .5, h), L(845.5, 0, 845.5, h), label(832.4, 20, 'SYSTEM', anchor='end')]

p = frame(262)
p += [label(14, 34, 'AGENTS')]
for y, a, b in ((44, 'MCP hosts', 'Claude Code, Codex, Cursor'), (98, 'oh-my-pi', 'native tool'), (152, 'CLI', 'scripts and replay')):
    p += [box(14, y, 200, 46), T(26, y + 20, a, 14, INK, True), T(26, y + 37, b, 11)]
    p += [L(214, y + 23, 238, y + 23, GREEN, 1.5)]
p += [L(238, 67, 238, 175, GREEN, 1.5), *arrow(238, 266, 121)]
p += [box(266, 44, 312, 154, GREEN), label(278, 64, 'FOXPAW'), T(278, 86, 'policy, then broker', 17, GREEN, True), L(266, 96.5, 578, 96.5)]
for y, k, v, c in ((116, 'read', 'allow', INK), (134, 'write', 'allow', INK), (152, 'irreversible', 'ask first', AMBER), (176, 'secrets', 'filled, never shown to the model', INK)):
    p += [T(278, y, k, 12), T(382 if y < 170 else 338, y, v, 12, c, True)]
p += [T(566, 116, 'default per site', 11, DIM, anchor='end')]
p += [L(578, 121, 595, 121, INK, 1.5), f'<circle cx="604" cy="121" r="9" fill="none" stroke="{INK}" stroke-width="1.5"/>',
      L(604, 112, 604, 130, AMBER, 2), L(613, 121, 632, 121, INK, 1.5)]
p += [box(632, 78, 200, 86, INK), label(644, 98, 'BROWSER'), T(644, 120, 'Firefox or Gecko', 14, INK, True),
      T(644, 138, 'signed in, own profile', 11, MID), T(644, 154, 'loopback only', 11, MID)]
p += [L(14, 222, 832, 222, INK, 2)]
for x, y in ((422, 198), (732, 164)):
    p += [L(x + .5, y, x + .5, 222, BLUE, dash='2 3'), R(x - 2.5, 219, 6, 6, fill=BLUE)]
p += [label(14, 244, 'AUDIT LOG'), T(108, 244, 'every action, refused ones too', 12, MID),
      T(832, 244, 'Ctrl+Alt+P pauses every agent', 12, INK, True, 'end')]
save('syn-foxpaw', 262, 'System synoptic: foxpaw. Agents reach a signed-in Firefox only through foxpaw, which allows reads '
     'and writes, asks before irreversible actions, fills secrets without showing them, and logs every action.', p)

p = frame(236)
cols = [(14, 'YOU BRING', 'your course', ['syllabus, textbook,', 'slides, old exams', 'exam date'], LINE, INK),
        (182, 'BUILDER', 'unit map', ['agent reads files', 'sets prerequisites', 'and exam weights'], GREEN, GREEN),
        (350, 'TUTOR', 'lesson', ['predict, explain,', 'draggable figures', 'cards for misses'], GREEN, GREEN),
        (518, 'CHECKPOINT', 'quiz', ['pass at 80%', 'unlocks the units', 'that depend on it'], AMBER, AMBER),
        (686, 'REVIEW', 'FSRS-7', ['card comes back', 'when recall falls', 'to 90%'], GREEN, GREEN)]
for i, (x, k, t, ls, st, c) in enumerate(cols):
    p += [box(x, 40, 146, 122, st), label(x + 10, 60, k), T(x + 10, 82, t, 17, c, True), L(x, 92.5, x + 146, 92.5)]
    p += [T(x + 10, 111 + 17 * j, s, 11, INK) for j, s in enumerate(ls)]
    if i:
        p += arrow(x - 22, x, 101)
# passing a checkpoint opens the next lesson
p += [L(591, 40, 591, 26, AMBER, 1.5), L(591, 26, 423, 26, AMBER, 1.5), L(423, 26, 423, 34, AMBER, 1.5),
      f'<path d="M423 40L419.5 32L426.5 32Z" fill="{AMBER}"/>', T(507, 20, 'next unit', 11, DIM, anchor='middle')]
p += [L(14, 190, 832, 190, INK, 2)]
for x in (255, 423, 591, 759):
    p += [L(x + .5, 162, x + .5, 190, BLUE, dash='2 3'), R(x - 2.5, 187, 6, 6, fill=BLUE)]
p += [label(14, 214, 'PLANNER'), T(94, 214, 'spreads what is left over the days to the exam', 12, MID),
      T(832, 214, 'mock exam two days out', 12, INK, True, 'end')]
save('syn-cram', 236, 'System synoptic: CRAM. Course files go to a builder agent that makes a unit map; a tutor teaches each '
     'unit, a checkpoint quiz unlocks the next, and FSRS-7 schedules reviews until the exam.', p)

# --- header
days = json.loads(gh('graphql', '-f', 'query={user(login:"nunera"){contributionsCollection(from:"2026-01-01T00:00:00Z",'
                     'to:"2026-12-31T23:59:59Z"){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}',
                     '--jq', '[.data.user.contributionsCollection.contributionCalendar.weeks[].contributionDays[]]'))
cal = {dt.date.fromisoformat(d['date']): d['contributionCount'] for d in days}
cal = {d: n for d, n in cal.items() if d.year == 2026 and d <= ASOF}
total, active = sum(cal.values()), sum(n > 0 for n in cal.values())
peak = max(cal, key=cal.get)
D = lambda m, d: dt.date(2026, m, d)
legs = [('ICHOR', '25–26 APR', D(4, 25), 1), ('GINSENG', '11–13 SEP', D(9, 11), 1), ('FOXPAW', '01 OCT', D(10, 1), 0),
        ('DETERMINE', '24–25 OCT', D(10, 24), 1), ('PATHS', '30 OCT', D(10, 30), 0), ('CLEANROOM', '07–08 NOV', D(11, 7), 1),
        ('FLACYOU', '10 NOV', D(11, 10), 0), ('CRAM', '07 DEC', D(12, 7), 1)]
hacks = [('HACKMHS 8', D(4, 25), D(4, 26)), ('HACKRICE 16', D(9, 11), D(9, 13)), ('HACKTX', D(10, 24), D(10, 25)), ('HACKUTD', D(11, 7), D(11, 8))]

head = re.search(r'</style>\n(.*?)(?=<line x1="0" y1="112.5")', old, re.S).group(1).rstrip().split('\n')
p = head + [L(0, 112.5, 846, 112.5), label(12, 130, 'PLAN VIEW'),
            T(834, 130, 'ROUTE IN DATE ORDER, NOT TO SCALE, DAYS BETWEEN STARTS', anchor='end')]
step = (846 - 2 * 60) / (len(legs) - 1)
for i, (n, when, day, team) in enumerate(legs):
    x = 60 + i * step
    if i:
        t = f'{(day - legs[i-1][2]).days} D'
        mid, half = x - step / 2, len(t) * 3.3 + 5
        p += [L(x - step + 9, 184, mid - half, 184, PINK, 1.5), L(mid + half, 184, x - 9, 184, PINK, 1.5), T(mid, 188, t, 11, PINK, anchor='middle')]
    p += [label(x + .2, 162, n, fill=INK, bold=True, anchor='middle'),
          f'<path d="M{x:g} 177L{x+7:g} 189L{x-7:g} 189Z" fill="{PINK if team else "none"}" stroke="{PINK}" stroke-width="1.5" stroke-linejoin="miter"/>',
          T(x, 212, when, 11, MID, anchor='middle')]
p += [T(12, 233, 'Hackathon dates, or first commit. Filled: team with @ZacharySF. Open: solo.'), L(0, 240.5, 846, 240.5),
      label(12, 258, 'PROFILE VIEW'), T(834, 258, 'CUMULATIVE CONTRIBUTIONS, 2026', anchor='end')]
px = 720 / ((ASOF - D(1, 1)).days + 1)
X = lambda d: 52 + (d - D(1, 1)).days * px
Y = lambda n: 406 - n * 120 / 700
for n, a, b in hacks:
    p.append(R(round(X(a), 1), 262, round(max(X(b) - X(a) + px, 5), 1), 144, fill=PINK, op='0.26'))
for n in range(100, 701, 100):
    p.append(L(52, round(Y(n)) + .5, 772, round(Y(n)) + .5, GRID, dash='1 4'))
    if n % 200 == 0:
        p.append(T(44, round(Y(n)) + 4, str(n), anchor='end'))
p.append(T(44, 410, '0', anchor='end'))
path, run = 'M52 406', 0
for d in sorted(cal):
    if cal[d]:
        run += cal[d]
        path += f'H{X(d):.1f}V{Y(run):.1f}'
p += [f'<path d="{path}H772" fill="none" stroke="{BLUE}" stroke-width="1.5"/>', L(52, 406.5, 772, 406.5)]
for m in range(1, 13):
    x = round(X(D(m, 1)))
    p += [L(x + .5, 406, x + .5, 411), T(x + 3, 423, D(m, 1).strftime('%b').upper())]
for n, a, b in hacks[:3]:
    p.append(label(round(X(a) - 4.6, 1), 280, n, fill=INK, bold=True, anchor='end'))
p.append(label(round(X(hacks[3][2]) + px + 3.5, 1), 280, 'HACKUTD', fill=INK, bold=True))
p += [T(780, round(Y(total) + 6, 1), str(total), 18, BLUE, True),
      T(12, 440, f'{active} active days. Peak day {cal[peak]} on {peak:%d %b}. Bands: hackathon dates. As of {ASOF}.'.replace(f'{peak:%b}', f'{peak:%b}'.upper()))]
save('header', 452, 'Approach plate for Michael Kryvonis, handle nunera, ECE Texas A&M class of 2030, Galveston TX, stack Rust '
     'Svelte Nix. Plan view: Ichor Apr 25 to 26, ginseng Sep 11 to 13, foxpaw Oct 1, Determine Oct 24 to 25, paths Oct 30, '
     f'cleanroom Nov 7 to 8, FlacYou Nov 10, CRAM Dec 7. Profile view: {total} contributions in 2026 with the four hackathons marked.', p)

# --- recorder
proj = [('Ichor', 'team'), ('ginseng', 'team'), ('foxpaw', 'solo'), ('Determine', 'team'), ('paths', 'solo'),
        ('cleanroom', 'team'), ('FlacYou', 'solo'), ('cram', 'team')]
start, end = D(4, 1), D(12, 31)
wx = lambda d: 146 + (d - start).days * 624 / ((end - start).days + 1)
weeks = {}
for n, _ in proj:
    c = Counter()
    for row in gh('--paginate', f'repos/nunera/{n}/commits?author=nunera&per_page=100',
                  '--jq', '.[]|[.commit.author.date,(.parents|length)]|@tsv').splitlines():
        ts, parents = row.split('\t')
        if int(parents) < 2:
            d = dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone(CT).date()
            c[d - dt.timedelta(days=(d.weekday() + 1) % 7)] += 1
    weeks[n] = c
top = -(-max(max(c.values()) for c in weeks.values()) // 10) * 10
print('weekly peaks', {n: max(c.values()) for n, c in weeks.items()}, 'totals', {n: sum(c.values()) for n, c in weeks.items()}, 'scale', top)
bot = 58 + 56 * len(proj) + 4
H = bot + 92
p = [R(.5, .5, 845, H - 1, stroke=LINE), label(12, 20, f'COMMITS PER WEEK, EVERY CHANNEL 0 TO {top}'), T(834, 20, f'AS OF {ASOF}', anchor='end'), L(0, 30.5, 846, 30.5)]
codes = ('MHS8', 'HR16', 'HTX', 'UTD')
for c, (n, a, b) in zip(codes, hacks):
    w = wx(b) - wx(a) + 624 / 275
    p += [R(round(wx(a), 1), 58, round(w, 1), bot - 58, fill=BLUE, op='0.2'), label(round(wx(a) + w / 2, 1), 52, c, fill=BLUE, bold=True, anchor='middle')]
months = [round(wx(D(m, 1))) for m in range(4, 13)]
p += [L(x + .5, 58, x + .5, bot, GRID, dash='1 3') for x in months]
ww = 7 * 624 / 275 - 1.5
for i, (n, kind) in enumerate(proj):
    base, c = 110 + 56 * i, weeks[n]
    p += [T(12, base - 22, 'CRAM' if n == 'cram' else n, 13, INK, True), T(12, base - 7, kind), L(146, base - 21.5, 770, base - 21.5, GRID, dash='1 4'), L(146, base + .5, 770, base + .5)]
    pk = max(c, key=c.get)
    for wk, k in sorted(c.items()):
        x, h = max(wx(wk), 146) + .75, k * 42 / top
        w = min(ww, 770 - x)
        p.append(R(round(x, 1), round(base - max(h, 1), 1), round(w, 1), round(max(h, 1), 1), fill=INK))
        if wk == pk and k > 1:
            p.append(T(round(x + w / 2, 1), round(base - h - 4, 1), str(k), 11, MID, anchor='middle'))
    s = sum(c.values())
    p += [T(834, base - 22, str(s), 13, INK, True, 'end'), label(834.4, base - 7, 'COMMITS' if s > 1 else 'COMMIT', anchor='end')]
p.append(L(146, bot + .5, 770, bot + .5))
for m, x in zip(range(4, 13), months):
    p += [L(x + .5, bot, x + .5, bot + 6), T(x + 3, bot + 20, f'01 {D(m, 1):%b}'.upper(), 11, MID)]
p.append(L(0, bot + 34.5, 846, bot + 34.5))
for x, c, s in zip((12, 208.8, 418.8, 621.6), codes, ('HackMHS 8, Apr 25–26', 'HackRice 16, Sep 11–13', 'HackTX 2026, Oct 24–25', 'HackUTD 2026, Nov 7–8')):
    p += [label(x, bot + 50, c, fill=BLUE, bold=True), T(x + len(c) * 7 + 8.8, bot + 50, s, 11, MID)]
p.append(T(12, bot + 72, 'Commits by nunera on default branches, merges left out, Sunday-start weeks.'))
save('recorder', H, 'Data recorder: weekly commits per project, April to December 2026, with the four hackathons marked. Commit totals: '
     + ', '.join(f"{'CRAM' if n == 'cram' else n} {sum(weeks[n].values())}" for n, _ in proj) + '.', p)

# --- footer: only the date moves
for v in ('', '.light'):
    f = OUT / f'footer{v}.svg'
    f.write_text(re.sub(r'\d{4}-\d\d-\d\d', str(ASOF), f.read_text()))
