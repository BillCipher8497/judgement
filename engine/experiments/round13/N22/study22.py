"""Three-card fixed-private-continuation tables, with read-only old inputs."""
import json
import sys
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parent / 'N20'))
import study as S
from exact_lp import propose
from reference import structural_worlds, public, deal_index
from bounded_ta import ta_card, clear_mid
np = S.B.np
TAGS = ('S3R4n3_t0', 'S3R4n3_t-1')


def corpus(tag):
    folder = S.ROUND12 / 'N2/results' / tag
    manifest = json.loads((folder / 'posterior_manifest.json').read_text())
    assert S.sha(folder / 'posterior_supports.npz') == manifest['posterior_sha256']
    with np.load(folder / 'posterior_supports.npz') as z:
        data = {k: z[k] for k in ('keys', 'support_offset', 'support_deal_index', 'reach_count')}
    return data


def selection(tag, data):
    old = json.loads((S.ROUND12 / 'N11/results' / tag / 'selection.json').read_text())
    groups = {p: [] for p in range(4)}
    for kid in old['indices']:
        hero, hand, hist = S.B.decode(data['keys'][kid])
        groups[hero].append(kid)
    chosen = {}
    for hero, ids in groups.items():
        chosen[hero] = (ids if len(ids) <= 8 else
                        [ids[int(i)] for i in np.linspace(0, len(ids)-1, 8, dtype=int)])
    return {'by_actor': chosen, 'indices': [i for ids in chosen.values() for i in ids],
            'pilot_indices': [ids[0] for ids in chosen.values() if ids]}


def structure(tag, kid, data):
    g = S.B.game(tag)
    hero, hand, hist = S.B.decode(data['keys'][kid])
    played, _, actor = public(g, hist)
    assert actor == hero and len(set(hand)-set(hist[4:])) == 3
    worlds = list(structural_worlds(g, hero, hand, hist))
    unseen = [c for c in g.deck if c not in hand and c not in hist[4:]]
    opponents = [(hero+k) % 4 for k in (1, 2, 3)]
    owners = np.array([[next(k for k, p in enumerate(opponents) if c in w[p])
                        for c in unseen] for w in worlds], np.uint8)
    first, last = map(int, data['support_offset'][kid:kid+2])
    ids = set(map(int, data['support_deal_index'][first:last]))
    posterior = np.array([i for i, w in enumerate(worlds) if deal_index(g, w) in ids], int)
    assert len(posterior) == int(data['reach_count'][kid]) >= 2
    left, _, trick, _, _, _ = g.replay(worlds[0], hist)
    actions = g.legal_cards(left[hero], trick)
    assert len(actions) >= 2
    return {'game': g, 'hero': hero, 'hand': hand, 'history': hist,
            'worlds': worlds, 'owners': owners, 'posterior': posterior,
            'unseen': unseen, 'actions': actions, 'hit': 10+hist[hero]}


def rollout(g, world, hero, hist, action):
    h = hist + (int(action),)
    while len(h) < 4+4*g.n:
        left, _, trick, _, _, p = g.replay(world, h)
        legal = g.legal_cards(left[p], trick)
        card = legal[0] if len(legal) == 1 else ta_card(g, p, world[p], h)
        assert card in legal
        h += (card,)
    _, bids, _, _, won, _ = g.replay(None, h)
    return int(g.scores(bids, won)[hero])


def maximum_margin_system(moment_rows, rhs, Q, inferior, hit):
    worlds, actions = Q.shape
    variables = worlds + 1 + actions-1
    matrix = [list(row)+[0]*(variables-worlds) for row in moment_rows]
    values = list(rhs)
    cursor = 0
    for other in range(actions):
        if other == inferior:
            continue
        row = [int(Q[w, other])-int(Q[w, inferior]) for w in range(worlds)]
        row += [1] + [int(j == cursor) for j in range(actions-1)]
        matrix.append(row)
        values.append(F(hit))
        cursor += 1
    cost = [0]*variables
    cost[worlds] = -1
    return matrix, values, cost
