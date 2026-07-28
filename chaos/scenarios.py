from enum import Enum


class ChaosScenario(Enum):
    NONE                 = "none"        # normal mode — no injection
    FLAPPING             = "flapping"    # alternates OK/ERROR every step
    GRADUAL_DEGRADATION  = "degradation" # latency 100ms→2000ms, then TIMEOUT, then ERROR
    INTERMITTENT_TIMEOUT = "intermittent"# 30% chance of TIMEOUT each check
    PERSISTENT_ERROR     = "persistent"  # ERROR for N steps, then OK
    SPIKE                = "spike"       # single ERROR at step K, rest OK
