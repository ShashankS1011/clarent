"""House of Quality calculations (stdlib only)."""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
class QFDError(ValueError): pass

def analyze(data):
    if not isinstance(data,dict): raise QFDError("input must be a JSON object")
    needs,reqs,rels=data.get("needs"),data.get("technical_requirements"),data.get("relationships")
    if not isinstance(needs,list) or not needs or not isinstance(reqs,list) or not reqs or not isinstance(rels,list): raise QFDError("needs, technical_requirements and relationships must be lists; needs and requirements cannot be empty")
    def ids(items,label):
        result=[]
        for x in items:
            if not isinstance(x,dict) or not isinstance(x.get("id"),str) or not x["id"].strip(): raise QFDError(f"each {label} needs an id")
            if x["id"] in result: raise QFDError(f"duplicate {label} id: {x['id']}")
            result.append(x["id"])
        return result
    nids=ids(needs,"need"); rids=ids(reqs,"technical requirement")
    weights={}
    for n in needs:
        w=n.get("weight")
        if isinstance(w,bool) or not isinstance(w,int) or not 1<=w<=5: raise QFDError(f"need {n['id']} weight must be an integer from 1 to 5")
        weights[n["id"]]=w
    matrix={}; seen=set()
    for rel in rels:
        if not isinstance(rel,dict): raise QFDError("each relationship must be an object")
        n,r,v=rel.get("need"),rel.get("requirement"),rel.get("value")
        if n not in nids: raise QFDError(f"unknown need: {n}")
        if r not in rids: raise QFDError(f"unknown technical requirement: {r}")
        if (n,r) in seen: raise QFDError(f"duplicate relationship {n}/{r}")
        if v not in (9,3,1): raise QFDError(f"relationship {n}/{r} value must be 9, 3 or 1")
        if not isinstance(rel.get("reason"),str) or not rel["reason"].strip(): raise QFDError(f"relationship {n}/{r} requires a reason")
        seen.add((n,r)); matrix[(n,r)]=v
    absolute={r:sum(weights[n]*matrix.get((n,r),0) for n in nids) for r in rids}
    total=sum(absolute.values())
    ranking=sorted(rids,key=lambda r:(-absolute[r],r))
    roof=data.get("roof",[])
    if not isinstance(roof,list): raise QFDError("roof must be a list")
    negative=[]
    for pair in roof:
        if not isinstance(pair,dict) or pair.get("correlation") not in ("positive","negative"): raise QFDError("roof entries need requirement_a, requirement_b and positive/negative correlation")
        a,b=pair.get("requirement_a"),pair.get("requirement_b")
        if a not in rids or b not in rids: raise QFDError("roof references an unknown technical requirement")
        if a==b: raise QFDError("roof cannot correlate a requirement with itself")
        if pair["correlation"]=="negative" and a in ranking[:3] and b in ranking[:3]: negative.append(pair)
    return {"absolute_importance":absolute,"relative_importance":{r:(absolute[r]/total if total else 0) for r in rids},"ranking":[{"rank":i+1,"id":r,"name":next(x.get("name",r) for x in reqs if x["id"]==r),"absolute":absolute[r],"relative":absolute[r]/total if total else 0} for i,r in enumerate(ranking)],"empty_needs":[n for n in nids if not any((n,r) in matrix for r in rids)],"empty_requirements":[r for r in rids if absolute[r]==0],"negative_roof_top_three":negative}
def main(argv=None):
    p=argparse.ArgumentParser(prog="clarent qfd"); p.add_argument("command",choices=["rank"]); p.add_argument("path"); p.add_argument("--format",choices=["text","json"],default="text"); a=p.parse_args(argv)
    try:r=analyze(json.loads(Path(a.path).read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,QFDError) as e: print(f"error: {e}",file=sys.stderr); return 2
    if a.format=="json": print(json.dumps(r,indent=2))
    else:
        for x in r["ranking"]: print(f"{x['rank']}. {x['id']} {x['name']!r} importance {x['absolute']} ({x['relative']:.0%})")
        for n in r["empty_needs"]: print(f"Unserved need: {n}")
        for x in r["empty_requirements"]: print(f"Unused technical requirement: {x}")
        for x in r["negative_roof_top_three"]: print(f"Negative roof correlation among top three: {x['requirement_a']} / {x['requirement_b']}")
    return 0
