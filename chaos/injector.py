import random

from chaos.scenarios import ChaosScenario
from environment_async import CheckResult


class ChaosInjector:
    """Post-processes CheckResults to inject controlled failures."""

    def __init__(
        self,
        scenario: ChaosScenario,
        seed: int = 42,
        persistent_steps: int = 5,
        spike_at_step: int = 3,
    ) -> None:
        self.scenario = scenario
        self._persistent_steps = persistent_steps
        self._spike_at_step = spike_at_step
        self._rng = random.Random(seed)

    def inject(self, result: CheckResult, step: int) -> CheckResult:
        if self.scenario == ChaosScenario.NONE:
            return result

        status = result.status
        latency_ms = result.latency_ms

        if self.scenario == ChaosScenario.FLAPPING:
            status = "OK" if step % 2 == 1 else "ERROR"

        elif self.scenario == ChaosScenario.GRADUAL_DEGRADATION:
            latency_ms = min(100.0 + step * 200.0, 2000.0)
            if step > 7:
                status = "ERROR"
            elif step > 4:
                status = "TIMEOUT"
            else:
                status = "OK"

        elif self.scenario == ChaosScenario.INTERMITTENT_TIMEOUT:
            if self._rng.random() < 0.30:
                status = "TIMEOUT"
                latency_ms = 5000.0

        elif self.scenario == ChaosScenario.PERSISTENT_ERROR:
            status = "ERROR" if step <= self._persistent_steps else "OK"

        elif self.scenario == ChaosScenario.SPIKE:
            if step == self._spike_at_step:
                status = "ERROR"

        return CheckResult(
            name=result.name,
            url=result.url,
            status=status,
            latency_ms=latency_ms,
            status_code=result.status_code,
        )
