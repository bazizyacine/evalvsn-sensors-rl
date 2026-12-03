# 3-round3 — the fresh-seed series of the third review round

The access-only stack, the rule stack with the channel-access agent alone,
became the article's primary comparison after the results of the main study
and of the ablations of E2, and all its sets in `1-round1` and `2-round2`
reuse the 60 seeds of the main study, on which it was chosen. This
study (study 12 in the comments of the code) measures it again, where the
choice was made, on 60 seeds that no other simulation of the article
has used, twenty per fire: its lead over the rule stack, and the hybrid
stack's gap with it. It is the series of fresh seeds of E2 in the article's
plan. The sets, the seeds, the two tests and what is reported were fixed on
2 December 2026, before the first simulation of the series, and the run
followed them.

## The sets

Three stacks, three fires, GOP 9-3 (`GC-PN-0p03-13`), alarm period T = 9 s,
the 10 × 10 grid of 40 m: 9 sets of 20 simulations, 180 in
all. Each set is the declaration of the reference set of its stack and fire
at GOP 9-3, every column and knob unchanged; only its name and its seeds
differ. `sets.txt` lists the sets by the names `code/campaign/sets.conf`
declares (paths from the root of the repository).

| Stack | Reference set (study) | Set of this series | Fires | Sets (simulations) |
|---|---|---|---|---|
| rules | `…-<fire>-rules` (`0-comparative`) | `…-<fire>-rules-fresh-s12` | F1, F2, F3 | 3 (60) |
| access only | `…-<fire>-rules-onlyA-s10` (`1-round1`) | `…-<fire>-rules-onlyA-fresh-s12` | F1, F2, F3 | 3 (60) |
| hybrid | `…-<fire>-hybrid` (`0-comparative`) | `…-<fire>-hybrid-fresh-s12` | F1, F2, F3 | 3 (60) |

(`…` is `set_AOMDV_QPV_GC-PN-0p03-13_p9-n100-d40`, `<fire>` is `fire`,
`fire2` or `fire3`, F1 to F3.) Set names end in `-fresh-s12`, so that no set
of the other studies is overwritten.

## The seeds

Every set of a fire takes the seeds of
`set_AOMDV_QPV_GC-PN-0p03-13_p9-n100-d40-fresh-<fire>`
(`run_sets.sh --seed-name`): the seed of realisation k is
`cksum("<that name>-<k>") mod 900000 + 1` (`seed_for` in
`code/campaign/run_sets.sh`), so that the three stacks of a fire pair,
realisation by realisation, on the same failure schedule, as in the other
studies. The 60 seeds, the column `seed` of `results/runs.tsv`:

| Fire | r01–r10 | r11–r20 |
|---|---|---|
| F1 | 406832, 190941, 381505, 423451, 168455, 173846, 448842, 88514, 541502, 304926 | 576130, 15379, 350927, 526901, 882537, 831676, 351624, 323376, 34644, 21717 |
| F2 | 437464, 568933, 197561, 383875, 625375, 368270, 79762, 44826, 725670, 554242 | 232382, 371343, 754067, 436649, 31381, 559432, 858780, 420628, 891088, 770281 |
| F3 | 463841, 332308, 765552, 490966, 4618, 262683, 612007, 559343, 716627, 325293 | 804753, 139300, 423392, 19398, 582266, 139115, 506583, 71519, 210659, 540646 |

They are distinct, and none is a seed of the other studies: the 60 of
the main study, which `1-round1` and `2-round2` reuse, and the 4 of
the development runs of `2-round2`.

## The two tests

On the mean PSNR of each simulation (the column `psnr` of
`results/runs.tsv`), paired by seed (fire, realisation) over the
60 seeds:

1. the access-only stack minus the rule stack;
2. the hybrid stack minus the access-only stack.

For each, the mean of the per-seed differences, its two-sided 95 % Student
interval and the two-sided p of the paired Student t
(`paired` in `code/analysis/sensors_rl/common/stats.py`): two single tests
at 0.05, outside the families of Holm's correction. No other test, no test
per fire, no subgroup; the results are reported whatever their sign and
their p. The loss of level M1, the packet loss and the images at or above
28 dB at the sink are given as their mean per stack, descriptive, without a
test. Beside them, for reading only, the report prints the same two
comparisons on the seeds of the main study at GOP 9-3.

`python3 -m sensors_rl report --only fresh`, run from `code/analysis/`
(`code/analysis/sensors_rl/analysis/fresh_seeds.py`), checks the seeds (each
the one `seed_for` gives, shared by the three stacks of its fire and
realisation, none among those of the other studies), then prints the means
and the two tests; `code/analysis/sensors_rl/claims/fresh_seeds.py`
recomputes the numbers the article gives.

## Run and results

Before the series, the first realisation of the three reference sets under
F1 (seed 45026) was replayed with the binaries that ran the second round:
every value of their rows of `runs.tsv`, `images.tsv`, `oracle.tsv` and
`declarations.tsv` in `0-comparative` and `1-round1` came out equal. Each
set of the series was complete at its first run; none ran again.

`results/runs.tsv` holds one row per simulation, with its seed, its routing
counters and its energy (`code/metrics/compile_runs.py`, from each set's
`events.tsv`, `code/metrics/routing_events.py`), each seed checked against
the one the set's log recorded; `results/images.tsv`, `results/oracle.tsv`
and `results/declarations.tsv` hold, per simulation, the loss of each
priority level of each image, the lost packets the connectivity oracle finds
recoverable or not, and what each declaration of a dead neighbor hits. The
compilation pairs the sets on the name of their seeds, from `code/metrics/`:

```bash
python3 compile_runs.py --seed-base=set_AOMDV_QPV_GC-PN-0p03-13_p9-n100-d40-fresh \
  --tables runs,images,oracle,declarations sensors-rl/3-round3
```
