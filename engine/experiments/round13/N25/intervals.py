"""Directed rational enclosures using correctly rounded Decimal primitives."""
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F

def decimal_input(x, precision, rounding):
    with localcontext() as c:
        c.prec = precision
        c.rounding = rounding
        return Decimal(x.numerator)/Decimal(x.denominator)

def transcend(x, kind, precision=100):
    x = F(x)
    low = decimal_input(x, precision, ROUND_FLOOR)
    high = decimal_input(x, precision, ROUND_CEILING)
    with localcontext() as c:
        c.prec = precision
        lo = getattr(low, kind)().next_minus()
        hi = getattr(high, kind)().next_plus()
    return F(lo), F(hi)

def exp(x):
    return transcend(x, 'exp')

def ln(x):
    assert x > 0
    return transcend(x, 'ln')

def divide_interval(lo, hi, denlo, denhi):
    assert denlo > 0
    values = [a/b for a in (lo,hi) for b in (denlo,denhi)]
    return min(values), max(values)

def bounds(energies, q, target_energy, contrasts):
    shift = max(energies)
    exponentials = [exp(e-shift) for e in energies]
    zl = sum((x[0] for x in exponentials), F(0))
    zu = sum((x[1] for x in exponentials), F(0))
    logzl, _ = ln(zl)
    _, logzu = ln(zu)
    hl = hu = F(0)
    for p in q:
        if p:
            l,u = ln(p)
            hl -= p*u
            hu -= p*l
    gap = (shift+logzl-target_energy-hu, shift+logzu-target_energy-hl)
    assert gap[1] >= 0, 'invalid entropy bound'
    values = []
    for d in contrasts:
        low = sum((v*(x[0] if v>=0 else x[1]) for v,x in zip(d,exponentials)), F(0))
        high = sum((v*(x[1] if v>=0 else x[0]) for v,x in zip(d,exponentials)), F(0))
        values.append(divide_interval(low,high,zl,zu))
    return gap, values
