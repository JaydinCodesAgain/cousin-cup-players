"""Public practice questions, designed independently of the official generator."""
import random

from cup3_public.contract import DISCIPLINES


def examples(seed):
    rng = random.Random(f"cup-iii-practice-v1:{seed}")
    for i,discipline in enumerate(DISCIPLINES):
        for _ in range(3):
            a,b,c = rng.sample(range(3,35),3)
            prompts = (
                ("Add opening float and cash collected, and subtract the bank deposit.",{"opening":a,"collected":b,"deposit":c},a+b-c),
                ("Find the horizontal axis crossing of y=m*x+t.",{"m":a,"t":b},-b/a),
                ("Compute gross gravitational potential energy in joules.",{"mass_kg":a,"gravity_m_s2":10,"height_m":b},10*a*b),
                ("Find the number of comparisons worst case in linear search.",{"length":a},a),
                ("Count records containing duplicate IDs after retaining the first row per ID.",{"ids":[a,b,a,c,b,a]},3),
                ("Find the revenue that gives zero economic profit.",{"explicit_cost":a,"implicit_cost":b},a+b),
                ("Find the integer number of teams required to process the listed cases.",{"cases":a*b+c,"per_team_capacity":b},(a*b+c+b-1)//b),
                ("Convert decimal megabytes to bits.",{"decimal_mb":a},8_000_000*a),
                ("At most one lamp is lit. The listed lamp is on. How many more lamps can be lit?",{"lamps":a,"lit":[1]},0),
                ("Find home expected-goal difference from the two team aggregates.",{"home_xg":a/10,"away_xg":b/10},(a-b)/10),
                ("Find how many person-hours remain after these completed tasks.",{"planned_hours":a+b+c,"completed_hours":[a,b]},c),
                ("Find minimum freight cost where each identical truck is paid per journey.",{"weight_units":a*b,"capacity":a,"journey_cost":c},b*c),
                ("Count case-insensitive exact matches of the token beta after splitting on spaces.",{"document":"Alpha BETA gamma Beta"},2),
                ("Use a majority-class baseline on the old labels. Predict the class of the new item, choosing A on a tie.",{"labels":["A","B","B","B","A"],"new_features":[a,b,c]},"B"),
                ("Compute the expected loss from two independent additive risks.",{"losses":[a,b],"probabilities":[0.2,0.4]},0.2*a+0.4*b),
                ("Convert the difference between day and night readings to watt-hours.",{"day_kWh":a,"night_kWh":b},1000*(a-b)),
            )
            prompt,quantities,answer = prompts[i]
            q = {"discipline":discipline,"level":1,"label":"Foundation","phase":"initial",
                 "prompt":prompt,"quantities":quantities,"requested_outputs":["result"],
                 "constraints":["Use only the quantities supplied."],"units":"As stated.",
                 "available_actions":["answer"]}
            yield q,answer
