
AIR_DENSITY = 1.225

DRAG_COEFF = {"flatcar":1.9,"boxcar":1.6,"hopper":1.7}
BEARING_A = {"roller":2.0,"journal":4.5}

def parse_length(v):
    if v.endswith("m"): return float(v[:-1])
    if v.endswith("ft"): return float(v[:-2])*0.3048
    if v.endswith("in"): return float(v[:-2])*0.0254
    return float(v)

def frontal_area(dim):
    return parse_length(dim["width"])*parse_length(dim["height"])

def compute_davis(mass_tonnes,wagon_type,dimensions,bearing="roller"):
    area = frontal_area(dimensions)
    Cd = DRAG_COEFF.get(wagon_type,1.8)
    A = BEARING_A[bearing]*mass_tonnes
    B = 0.03*mass_tonnes
    C = 0.5*AIR_DENSITY*Cd*area
    return A,B,C
