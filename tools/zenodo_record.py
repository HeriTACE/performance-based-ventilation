"""List the archived versions of the tool on Zenodo with their DOIs (public API, no login).

After a GitHub release, Zenodo needs a few minutes to archive it. The concept DOI (all versions) stays
10.5281/zenodo.24784903; each release gets its own version DOI, e.g. to cite the version of a deliverable.

usage: python tools/zenodo_record.py [record id, default: the concept record 24784903]
Standard library only.
"""
import json
import sys
import urllib.request

CONCEPT = "24784903"


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def main(record=CONCEPT):
    rec = get(f"https://zenodo.org/api/records/{record}")
    concept = rec.get("conceptrecid", record)
    print(f"concept DOI (all versions): {rec.get('conceptdoi')}")
    versions = get(f"https://zenodo.org/api/records/{rec['id']}/versions")["hits"]["hits"]
    for v in sorted(versions, key=lambda v: v["metadata"].get("publication_date", "")):
        m = v["metadata"]
        print(f"  {m.get('version', '?'):>8}  {v['doi']}  {m.get('publication_date')}  "
              f"{(m.get('license') or {}).get('id', '')}  https://zenodo.org/records/{v['id']}")
    if not versions:
        print(f"  no versions found for concept record {concept}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
