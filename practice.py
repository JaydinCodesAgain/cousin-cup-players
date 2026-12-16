"""Practice runner for your own reviewed source. Competition uses Docker."""
import argparse
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))

from cup3_public.compatibility import PLAYERS, PROTOCOL, local_release
from cup3_public.contract import ABSTAIN, ARENAS, LIMITS
from cup3_public.practice_arena import scrimmage
from cup3_public.practice_bank import examples


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    version = local_release(ROOT, PLAYERS).version
    cli.add_argument("--version", action="version", version=f"%(prog)s {version}")
    cli.add_argument("--own-code",action="store_true")
    cli.add_argument("--file", type=Path, help="Defaults to my_agent.py if present, or agent_template.py.")
    cli.add_argument("--seed",default="open-practice")
    cli.add_argument("--only",choices=("academic","arena"))
    cli.add_argument("--detail",action="store_true")
    args = cli.parse_args()
    if not sys.flags.isolated or not args.own_code:
        cli.error("Use python -I practice.py --own-code with a file you wrote or reviewed.")
    local_agent = ROOT / "my_agent.py"
    agent_file = args.file or (local_agent if local_agent.is_file() else ROOT / "agent_template.py")
    try:
        code = compile(agent_file.read_bytes(), str(agent_file), "exec")
    except OSError as exc:
        cli.error(str(exc))

    def boot(activity):
        scope = {"__name__":"agent"}
        exec(code,scope)
        if "Agent" in scope:
            agent = scope["Agent"]()
        else:
            from types import SimpleNamespace
            agent = SimpleNamespace(solve=scope.get("solve"),act=scope.get("choose_move"))
        if callable(getattr(agent,"reset",None)):
            agent.reset()
        if callable(getattr(agent,"initialise",None)):
            agent.initialise({"protocol":PROTOCOL,"activity":activity,"limits":LIMITS.copy()})
        return agent

    if args.only!="arena":
        results = {}
        for observation,expected in examples(args.seed):
            try:
                answer = boot("academic").solve(observation)
                value = answer["answers"].get("result") if type(answer.get("answers")) is dict else ABSTAIN
                correct = int(type(value) in (int,float) and math.isclose(expected,value,abs_tol=1e-6)
                              if type(expected) in (int,float) else value==expected)
            except Exception:
                value,correct = None,0
            points,count = results.get(observation["discipline"],(0,0))
            results[observation["discipline"]] = (points+correct,count+1)
            if args.detail:
                print(observation, "answer", value, "reference", expected)
        for discipline,(points,count) in results.items():
            print(f"{discipline:24} {points}/{count}")
    if args.only!="academic":
        for arena,title in ARENAS.items():
            count,faults = scrimmage(boot("arena"),args.seed,arena)
            print(f"{title:24} objective {count} / illegal actions {faults}")


if __name__=="__main__":
    main()
