"""Independent, solo practice boards for protocol and planning exercises."""
import random

from cup3_public.contract import ARENAS


def scrimmage(agent,seed,arena):
    rng = random.Random(f"cup-iii-practice-arena-v1:{seed}:{arena}")
    size,turns = 15,18
    player,home,rival = 16,16,208
    targets = set(rng.sample(range(33,157),16))
    walls = set(rng.sample([p for p in range(32,198) if p%size in (4,8,12) and p not in targets],12))
    owned = set()
    bag = False
    energy,stock,credits,outcome,faults = 8,0,4,0,0
    for t in range(turns):
        x,y = player%size,player//size
        directions = {"U":(0,-1),"D":(0,1),"L":(-1,0),"R":(1,0),"S":(0,0)}
        moves = {a:(y+dy)*size+x+dx for a,(dx,dy) in directions.items()
                 if 0<=x+dx<size and 0<=y+dy<size and (y+dy)*size+x+dx not in walls}
        operations = []
        if arena=="empire":
            operations = (["HARVEST"] if player in targets else [])+(["INVEST","TRADE"] if player==home else [])
        if arena=="supply":
            operations = (["LOAD"] if player in targets else [])+(["DELIVER"] if player==home else [])
        if arena=="survival":
            operations = ["REST"]+(["FORAGE"] if player in targets else [])
        if arena=="territory" and player in targets:
            operations = ["FORTIFY"]
        radius = 4 if arena in ("maze","survival") else size*2
        visible = lambda p:abs(p%size-x)+abs(p//size-y)<=radius
        goal = min(targets,default=home)
        observation = dict(event=arena,title=ARENAS[arena],tier=1,turn=t,turns=turns,
                           width=size,height=size,me=player,rival=rival if visible(rival) else None,
                           home=home,rival_home=rival,score=outcome,rival_score=0,carrying=bag,
                           rival_carrying=False,visibility_radius=radius,walls=sorted(p for p in walls if visible(p)),
                           moves=moves,items=[[p,1] for p in sorted(targets) if visible(p)] if arena in ("gold","parcel") else [],
                           mine=sorted(owned),theirs=[],nodes=sorted(p for p in targets if visible(p)),
                           flags=[goal] if arena in ("maze","relay") else [],next_flags=[],
                           stock=stock,credits=credits,energy=energy,
                           conditions={"demand":2 if t<turns//2 else 3,"wind":0,"hazard_phase":-1},
                           closed_edges=[],available_actions=[*moves,*operations])
        try:
            action = agent.act(observation)
        except Exception:
            action = None
        if type(action) is not str or action not in observation["available_actions"]:
            faults += 1
            continue
        player = moves.get(action,player)
        if arena=="gold" and player in targets or arena in ("maze","relay") and player==goal:
            outcome += 1
            targets.discard(player)
        if arena=="parcel" and player in targets and not bag:
            bag = True
            targets.remove(player)
        if arena=="parcel" and player==home and bag:
            bag = False
            outcome += 1
        if arena=="turf" or arena=="power" and player in targets or action=="FORTIFY":
            owned.add(player)
        if arena in ("turf","power","territory"):
            outcome = len(owned)
        if action in ("HARVEST","LOAD"):
            stock = min(8,stock+2)
        if action in ("TRADE","DELIVER","INVEST") and stock:
            amount = min(stock,observation["conditions"]["demand"])
            stock -= amount
            outcome += amount
        if arena=="survival":
            energy = min(8,max(0,energy+(2 if action in ("REST","FORAGE") else -1)))
            outcome += int(player!=home and energy>0)
    return outcome,faults
