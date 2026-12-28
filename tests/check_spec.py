import csv,json,pathlib,unittest
P=pathlib.Path(__file__).resolve().parents[1]/'specifications'
S=json.loads((P/'screens.json').read_text()); R=S['screens']; T=json.loads((P/'design-tokens.json').read_text())
def contrast(a,b):
    def luminance(s):
    c=[int(s[i:i+2],16)/255 for i in (1,3,5)];return sum(x*y for x,y in zip([v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c],[.2126,.7152,.0722]))
    x,y=sorted([luminance(a),luminance(b)]);return (y+.05)/(x+.05)
    class Spec(unittest.TestCase):
    def test_ids(self):self.assertEqual(len({r['id'] for r in R}),38)
    def test_routes(self):self.assertEqual(len({r['route'] for r in R}),len(R))
    def test_api_count(self):self.assertEqual(len({a for r in R for a in r['api']}),95)
    def test_csv_parity(self):
    with (P/'screens.csv').open() as f: self.assertEqual([x['id'] for x in csv.DictReader(f)],[r['id'] for r in R])
    def test_acceptance(self):
    with (P/'acceptance.csv').open() as f:a=list(csv.DictReader(f));self.assertEqual(len({x['id'] for x in a}),40);self.assertTrue(all(x['screen'] in {r['id'] for r in R} and x['status']=='PENDING' for x in a))
    def test_contrast(self):
    for name in ('light','dark'):
    t=T[name]
    for fg,bg in [('text','surface'),('text','canvas'),('muted','surface'),('muted','canvas'),('primaryText','primary'),('navText','nav'),('success','surface'),('warning','surface'),('danger','surface')]:
        with self.subTest(theme=name,fg=fg,bg=bg):self.assertGreaterEqual(contrast(t[fg],t[bg]),4.5)
    for fg,bg in [('controlBorder','surface'),('focus','surface'),('focus','canvas')]:
        with self.subTest(theme=name,fg=fg,bg=bg):self.assertGreaterEqual(contrast(t[fg],t[bg]),3)
    if __name__=='__main__':unittest.main(verbosity=2)
