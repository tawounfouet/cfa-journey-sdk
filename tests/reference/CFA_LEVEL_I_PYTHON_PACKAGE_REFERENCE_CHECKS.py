"""Synthetic reference campaign reconstructed from the L1 design (not SDK tests).
Historical target values and documented assumptions are preserved. Other fixture
inputs are newly chosen; the original generation script is not available.
Run: python CFA_LEVEL_I_PYTHON_PACKAGE_REFERENCE_CHECKS.py
"""
from decimal import Decimal as D, localcontext
from math import isclose
from statistics import variance
import json


def run():
    out = []
    def check(ref, name, actual, expected, inputs, basis="reconstructed_fixture"):
        a, e = float(actual), float(expected)
        tolerance = 1e-10
        out.append(dict(id=ref, name=name, actual=a, expected=e,
                        absolute_tolerance=tolerance, relative_tolerance=0,
                        inputs=inputs, basis=basis,
                        passed=isclose(a, e, abs_tol=tolerance, rel_tol=0),
                        scope="standalone_reference_not_sdk_test"))
    with localcontext() as ctx:
        ctx.prec = 50
        check('REF-01', 'HPR', (D(88)-80+4)/80, '.15', dict(initial=80, final=88, income=4))
        check('REF-02', 'FV', D(1000)*D('1.05')**2, '1102.5', dict(pv=1000, rate='.05', periods=2))
        check('REF-03', 'PV', D('1102.5')/D('1.05')**2, '1000', dict(fv='1102.5', rate='.05', periods=2))
        check('REF-04', 'Annuity payment zero rate', D(1000)/10, '100', dict(principal=1000, rate=0, periods=10))
        check('REF-05', 'Sample variance', variance([1,2,3]), '1', dict(values=[1,2,3], ddof=1))
        check('REF-06', 'Cross FX', D('1.2')*150, '180', dict(USD_per_EUR='1.2', JPY_per_USD=150, output='JPY_per_EUR'))
        check('REF-07', 'WACC', D('.6')*D('.10')+D('.4')*D('.05')*(1-D('.25')), '.075', dict(equity_weight='.6', debt_weight='.4', equity_cost='.10', debt_cost='.05', tax='.25'))
        check('REF-08', 'Cash conversion cycle', 50+40-30, '60', dict(dio=50,dso=40,dpo=30,unit='days'))
        check('REF-09', 'Gordon DDM', D(5)/(D('.08')-D('.03')), '100', dict(next_dividend=5, required_return='.08', growth='.03'))
        check('REF-10', 'Bond price at par', D(50)/D('1.05')+D(1050)/D('1.05')**2, '1000', dict(face=1000,coupon=50,rate='.05',periods=2))
        check('REF-11', 'Put-call parity residual', (12-7)-(105-100), '0', dict(call=12,put=7,spot=105,discounted_strike=100), 'documented_difference_reconstructed_option_prices')
        check('REF-12', 'Option time value', 8-max(105-100,0), '3', dict(call_price=8,spot=105,strike=100))
        va=D('.6'); vb=D('.4'); sa=D('.1'); sb=D('.05'); rho=D('-.05')
        check('REF-13', 'Portfolio variance', (va*sa)**2+(vb*sb)**2+2*va*vb*rho*sa*sb, '.00388', dict(weights=['.6','.4'], vols=['.1','.05'], rho='-.05', same_period=True))
        check('REF-14', 'Balance residual', 150-100-50, '0', dict(assets=150,liabilities=100,equity=50))
        check('REF-15', 'Sequential performance fee', (D(120)-100-2)*D('.2'), '3.6', dict(gross_value=120,initial_value=100,fixed_fee=2,performance_fee_rate='.2'), 'documented_historical_inputs')
    return out

if __name__ == '__main__':
    results = run()
    print(json.dumps(results, indent=2, allow_nan=False))
    raise SystemExit(0 if all(r['passed'] for r in results) else 1)
