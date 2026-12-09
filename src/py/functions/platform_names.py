from unidecode import unidecode

_ALIASES = {
    "pandape": "PandaPé",
    "teamtailor": "TeamTailor",
    "oraclecloud": "Oracle Cloud",
    "oracle cloud": "Oracle Cloud",
    "solides": "Sólides",
    "infojobs": "InfoJobs",
    "inhire": "InHire",
}


def canonical_platform(name: str) -> str:
    """Unifica grafias equivalentes. Nome desconhecido volta sem espaço extra."""
    raw = " ".join((name or "").split())
    key = unidecode(raw).casefold()
    return _ALIASES.get(key, raw)
