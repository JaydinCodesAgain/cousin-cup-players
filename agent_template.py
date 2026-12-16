"""Copy this file to my_agent.py and develop your submission there."""

import random


class Agent:
    def reset(self):
        self.latest_evidence = None

    def initialise(self, config):
        if config["protocol"] != 3:
            raise ValueError("This agent expects Cousin Cup protocol 3.")
        self.random = random.Random(17)

    def solve(self, observation):
        quantities = observation["quantities"]
        if {"opening", "collected", "deposit"} <= quantities.keys():
            total = quantities["opening"] + quantities["collected"] - quantities["deposit"]
            return {"answers": {"result": total}, "confidence": 1}
        return {"answers": {}, "confidence": 0}

    def learn(self, feedback):
        self.latest_evidence = feedback["evidence"]

    def act(self, environment):
        actions = environment["available_actions"]
        if environment["energy"] < 3 and "REST" in actions:
            return "REST"
        moves = [action for action in environment["moves"] if action != "S"]
        return self.random.choice(moves) if moves else "S"
