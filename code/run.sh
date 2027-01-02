#!/bin/bash
# The whole test, in order. Needs: pip install -r requirements.txt, RUN=<an empty folder outside git>, DOBOT=<another empty folder outside git>, MUJOCO_GL=egl. About 11 hours on 4 processor cores, no graphics card. The extra test takes about 3 hours more.
# eyes.sha256 names the three released eyes of our run. Another processor makes slightly different ones, and results are opened only once.
# So to repeat the test: copy the folder without .git, empty results/ except planner.json and the people_ files, put your own checksums into eyes.sha256, then run git init and commit.
set -e; cd "$(dirname "$0")"; export MUJOCO_GL=${MUJOCO_GL:-egl} OMP_NUM_THREADS=1; P=${PYTHON:-python}
case $1 in
released) $P world.py recordings; for s in 1 2 3; do OMP_NUM_THREADS=4 $P world.py eye $s; done;;
data) bash real_get.sh;;
practice) $P round.py begin P1; $P round.py finish P1; for t in b c d e; do $P planner.py fit P1; $P round.py finish P1 $t; done; $P planner.py fit P1; $P round.py show P1; for q in evenold smallold few many none much; do $P round.py begin P$q; $P round.py finish P$q; $P round.py show P$q; done; $P real.py rehearse 100 40 8; $P chances.py;;
# from here on the plan has to be frozen
round1a) $P round.py begin 1; for s in 0 1 2 3 4 5 6 7; do $P people.py sheet 1 $s 8 > $RUN/blind$s.md; $P people.py sheet 1 $s 8 errors > $RUN/sees$s.md; done;;   # then the stand-ins choose, people.py save puts their answers into results/, and both files are committed
round1b) $P round.py finish 1; $P round.py open 1;;
round2a) for q in evenold smallold few many none much; do [ -e ../results/round$q.json ] || { $P round.py begin $q; $P round.py finish $q; $P round.py open $q; }; done;;
round2b) $P real.py test;;
verdict) $P round.py verdict;;
# not part of the frozen test: numbers thought of afterwards, and the extra test with a better model
afterwards) $P afterwards.py formulas; $P afterwards.py checks;;
extra) $P afterwards.py practice; $P afterwards.py begin; $P afterwards.py finish; $P afterwards.py open;;   # in a fresh repeat this stops after "practice": commit results/practice, then start this step again
charts) mkdir -p ../results/charts; $P charts.py ../results ../results/charts scene;;
*) echo "released, data, practice, round1a, round1b, round2a, round2b, verdict, afterwards, extra or charts"; exit 1;;
esac
