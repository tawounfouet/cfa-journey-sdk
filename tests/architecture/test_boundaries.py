import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from check_architecture import inspect, violations_for

class BoundaryTests(unittest.TestCase):
    def setUp(self):self.allowed={p['import']:set(p['depends_on']) for p in json.loads((ROOT/'contracts/package-boundaries.json').read_text())}
    def test_actual_sources(self):self.assertEqual(inspect(ROOT)['violations'],[])
    def test_forbidden_level_import(self):self.assertTrue(violations_for('import cfa_level1','cfa_level2.module','cfa_level2',self.allowed))
    def test_allowed_core_import(self):self.assertFalse(violations_for('from financial_core.math import tvm','cfa_level2.module','cfa_level2',self.allowed))
    def test_core_reverse_dependency(self):self.assertTrue(violations_for('from cfa_knowledge import synthetic','financial_core.x','financial_core',self.allowed))
    def test_absolute_cross_pathway(self):self.assertTrue(violations_for('from cfa_level3.pathways import private_markets','cfa_level3.pathways.private_wealth.x','cfa_level3.pathways.private_wealth',self.allowed))
    def test_relative_cross_pathway(self):self.assertTrue(violations_for('from .. import private_markets','cfa_level3.pathways.private_wealth.x','cfa_level3.pathways.private_wealth',self.allowed))
