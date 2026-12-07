#!/bin/bash
# Batch 1: the full system and the Rule 90 control on every relative-termination prover.
cd "$(dirname "$0")"
laneA() { for t in matchbox mnm; do ./run_prover.sh $t srs/wall0111_rule30.ari 3600 logs/full_$t.log; done
          for t in matchbox mnm; do ./run_prover.sh $t srs/wall0111_rule90_control.ari 900 logs/control90_$t.log; done; }
laneB() { for t in aprove natt mint; do ./run_prover.sh $t srs/wall0111_rule30.ari 3600 logs/full_$t.log; done
          for t in aprove natt mint; do ./run_prover.sh $t srs/wall0111_rule90_control.ari 900 logs/control90_$t.log; done; }
laneA & laneB & wait
echo batch1 done > logs/batch1.done
