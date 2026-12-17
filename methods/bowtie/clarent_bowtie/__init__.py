"""Bow-tie barrier validation and path analysis (stdlib only)."""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
class BowtieError(ValueError): pass

def analyze(data):
    if not isinstance(data,dict): raise BowtieError("input must be a JSON object")
    if not isinstance(data.get("top_event"),str) or not data["top_event"].strip(): raise BowtieError("top_event is required")
    threats,cons,barriers=data.get("threats"),data.get("consequences"),data.get("barriers")
    if not all(isinstance(x,list) for x in (threats,cons,barriers)): raise BowtieError("threats, consequences and barriers must be lists")
    def validate_items(items,kind):
        ids=set()
        for x in items:
            if not isinstance(x,dict) or not isinstance(x.get("id"),str) or not x["id"].strip(): raise BowtieError(f"each {kind} needs an id")
            if x["id"] in ids: raise BowtieError(f"duplicate {kind} id: {x['id']}")
            ids.add(x["id"])
        return ids
    tids=validate_items(threats,"threat"); cids=validate_items(cons,"consequence")
    bids=validate_items(barriers,"barrier"); bypath={}
    for b in barriers:
        if b.get("side") not in ("preventive","mitigating"): raise BowtieError(f"barrier {b['id']} side must be preventive or mitigating")
        if not isinstance(b.get("owner"),str) or not b["owner"].strip(): raise BowtieError(f"barrier {b['id']} requires an owner")
        if not isinstance(b.get("check"),str) or not b["check"].strip(): raise BowtieError(f"barrier {b['id']} requires a check")
        refs=b.get("paths")
        if not isinstance(refs,list) or not refs: raise BowtieError(f"barrier {b['id']} requires paths")
        expected=tids if b["side"]=="preventive" else cids
        for ref in refs:
            if ref not in expected: raise BowtieError(f"barrier {b['id']} references unknown {'threat' if b['side']=='preventive' else 'consequence'}: {ref}")
            bypath.setdefault((b["side"],ref),[]).append(b["id"])
    unguarded=[]; single=[]
    for side,items in (("preventive",threats),("mitigating",cons)):
        for item in items:
            ids=bypath.get((side,item["id"]),[])
            entry={"id":item["id"],"name":item.get("name",item["id"]),"barriers":ids}
            if not ids: unguarded.append({"side":side,**entry})
            elif len(ids)==1: single.append({"side":side,**entry})
    deps={}
    for b in barriers:
        for dep in b.get("dependencies",[]):
            if not isinstance(dep,str) or not dep.strip(): raise BowtieError(f"barrier {b['id']} dependencies must be non-empty strings")
            deps.setdefault(dep,[]).append(b["id"])
    shared=[{"dependency":d,"barriers":ids} for d,ids in deps.items() if len(ids)>1]
    return {"top_event":data["top_event"],"unguarded":unguarded,"single_barrier":single,"shared_dependencies":shared}
def main(argv=None):
    p=argparse.ArgumentParser(prog="clarent bowtie"); p.add_argument("command",choices=["check"]); p.add_argument("path"); p.add_argument("--format",choices=["text","json"],default="text"); a=p.parse_args(argv)
    try: r=analyze(json.loads(Path(a.path).read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,BowtieError) as e: print(f"error: {e}",file=sys.stderr); return 2
    if a.format=="json": print(json.dumps(r,indent=2))
    else:
        for x in r["unguarded"]: print(f"Unguarded: {x['side']} path {x['id']} {x['name']!r} has no barrier")
        for x in r["single_barrier"]: print(f"Single barrier: {x['side']} path {x['id']} relies only on {x['barriers'][0]}")
        for x in r["shared_dependencies"]: print(f"Shared dependency: {', '.join(x['barriers'])} depend on {x['dependency']!r}")
        if not any(r[k] for k in ("unguarded","single_barrier","shared_dependencies")): print("No barrier gaps or shared dependencies found.")
    return 0
