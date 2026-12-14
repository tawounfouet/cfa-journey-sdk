import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from verify_evidence import verify

class ContractSmoke(unittest.TestCase):
    def read(self,name):return json.loads((ROOT/name).read_text())
    def test_vs001_is_proposed(self):
        c=self.read('contracts/vs001.json');self.assertEqual(len(c['symbols']),2);self.assertEqual(sum(map(len,c['scope']['candidate_los'].values())),5);self.assertIs(c['release_allowed'],False);self.assertEqual(c['implementation_status'],'not_implemented')
    def test_adr_not_approved(self):
        a=self.read('docs/adr/decision-log.json')['decisions'];self.assertEqual(len(a),12);self.assertTrue(all(x['status']=='proposed' and x['approver'] is None for x in a))
    def test_backlog_preserved(self):
        t=self.read('docs/backlog-index.json')['tickets'];self.assertEqual(len(t),73);self.assertEqual(len({x['ticket_id'] for x in t}),73);self.assertEqual(sum(len(x['dependencies']) for x in t),169)
    def test_test_plan_not_promoted(self):
        p=self.read('docs/test-plan-index.json');self.assertEqual(len(p['planned_cases']),84);self.assertEqual(len(p['adr_criteria']),39);self.assertTrue(all(x['status']=='not_executed' for x in p['planned_cases']+p['adr_criteria']))
    def test_evidence_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'file';p.write_bytes(b'original'); m={'track':'experimental','release_allowed':False,'mastery_attested':False,'artifacts':[{'path':'file','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}]}
            self.assertEqual(verify(m,root),1);p.write_bytes(b'changed!')
            with self.assertRaises(ValueError):verify(m,root)
    def test_evidence_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            m={'track':'experimental','release_allowed':False,'mastery_attested':False,'artifacts':[{'path':'../file','sha256':'0'*64,'bytes':0}]}
            with self.assertRaises(ValueError):verify(m,Path(tmp))
    def test_release_and_mastery_denied(self):
        m=self.read('contracts/evidence-example.json'); self.assertEqual(verify(m,ROOT),0)
        for change in ({'release_allowed':True},{'mastery_attested':True},{'track':'qualified'}):
            with self.subTest(change=change),self.assertRaises(ValueError):verify(m|change,ROOT)
