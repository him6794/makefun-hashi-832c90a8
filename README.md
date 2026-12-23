# Hashi Speed Sprint: Fastest Exact Bridges Solver

My entry for make.fun's
[Hashi Speed Sprint: Fastest Exact Bridges Solver](https://make.fun/bounty/u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8)
($20.23 pool, top 5).

[![make.fun · u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8](https://make.fun/badge/u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8.svg)](https://make.fun/bounty/u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8)
[![rank](https://make.fun/badge/u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8/him6794/makefun-hashi-832c90a8/rank.svg)](https://make.fun/bounty/u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8)
[![reward](https://make.fun/badge/u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8/him6794/makefun-hashi-832c90a8/reward.svg)](https://make.fun/bounty/u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hashi-speed-sprint-fastest-exact-bridges-solver-832c90a8)

## Approach

`main.py` treats each candidate pair (nearest island in one
of the four directions) as a domain of 0–2 bridges and
propagates: an island's degree narrows every incident
domain (the rest must still be able to reach the digit),
crossing pairs cannot both be used, and the graph of
still-possible edges must keep all islands connected. It
then branches on the narrowest domain, trying 2, 1, 0.
It reads each `/input/<id>.in` and writes
`/output/<id>.out`, honouring `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR`. Verified against all 4 public
examples with the kit checker; the 25×24 practice board
solves in ~50 ms. License: MIT — see `LICENSE`.
