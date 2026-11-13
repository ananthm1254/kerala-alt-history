import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
sub('kerala_sim/world/engines/econ.py','''def _load_adapters() -> dict:''','''def _realised_all_from() -> int:
    from ..phase34 import live_from
    return live_from()


def _load_adapters() -> dict:''')
sub('params/phase34.yaml','''  # A-EC-P3-5: the year closes on the realised months for all 13 sectors (A-EC-G5 extended) from this year
  realised_all_from: 1957
''','''  # A-EC-P3-5: the year closes on the realised months for all 13 sectors (A-EC-G5 extended) from live_from (econ.py sets pp realised_all_from)
''')
