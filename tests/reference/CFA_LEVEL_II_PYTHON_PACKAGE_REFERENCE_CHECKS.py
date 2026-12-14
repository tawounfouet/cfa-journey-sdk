"""Independent synthetic reference calculations. Not an implementation of financial_core."""
import json
from math import isclose, exp, log, sqrt, erf, fsum
from statistics import mean, stdev


def run():
    out = []
    def check(name, actual, expected, tolerance=1e-10):
        ok = isclose(actual, expected, rel_tol=0, abs_tol=tolerance)
        out.append(dict(id=f'REF-{len(out)+1:02}', name=name, actual=actual,
                        expected=expected, tolerance=tolerance, status='pass' if ok else 'fail',
                        scope='standalone_reference_calculation'))
    # Orthogonal design: intercept, two predictors; residual vector orthogonal to both.
    x1, x2 = [-1,-1,1,1], [-1,1,-1,1]
    y = [2+3*a-2*b+0.5*a*b for a,b in zip(x1,x2)]
    check('OLS intercept', mean(y), 2)
    check('OLS beta 1', fsum(a*v for a,v in zip(x1,y))/4, 3)
    check('OLS beta 2', fsum(b*v for b,v in zip(x2,y))/4, -2)
    a1 = .2+.5*2-.1*1
    check('AR(2) forecast t+1', a1, 1.1)
    check('AR(2) forecast t+2', .2+.5*a1-.1*2, .55)
    check('AR(2) unconditional mean', .2/(1-.5+.1), 1/3)
    check('FX covered forward quote/base', 1.2*1.05/1.03, 1.2233009708737863)
    check('Growth accounting, log-growth approximation', .35*.04+.65*.02+.01, .037)
    check('WACC', .6*.10+.4*.05*(1-.25), .075)
    fcff=100*(1-.25)+12-20-7
    check('FCFF, EUR million', fcff, 60)
    ev=fcff*1.05/(.09-.05)
    check('FCFF enterprise value, EUR million', ev, 1575)
    check('Equity per share, EUR', (ev-300)/50, 25.5)
    check('Residual income, EUR million', 15-.1*100, 5)
    # Zero-coupon and coupon instrument, annual compounding.
    df1=95/100
    df2=(98-5*df1)/105
    check('Bootstrap second discount factor', df2, 0.8880952380952381)
    check('Bootstrap repricing', 5*df1+105*df2, 98)
    check('One-year forward from discount factors', df1/df2-1, .0697050938337802)
    # Simplified single-period CDS without accrued premium on default.
    check('CDS par premium, survival-paid premium', .02*.6/.98, .012244897959183673)
    check('European put-call parity, residual', (12-8)-(104-100), 0)
    check('NAV premium', 102/100-1, .02)
    check('Property cap-rate value', 6/.075, 80)
    # Worst two losses of ten equal-probability observations; discrete ES.
    losses=sorted([-2,-1,0,1,2,3,4,5,8,10]);check('Historical ES, worst 20 percent', mean(losses[-2:]), 9)
    check('Tracking error, invariant additive shift', stdev([1-.2,-2-.2,3-.2]), stdev([1,-2,3]))
    check('Factor variance plus specific variance', 1.2**2*.04+.01, .0676)
    # Cost deducted once at rebalancing, no leverage.
    check('One-period net wealth after proportional entry cost', 100*(1-.001)*(1+.02), 101.898)
    return out

if __name__ == '__main__':
    results=run()
    print(json.dumps(results, indent=2, allow_nan=False))
    raise SystemExit(any(x['status']!='pass' for x in results))
