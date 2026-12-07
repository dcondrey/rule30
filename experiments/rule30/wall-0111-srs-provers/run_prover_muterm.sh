#!/bin/bash
# Run one competition prover image on one problem inside the Linux VM.
# usage: run_prover.sh TOOL PROBLEM.ari TIMEOUT_SECONDS LOG [cert]
# The first output line of each prover is its verdict (YES / NO / MAYBE).
set -u
tool=$1; prob=$(readlink -f "$2"); t=$3; log=$4; cert=${5:-}
dir=$(dirname "$prob")
case $tool in
  matchbox) img=jwaldmann/termcomp2026-mbox:27-06-2026.c3
            # the competition wrapper /app/solver uses -M18G; capped at 12G here to stay inside the VM
            cmd=(/app/pure-matchbox +RTS -N4 -M12G -RTS -S /app/c3.strat ${cert:+--cpf} --print-proof --print-lanes --print-stats --category SRS_Relative --timeout "$t" "$prob") ;;
  aprove)   img=jckassing/aprove_solver:aprove_termcomp26_v3
            cmd=(solver --timeout "$t" --category SRS_Relative ${cert:+--cert} "$prob") ;;
  mnm)      img=dieterhofbauer/multumnonmulta:3.25.0
            cmd=(java -jar -Xms4G -Xmx12G --enable-preview -XX:+UnlockExperimentalVMOptions -XX:+UseCompactObjectHeaders /bin/MnM-3.25.0.jar "$prob") ;;
  natt)     img=akihisayamada/natt:termcomp2025.1
            cmd=(sh -c "java -jar /natt/bin/txtr-0.jar /natt/bin/ari.xml.txtr '$prob' | /natt/bin/NaTT.exe") ;;
  muterm)   img=raulgut/muterm-image:term-comp2025
            cmd=(/usr/bin/solver --timeout="$t" --category=SRS_Relative "$prob") ;;
  mint)     img=tspn/mint-termcomp:2026
            cmd=(/usr/local/bin/solver --timeout "$t" --category SRS_Relative "$prob") ;;
  *) echo "unknown tool $tool" >&2; exit 2 ;;
esac
{
  echo "# tool=$tool image=$img digest=$(nerdctl image inspect "$img" --format '{{index .RepoDigests 0}}')"
  echo "# problem=$prob sha256=$(sha256sum "$prob" | cut -d' ' -f1) timeout=$t cert=${cert:-no}"
  echo "# start=$(date -u +%FT%TZ)"
} > "$log"
start=$(date +%s)
name="srs-$tool-$$-$start"
timeout --kill-after=30 $((t + 60)) nerdctl run --rm --name "$name" --cpus 4 --memory 16g --entrypoint "" -v "$dir:$dir" -w "$dir" "$img" "${cmd[@]}" >> "$log" 2>&1
rc=$?
# timeout only stops the client; the container itself has to be removed
nerdctl rm -f "$name" > /dev/null 2>&1
echo "# exit=$rc wall_seconds=$(( $(date +%s) - start )) end=$(date -u +%FT%TZ)" >> "$log"
