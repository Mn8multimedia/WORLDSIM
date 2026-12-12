"""Build the public Enkai WorldSim HTML. Run: python tools/build_share.py."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FIELDS = ("headline", "water_above_normal_ft", "advisories", "closures", "confidence", "fetched")
PUBLIC_HOSTS = {
    "fl511.com", "floridasturnpike.com", "forecastmiami.com",
    "floridadisaster.org", "hellobroward.com",
}
RESTRICTED_CONTENT = re.compile(
    r"sk-ant-[a-z0-9_-]{15,}|tvly-(?:(?:dev|prod)-)?[a-z0-9_-]{20,}"
    r"|\b(?:ANTHROPIC_API_KEY|TAVILY_API_KEY)\b"
    r"|\b(?:gh[pousr]_[a-z0-9]{20,}|github_pat_[a-z0-9_]{20,}|sb_secret_[a-z0-9_-]{15,})"
    r"|\beyJ[a-z0-9_-]{10,}\.eyJ[a-z0-9_-]{10,}\.[a-z0-9_-]{12,}"
    r"|\b(?:authorization:\s*bearer|begin (?:openssh |rsa |ec )?private key)\b"
    r"|\b[a-z]:[\\/](?:labmiami|enkai|users)\b|file://",
    re.IGNORECASE,
)


def public_source(source: dict) -> bool:
    parts = urlsplit(source["url"])
    host = parts.hostname or ""
    return (
        parts.scheme == "https"
        and parts.username is None
        and parts.password is None
        and not parts.query
        and (host.endswith(".gov") or host.removeprefix("www.") in PUBLIC_HOSTS)
    )


def replace_once(content: str, old: str, new: str) -> str:
    if content.count(old) != 1:
        raise ValueError("The share template no longer matches the evacuation page.")
    return content.replace(old, new, 1)


def build() -> None:
    content = (ROOT / "evac" / "index.html").read_text(encoding="utf8")
    saved = json.loads((ROOT / "data" / "live_snapshot.json").read_text(encoding="utf8"))
    snapshot = {field: saved[field] for field in PUBLIC_FIELDS}
    snapshot["sources"] = []
    public_ids = {}
    for source_id, source in enumerate(saved["sources"], 1):
        if public_source(source):
            snapshot["sources"].append({key: source[key] for key in ("title", "url", "method") if key in source})
            public_ids[source_id] = len(snapshot["sources"])
    for closure in snapshot["closures"]:
        closure["source_id"] = public_ids.get(closure.get("source_id"))
    snapshot.update(publicSnapshot=True, snapshot=True)
    payload = json.dumps(snapshot, allow_nan=False).replace("<", r"\u003c")
    start = content.index("async function getBrief(refresh){")
    end = content.index("async function loadLive(refresh){", start)
    content = content[:start] + f"async function getBrief(){{return {payload};}}\n" + content[end:]
    content = replace_once(content, '<button id="refresh">Refresh</button>', "")
    if RESTRICTED_CONTENT.search(content):
        raise ValueError("Potential credential or local path detected in the public build.")
    target = ROOT / "dist" / "share" / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf8", newline="\n")
    print(f"Wrote {target.relative_to(ROOT)} with {len(snapshot['sources'])} public OSINT links.")


if __name__ == "__main__":
    build()
