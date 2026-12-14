"""Smoke checks against actual installed wheel distributions, not financial tests."""
import importlib
import importlib.metadata as md
import inspect
from pathlib import Path
import sys
import unittest

PACKAGES={'financial_core':'cfa-journey-financial-core','cfa_level1':'cfa-journey-level1','cfa_level2':'cfa-journey-level2','cfa_level3':'cfa-journey-level3','cfa_knowledge':'cfa-journey-knowledge','cfa_assessment':'cfa-journey-assessment','cfa_learning':'cfa-journey-learning'}

class InstalledSmoke(unittest.TestCase):
    def test_all_imports_from_environment(self):
        self.assertNotEqual(sys.prefix,sys.base_prefix)
        for name,dist in PACKAGES.items():
            with self.subTest(name=name):
                mod=importlib.import_module(name)
                self.assertTrue(Path(mod.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()))
                self.assertEqual(md.version(dist),'0.1.0')
                self.assertEqual(mod.IMPLEMENTATION_STATUS,'scaffold')
                self.assertIs(mod.RELEASE_ALLOWED,False)
    def test_only_expected_distributions(self):
        names={d.metadata['Name'].lower() for d in md.distributions()}
        self.assertTrue(set(PACKAGES.values()) <= names)
        self.assertFalse(names- set(PACKAGES.values())-{'pip','setuptools','wheel'})
    def test_synthetic_resource_is_bundled(self):
        from cfa_knowledge.synthetic import load_demo
        demo=load_demo();self.assertEqual(demo['rights_status'],'synthetic');self.assertIs(demo['release_allowed'],False)
        demo['id']='changed';self.assertEqual(load_demo()['id'],'SYNTH-DEMO-001')
    def test_hpr_signature_and_fail_closed(self):
        from financial_core.math.returns import holding_period_return
        from financial_core.errors import CapabilityNotImplementedError
        self.assertEqual(list(inspect.signature(holding_period_return).parameters),['initial_price','final_price','income'])
        with self.assertRaises(CapabilityNotImplementedError):holding_period_return(80,88,4)
    def test_pv_signature_and_fail_closed(self):
        from financial_core.math.tvm import present_value
        from financial_core.errors import CapabilityNotImplementedError
        self.assertEqual(list(inspect.signature(present_value).parameters),['cashflows','rate'])
        with self.assertRaises(CapabilityNotImplementedError):present_value([0,50,1050],.06)
    def test_pathway_namespaces(self):
        for p in ['portfolio_management','private_markets','private_wealth']:
            with self.subTest(p=p):self.assertIsNotNone(importlib.import_module('cfa_level3.pathways.'+p))
