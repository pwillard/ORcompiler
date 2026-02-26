
print("LOADED derailment module v2")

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


def compute_derailment_inputs(cfg, diag=None):

    prototype = cfg.get("prototype", {})
    derail = prototype.get("derailment")

    print("DEBUG derail =", derail)

    if derail is None:
        if diag:
            diag.info("No derailment geometry defined")
        return {}

    mapping = {
        "bogie_centres_m": "ORTSLengthBogieCentre",
        "car_body_length_m": "ORTSLengthCarBody",
        "coupler_face_length_m": "ORTSLengthCouplerFace",
        "axles": "ORTSNumberAxles",
    }

    result = {}

    for yaml_key, orts_key in mapping.items():
        value = derail.get(yaml_key)

        # ✅ CORRECT TEST
        if value is not None:
            result[orts_key] = value



    if result and diag is not None:
        diag.ok("Derailment geometry applied")

    return result