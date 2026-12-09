"""Independent fixed-N power helper for root-paired binary completion; no external modules."""
import argparse
import json
import math
from statistics import NormalDist


def zero_error_upper(n, alpha=.05):
    if not isinstance(n,int) or n <= 0 or not 0 < alpha < 1:
        raise ValueError("need positive independent n and 0<alpha<1")
    return -math.expm1(math.log(alpha) / n)


def exact_paired_p(wins, losses):
    if not all(isinstance(x,int) and x>=0 for x in (wins,losses)): raise ValueError("invalid counts")
    n=wins+losses
    if n==0: return 1.
    return min(1.,2*(sum(math.comb(n,j) for j in range(min(wins,losses)+1)) / 2**n))


def approximate_roots(delta, discordance, alpha=.05, power=.8):
    # Normal planning only. EACH root contributes ONE binary score per model; no repeats.
    if not (0<delta<=discordance<=1 and 0<alpha<1 and 0.5<power<1): raise ValueError("invalid effect assumptions")
    z=NormalDist()
    return math.ceil(((z.inv_cdf(1-alpha/2)*math.sqrt(discordance) + z.inv_cdf(power)*math.sqrt(discordance-delta**2))/delta)**2)

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zero-error-roots',type=int,nargs='+',default=[16,32,128,298,299])
    args=parser.parse_args()
    print(json.dumps({'scope':'statistical design only; no model or evidence of independence',
        'upper95_zero_errors':{n:zero_error_upper(n) for n in args.zero_error_roots},
        'approx_eligible_roots_for_5pp_lift_80pct_power':{str(q):approximate_roots(.05,q) for q in (.10,.25,.50)},
        'assumptions':'iid root each with one predeclared binary score, fixed N, fixed candidate, two-sided 5% alpha; separate holdout for high-impact cases'},indent=2))
