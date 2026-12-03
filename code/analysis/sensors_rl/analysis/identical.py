"""The fire series of E5 against its reference scenario, simulation by
simulation (3 December 2026, third review round): how many of
the 60 simulations of each stack under a variant of the fire are identical to
the simulation of the same seed in the reference scenario (AZ = 1 dB/m,
PF = 0.5, failure instants uniform in the TF = 60 s before the front).

  stacks     the rule, access-only and hybrid stacks of the fire series
             (access_robustness.STACKS and arm), GOP 9-3, T = 9 s, 40 m grid
  pairs      a variant's simulation and the reference scenario's with the
             same fire and realisation, from the runs.tsv of studies 09 to 11
  identical  the same seed, and every measure column of runs.tsv that both
             simulations provide equal as written: the PSNR, the SSIM and the
             losses of mt.dat, the PSNR, SSIM and loss of each image at the
             sink and the routing counters, 77 columns. compile_runs.py
             writes every set's values the same way, so two equal cells are
             the same output at the precision stored. The energy (e_total,
             e_node, lifetime) is left empty in study 10's runs.tsv for the
             sets whose events.tsv has no energy columns, among them the
             rule and hybrid stacks' variants and the access-only stack's
             reference: it is compared in no pair, and the report says how
             many columns each pair compares. This is the strictest criterion
             the stored data allows. The report gives beside it a narrower
             one, PSNR, loss, M1 loss and SSIM alone: under FAILURES it finds at
             most one more identical simulation per stack and variant, and the
             same bounds

The variants of PF and of the distribution of the failure instants
(FAILURES) change, in their sets' declarations, only firefail or
firefaildist (declared_change). In code/campaign/evalvsn.tcl these knobs set
only the failures before combustion: when PF > 0, two draws per node from an
RNG of their own, seeded from the realisation, decide whether the node fails
(the first, against PF) and when (the second, squared under the second
distribution); at PF = 0 no node fails before the front. The text gives, in
the limits (4.4), how many of the 60 simulations of each stack differ from
the reference scenario's under these four variants (failure_bounds);
claims/synthesis.py reads it. report --only identical prints every variant of
the fire series."""
from collections import namedtuple

from ..common import data, paths
from . import access_robustness as ar
from . import robustness

# The key columns of runs.tsv; every other column is a measure.
KEYS = ('set', 'realisation', 'seed', 'arm', 'fire', 'split', 'period', 'dist')
# The narrower criterion: PSNR, loss, M1 loss and SSIM alone.
MAIN = ('psnr', 'pktLoss', 'pktlossM1', 'ssim')
# The variants that change the failures before combustion only: PF = 0, 0.25
# and 0.75, and the second distribution of the failure instants.
FAILURES = ('pf0', 'pf025', 'pf075', 'fd1')
STUDIES = (paths.STUDY_E0, paths.STUDY_R1, paths.STUDY_R2)
LEVELS = {level.key: level for level in ar.SERIES['fire']}

Count = namedtuple('Count', 'pairs seeds identical main columns')

_RUNS = {}


def runs():
    """{(arm, split, period, dist, fire, realisation): row} of the runs.tsv of
    studies 09 to 11, read once; a row without an arm (a set revision.tsv
    does not hold) is left out. Two rows under one key stop it."""
    if not _RUNS:
        for study in STUDIES:
            for r in data.read_tsv(paths.results(study, 'runs.tsv')) or ():
                if not r['arm']:
                    continue
                key = (r['arm'], r['split'], r['period'], r['dist'], r['fire'], r['realisation'])
                if key in _RUNS:
                    raise ValueError('two simulations in runs.tsv under %s' % (key,))
                _RUNS[key] = r
    return _RUNS


def rows(stack, level):
    """{(fire, realisation): row} of a stack at a level of the fire series
    (ar.REFERENCE for the reference scenario)."""
    head = (ar.arm(stack, level), level.split, level.period, level.dist)
    return {k[4:]: r for k, r in runs().items() if k[:4] == head}


def compared(a, b):
    """The measure columns both simulations provide."""
    return [c for c in a if c not in KEYS and a[c] != '' and b.get(c, '') != '']


def same(a, b, columns=None):
    """The two simulations are identical: the same seed and every measure
    column both provide (or the columns given) equal as written."""
    return a['seed'] == b['seed'] and all(a[c] == b[c] for c in (columns or compared(a, b)))


def count(stack, variant):
    """Count of a stack under a variant of the fire series: its pairs, those
    that share their seed, the identical ones, those identical on MAIN alone,
    and the set of the numbers of columns its pairs compare; None while
    either arm lacks some of the 60 seeds."""
    a, b = rows(stack, LEVELS[variant]), rows(stack, ar.REFERENCE)
    if len(a) != data.SEEDS or set(a) != set(b):
        return None
    pairs = [(a[k], b[k]) for k in sorted(a)]
    return Count(len(pairs), sum(x['seed'] == y['seed'] for x, y in pairs), sum(same(x, y) for x, y in pairs),
                 sum(same(x, y, MAIN) for x, y in pairs), {len(compared(x, y)) for x, y in pairs})


