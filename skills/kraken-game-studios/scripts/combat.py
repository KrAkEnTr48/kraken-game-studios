"""Compare deterministic melee or firing cycles on an integer simulation clock."""
import argparse
import csv
import json
from fractions import Fraction

FIELDS = ['move','windup','active','recovery','damage','feedback_tick']

def count(value):
    n=int(value)
    if n<0 or n>10**9:
        raise ValueError('tick and health values must be integers between 0 and 1000000000')
    return n

def model(row,args):
    wind, active, recovery, damage, cue = (count(row[k]) for k in FIELDS[1:])
    if not (active and damage):
        raise ValueError("active and damage must be positive")
    if cue >= wind+active+recovery:
        raise ValueError("feedback_tick must be inside cycle")
    duration=wind+active+recovery
    ms=lambda ticks:round(ticks*1000/args.hz,3)
    dmg=max(0,damage-args.armor)
    hits=(args.hp+dmg-1)//dmg if dmg else None
    last_tick=wind+(hits-1)*duration if hits else None
    per_second=Fraction(args.hz,duration)
    out={
        'move':row['move'].strip(),
        'active_ticks_half_open':[wind,wind+active],
        'cycle_ticks':duration,
        'first_hit_ms':ms(wind),
        'active_duration_ms':ms(active),
        'recovery_ms':ms(recovery),
        'cycle_ms':ms(duration),
        'cue_minus_contact_ticks':cue-wind,
        'cue_minus_contact_ms':ms(cue-wind),
        'damage_after_flat_armor':dmg,
        'ideal_sustained_dps':round(float(per_second*dmg),3),
        'hits_to_defeat':hits,
        'ideal_defeat_ms':ms(last_tick) if hits else None,
        'overkill':hits*dmg-args.hp if hits else None,
        'flags':[]
    }
    if not dmg:out['flags'].append('target immune at this armor')
    if cue < wind or cue>=wind+active:out['flags'].append('contact cue outside active ticks')
    if args.window is not None:
        available=(args.window*args.hz)//1000
        count_in_window=max(0,1+(available-wind)//duration)
        out['contacts_by_deadline']=count_in_window
        out['damage_by_deadline']=count_in_window*dmg
        out['target_defeated_by_deadline']=bool(hits and hits<=count_in_window)
    return out

def sequence(moves,args):
    """Play one explicit chain. Keep computing dummy damage after defeat."""
    table={m['move'].casefold():m for m in moves}
    start=total=by_deadline=0
    defeat=None
    timeline=[]
    for i,choice in enumerate(args.sequence):
        m=table.get(choice.strip().casefold())
        if m is None:
            raise ValueError(f'unknown move in sequence: {choice!r}')
        if i:
            start+=args.gap
        contact=start+m['active_ticks_half_open'][0]
        total+=m['damage_after_flat_armor']
        if defeat is None and total>=args.hp:
            defeat=contact
        if args.window is not None and 1000*contact<=args.window*args.hz:
            by_deadline=total
        timeline.append({'move':m['move'],'input_tick':start,'contact_tick':contact,
                         'contact_ms':round(1000*contact/args.hz,3),
                         'cumulative_dummy_damage':total})
        start+=m['cycle_ticks']
    details={'extra_gap_ticks':args.gap,'timeline':timeline,'ideal_defeat_tick':defeat,
             'ideal_defeat_ms':None if defeat is None else round(1000*defeat/args.hz,3)}
    if args.window is not None:
        details.update(damage_by_deadline=by_deadline,target_defeated_by_deadline=by_deadline>=args.hp)
    return details

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input')
    cli.add_argument('--hz',type=count,required=True,help='simulation ticks per second')
    cli.add_argument('--hp',type=count,required=True)
    cli.add_argument('--armor',type=count,default=0,help='flat damage reduction per hit')
    cli.add_argument('--window',type=count,help='inclusive deadline in integer milliseconds from input')
    cli.add_argument('--sequence',nargs='+',metavar='MOVE',help='ordered move names to play once, quote names with spaces')
    cli.add_argument('--gap',type=count,default=0,help='extra simulation ticks between full cycles in the explicit sequence')
    a=cli.parse_args()
    if a.gap and not a.sequence:cli.error('--gap requires --sequence')
    if not a.hz or not a.hp:cli.error('hz and hp must be positive')
    try:
        moves=[]
        seen=set()
        with open(a.input,encoding='utf-8-sig',newline='') as f:
            rows=csv.DictReader(f,strict=True)
            if rows.fieldnames!=FIELDS:raise ValueError('expected '+','.join(FIELDS))
            for row in rows:
                if None in row or any(not (v or '').strip() for v in row.values()):
                    raise ValueError('empty or extra column')
                key=row['move'].casefold().strip()
                if key in seen:raise ValueError('duplicate move')
                seen.add(key)
                moves.append(model(row,a))
        if not moves:raise ValueError('empty move list')
        result={'clock_hz':a.hz,'hp':a.hp,'flat_armor':a.armor,
            'window_ms':a.window,
            'model':'Hypothesis. First active tick hits once. Individual rows repeat a full cycle. An optional sequence plays once with a gap between full cycles. Window damage uses an immortal target.',
            'moves':moves}
        if a.sequence:result['sequence']=sequence(moves,a)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (csv.Error,OSError,ValueError) as e:
        cli.error('row %s: %s'%(rows.line_num if 'rows' in locals() else '?',e))
if __name__=='__main__':
    main()
