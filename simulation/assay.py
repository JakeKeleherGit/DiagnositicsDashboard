from dataclasses import dataclass
from enum import Enum

# these are the major phases of a simulated diagnostic test run, with 
# start and end times for each phase and a description to show on the dashboard
class AssayPhase(str, Enum):
    WARMUP = "WARMUP"
    CARTRIDGE_CHECK = "CARTRIDGE_CHECK"
    SAMPLE_MIX = "SAMPLE_MIX"
    INCUBATION = "INCUBATION"
    OPTICAL_READ = "OPTICAL_READ"
    ANALYSIS = "ANALYSIS"
    COMPLETE = "COMPLETE"


# one assay step describes a phase and when it happens during the testq
@dataclass(frozen=True)
class AssayStep:
    phase: AssayPhase
    start_second: int
    end_second: int
    description: str

# this is the simulated timeline for one diagnostic run
ASSAY_STEPS = [
    AssayStep(AssayPhase.WARMUP, 0, 5, "Thermal system stabilizing."),
    AssayStep(AssayPhase.CARTRIDGE_CHECK, 5, 8, "Cartridge presence and lot checks"),
    AssayStep(AssayPhase.SAMPLE_MIX, 8, 12, "Mixing sample with reagents."),
    AssayStep(AssayPhase.INCUBATION, 12, 20, "Controlled incubation period."),
    AssayStep(AssayPhase.OPTICAL_READ, 20, 24, "Optical signal acquisition."),
    AssayStep(AssayPhase.ANALYSIS, 24, 28, "Resulult interpretation"),
]

# this function checks the elapsed time and returns the current assay phase.
def phase_for_elapsed(elapsed_seconds: int) -> AssayPhase:
    for step in ASSAY_STEPS:
        if step.start_second <= elapsed_seconds < step.end_second:
            return step.phase
        
    return AssayPhase.COMPLETE
