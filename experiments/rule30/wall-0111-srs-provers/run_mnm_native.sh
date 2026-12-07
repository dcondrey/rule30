#!/bin/bash
# MultumNonMulta 3.25.0 (jar unchanged, SHA-256 3ac75973...) in the native aarch64 image built from
# tools/mnm-arm64/Dockerfile, because the amd64 competition image stalls under Rosetta on this problem.
# usage: run_mnm_native.sh PROBLEM TIMEOUT LOG
cd "$(dirname "$0")"
prob=$(readlink -f "$1"); t=$2; log=$3; dir=$(pwd); img=mnm-arm64:3.25.0
mkdir -p logs/mnm_native_cwd
{
  echo "# tool=mnm-native image=$img id=$(nerdctl image inspect $img --format '{{.Id}}') jar_sha256=$(nerdctl run --rm --entrypoint '' $img sha256sum /bin/MnM-3.25.0.jar | cut -d' ' -f1)"
  echo "# problem=$prob sha256=$(sha256sum "$prob" | cut -d' ' -f1) timeout=$t"
  echo "# start=$(date -u +%FT%TZ)"
} > "$log"
start=$(date +%s); name="srs-mnmnative-$start"
timeout --kill-after=30 "$t" nerdctl run --rm --name "$name" --cpus 4 --memory 15g --entrypoint "" -v "$dir:$dir" -w "$dir/logs/mnm_native_cwd" "$img" \
  java -XX:UseSVE=0 -Xms4G -Xmx12G --enable-preview -XX:+UnlockExperimentalVMOptions -XX:+UseCompactObjectHeaders -jar /bin/MnM-3.25.0.jar "$prob" >> "$log" 2>&1
rc=$?
nerdctl rm -f "$name" > /dev/null 2>&1
echo "# exit=$rc wall_seconds=$(( $(date +%s) - start )) end=$(date -u +%FT%TZ)" >> "$log"
