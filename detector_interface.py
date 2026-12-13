"""
Sanitized Public Interface for AI Detection Engines and Score Thresholds.

Defines the abstract BaseDetector seam, immutable scoring contracts
(TokenScore, SentenceScore, DetectionResult), and centralized ScoreThresholds
extracted from the aidetect package.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class GranularityLevel(str, Enum):
    """Supported granularity levels for detection scoring."""
    DOCUMENT = "document"
    SENTENCE = "sentence"
    TOKEN = "token"


@dataclass(frozen=True)
class TokenScore:
    """Per-token AI probability or perplexity score."""
    token: str
    score: float
    log_prob: Optional[float] = None
    start_char: Optional[int] = None
    end_char: Optional[int] = None


@dataclass(frozen=True)
class SentenceScore:
    """Per-sentence AI detection probability."""
    sentence: str
    score: float
    token_scores: List[TokenScore] = field(default_factory=list)
    start_char: Optional[int] = None
    end_char: Optional[int] = None

    @property
    def is_flagged(self) -> bool:
        """True if sentence meets or exceeds the 15% flagging threshold."""
        return self.score >= ScoreThresholds.FLAGGED_THRESHOLD


@dataclass(frozen=True)
class DetectionResult:
    """Standardized result contract returned by all detector adapters."""
    score: float
    is_ai: bool
    is_target_met: bool
    flagged_count: int
    sentence_scores: List[SentenceScore] = field(default_factory=list)
    token_scores: List[TokenScore] = field(default_factory=list)
    detector_name: str = ""
    elapsed_ms: float = 0.0
    raw_response: Dict[str, Any] = field(default_factory=dict)
    rate_limited: bool = False
    error: Optional[str] = None

    @property
    def flagged_sentences(self) -> List[SentenceScore]:
        """Returns sentence scores meeting or exceeding the flagging threshold."""
        return [s for s in self.sentence_scores if s.is_flagged]


class ScoreThresholds:
    """Centralized scoring thresholds governing detection and optimization."""
    TARGET_AI_THRESHOLD: float = 0.10
    FLAGGED_THRESHOLD: float = 0.15
    IS_AI_THRESHOLD: float = 0.50

    @classmethod
    def is_target_achieved(cls, score: float) -> bool:
        """True when document score satisfies the sub-10% target threshold."""
        return score < cls.TARGET_AI_THRESHOLD

    @classmethod
    def is_sentence_flagged(cls, sentence_score: float) -> bool:
        """True when sentence score triggers rephrasing (>= 15%)."""
        return sentence_score >= cls.FLAGGED_THRESHOLD

    @classmethod
    def is_ai(cls, score: float) -> bool:
        """True when score indicates AI authorship (>= 50%)."""
        return score >= cls.IS_AI_THRESHOLD

    @classmethod
    def build_result(
        cls,
        score: float,
        sentence_scores: Optional[List[SentenceScore]] = None,
        token_scores: Optional[List[TokenScore]] = None,
        detector_name: str = "",
        elapsed_ms: float = 0.0,
        raw_response: Optional[Dict[str, Any]] = None,
        rate_limited: bool = False,
        error: Optional[str] = None,
    ) -> DetectionResult:
        """Constructs a validated DetectionResult enforcing threshold invariants."""
        sentences = sentence_scores or []
        tokens = token_scores or []
        raw = raw_response or {}
        score_val = max(0.0, min(1.0, float(score)))
        flagged_count = sum(1 for s in sentences if cls.is_sentence_flagged(s.score))

        return DetectionResult(
            score=round(score_val, 4),
            is_ai=cls.is_ai(score_val),
            is_target_met=cls.is_target_achieved(score_val) and not rate_limited and error is None,
            flagged_count=flagged_count,
            sentence_scores=sentences,
            token_scores=tokens,
            detector_name=detector_name,
            elapsed_ms=round(elapsed_ms, 2),
            raw_response=raw,
            rate_limited=rate_limited,
            error=error,
        )


class BaseDetector(ABC):
    """Unified abstract interface for Sapling, Perplexity, Local, and Mock detectors."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Identifier name of the detector adapter."""
        raise NotImplementedError

    @property
    def supported_granularities(self) -> List[GranularityLevel]:
        """Granularity levels supported by this detector."""
        return [GranularityLevel.DOCUMENT, GranularityLevel.SENTENCE]

    @abstractmethod
    def detect(self, text: str) -> DetectionResult:
        """Evaluates input text and returns a standardized DetectionResult."""
        raise NotImplementedError

    def detect_batch(self, texts: List[str]) -> List[DetectionResult]:
        """Evaluates a batch of texts sequentially or via batch endpoints."""
        return [self.detect(t) for t in texts]
