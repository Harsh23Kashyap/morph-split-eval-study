"""Accept a draw slip only if its provenance and every value match the site's data.json. Exit 1 otherwise."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def fail(msg):
    print("REJECT", msg)
    sys.exit(1)


def main(path):
    slip = json.load(open(path))
    data_path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
    if not data_path:
        fail("no data.json next to the checker")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("data.json does not match its own sha256")
    if slip.get("schema") != 1 or slip.get("kind") != "draw slip":
        fail("not a draw slip")
    if slip.get("data_sha256") != data["data_sha256"] or slip.get("package_version") != data["package_version"]:
        fail("provenance does not match this data.json")
    known = {c["id"] for c in data["claims"]}
    if not slip.get("claim_ids") or not set(slip["claim_ids"]) <= known:
        fail("claim ids missing or unknown")
    draw = slip.get("draw") or {}
    match = next((d for d in data["draws"] if d["seed"] == draw.get("seed")), None)
    if match is None:
        fail(f"seed {draw.get('seed')} is not one of the sealed draws")
    if match != draw:
        fail(f"draw {draw.get('seed')} values differ from data.json")
    if slip.get("compare_seed") not in {d["seed"] for d in data["draws"]}:
        fail("compare seed is not one of the sealed draws")
    print(f"ACCEPT draw slip seed {draw['seed']}, D {draw['d']:+.4f}, data {data['data_sha256'][:12]}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        fail("usage: check_export.py <slip.json>")
    main(sys.argv[1])
