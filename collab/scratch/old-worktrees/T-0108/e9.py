import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='kerala_sim/econ/pipeline.py'
sub(p,'''        store = getattr(self, "crop_ratio", None)
        if store is not None and year in store:            # a year replayed after a World load: its ratios as realised (A-EC-G5b)
            ratio = np.asarray(store[year], float)
        else:''','''        store = getattr(self, "crop_ratio", None)
        secs = tuple(SECTORS) if year >= int(self.pp.get("realised_all_from", 9999)) else CROP_SECTORS     # A-EC-P3-5 (T-0109): all 13 sectors from realised_all_from
        if store is not None and year in store:            # a year replayed after a World load: its ratios as realised (A-EC-G5b)
            ratio = np.asarray(store[year], float)
            secs = tuple(SECTORS) if ratio.shape[1] == len(SECTORS) else CROP_SECTORS
        else:''')
sub(p,'''            ratio = np.ones((Y.shape[0], len(CROP_SECTORS)))
            for k, s in enumerate(CROP_SECTORS):''','''            ratio = np.ones((Y.shape[0], len(secs)))
            for k, s in enumerate(secs):''')
sub(p,'''        for k, s in enumerate(CROP_SECTORS):
            Y[:, IX[s]] *= ratio[:, k]''','''        for k, s in enumerate(secs):
            Y[:, IX[s]] *= ratio[:, k]''')
sub('kerala_sim/world/engines/econ.py','''            self.model.crop_ratio = self.crop_ratio             # A-EC-G5b''','''            self.model.pp["realised_all_from"] = _realised_all_from()      # A-EC-P3-5 (T-0109): all 13 sectors close on the realised months from here
            self.model.crop_ratio = self.crop_ratio             # A-EC-G5b''')
