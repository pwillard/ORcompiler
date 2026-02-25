class Diagnostics:

    def __init__(self, enabled=False):
        self.enabled = enabled

    def info(self, msg):
        if self.enabled:
            print(f"[INFO] {msg}")

    def ok(self, msg):
        if self.enabled:
            print(f"[OK]   {msg}")

    def warn(self, msg):
        if self.enabled:
            print(f"[WARN] {msg}")

    def fail(self, msg):
        print(f"[FAIL] {msg}")