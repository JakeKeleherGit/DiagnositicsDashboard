from dataclasses import dataclass

from simulation.sensors import SensorSnapshot

# this stores the result of one QC rule
@dataclass (frozen=True)
class QcRuleResult:
    name: str
    passed: bool
    detail: str


# this stores the full QC summarty for one sensor snapshot
@dataclass (frozen=True)
class QCSummary:
    passed: bool
    results: list[QcRuleResult]

    # this gives us only the rules that failed
    @property
    def failed_results(self) -> list[QcRuleResult]:
        return [result for result in self.results if not result.passed]
    

# this class checks sensor values against expected operating ranges.
class QcEngine:
    def evaluate(self, snapshot: SensorSnapshot) -> QCSummary:
        # run every QC rule against the latest sensor data
        results = [
            self._temperature_rule(snapshot),
            self._pressure_rule(snapshot),
            self._voltage_rule(snapshot),
            self._current_rule(snapshot),
            self._cartridge_rule(snapshot),
        ]

        # the full QC check passes only if every individual rule passes
        return QCSummary(passed=all(result.passed for result in results), results=results,)
    
    def _temperature_rule(self, snapshot: SensorSnapshot) -> QcRuleResult:
        # diagnostic instruments often need a tight temperature range.
        # during warmup, the analyzer is allowed to be below operating temp, \
        # but once the assay starts, the temperature should be stable in the expected range. 
        # A failed temperature check could indicate a heater failure, a broken sensor, or an 
        # extreme ambient temperature.

        if snapshot.assay_phase in {"WARMUP", "CARTRIDGE_CHECK"}:
            passed = snapshot.temperature_c < 39

            return QcRuleResult(
                name="Temperature",
                passed=passed,
                detail=f"{snapshot.temperature_c:.2f} C during {snapshot.assay_phase}",
            )

        # during active phases, temp must be near operating range
        passed = 36.5 <= snapshot.temperature_c <= 38.5

        return QcRuleResult(
            name="Temperature",
            passed=passed,
            detail=f"{snapshot.temperature_c:.2f} C, expected 36.5-38.5 C",
        )
    
    def _pressure_rule(self, snapshot: SensorSnapshot) -> QcRuleResult:
        # Pressure can help detect fluid movement, leaks, or blockages
        passed = 0.2 <= snapshot.pressure_psi <= 1.8

        return QcRuleResult(
            name="Pressure",
            passed=passed,
            detail=f"{snapshot.pressure_psi: .2f} PSI, expected 0.2-1.8 PSI",
        )
    
    def _voltage_rule(self, snapshot: SensorSnapshot) -> QcRuleResult:
        # voltage should stay stable so the analyzer electronics behave reliably
        passed = 11.75 <= snapshot.voltage_v <= 12.25

        return QcRuleResult(
            name="Voltage",
            passed=passed,
            detail=f"{snapshot.voltage_v:.2f} V, expected 11.75-12.25 V",
        )
        
    def _current_rule(self, snapshot: SensorSnapshot) -> QcRuleResult:
        # current draw can show whether motors, heaters, or electronics are behaving
        passed = 80.0 <= snapshot.current_ma <= 280.0

        return QcRuleResult(
            name="Current",
            passed=passed,
            detail=f"{snapshot.current_ma:.1f} mA, expected 80-280 mA",
        )
    
    def _cartridge_rule(self, snapshot: SensorSnapshot) -> QcRuleResult:
        # the test cannot be valid if the cartridge is missing
        return QcRuleResult(
            name="Cartridge",
            passed=snapshot.cartridge_loaded,
            detail="Loaded" if snapshot.cartridge_loaded else "Missing",
        )
