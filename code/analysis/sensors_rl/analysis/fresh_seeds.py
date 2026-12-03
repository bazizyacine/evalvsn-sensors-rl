"""Study 12, the fresh-seed series of the third review round: the rule,
access-only and hybrid stacks at GOP 9-3, T = 9 s, on 60 seeds no other
simulation uses, twenty per fire, read from the study's results/runs.tsv. Its
sets, seeds, tests and secondary measures were fixed before its simulations,
in data/sensors-rl/3-round3/README.md, which rules this module.

  tests      access - rules, the access-only stack minus the rule stack, and
             hybrid - access, the hybrid stack minus the access-only stack:
             the mean PSNR of each simulation, paired by seed over the 60
             seeds (stats.paired: the mean difference, its two-sided 95 %
             Student interval, the p of the paired t); two single tests, no
             correction, no other test
  secondary  the loss of level M1, the packet loss and the images at or above
             28 dB at the sink: their means per stack, descriptive, no test
  beside     the same two comparisons on the 60 seeds of E0 and E2 at GOP 9-3
             (round2.access_gops), for reading only: no test compares them

Every function that tests gives None while a stack lacks some of the 60
seeds; seeds() checks that the series ran on the seeds its README fixes,
paired across the stacks and new. The article takes these results since the
third round (IN_ARTICLE): the plan puts the series' nine sets in E2, the
series of fresh seeds (tables/plan.py), its two tests are single tests of E2
(analysis/assumptions.py), and the claims read them (S15,
claims/fresh_seeds.py)."""
import sys

import sets     # code/metrics, on sys.path by paths

from ..common import data, paths, stats
from ..compile.simulations import FLOOR_DB

# The one switch of the article, as access_robustness.IN_ARTICLE: True since
# the text gives these results (round 3); it puts the nine sets in the plan's
# tables (tables/plan.py) and the two tests among the single tests of E2
# (analysis/assumptions.py). It does not stand on partial data: active() stops.
IN_ARTICLE = True

STACKS = ('rules', 'access', 'hybrid')
ARMS = {'rules': 'rules-fresh-s12', 'access': 'rules-onlyA-fresh-s12', 'hybrid': 'hybrid-fresh-s12'}
COMPARISONS = {'access - rules': ('access', 'rules'), 'hybrid - access': ('hybrid', 'access')}
# The name the series pairs its sets on (run_sets.sh --seed-name=SEED_NAME-<fire>),
# and the one of the 60 seeds of E0 that every other set of the article takes.
SEED_NAME = 'set_AOMDV_QPV_GC-PN-0p03-13_p9-n100-d40-fresh'
E0_SEED_NAME = 'set_AOMDV_QPV_GC-PN-0p03-13_p9-n100-d40'
SIMS = 20
# The measures and their column of runs.tsv; usable counts the images of the
# simulation whose PSNR at the sink reaches FLOOR_DB, as round2.tsv does.
METRICS = (('psnr', 'psnr', 'PSNR (dB)'), ('m1loss', 'pktlossM1', 'M1 loss (%)'), ('loss', 'pktLoss', 'loss (%)'),
           ('usable', None, 'images >= 28 dB'))


def rows():
    """The rows of the study's results/runs.tsv; [] before its compilation."""
    return data.table(paths.results(paths.STUDY_R3, 'runs.tsv')) or []


def _value(r, metric):
    if metric == 'usable':
        return float(sum(1 for c, v in r.items() if c.startswith('psnr_i') and v != '' and float(v) >= FLOOR_DB))
    column = dict((m, c) for m, c, _ in METRICS)[metric]
    return float(r[column]) if r[column] != '' else None


def values(stack, metric='psnr'):
    """{seed: value} of a stack, a seed being (fire, realisation); a cell
    the simulation leaves empty is not a seed."""
    out = {}
    for r in rows():
        if r['arm'] == ARMS[stack] and r['split'] == '9M3D' and r['period'] == 'p9' and r['dist'] == '40':
            v = _value(r, metric)
            if v is not None:
                out[(r['fire'], r['realisation'])] = v
    return out


def complete():
    """The three stacks hold the same 60 seeds."""
    found = [set(values(s)) for s in STACKS]
    return all(len(f) == data.SEEDS and f == found[0] for f in found)


