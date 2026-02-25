# resistance.py
#
# Coalstone / FCalc style Davis resistance generator
# Prototype-driven with optional overrides

# INTERNAL UNIT POLICY
# --------------------
# mass_tonnes = metric tonnes everywhere outside physics
# physics converts internally to US short tons

from __future__ import annotations

KG_PER_US_TON = 907.185
M2_TO_FT2 = 10.7639

def compute_davis_from_prototype(cfg: dict, diag=None) -> dict:

    proto = cfg.get("prototype", {})
    res = proto.get("resistance", {})

    print("DEBUG METHOD:", repr(res.get("method")))

    method = str(res.get("method", "")).strip().lower()

    if method != "coalstone_fcalc":
        if diag:
            diag.info(f"Physics skipped: method='{method}'")
        return {}

    mass_tonnes = cfg.get("mass_tonnes")
    if not mass_tonnes:
        return {}

    if diag:
        diag.info(f"Physics mass_tonnes = {mass_tonnes:.2f}")

    # metric tonnes → US short tons
    weight_tons = mass_tonnes / 0.907185

    # --- USE THIS FIRST ---
    frontal_area_ft2 = res.get("frontal_area_ft2")
    if not frontal_area_ft2:
        return {}  # require explicit area

    Cd = float(res.get("drag_coefficient", 1.0))

    A = (1.3 + 29 / weight_tons) * weight_tons
    B = 0.03 * weight_tons
    C = Cd * float(frontal_area_ft2) / 1000.0
    Friction = A *1.25

    return {
        "ORTSDavis_A": round(A, 3),
        "ORTSDavis_B": round(B, 4),
        "ORTSDavis_C": round(C, 6),
        "ORTSDavisDragConstant": round(Cd, 4),
        "ORTSStandstillFriction": round(Friction, 3),
        "ORTSMergeSpeed": "5mph",
    }