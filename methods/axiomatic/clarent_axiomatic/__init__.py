"""Deterministic FR–DP design-matrix analysis (stdlib only)."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

class DesignError(ValueError): pass

def analyze(data):
    if not isinstance(data, dict): raise DesignError("input must be a JSON object")
    frs, dps, cells = data.get("functional_requirements"), data.get("design_parameters"), data.get("cells")
    if not isinstance(frs,list) or not frs or not isinstance(dps,list) or not dps or not isinstance(cells,list):
        raise DesignError("functional_requirements, design_parameters and cells must be non-empty/non-empty lists")
    def ids(items, kind):
        out=[]
        for x in items:
            if not isinstance(x,dict) or not isinstance(x.get("id"),str) or not x["id"].strip():
                raise DesignError(f"each {kind} needs a non-empty id")
            if x["id"] in out: raise DesignError(f"duplicate {kind} id: {x['id']}")
            out.append(x["id"])
        return out
    fids=ids(frs,"functional requirement"); dids=ids(dps,"design parameter")
    if len(fids)>len(dids): raise DesignError("more functional requirements than design parameters")
    if len(dids)>len(fids): warning=f"more design parameters ({len(dids)}) than functional requirements ({len(fids)})"
    else: warning=None
    matrix=[[0]*len(dids) for _ in fids]; reasons={}
    for c in cells:
        if not isinstance(c,dict): raise DesignError("each cell must be an object")
        f,d=c.get("fr"),c.get("dp")
        if f not in fids: raise DesignError(f"unknown functional requirement: {f}")
        if d not in dids: raise DesignError(f"unknown design parameter: {d}")
        reason=c.get("reason")
        if not isinstance(reason,str) or not reason.strip(): raise DesignError(f"cell {f}/{d} requires a reason")
        i,j=fids.index(f),dids.index(d)
        if matrix[i][j]: raise DesignError(f"duplicate cell {f}/{d}")
        matrix[i][j]=1; reasons[(f,d)]=reason.strip()
    # For each row permutation and column permutation, seek upper/lower triangular nonzero pattern.
    def triangular(mat):
        n=len(mat)
        for order in ("upper","lower"):
            for perm in __import__("itertools").permutations(range(len(dids)),n):
                ok=True
                for i,row in enumerate(mat):
                    for j,v in enumerate(row):
                        pos=perm.index(j)
                        if v and ((order=="upper" and pos<i) or (order=="lower" and pos>i)): ok=False
                if ok: return order,perm
        return None
    diagonal=all(sum(row)==1 for row in matrix) and all(sum(matrix[i][j] for i in range(len(fids)))==1 for j in range(len(dids))) and len(fids)==len(dids)
    if diagonal: classification="uncoupled"; order=list(dids)
    else:
        tri=triangular(matrix)
        if tri:
            classification="decoupled"; order=[dids[j] for j in tri[1]]
        else:
            classification="coupled"; order=[]
    couplings=[]
    for i,f in enumerate(fids):
        linked=[dids[j] for j,v in enumerate(matrix[i]) if v]
        if len(linked)>1: couplings.append({"fr":f,"design_parameters":linked})
    return {"classification":classification,"matrix":matrix,"fr_ids":fids,"dp_ids":dids,"dp_order":order,"couplings":couplings,"warning":warning,"reasons":[{"fr":f,"dp":d,"reason":r} for (f,d),r in reasons.items()]}

def main(argv=None):
    p=argparse.ArgumentParser(prog="clarent axiomatic"); p.add_argument("command",choices=["check"]); p.add_argument("path"); p.add_argument("--format",choices=["text","json"],default="text"); a=p.parse_args(argv)
    try: result=analyze(json.loads(Path(a.path).read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,DesignError) as e: print(f"error: {e}",file=sys.stderr); return 2
    if a.format=="json": print(json.dumps(result,indent=2))
    else:
        print(result["classification"].capitalize()+(" design" if result["classification"]!="decoupled" else f" design; set DPs in order: {' before '.join(result['dp_order'])}"))
        if result["warning"]: print("Warning: "+result["warning"])
        for c in result["couplings"]: print(f"Coupling: {c['fr']} depends on {', '.join(c['design_parameters'])}")
    return 0
