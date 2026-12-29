import unittest,tempfile,json
from pathlib import Path
import arena
def fake(n,prompt,build):
    return ('<html><p>SIMULATION '+n+'</p></html>' if build else json.dumps({'review':'DEMO ONLY. No code or real browser evaluated.','probes':[{'name':'simulated','steps':[['counts',0,0,0]]}]})),{}
def test(f,probes=None):
    return [['Mock case '+str(i+1),'PASS','Simulated only'] for i in range(8 if probes is None else len(probes))]
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        self.calls=[]
    def call(self,n,p,b):
        self.calls.append((n,p,b))
        return fake(n,p,b)
    def go(self,**opts):
        return arena.run(self.path,'Brief',call=self.call,test=test,fixture=True,**opts)
    def test_cross(self):
        s=self.go()
        self.assertEqual(self.calls[0][1],self.calls[1][1])
        self.assertEqual([c[0] for c in self.calls],['Claude','Codex','Codex','Claude'])
        for i,name in [(2,'Claude'),(3,'Codex')]:
            self.assertIn('SIMULATION '+name,self.calls[i][1])
            self.assertNotIn('SIMULATION '+self.calls[i][0],self.calls[i][1])
        self.assertEqual(len(s['entries']['entry-1']['peer_tests']),1)
        self.go();self.assertEqual(len(self.calls),4)
    def test_resume(self):
        with self.assertRaisesRegex(ValueError,'budget'):self.go(cap=2)
        self.go();self.assertEqual(len(self.calls),4)
    def test_tamper(self):
        self.go()
        (self.path/'entry-1/index.html').write_text('changed')
        with self.assertRaisesRegex(ValueError,'changed'):self.go()
    def test_parse(self):
        s=json.dumps({'type':'item.completed','item':{'type':'agent_message','text':'done'}})
        self.assertEqual(arena.parse('Codex',s)[0],'done')
        self.assertEqual(arena.parse('Claude','{"result":"ok"}')[0],'ok')
        with self.assertRaises(ValueError):arena.parse('Claude','{"is_error":true}')
    def test_malformed(self):
        self.assertEqual(arena.review('invalid')['probes'],[])
    def test_order(self):
        self.go(reverse=True)
        self.assertEqual(self.calls[0][0],'Codex')
    def test_escaping(self):
        s=self.go()
        s['entries']['entry-1']['review']['review']='<script>alert(1)</script>'
        arena.report(self.path,s)
        self.assertNotIn('<script>',arena.read(self.path/'results.html'))
if __name__=='__main__':unittest.main(verbosity=2)
