def resolve_body_shape(cfg, variant_suffix):

    shape = cfg["shape"]

    if isinstance(shape, str):
        return shape

    if variant_suffix == "LD" and shape.get("loaded"):
        return shape["loaded"]

    if shape.get("empty"):
        return shape["empty"]

    return shape.get("body")