cd /mnt/c/Users/HP/Documents/sdp_f2_wt
source ~/venvs/sdp/bin/activate
export PYTHONHASHSEED=0 PYTHONPATH=src:scripts HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
export OPENROUTER_API_KEY="(read from the repo .env; never printed)"
[ -n "$OPENROUTER_API_KEY" ] || { echo "no key"; exit 3; }
D=/mnt/c/Users/HP/Documents/sdp/output/f2_20261226/run_f2.py
L=/mnt/c/Users/HP/Documents/sdp/output/f2_20261226/run_logs