def active():
    """The article takes the series: IN_ARTICLE, which stands only on complete data."""
    if IN_ARTICLE and not complete():
        sys.exit('analysis/fresh_seeds.py: IN_ARTICLE is set while the series lacks seeds: %s'
                 % ', '.join('%s %d of %d' % (s, len(values(s)), data.SEEDS) for s in STACKS))
    return IN_ARTICLE


def test(comparison):
    """Estimate of one of the two comparisons over the 60 seeds, a single
    test; None while a stack lacks some of them."""
    if not complete():
        return None
    a, b = (values(s) for s in COMPARISONS[comparison])
    return stats.paired(a, b)


def mean(stack, metric='psnr'):
    """The mean of a measure over the 60 simulations of a stack, None while
    some are missing."""
    return stats.complete_mean(values(stack, metric).values(), data.SEEDS)


def reference(comparison):
    """The same comparison on the 60 seeds of E0 and E2 at GOP 9-3, as the
    article gives it (round2.access_gops; its p is Holm's over the three
    GOPs there)."""
    from . import round2    # here: round2 reads tables/plan.py, which reads this module
    return round2.access_gops(comparison)['9M3D']


def seeds():
    """dict: rows (simulations in runs.tsv), sets, distinct seeds, those that
    are not the seed sets.seed_for gives realisation i of SEED_NAME-<fire>,
    the (fire, realisation) whose stacks do not share one seed, and the
    seeds the article's other studies (09, 10, 11) hold."""
    token = {v: k for k, v in sets.FIRE.items()}
    rs = [r for r in rows() if r['arm'] in ARMS.values()]
    wrong = [(r['set'], r['realisation'], r['seed']) for r in rs
             if int(r['seed']) != sets.seed_for('%s-%s' % (SEED_NAME, token[r['fire']]), int(r['realisation'][1:]), SIMS)]
    per = {}
    for r in rs:
        per.setdefault((r['fire'], r['realisation']), set()).add(r['seed'])
    unpaired = sorted(k for k, v in per.items() if len(v) != 1)
    fresh = {int(r['seed']) for r in rs}
    used = set()
    for study in (paths.STUDY_E0, paths.STUDY_R1, paths.STUDY_R2):
        used |= {int(r['seed']) for r in data.read_tsv(paths.results(study, 'runs.tsv')) or ()}
    e0 = {sets.seed_for('%s-%s' % (E0_SEED_NAME, t), i, SIMS) for t in token.values() for i in range(1, SIMS + 1)}
    return dict(rows=len(rs), sets=len({r['set'] for r in rs}), seeds=len(fresh), wrong=wrong, unpaired=unpaired,
                used=len(used), e0=len(e0), e0_in_used=len(e0 & used), reused=sorted(fresh & (used | e0)))


def report():
    """The checks of the seeds, the means per stack, the two tests and,
    beside them, the same comparisons on the seeds of E0."""
    from . import round2
    print('The fresh-seed series (study 12, data/sensors-rl/3-round3/README.md): GOP 9-3, T = 9 s, the 40 m grid')
    if not rows():
        print('  no results/runs.tsv yet: the series is not compiled')
        return
    c = seeds()
    print('  %d simulations of %d sets, %d distinct seeds; %d not the seed of %s-<fire>; %d seeds not shared by the three stacks'
          % (c['rows'], c['sets'], c['seeds'], len(c['wrong']), SEED_NAME, len(c['unpaired'])))
    print('  seeds of studies 09 to 11 (runs.tsv): %d, the 60 of E0 among them: %d; fresh seeds among them: %d%s'
          % (c['used'], c['e0_in_used'], len(c['reused']), ' ' + ', '.join(map(str, c['reused'])) if c['reused'] else ''))
    if not complete():
        print('  incomplete: %s' % ', '.join('%s %d of %d seeds' % (s, len(values(s)), data.SEEDS) for s in STACKS))
        return
    print('  means over the 60 seeds (secondary measures descriptive, no test)')
    print('    %-8s' % 'stack' + ''.join('%17s' % name for _, _, name in METRICS))
    for s in STACKS:
        print('    %-8s' % s + ''.join('%17.2f' % mean(s, m) for m, _, _ in METRICS))
    print('  PSNR (dB), paired by seed, two single tests')
    for comparison in COMPARISONS:
        print(round2._line(comparison, test(comparison)))
    print('  beside them, for reading only: the same comparisons on the 60 seeds of E0 and E2, GOP 9-3')
    for comparison in COMPARISONS:
        print(round2._line(comparison, reference(comparison)))
