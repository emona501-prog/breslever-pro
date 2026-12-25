M = 'Berakhot'
R = [
(6, 'אין פרי בטנה של אשה מתברך אלא מפרי בטנו של איש', '99.1.0', None, dict(s='רבי נתן אומר')),
(3, 'כל שנותיו של דוד לא ראה חלום טוב', '107.0.3', None, dict(s='כל שנותיו של דוד')),
]
MI = [dict(c=r[0], t=r[1], m=M, at=tuple(map(int, r[2].split('.'))), **({'to': tuple(map(int, r[3].split('.')))} if len(r) > 3 and r[3] else {}), **(r[4] if len(r) > 4 else {})) for r in R]
