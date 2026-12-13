"""
Sanitized Protocol & Orchestration Contracts for Scientific Text Rephrasing.

Exposes the public seams for ScientificDetailShield, ScientificValidator,
SplitAndOptimizeLoop, and RephrasePipeline without proprietary prompt templates
or provider credentials.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from detector_interface import BaseDetector, ScoreThresholds


@dataclass(frozen=True)
class ProtectionManifest:
    """Manifest of shielded LaTeX math, citations, numbers, units, and code spans."""
    placeholders: Dict[str, str] = field(default_factory=dict)
    math_count: int = 0
    citation_count: int = 0
    numeric_count: int = 0


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of a single behavioral invariant check."""
    valid: bool
    category: str  # "preservation", "voice", "em_dash"
    errors: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidationReport:
    """Unified validation report aggregating all scientific invariant checks."""
    is_valid: bool
    results: Dict[str, ValidationResult] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    @property
    def preservation_passed(self) -> bool:
        res = self.results.get("preservation")
        return res.valid if res else True

    @property
    def voice_passed(self) -> bool:
        res = self.results.get("voice")
        return res.valid if res else True

    @property
    def zero_em_dashes_passed(self) -> bool:
        res = self.results.get("em_dash")
        return res.valid if res else True


@dataclass
class PipelineConfig:
    """Configuration settings for RephrasePipeline."""
    target_score: float = ScoreThresholds.TARGET_AI_THRESHOLD
    max_iterations: int = 5
    detector_type: str = "mock"
    llm_provider: Optional[str] = None
    flagged_threshold: float = ScoreThresholds.FLAGGED_THRESHOLD
    preserve_latex: bool = True
    verbose: bool = False


@dataclass
class PipelineResult:
    """End-to-end result object returned by RephrasePipeline.process()."""
    success: bool
    initial_score: float
    final_score: float
    iterations: int
    final_text: str
    validation_passed: bool
    elapsed_seconds: float = 0.0
    history: List[Dict[str, Any]] = field(default_factory=list)
    validation_report: Optional[ValidationReport] = None
    error: Optional[str] = None

    @property
    def is_target_met(self) -> bool:
        return ScoreThresholds.is_target_achieved(self.final_score)


class ScientificDetailShieldProtocol(ABC):
    """Protects equations, citations, numbers, and units before rephrasing."""

    @abstractmethod
    def protect(self, text: str) -> Tuple[str, ProtectionManifest]:
        """Replaces protected scientific spans with deterministic placeholders."""
        raise NotImplementedError

    @abstractmethod
    def restore(self, text: str, manifest: ProtectionManifest) -> str:
        """Restores protected scientific spans with 100% byte fidelity."""
        raise NotImplementedError


class ScientificValidatorProtocol(ABC):
    """Programmatic validator enforcing scientific preservation and voice invariants."""

    @abstractmethod
    def validate_scientific_preservation(self, original: str, modified: str) -> ValidationResult:
        """Verifies 100% retention of numbers, units, math, and citations."""
        raise NotImplementedError

    @abstractmethod
    def validate_third_person_voice(self, text: str) -> ValidationResult:
        """Enforces strict third-person impersonal voice (no I/me/my/we/our/us)."""
        raise NotImplementedError

    @abstractmethod
    def validate_zero_em_dashes(self, text: str) -> ValidationResult:
        """Enforces zero em-dashes (em-dash, ---, isolated --) in academic prose."""
        raise NotImplementedError

    @abstractmethod
    def validate_all(self, original: str, modified: str) -> ValidationReport:
        """Runs all behavioral invariant checks and returns a unified report."""
        raise NotImplementedError


class RephrasePipelineProtocol(ABC):
    """Deep pipeline interface: shield -> split -> rephrase -> optimize -> validate."""

    def __init__(self, detector: BaseDetector, config: Optional[PipelineConfig] = None):
        self.detector = detector
        self.config = config or PipelineConfig()

    @abstractmethod
    def process(self, text: str, target_score: Optional[float] = None, dry_run: bool = False) -> PipelineResult:
        """Executes detection, iterative sentence optimization, and invariant checks."""
        raise NotImplementedError
