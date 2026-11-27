"""Standard-form LP for a holder-marginal error radius."""
from fractions import Fraction as F


def build(moment_rows, moment_rhs, advantage):
    worlds = len(advantage)
    moments = len(moment_rows)
    epsilon = worlds
    variables = worlds + 1 + 2*moments + 1
    matrix = []
    rhs = []
    row = [0]*variables
    row[:worlds] = [1]*worlds
    matrix.append(row)
    rhs.append(F(1))
    for i, (moment, value) in enumerate(zip(moment_rows, moment_rhs)):
        for side, sign in enumerate((1, -1)):
            row = [0]*variables
            row[:worlds] = [sign*v for v in moment]
            row[epsilon] = -1
            row[worlds + 1 + 2*i + side] = 1
            matrix.append(row)
            rhs.append(sign*value)
    row = [0]*variables
    row[:worlds] = advantage
    row[-1] = 1
    matrix.append(row)
    rhs.append(F(0))
    cost = [0]*variables
    cost[epsilon] = 1
    return matrix, rhs, cost
