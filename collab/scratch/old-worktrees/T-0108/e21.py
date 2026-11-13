import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='tests/test_phase34.py'
sub(p,'''    orig_read = Path.read_text
    if live_from is not None:''','''    orig_read = Path.read_text
    yamlcache.clear()                                   # the override is read through Path.read_text; a cached parse would hide it
    if live_from is not None:''')
sub(p,'''        Path.read_text = orig_read
''','''        Path.read_text = orig_read
        yamlcache.clear()
''')
sub(p,'from kerala_sim import paths\n','from kerala_sim import paths, yamlcache\n')
