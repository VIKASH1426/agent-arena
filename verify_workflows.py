"""Local integration tests. Temporary data only, never call a model."""
import json, os, sqlite3, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import closing
import workflows as w
import arena
import verify

class WorkflowTests(unittest.TestCase):
    def test_override(self):
        with patch.dict(os.environ,OPENAI_API_KEY='fixture'), patch.object(arena.subprocess,'run') as run:
            with self.assertRaisesRegex(ValueError,'override'):
                arena.accounts()
            run.assert_not_called()

    def test_adapters(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            folder = base/'match'
            w.prepare(folder,base)
            m = json.loads(w.read(folder/'match.json'))
            brief = w.read(folder/'brief.md')
            goal = w.TASK+brief
            data = Path(m['studio'])
            c = Path(m['claude'])
            self.assertEqual(m['brief'],w.digest(brief.encode()))
            self.assertNotEqual(c.parent,data.parent)
            with w.server(data) as (_,api):
                p = api('state',id=m['project'])
                self.assertEqual(p['runs'],0)
                self.assertIn(goal,api('prompt',id=p['id'],task=m['task']))
            with self.assertRaises(ValueError):
                w.studio_build(m,goal)
            with self.assertRaises(FileNotFoundError):
                w.score(folder,m,brief)
            self.assertFalse((folder/'state.json').exists())
            # Synthetic evidence only in this temporary test database.
            code = b'<html>offline fixture only</html>'
            f = Path(p['root'])/'index.html'
            f.write_bytes(code)
            p['runs'] = 1
            p['tasks'][0].update(state='Done',result='fixture',gate='Partial',evidence='fixture',
                                 stamp={'index.html':w.digest(code)})
            with closing(sqlite3.connect(data/'studio.db')) as db:
                with db:
                    db.execute('UPDATE projects SET value=? WHERE id=?',(json.dumps(p),p['id']))
                    db.execute("INSERT INTO jobs VALUES('fixture',?,?,'run','Review',1,2)",(p['id'],m['task']))
            with self.assertRaises(ValueError):
                w.studio_build(m,goal+'changed')
            with patch.object(w,'claude_build',return_value=(code,{})),patch.object(w,'evaluate',verify.test):
                w.score(folder,m,brief)
            page = w.read(folder/'results.html')
            self.assertIn('Claude engineering workflow',page)
            self.assertIn('Vikash Studio 6 workflow',page)
            self.assertEqual(page.count('8 / 8'),2)
            f.write_bytes(code+b'changed')
            with self.assertRaisesRegex(ValueError,'changed'):
                w.studio_build(m,goal)

if __name__=='__main__':
    unittest.main(verbosity=2)
