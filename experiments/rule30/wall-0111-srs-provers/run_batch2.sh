#!/bin/bash
# Batch 2: long runs on the full system (4 h each) after batch 1's memory-heavy lane has finished.
cd "$(dirname "$0")"
./run_prover.sh matchbox srs/wall0111_rule30.ari 14400 logs/full4h_matchbox.log
./run_prover.sh mnm srs/wall0111_rule90_control.ari 900 logs/control90_mnm.log
./run_prover.sh mnm srs/wall0111_rule30.ari 14400 logs/full4h_mnm.log
until [ -f logs/batch1.done ]; do sleep 60; done
./run_prover.sh aprove srs/toy_relative_yes.ari 600 logs/smoke_toy_aprove_cert.log cert
./run_prover.sh aprove srs/wall0111_rule30.ari 14400 logs/full4h_aprove.log
echo batch2 done > logs/batch2.done