def counts(variants=robustness.FIRE_VARIANTS):
    """{(stack, variant): Count} over the stacks of the fire series."""
    return {(s, v): count(s, v) for v in variants for s in ar.STACKS}


def failure_bounds():
    """(fewest, most) simulations of the 60 that differ from the reference
    scenario's, over the three stacks and the four FAILURES; None while an
    arm lacks some of the 60 seeds or a pair does not share its seed."""
    cs = counts(FAILURES)
    if any(c is None or c.seeds != c.pairs for c in cs.values()):
        return None
    differ = [c.pairs - c.identical for c in cs.values()]
    return min(differ), max(differ)


# ------------------------------------------------------------ declarations

def _declarations():
    """{set: (columns 2 to 13, {knob: value})} of code/campaign/sets.conf."""
    out = {}
    for line in open(paths.CONF, encoding='utf-8'):
        f = line.split()
        if f[:1] and f[0].startswith('set_'):
            out[f[0]] = (tuple(f[1:13]), dict(kv.split('=', 1) for kv in f[13].split(',')) if len(f) > 13 else {})
    return out


def declared_change(stack, variant):
    """{knob: (reference, variant)} of the declarations of a stack's sets
    under a variant against the reference scenario's, fire by fire (None: not
    declared; the pairs of the three fires joined by '/' when they differ); a
    column of the declaration other than the knobs that differs is named
    'column N'. None without runs.tsv."""
    conf = _declarations()
    a, b = rows(stack, LEVELS[variant]), rows(stack, ar.REFERENCE)
    if not a or not b:
        return None
    out = {}
    for fire in data.FIRES:
        (ca, ka), (cb, kb) = (conf[next(r['set'] for k, r in d.items() if k[0] == fire)] for d in (a, b))
        for i, (x, y) in enumerate(zip(cb, ca), 2):
            if x != y:
                out.setdefault('column %d' % i, set()).add((x, y))
        for k in sorted(set(ka) | set(kb)):
            if ka.get(k) != kb.get(k):
                out.setdefault(k, set()).add((kb.get(k), ka.get(k)))
    return {k: v.pop() if len(v) == 1 else tuple('/'.join(str(x) for x in side) for side in zip(*sorted(v, key=str)))
            for k, v in out.items()}


# -------------------------------------------------------------------- report

def report():
    """Per variant of the fire series: what its declarations change, then the
    identical simulations of each stack; the bounds of the FAILURES."""
    print('Fire series of E5 against the reference scenario, simulation by simulation (GOP 9-3, T = 9 s, 40 m grid)')
    print('  identical: the same seed and every measure column of runs.tsv both simulations provide, equal as written;')
    if not runs():
        print('  the runs.tsv of studies 09 to 11 are missing')
        return
    print('  in parentheses, identical on %s alone (the narrower criterion);' % ', '.join(MAIN))
    print('  a declared change marked * is not the same for the three stacks')
    cs = counts()
    print('\n  %-7s %-34s' % ('variant', 'declared change (reference -> variant)') + ''.join('%15s' % s for s in ar.STACKS))
    for v in robustness.FIRE_VARIANTS:
        change = declared_change(ar.STACKS[0], v) or {}
        label = ', '.join('%s %s -> %s' % (k, x, y) for k, (x, y) in sorted(change.items())) or '--'
        mark = '' if all(declared_change(s, v) == change for s in ar.STACKS) else ' *'
        cells = ''.join('%15s' % ('%d (%d) of %d' % (c.identical, c.main, c.pairs) if c else 'incomplete')
                        for c in (cs[s, v] for s in ar.STACKS))
        print('  %-7s %-34s' % (v, label + mark) + cells)
    done = [c for c in cs.values() if c]
    columns = ', '.join(str(n) for n in sorted(set().union(*(c.columns for c in done))))
    measures = len([c for c in next(iter(runs().values())) if c not in KEYS])
    print('\n  pairs that share their seed: %d of %d; measure columns compared in a pair: %s of %d'
          % (sum(c.seeds for c in done), sum(c.pairs for c in done), columns, measures))
    bounds = failure_bounds()
    if bounds:
        print('  under %s, %d to %d of the %d simulations of each stack differ from the reference scenario\'s (%d to %d identical)'
              % (', '.join(FAILURES), bounds[0], bounds[1], data.SEEDS, data.SEEDS - bounds[1], data.SEEDS - bounds[0]))
