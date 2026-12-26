"""Immutable CRS execution context and source/task indexes."""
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
