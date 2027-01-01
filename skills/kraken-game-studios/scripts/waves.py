"""Generate a reproducible JSON encounter schedule from a designer's point budgets."""
import argparse
import json
import random
import re
from typing import NamedTuple


class Enemy(NamedTuple):
    id: str
    cost: int
    weight: int
    first_wave: int


def enemy_spec(text):
    fields = text.split(':')
    if len(fields) != 4 or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,47}', fields[0]):
        raise argparse.ArgumentTypeError('expected id:cost:weight:first_wave')
    try:
        values = list(map(int, fields[1:]))
    except ValueError:
        raise argparse.ArgumentTypeError('cost, weight and first_wave must be integers')
    if any(n < 1 or n > 50000 for n in values):
        raise argparse.ArgumentTypeError('cost, weight and first_wave must be in 1..50000')
    return Enemy(fields[0], *values)


def allocate(types, budget, wave, rng):
    # Unbounded knapsack. Preserve a feasible continuation after each random pick.
    reachable = bytearray(budget + 1)
    reachable[0] = 1
    for points in range(1, budget + 1):
        reachable[points] = any(
            e.cost <= points and reachable[points - e.cost] for e in types)
    remaining = reachable.rfind(b'\x01')
    first = True
    while remaining:
        options = [e for e in types if e.cost <= remaining and reachable[remaining - e.cost]]
        if first and wave > 1:
            options = [e for e in options if e.first_wave == wave] or options
        ticket = rng.randrange(sum(e.weight for e in options))
        for candidate in options:
            ticket -= candidate.weight
            if ticket < 0:
                break
        yield candidate
        remaining -= candidate.cost
        first = False


def schedule(args, budgets, roster):
    waves = []
    start = 0
    for wave, budget in enumerate(budgets, 1):
        # Separate streams keep lane layout independent of archetype draws.
        types = [e for e in roster if e.first_wave <= wave]
        picks = random.Random(f'{args.seed}/{wave}/types')
        placement = random.Random(f'{args.seed}/{wave}/lanes')
        events = []
        for i, enemy in enumerate(allocate(types, budget, wave, picks)):
            group, slot = divmod(i, args.group)
            if slot == 0:
                lanes = placement.sample(range(args.lanes), args.group)
            offset = group * args.interval_ms
            events.append(dict(id=f'{wave}-{i+1}', enemy=enemy.id, cost=enemy.cost,
                               lane=lanes[slot], group=group + 1, at_ms=start + offset,
                               offset_ms=offset))
        duration = events[-1]['offset_ms'] + args.interval_ms
        spent = sum(e['cost'] for e in events)
        waves.append(dict(wave=wave, budget=budget, spent=spent, unspent=budget - spent,
                          count=len(events), start_ms=start, duration_ms=duration,
                          intensity=round(1000 * spent / duration, 4), events=events))
        start += duration + args.rest_ms
    return dict(schema=1, seed=args.seed, players=args.players, lanes=args.lanes,
                group_limit=args.group, interval_ms=args.interval_ms, rest_ms=args.rest_ms,
                base_budget=args.budget, growth=args.growth, extra_player_pct=args.extra_player_pct,
                intensity_unit='points_per_spawn_second', roster=[e._asdict() for e in roster],
                total_events=sum(w['count'] for w in waves), waves=waves)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, required=True, help='integer seed for replay')
    parser.add_argument('--enemy', type=enemy_spec, action='append', metavar='ID:COST:WEIGHT:FIRST_WAVE',
                        help='repeat to replace the default roster')
    limits = (
        ('players', 1, 1, 64, 'team size'),
        ('waves', 4, 1, 500, 'wave count'),
        ('budget', 6, 1, 50000, 'first solo wave points'),
        ('growth', 3, 0, 50000, 'additional points per wave'),
        ('extra-player-pct', 65, 0, 500, 'extra percent per additional player'),
        ('group', 3, 1, 64, 'maximum simultaneous spawns per group'),
        ('lanes', 3, 1, 64, 'entry lanes'),
        ('interval-ms', 2400, 1, 3600000, 'milliseconds per group'),
        ('rest-ms', 4000, 0, 3600000, 'milliseconds between waves'),
    )
    for flag, default, low, high, meaning in limits:
        parser.add_argument('--' + flag, type=int, default=default,
                            help=f'{meaning} ({low}..{high}, default {default})')
    args = parser.parse_args()
    for flag, _, low, high, _ in limits:
        if not low <= getattr(args, flag.replace('-', '_')) <= high:
            parser.error(f'--{flag} must be in {low}..{high}')
    if abs(args.seed) > 2**53 - 1:
        parser.error('seed must be a JSON-safe integer')
    if args.group > args.lanes:
        parser.error('--group must be <= --lanes, one spawn per lane per group')
    roster = args.enemy or [Enemy('scout', 1, 5, 1), Enemy('guard', 2, 2, 2),
                            Enemy('heavy', 4, 1, 4)]
    if len(roster) > 32 or len({e.id.lower() for e in roster}) != len(roster):
        parser.error('use at most 32 unique enemy IDs, ignoring case')
    scale = 100 + (args.players - 1) * args.extra_player_pct
    budgets = [((args.budget + i * args.growth) * scale + 50) // 100 for i in range(args.waves)]
    if sum(budgets) > 50000:
        parser.error('total encounter budget exceeds 50000 points')
    if not any(e.first_wave == 1 and e.cost <= budgets[0] for e in roster):
        parser.error('wave 1 needs an unlocked and affordable enemy')
    print(json.dumps(schedule(args, budgets, roster), indent=2))


if __name__ == '__main__':
    main()
