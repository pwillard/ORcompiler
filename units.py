# Units.py  
# weight conversion

# ------------------------------------------------------------
# UNIT POLICY
# ------------------------------------------------------------
# YAML authoring units:
#   length  -> meters
#   mass    -> metric tonnes
#
# Internal physics:
#   SI units only (meters, tonnes)
#
# WAG output:
#   converted only where Open Rails requires legacy units
# ------------------------------------------------------------

LB_TO_KG = 0.45359237
KG_TO_TONNE = 0.001

def pounds_to_tonnes(lb_string):
    value = float(lb_string.lower().replace("lb",""))
    kg = value * LB_TO_KG
    return kg * KG_TO_TONNE
