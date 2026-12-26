"""Validated source geometry extraction and non-mutating coordinate transforms."""
def source_median_points(node,cell_size=160.0,source_canvas_size=1024.0):
    ctx=node.get("source_context",{}); info=ctx.get("information",{}) if isinstance(ctx,dict) else {}
    attrs=info.get("attributes",{}) if isinstance(info,dict) else {}
    if not isinstance(attrs,dict): return None,{}
    meta={k:attrs.get(k) for k in ("geometry_format","coordinate_space","source_dataset","source_glyph_record","source_blob_sha")}
    meta.update({"source_refs":info.get("source_refs",[]),"provenance_refs":info.get("provenance_refs",[]),
                 "epistemic_status":info.get("epistemic_status"),
                 "geometry_path_present":isinstance(attrs.get("geometry_path"),str)})
    points=attrs.get("median_points")
    if not isinstance(points,list) or len(points)<2: return None,meta
    result=[]
    for p in points:
        if not isinstance(p,(list,tuple)) or len(p)!=2: raise ValueError("median point must be [x,y]")
        x,y=p
        if not isinstance(x,(int,float)) or not isinstance(y,(int,float)): raise ValueError("non-numeric median point")
        if not (-128<=float(x)<=source_canvas_size+128 and -128<=float(y)<=source_canvas_size+128):
            raise ValueError("median points outside supported source bounds")
        scale=cell_size/source_canvas_size; result.append((float(x)*scale,float(y)*scale))
    return result,meta

def transform_points(points,tx=0.0,ty=0.0):
    return [(x+tx,y+ty) for x,y in points]
