import GEOparse
g = GEOparse.get_GEO('GSE251778', destdir='data', silent=True)
x = next(iter(g.gsms.values()))
print(x.metadata.keys())
print(x.metadata.get('characteristics_ch1'))
