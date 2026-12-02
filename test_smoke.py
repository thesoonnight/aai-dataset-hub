import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class SmokeTest(unittest.TestCase):
    def test_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('init.py','hub','catalog_sync.py','ui3.html','web'):
                shutil.copy(Path(__file__).parent / name, root)
            runpy.run_path(str(root/'init.py'))
            w = runpy.run_path(str(root/'web'))
            c, base = w['app'].test_client(), w['base']
            self.assertEqual(c.get(base).status_code, 200)
            info = dict(name='画作',version='v1',topics='国画',count=1,size=3)
            token = c.post(base+'start',json=info).get_data(as_text=True)
            url = base+'transfer/'+token+'/'
            self.assertEqual(c.post(url+'finish').status_code,400)
            self.assertEqual(c.post(url+'file?size=3&path=a.csv',data=b'a,b').status_code,200)
            self.assertEqual(c.post(url+'finish').status_code,200)
            self.assertEqual(c.post(base+'start',json=info).status_code,409)
            self.assertEqual(c.get(base+'browse/1?file=a.csv').json['rows'],[['a','b']])
            self.assertEqual(c.get(base+'browse/1?file=../').status_code,400)
            self.assertEqual(c.post(base+'favorite/1',json={'on':True}).status_code,200)
            self.assertIn('画作',c.get(base+'?scope=mine').get_data(as_text=True))
            folder = root/'data'/'external@v2'
            folder.mkdir()
            result = subprocess.check_output([sys.executable,root/'hub','path','external@v2'],text=True)
            self.assertEqual(result.strip(),str(folder))
