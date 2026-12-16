# Cousin Cup III · Players

The public player kit for the Cousin Cup III AI engineering championship. Use it to develop a single-file Python agent, practice across 16 disciplines and ten arenas, and check the version you plan to submit.

## Install and start

Install Python 3.12. Download and extract the player ZIP or clone this repository. Everything uses the Python standard library. The [dependency file](requirements.txt) records that requirement.

Copy the starter into your own ignored file from the player folder.

```powershell
Copy-Item agent_template.py my_agent.py
python -I practice.py --own-code
python -I test_compatibility.py
```

On macOS or Linux, use `cp agent_template.py my_agent.py`. The practice command uses `my_agent.py` when present and falls back to the tracked starter for an untouched checkout. It executes local trusted code. Use `--file` for a separate reviewed experiment and `--detail` for the worked outputs.

## Update and submit

Keep your implementation in `my_agent.py`. Leave `agent_template.py` as the tracked reference for framework updates. Personal code, training files, trained models and development directories are ignored by Git. Run `git pull --ff-only` from your own clone to update framework files. Review template changes when adapting to a new protocol.

```powershell
git pull --ff-only
python -I practice.py --version
python -I test_compatibility.py
```

Submit your single UTF-8 Python file and the `release.json` from the kit you used. The referee checks both declarations against its supported release major, minimum version, protocol, ruleset and public contract fingerprint. A declared release identifies the kit you used. Automated practice and agent checks still matter.

## Public references

- [Competition categories, arena rules and agent interface](docs/PARTICIPANT.md)
- [Complete scoring criteria](docs/SCORING.md)
- [Release history](CHANGELOG.md)

Maintainers can run `python -I audit_history.py` in a Git checkout to review every reachable commit against its public file list. Review changes to `public-files.txt` before releasing a new version. Run `python -I test_compatibility.py` from a checkout or ZIP.
