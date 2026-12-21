import random
from collections import Counter

BUCKETS = ['0-5', '6-10', '11+']
TEAMS = ['Hyderabad Hawks', 'Vizag Waves']
PLAYERS = ['Arun Dev Ishaan Kiran Ravi Akhil Nikhil Manu Raj Lalit Vinay'.split(),
           'Sam Adi Omar Vijay Rishi Bala Ram Amit Sanju Rahul Kartik'.split()]


def points(choice, total):
    index = 0 if total <= 5 else 1 if total <= 10 else 2
    return [10, 3, 0][abs(BUCKETS.index(choice) - index)]


def start(game=1, innings=1, target=None):
    return dict(game=game, innings=innings, target=target, legal=0, runs=0,
                wickets=0, pair=[0, 1], overRuns=0, started=False, done=False)


def upcoming(last):
    if not last or last['done']:
        return start(last['game'] + 1 if last else 1)
    if last['ended']:
        return start(last['game'], 2, last['runs'] + 1)
    return last.copy()


def delivery(last, outcome=None):
    s = upcoming(last)
    over = s['legal'] // 6 + 1
    outcome = outcome if outcome is not None else random.choices(
        ['0','1','2','3','4','6','W','Wd','Nb'], [26,32,12,1,14,6,5,3,1])[0]
    legal = outcome not in ('Wd','Nb')
    bat = int(outcome) if outcome.isdigit() else 0
    runs = bat + int(not legal)
    a, b = s['pair']
    name = PLAYERS[s['innings']-1][a]
    if not s['started']:
        s['overRuns'] = 0
    s['legal'] += int(legal)
    s['runs'] += runs
    s['overRuns'] += runs
    if outcome == 'W':
        s['wickets'] += 1
        a = s['wickets'] + 1
    if bat % 2:
        a, b = b, a
    complete = legal and s['legal'] % 6 == 0
    if complete:
        a, b = b, a
    ended = s['legal'] >= 120 or s['wickets'] == 10 or (
        s['target'] is not None and s['runs'] >= s['target'])
    label = {'W':'Wicket!', 'Wd':'Wide', 'Nb':'No ball', '0':'Dot ball',
             '4':'Four!', '6':'Six!'}.get(outcome, f"{bat} run" + ('s' if bat != 1 else ''))
    s.update(type='ball', seq=last['seq']+1 if last else 1, over=over,
             team=TEAMS[s['innings']-1], batter=name, pair=[a,b], outcome=outcome,
             bat=bat, ballRuns=runs, isLegal=legal, started=not complete, ended=ended,
             done=ended and s['innings']==2, overs=f"{s['legal']//6}.{s['legal']%6}",
             rate=round(6*s['runs']/s['legal'],2) if s['legal'] else 0,
             commentary=f'{name} · {label}', ai=False)
    return s


def facts(balls):
    last = balls[-1]
    scores = Counter()
    for ball in balls:
        scores[ball['batter']] += ball['bat']
    best = max(scores.values())
    leaders = ', '.join(n for n,v in scores.items() if v == best)
    return dict(top=f'{leaders} · {best} runs (match high).',
                score=f"{last['team']} {last['runs']}/{last['wickets']} in {last['overs']} overs.",
                rate=f"Current run rate {last['rate']:.2f}.",
                target=f"Target {last['target']}." if last['target'] else 'No target yet.',
                sixes=f"Match sixes · {sum(b['bat']==6 for b in balls)}.",
                fours=f"Match fours · {sum(b['bat']==4 for b in balls)}.",
                wickets=f"Current innings · {last['wickets']} wickets.",
                last=last['commentary'])
