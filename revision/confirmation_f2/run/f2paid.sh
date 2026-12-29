source /mnt/c/Users/HP/AppData/Local/Temp/claude/s/747943874089/scratchpad/f2env.sh
python $D stage1 > $L/stage1.log 2>&1 || { echo "stage1 stopped"; tail -5 $L/stage1.log; exit 2; }
tail -2 $L/stage1.log
python $D answers > $L/answers.log 2>&1 &
A=$!
python $D detectors > $L/detectors.log 2>&1; echo "detectors exit $?"; tail -2 $L/detectors.log
wait $A; echo "answers exit $?"; tail -2 $L/answers.log
