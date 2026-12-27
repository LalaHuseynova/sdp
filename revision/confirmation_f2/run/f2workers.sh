source /mnt/c/Users/HP/AppData/Local/Temp/claude/s/747943874089/scratchpad/f2env.sh
unset OPENROUTER_API_KEY   # retrieval is free; workers never need the key
N=${1:-4}
for i in $(seq 1 $N); do python $D worker > $L/worker_${i}_$(date +%H%M%S).log 2>&1 & sleep 5; done
wait
ls ~/f2_run/claims | wc -l; ls ~/f2_run/claims/*/done 2>/dev/null | wc -l; ls ~/f2_run/claims/*/error.txt 2>/dev/null
