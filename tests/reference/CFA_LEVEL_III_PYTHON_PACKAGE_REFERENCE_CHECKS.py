"""Independent numerical references, not tests of a deployed CFA SDK."""
import math
import statistics
import json
from pathlib import Path


def run():
    results = []
    def check(name, actual, expected, tolerance=1e-9):
        ok = math.isclose(actual, expected, rel_tol=0, abs_tol=tolerance)
        results.append(dict(name=name, actual=actual, expected=expected, absolute_tolerance=tolerance, passed=ok))
    def risk(w):
        return math.sqrt((w*.15)**2+((1-w)*.05)**2+2*w*(1-w)*.2*.15*.05)
    check('Atlas: rendement 30/70', .3*.08+.7*.03, .045)
    check('Atlas: volatilité 30/70', risk(.3), .06228964600958975)
    check('Atlas: volatilité 50/50', risk(.5), .08366600265340755)
    check('Atlas: volatilité 70/30', risk(.7), .10899541274750969)
    best=max(i for i in range(1001) if risk(i/1000)<=.08)
    check('Atlas: poids maximal sur grille',best/1000,.468)
    check('Atlas: rendement optimal grille',.03+.05*best/1000,.0534)
    check('Atlas: contrainte respectée',float(risk(best/1000)<=.08<risk((best+1)/1000)),1)
    check('Ratio de financement',110/100,1.1)
    check('Duration gap ajusté',7-100/110*9, -1.1818181818181817)
    check('DV01 obligation',1000000*5*.0001,500)
    check('Approximation choc de spread',-4*.005,-.02)
    check('Rendement temporel chaîné',1.1*.95-1,.045)
    check('Rendement actif arithmétique',.09-.07,.02)
    # Brinson-Fachler, two sectors. Allocation + selection + interaction.
    wp=[.6,.4]; wb=[.5,.5]; rp=[.12,.04]; rb=[.10,.06]; b=sum(w*r for w,r in zip(wb,rb))
    alloc=sum((p-q)*(r-b) for p,q,r in zip(wp,wb,rb))
    sel=sum(q*(r-s) for q,r,s in zip(wb,rp,rb))
    interaction=sum((p-q)*(r-s) for p,q,r,s in zip(wp,wb,rp,rb))
    check('Brinson allocation',alloc,.004)
    check('Brinson sélection',sel,0)
    check('Brinson interaction',interaction,.004)
    check('Brinson réconciliation',alloc+sel+interaction,sum(w*r for w,r in zip(wp,rp))-b)
    check('Tracking error invariant aux frais additifs constants',statistics.stdev([.01,-.02,.03]),statistics.stdev([.009,-.021,.029]))
    check('Active share',.5*sum(abs(a-b) for a,b in zip([.7,.3],[.5,.5])),.2)
    check('Protective put: payoff hors prime',max(90,100),100)
    check('Swaption payer normalisée',max(.06-.04,0),.02)
    check('Swaption receiver normalisée',max(.04-.06,0),0)
    check('Rendement non couvert en devise domestique',1.10*1.05-1,.155)
    check('DPI',60/100,.6)
    check('RVPI',80/100,.8)
    check('TVPI', (60+80)/100,1.4)
    check('TVPI = DPI + RVPI',(60+80)/100,60/100+80/100)
    check('EV de sortie',20*6,120)
    check('Equity de sortie',120-40,80)
    check('MOIC',80/40,2)
    check('TRI sans flux intermédiaires',2**(.25)-1,.189207115002721)
    check('DSCR',12/8,1.5)
    check('Valorisation immobilière directe',4/.05,80)
    check('Rendement réel exact',1.05/1.02-1,.02941176470588225)
    check('Rendement net fiscalité fictive',.06*(1-.25),.045)
    check('Passif à financer en valeur actuelle',105/1.05,100)
    return results

if __name__ == '__main__':
    results=run()
    for r in results:
        print(('PASS' if r['passed'] else 'FAIL') + ' | ' + r['name'] + ' | ' + str(r['actual']))
    print(f"{sum(r['passed'] for r in results)}/{len(results)} reference checks passed")
    raise SystemExit(0 if all(r['passed'] for r in results) else 1)
