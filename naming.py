
def build_base_name(cfg):
    return f"{cfg['reporting_marks']}_{cfg['number']}"

def build_variant_name(base,suffix):
    return f"{base}_{suffix}" if suffix else base

def build_display_name(cfg,suffix):
    base=f"{cfg.get('class','Wagon')} {cfg['reporting_marks']} {cfg['number']}"
    if suffix=="MT": return base+" Empty"
    if suffix=="LD": return base+" Loaded"
    return base
