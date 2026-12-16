"""A conservative public example that remembers explored cells in one leg."""
from collections import deque


class Agent:
    def reset(self):
        self.visited = set()
        self.blocked = set()

    def solve(self,observation):
        return {"answers":{},"confidence":0}

    def act(self,environment):
        here,n = environment["me"],environment["width"]
        self.visited.add(here)
        self.blocked.update(environment["walls"])
        moves = environment["moves"]
        available = environment["available_actions"]
        if environment["energy"]<3 and "REST" in available:
            return "REST"
        if environment["stock"] and "DELIVER" in available:
            return "DELIVER"
        if environment["stock"] and "TRADE" in available:
            return "TRADE"
        if not environment["stock"]:
            for action in ("LOAD","HARVEST"):
                if action in available:
                    return action
        goals = set(environment["flags"] or [p for p,_ in environment["items"]])
        if environment["carrying"] or environment["stock"]:
            goals = {environment["home"]}
        queue = deque((p,first) for first,p in moves.items() if first!="S")
        seen = {here,*moves.values()}
        fallback = "S"
        while queue:
            cell,first = queue.popleft()
            if cell in goals:
                return first
            if fallback=="S" and cell not in self.visited:
                fallback = first
            x,y = cell%n,cell//n
            for dx,dy in ((0,-1),(1,0),(0,1),(-1,0)):
                if not (0<=x+dx<n and 0<=y+dy<environment["height"]):
                    continue
                other = (y+dy)*n+x+dx
                if other not in seen and other not in self.blocked:
                    seen.add(other)
                    queue.append((other,first))
        return fallback
