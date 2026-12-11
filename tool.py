# Created and owned by Shoukhin.
"""Plan independent workload placement without dispatching work."""
import argparse
from fractions import Fraction
import json

def ident(v):
    if not isinstance(v,str) or not v.strip():
        raise ValueError("nonempty ID required")
    return v

def labels(v):
    if not isinstance(v,list): raise ValueError("labels must be arrays")
    result=[ident(x) for x in v]
    if len(set(result))!=len(result): raise ValueError("duplicate labels")
    return set(result)

def integer(v,lo,hi):
    if type(v) is not int or not lo<=v<=hi:
        raise ValueError("integer outside allowed range")
    return v

def plan(nodes,jobs):
    if not isinstance(nodes,list) or not isinstance(jobs,list):
        raise ValueError("nodes and jobs must be arrays")
    available={}
    for n in nodes:
        if not isinstance(n,dict): raise ValueError("invalid node")
        name=ident(n.get("id"))
        if name in available: raise ValueError("duplicate node ID")
        cpu=integer(n.get("cpu_millicores"),1,10**12)
        mem=integer(n.get("memory_mib"),1,10**12)
        available[name]={"cpu":cpu,"mem":mem,"total_cpu":cpu,"total_mem":mem,"labels":labels(n.get("capabilities",[]))}
    parsed=[]
    seen=set()
    for j in jobs:
        if not isinstance(j,dict): raise ValueError("invalid job")
        name=ident(j.get("id"))
        if name in seen: raise ValueError("duplicate job ID")
        seen.add(name)
        parsed.append((integer(j.get("priority",0),-10**9,10**9),integer(j.get("memory_mib"),1,10**12),
                       integer(j.get("cpu_millicores"),1,10**12),name,labels(j.get("requires",[]))))
    parsed.sort(key=lambda j:(-j[0],-j[1],-j[2],j[3]))
    assignments=[]
    unplaced=[]
    for priority,mem,cpu,name,required in parsed:
        eligible=[]
        capable=False
        for node,remaining in available.items():
            if not required<=remaining["labels"]: continue
            capable=True
            if cpu>remaining["cpu"] or mem>remaining["mem"]: continue
            score=Fraction(remaining["cpu"]-cpu,remaining["total_cpu"])+Fraction(remaining["mem"]-mem,remaining["total_mem"])
            eligible.append((score,node))
        if not eligible:
            unplaced.append({"job":name,"reason":"insufficient_capacity" if capable else "no_capable_node"})
            continue
        _,node=min(eligible)
        available[node]["cpu"]-=cpu
        available[node]["mem"]-=mem
        assignments.append({"job":name,"node":node,"cpu_millicores":cpu,"memory_mib":mem})
    return {"assignments":assignments,"unplaced":unplaced,
            "remaining":[{"node":n,"cpu_millicores":a["cpu"],"memory_mib":a["mem"]} for n,a in sorted(available.items())]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f: x=json.load(f)
        if not isinstance(x,dict): raise ValueError("object required")
        print(json.dumps(plan(x.get("nodes"),x.get("jobs")),indent=2))
    except (OSError,ValueError): p.error("invalid placement inventory")
if __name__=="__main__": main()
