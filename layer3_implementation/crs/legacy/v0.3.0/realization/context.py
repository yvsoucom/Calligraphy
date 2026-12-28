"""Immutable CRS execution context and scope-aware WORK/RHYTHM/PERFORMANCE inheritance."""
from dataclasses import dataclass
import hashlib,json

def canonical_json(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def digest(data): return hashlib.sha256(data).hexdigest()
def _walk(node,index):
    key=node.get("node_id")
    if not isinstance(key,str) or not key: raise ValueError("source node missing node_id")
    if key in index: raise ValueError(f"duplicate source node: {key}")
    index[key]=node
    for child in node.get("children",[]): _walk(child,index)

def merge_scope_context(parent,source_node=None,realization_context=None,task_payload=None):
    """Merge ancestor < current source scope < realization scope < stroke task values.

    Domain values remain separated under WORK/RHYTHM/PERFORMANCE and provenance
    context is retained per hierarchy level so overrides are auditable.
    """
    local=dict(parent or {})
    source=(source_node or {}).get("source_context",{})
    level=(source_node or {}).get("node_type","unknown")
    scopes=dict(local.get("source_context_by_level",{})); scopes[level]=source
    local["source_context_by_level"]=scopes
    realized=dict(local.get("realization_context_by_level",{}))
    if realization_context is not None: realized[level]=realization_context
    local["realization_context_by_level"]=realized
    for domain in ("work","rhythm","performance","information","layout","size"):
        value=source.get(domain) if isinstance(source,dict) else None
        if isinstance(value,dict): local[domain]={**(local.get(domain,{}) if isinstance(local.get(domain),dict) else {}),**value}
    if isinstance(realization_context,dict):
        local["realization_scope"]={**(local.get("realization_scope",{}) if isinstance(local.get("realization_scope"),dict) else {}),**realization_context}
    if isinstance(task_payload,dict):
        local["task_scope"]=task_payload
        for domain in ("work","rhythm","performance","information"):
            value=task_payload.get(domain)
            if isinstance(value,dict): local[domain]={**(local.get(domain,{}) if isinstance(local.get(domain),dict) else {}),**value}
    return local

@dataclass(frozen=True)
class RunContext:
    crs:dict
    source_nodes:dict
    tasks_by_source:dict
    crs_sha256:str
    cell_size:float=160.0
    source_canvas_size:float=1024.0
    profile:dict|None=None
    @classmethod
    def build(cls,crs,profile=None):
        nodes={}; _walk(crs["source_hierarchy"],nodes); tasks={}
        for task in crs.get("realization_graph",{}).get("tasks",[]):
            for ref in task.get("source_node_refs",[]): tasks.setdefault(ref,[]).append(task)
        return cls(crs,nodes,tasks,digest(canonical_json(crs)),profile=profile)
    def source_node(self,ref):
        if ref not in self.source_nodes: raise ValueError(f"unresolved source node ref: {ref!r}")
        return self.source_nodes[ref]
    def task_for(self,ref):
        tasks=self.tasks_by_source.get(ref,[])
        return next((t for t in tasks if t.get("task_type")=="calligraphy.stroke_realization"),tasks[0] if tasks else None)
