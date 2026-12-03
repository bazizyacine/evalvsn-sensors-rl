"""S15: the series of fresh seeds of the third review round (study 12,
analysis/fresh_seeds.py, data/sensors-rl/3-round3/README.md) as the text
gives it, each number recomputed from the study's results/runs.tsv by the
package's functions:

  the series  its three stacks at GOP 9-3, its 60 seeds, twenty per fire,
              that no other simulation uses, its 180 simulations and its two
              single tests (section 2.7), and its line of the plan table
  the tests   the access-only stack minus the rule stack and the hybrid stack
              minus the access-only stack, paired by seed over the 60 seeds,
              single tests (section 3.3); the first again in the limits (4.4)
              and in the conclusions

Its nine sets in the counts of E2 and the seeds of section 2.6 are S12
(claims/methods.py); its two tests in the counts of the tests, S11
(claims/review.py). The same comparisons on the seeds of E0 and E2, which the
study's README gives beside them for reading only, are not tested against
these."""
import glob
import os

from ..analysis import fresh_seeds as fs
from ..common import data, paths
from ..tables import plan
from .checks import gap_checks, table


def _other_seeds():
    """The seeds of every runs.tsv under data/ but the study's own."""
    own = os.path.realpath(paths.results(paths.STUDY_R3, 'runs.tsv'))
    out = set()
    for f in glob.glob(os.path.join(paths.ROOT, 'data', '**', 'runs.tsv'), recursive=True):
        if os.path.realpath(f) != own:
            out |= {int(r['seed']) for r in data.read_tsv(f) or () if r.get('seed', '') != ''}
    return out


def claims(C):
    """Adds the rows of S15 to the Claims C."""
    claim = C.claim
    if not fs.active():
        claim('S15', 'série à graines nouvelles (étude 12) : hors de l\'article', '', [(None, '=', 0, 0)])
        return
    c = fs.seeds()
    access = fs.values('access')
    per_fire = {}
    for fire, _ in access:
        per_fire[fire] = per_fire.get(fire, 0) + 1
    rows = [r for r in fs.rows() if r['arm'] in fs.ARMS.values()]
    at_93 = all((r['split'], r['period'], r['dist']) == ('9M3D', 'p9', '40') for r in rows)
    fresh = {int(r['seed']) for r in rows}
    single = len(fs.COMPARISONS) == 2 and not any('fresh' in f.series.split() for f in plan.FAMILIES)

    # the series, section 2.7
    claim('S15', 'série à graines nouvelles : trois piles au GOP 9-3 (T = 9 s, grille de 40 m) ; graines, vingt par feu, appariées entre '
          'les piles ; aucune dans un autre runs.tsv de data/ ; simulations ; deux tests uniques, hors des familles',
          'Elle mesure trois piles, à règles, à accès seul et hybride, au GOP 9-3 sur 60 graines qu\'aucune autre simulation n\'utilise, '
          'vingt par feu, soit 180 simulations. Deux tests uniques comparent la pile à accès seul à la pile à règles, puis la pile hybride '
          'à la pile à accès seul',
          [(len(fs.STACKS) == 3 and fs.complete() and at_93, '=', True, 0), (c['seeds'], '=', 60, 0), (data.SEEDS, '=', 60, 0),
           (sorted(per_fire.values()) == [20, 20, 20], '=', True, 0), (not c['wrong'] and not c['unpaired'], '=', True, 0),
           (not (fresh & _other_seeds()) and not c['reused'], '=', True, 0), (c['rows'], '=', 180, 0), (single, '=', True, 0)])
    claim('S15', 'tableau du plan, E2 : la série à graines nouvelles, ses graines par feu, ses piles et son GOP ; ses configurations',
          '60 graines inédites, 20 par feu (graines nouvelles) & règles, accès seul, hybride & 9-3',
          [(c['seeds'], '=', 60, 0), (min(per_fire.values()), '=', 20, 0), (max(per_fire.values()), '=', 20, 0),
           (plan.collect()['E2']['fresh']['stacks'] == {'rules', 'access', 'hybrid'}, '=', True, 0),
           (plan.collect()['E2']['fresh']['gops'] == {'9-3'} and c['sets'] == 9, '=', True, 0)],
          source=table('revision-plan'))

    # the two tests, section 3.3
    ar, ha = fs.test('access - rules'), fs.test('hybrid - access')
    text = ('Sur 60 graines nouvelles, au GOP 9-3, la pile à accès seul dépasse aussi la pile à règles (+1,62 dB [1,19 ; 2,05], '
            'p < 0,001, test unique')
    claim('S15', 'PSNR, pile à accès seul − pile à règles, GOP 9-3, 60 graines nouvelles, test unique (résultats)', text,
          gap_checks(ar, text) + [(ar.n, '=', 60, 0), (ar.holm is None, '=', True, 0)])
    text = ('Entre les piles hybride et à accès seul, aucune différence statistiquement significative n\'a été détectée sur ces graines '
            '(−0,08 dB [−0,54 ; 0,38], p = 0,72, test unique')
    claim('S15', 'PSNR, pile hybride − pile à accès seul, GOP 9-3, 60 graines nouvelles, test unique : p ≥ 0,05 (résultats)', text,
          gap_checks(ha, text) + [(ha.n == 60 and ha.holm is None and ha.p >= 0.05, '=', True, 0)])

    # the lead again, in the limits and in the conclusions
    text = ('La pile à accès seul est devenue la comparaison principale après les résultats de l\'étude principale et des ablations, sur '
            'leurs 60 graines. Sur 60 graines nouvelles, au GOP 9-3, son avance sur la pile à règles est de +1,62 dB [1,19 ; 2,05] '
            '(p < 0,001, test unique')
    claim('S15', 'PSNR, pile à accès seul − pile à règles, GOP 9-3, 60 graines nouvelles, test unique ; graines de E0 et E2 (limites)',
          text, gap_checks(ar, text) + [(ar.n, '=', 60, 0), (data.SEEDS, '=', 60, 0)])
    text = 'Sur 60 graines nouvelles, son avance au GOP 9-3 est de +1,62 dB [1,19 ; 2,05] (p < 0,001, test unique'
    claim('S15', 'PSNR, pile à accès seul − pile à règles, GOP 9-3, 60 graines nouvelles, test unique (conclusions)',
          text, gap_checks(ar, text) + [(ar.n, '=', 60, 0)])
