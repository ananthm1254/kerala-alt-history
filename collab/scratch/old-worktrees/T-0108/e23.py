import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
sub('tests/test_world_demography_v2.py','("demography", "agriculture", "labour", "disasters", "firms_agent")','("demography", "agriculture", "labour", "disasters", "firms_agent", "phase4")')
sub('tests/test_econ_m_native.py','eng.reads == ("~econ.year", "~econ.plan", "~commodities.month", "~rbk_policy.policy")','eng.reads == ("~econ.year", "~econ.plan", "~commodities.month", "~rbk_policy.policy", "~phase3.month", "~phase4.month")')
