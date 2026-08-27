from dataclasses import dataclass

@dataclass
class SurfaceAlbedoResult:
    effective_albedo: float
    absorbed_shortwave: float