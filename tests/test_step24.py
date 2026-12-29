"""Unit tests use invented texts only. Release checks do not need inference or secrets."""
import unittest,json,hashlib
from pathlib import Path
from scripts.dataset.step24_verifier import process,surface
from scripts.dataset.step24_score import kappa
from scripts.dataset.step24_trace import root,read,lines,base,sha
from scripts.eval.error_analysis_aste import load_semeval_file
class Rules(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(process('Chào buổi sáng .','[]'),([],[],[],[]))
    def test_bad(self):
        b,a,events,flags=process('Hoa sen .','invented|word|NEG\ninvalid')
        self.assertFalse(b or a)
        self.assertTrue(flags[0]['unaligned'] and flags[0]['verbatim_error'] and flags[1]['format_error'])
    def test_boundary_and_negative(self):
        s='Tại phường Hoa Mai , xe máy bị chết máy .'
        b,a,_,_=process(s,'phường Hoa Mai|xe máy bị chết máy|NEG')
        self.assertEqual(surface(s.split(),a[0][0]),'Hoa Mai')
        self.assertEqual(surface(s.split(),a[0][1]),'chết máy')
        self.assertNotEqual(a,b)
    def test_polarity(self):
        s='Đường Hoa Mai không còn ngập .'
        b,a,_,_=process(s,'Đường Hoa Mai|ngập|NEG')
        self.assertEqual(a[0][2],'POS')
        self.assertEqual(surface(s.split(),a[0][1]),'không còn ngập')
    def test_nonoverlap(self):
        v,w,_,_=process('Hoa Mai ngập .','Hoa Mai|Hoa Mai ngập|NEG')
        self.assertFalse(v or w)
    def test_kappa(self):
        a=[[((0,),(1,),'POS'),((2,),(3,),'NEG')]]
        self.assertEqual(kappa(a,a)['kappa'],1)
        self.assertIsNone(kappa(a,[[]])['kappa'])
        self.assertEqual(kappa(a,[[((0,),(1,),'NEG'),((2,),(3,),'POS')]])['kappa'],-1)
    def test_dedup(self):
        b,a,e,f=process('Hoa Mai ngập .','Hoa Mai|ngập|NEG\nHoa Mai|ngập|NEG')
        self.assertEqual((len(b),len(a)),(1,1))
        self.assertTrue(f[1]['duplicate'])
    def test_conservative(self):
        b,a,_,_=process('Tại đường Trúc , mưa ngập sâu .','người dân|ngập sâu|NEG')
        self.assertEqual(len(a),0)
class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sets=root/'sets'
        if not cls.sets.exists():raise unittest.SkipTest('Rebuild step24_release first')
        cls.manifest=read(root/'manifest.json')['sets']
    def test_split(self):
        maps={}
        for i,n in enumerate([5504,3544,5504,1960,1960,1960],1):
            d=self.sets/('H'+str(i))
            ids=read(d/'split_ids.json')['splits']
            self.assertFalse(set(ids['train'])&set(ids['dev']+ids['test']))
            self.assertEqual(len(set(ids['train'])),n)
            for split in ['dev','test']:
                f=split+'_triplets.txt'
                self.assertEqual(sha(base/f),sha(d/f))
            maps[i]=dict(zip(ids['train'],lines(d/'train_triplets.txt'),strict=True))
            self.assertEqual(sha(d/'train_triplets.txt'),self.manifest['H'+str(i)]['files']['train_triplets.txt'])
        self.assertEqual(maps[1],maps[2]|maps[4])
        self.assertEqual(maps[3],maps[2]|maps[6])
        self.assertEqual(list(maps[4]),list(maps[5]))
        self.assertEqual(list(maps[4]),list(maps[6]))
    def test_labels(self):
        sets=[load_semeval_file(self.sets/k/'train_triplets.txt') for k in ['H4','H5','H6']]
        for x,y in sets:
            self.assertEqual(x,sets[0][0])
            self.assertEqual(len(y),1960)
            self.assertTrue(all(set(a).isdisjoint(o) for row in y for a,o,p in row))
        for k,(x,z) in zip(['H5','H6'],sets[1:]):
            g=sets[0][1]
            tp=sum(len(set(a)&set(b)) for a,b in zip(g,z))
            saved=read(root/'scores.json')['metrics'][k]
            self.assertEqual(saved['triplet_strict']['f1'],round(200*tp/sum(len(a)+len(b) for a,b in zip(g,z)),2))
            self.assertEqual(saved['polarity_exact_pair'],kappa(g,z))
    def test_usage(self):
        q=read(root/'timing.json')
        t=read(root/'scores.json')['usage']['total']
        self.assertEqual(len(q),t['calls'])
        self.assertEqual(len(set((r['id'],r['stage']) for r in q)),len(q))
        self.assertEqual(sum(r['usage']['total_tokens'] for r in q),t['total_tokens'])
        self.assertEqual(sum(r['stage']=='H5' for r in q),1960)
        self.assertTrue(all(r['end']>=r['start'] for r in q))
if __name__=='__main__':unittest.main()
