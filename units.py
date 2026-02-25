# Units.py  
# weight conversion

LB_TO_KG = 0.45359237
KG_TO_TONNE = 0.001

def pounds_to_tonnes(lb_string):
    value = float(lb_string.lower().replace("lb",""))
    kg = value * LB_TO_KG
    return kg * KG_TO_TONNE
