from zl import _items
def aseq(v): return [dict(x,h=x['ar']) for x in _items(v)]
