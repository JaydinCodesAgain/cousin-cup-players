"""Public example. It demonstrates a confidence-bearing answer and legal actions."""
import random


class Agent:
    def initialise(self,config):
        self.config = config
        self.random = random.Random(17)

    def solve(self,observation):
        q = observation["quantities"]
        if {"opening","collected","deposit"}<=q.keys():
            return {"answers":{"result":q["opening"]+q["collected"]-q["deposit"]},"confidence":1}
        return {"answers":{},"confidence":0}

    def act(self,environment):
        moves = environment["moves"]
        if environment["event"]=="survival" and environment["energy"]<3:
            if "REST" in environment["available_actions"]:
                return "REST"
        options = [a for a in moves if a!="S"]
        return self.random.choice(options) if options else "S"

    def learn(self,feedback):
        self.latest_evidence = feedback["evidence"]

    def reset(self):
        self.latest_evidence = None
