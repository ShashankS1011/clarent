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
    # Search row and column permutations for a triangular matrix. Extra all-zero
    # DP columns are harmless; every active column must participate in the ordering.
    from itertools import permutations
    active=[j for j in range(len(dids)) if any(row[j] for row in matrix)]
    def triangular():
        if len(active)>len(fids): return None
        for row_perm in permutations(range(len(fids))):
            for col_perm in permutations(active):
                for direction in ("upper","lower"):
                    valid=True
                    for i,row_index in enumerate(row_perm):
                        for j,col_index in enumerate(col_perm):
                            if matrix[row_index][col_index] and ((direction=="upper" and j<i) or (direction=="lower" and j>i)):
                                valid=False
                                break
                        if not valid: break
                    if valid: return direction,row_perm,col_perm
        return None
    diagonal=(len(fids)==len(dids) and all(sum(row)==1 for row in matrix) and
              all(sum(matrix[i][j] for i in range(len(fids)))==1 for j in range(len(dids))))
    if diagonal:
        classification="uncoupled"; order=list(dids); fr_order=list(fids)
    else:
        tri=triangular()
        if tri:
            classification="decoupled"
            fr_order=[fids[i] for i in tri[1]]
            ordered_cols=tri[2] if tri[0]=="lower" else tuple(reversed(tri[2]))
            order=[dids[j] for j in ordered_cols]+[dids[j] for j in range(len(dids)) if j not in tri[2]]
        else:
            classification="coupled"; order=[]; fr_order=list(fids)
    couplings=[]
    for i,f in enumerate(fids):
        linked=[dids[j] for j,v in enumerate(matrix[i]) if v]
        if len(linked)>1: couplings.append({"fr":f,"design_parameters":linked})
    return {"classification":classification,"matrix":matrix,"fr_ids":fids,"dp_ids":dids,"dp_order":order,"fr_order":fr_order,"couplings":couplings,"warning":warning,"reasons":[{"fr":f,"dp":d,"reason":r} for (f,d),r in reasons.items()]}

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
