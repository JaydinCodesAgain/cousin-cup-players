"""Public compatibility metadata shared by the two independently shipped kits."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

PLAYERS = "cousin-cup-players"
REFEREE = "cousin-cup-referee"
PROTOCOL = 3
STABLE_VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", re.ASCII)
CONTRACT_FILES = ("cup3_public/contract.py", "docs/SCORING.md")


def version_parts(version):
    match = STABLE_VERSION.fullmatch(version) if isinstance(version, str) and len(version) <= 32 else None
    if match is None:
        raise ValueError("Expected a stable MAJOR.MINOR.PATCH release version.")
    return tuple(int(part) for part in match.groups())


def contract_sha256(root):
    digest = hashlib.sha256()
    for filename in CONTRACT_FILES:
        digest.update(filename.encode("ascii") + b"\0")
        # Line-ending changes do not change the public contract fingerprint.
        digest.update((root / filename).read_bytes().replace(b"\r\n", b"\n"))
        digest.update(b"\0")
    return digest.hexdigest()


@dataclass(frozen=True)
class Release:
    repository: str
    version: str
    protocol: int
    ruleset: str
    contract_sha256: str
    minimum_player_version: str | None = None


def read_release(path, repository):
    with Path(path).open("rb") as source:
        raw = source.read(4097)
    if len(raw) > 4096:
        raise ValueError("Release manifest exceeds 4096 bytes.")
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError) as exc:
        raise ValueError(f"Invalid release manifest {path}.") from exc
    fields = {"repository", "version", "protocol", "ruleset", "contract_sha256"}
    if repository == REFEREE:
        fields.add("minimum_player_version")
    if not isinstance(data, dict) or data.keys() != fields or data["repository"] != repository:
        raise ValueError(f"Expected a {repository} release manifest in {path}.")
    release = Release(**data)
    version = version_parts(release.version)
    if type(release.protocol) is not int or release.protocol <= 0:
        raise ValueError("The protocol must be a positive integer.")
    if not isinstance(release.ruleset, str) or not re.fullmatch(r"[0-9]+\.[0-9]+", release.ruleset):
        raise ValueError("Expected a MAJOR.MINOR ruleset ID.")
    if not isinstance(release.contract_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", release.contract_sha256):
        raise ValueError("Expected a lowercase SHA-256 public-contract fingerprint.")
    if repository == REFEREE and version_parts(release.minimum_player_version)[0] != version[0]:
        raise ValueError("The minimum supported player version must share the referee release major.")
    return release


def local_release(root, repository):
    root = Path(root)
    release = read_release(root / "release.json", repository)
    if release.protocol != PROTOCOL or release.contract_sha256 != contract_sha256(root):
        raise ValueError(f"{repository} version metadata disagrees with its installed public contract.")
    return release


def require_compatible(referee, players):
    if referee.repository != REFEREE or players.repository != PLAYERS:
        raise ValueError("Compatibility checks require referee and player releases in that order.")
    player_version = version_parts(players.version)
    if player_version[0] != version_parts(referee.version)[0]:
        raise ValueError(f"Player kit {players.version} has an incompatible release major for referee {referee.version}.")
    if player_version < version_parts(referee.minimum_player_version):
        raise ValueError(f"Player kit {players.version} is older than required {referee.minimum_player_version}.")
    if players.protocol != referee.protocol or players.ruleset != referee.ruleset:
        raise ValueError(f"Player kit {players.version} has an incompatible protocol or ruleset.")
    if players.contract_sha256 != referee.contract_sha256:
        raise ValueError(f"Player kit {players.version} has a different public contract fingerprint.")
