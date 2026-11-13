import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='tests/test_phase34.py'
sub(p,'''    if live_from is not None:
        I._install_override("phase34.yaml", {"live_from": live_from})
    orig_posts''','''    orig_read = Path.read_text
    if live_from is not None:
        I._install_override("phase34.yaml", {"live_from": live_from})
    orig_posts''')
sub(p,'''        monthly.sector_posts, R.step_month = orig_posts, orig_step
    out["extra_g"]''','''        monthly.sector_posts, R.step_month = orig_posts, orig_step
        Path.read_text = orig_read
    out["extra_g"]''')
sub(p,'import numpy as np\nimport pytest\n','from pathlib import Path\n\nimport numpy as np\nimport pytest\n')
