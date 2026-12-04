"""Run a single experiment stage in a fresh process and log its resource usage."""
import json
import resource
import subprocess
import sys
import time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
stage=sys.argv[1]
start=time.perf_counter()
with (root/f'results/raw/{stage}.log').open('w') as out:
    p=subprocess.run([sys.executable,str(root/'scripts/run.py'),stage,*sys.argv[2:]],stdout=out,stderr=subprocess.STDOUT)
r=resource.getrusage(resource.RUSAGE_CHILDREN)
(root/f'results/raw/{stage}_resources.json').write_text(json.dumps(dict(exit_code=p.returncode,wall_seconds=time.perf_counter()-start,
        user_seconds=r.ru_utime,system_seconds=r.ru_stime,peak_rss_kib=r.ru_maxrss),indent=2))
sys.exit(p.returncode)
