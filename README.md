![AI Text Detection & Scientific Rephrasing Benchmark](hero_banner.svg)

# AI Text Detection & Scientific Text Rephrasing Benchmark (`aidetect`)

A modular, interface-driven benchmark and rephrasing protocol for evaluating AI-detection probability in scientific manuscripts and iteratively rewriting flagged sentences below **10% AI score** (`< 0.10`) while preserving **100% of mathematical equations, citations, numbers, and physical units**.

> **Note:** This showcase repository publishes sanitized public interfaces (`detector_interface.py`, `rephrase_protocol.py`, `cli_interface.py`), real observed offline calibration & E2E verification metrics (`benchmark_summary.json`), and visual architecture assets. Proprietary prompt templates, `.env` credentials, and API keys are excluded.

---

## Architecture Explainer

![Architecture Explainer Preview](explainer_preview.gif)

Watch the full 4:3 (`1280×960` @ 30 fps) Ligne-Claire Ink Story explainer with beat-synced audio: [`explainer_demo.mp4`](explainer_demo.mp4).

---

## System Architecture

![RephrasePipeline Architecture](architecture_diagram.svg)

### Core Pipeline Stages
1. **Input & Cleaning (`LatexCleaner`, `AcademicSentenceSplitter`)**: Normalizes `.tex`, `.md`, `.txt`, and `stdin` inputs while preserving LaTeX structural balance.
2. **Scientific Detail Shield (`ScientificDetailShieldProtocol`)**: Extracts equations (`$...$`, `$$...$$`), citations (`\cite{...}`, `[12]`), numbers, and physical units into a `ProtectionManifest` with deterministic placeholders before any text transformation.
3. **Split-and-Optimize Loop (`SplitAndOptimizeLoop`)**: Scores each sentence against a `BaseDetector` seam, flags sentences with `score >= 0.15` (`ScoreThresholds.FLAGGED_THRESHOLD`), generates academic rewrites via `BaseRephraser` (`RuleBasedRephraser` or `LLMRephraserAdapter`), and uses checkpoint backtracking to converge document score below `0.10` (`ScoreThresholds.TARGET_AI_THRESHOLD`).
4. **Behavioral Invariant Validation (`ScientificValidatorProtocol`)**: Enforces three programmatic invariants before `restore()` returns the final manuscript:
   - **100% Detail Preservation**: Byte-exact retention of equations, citations, numbers, units, and code spans.
   - **Strict Third-Person Impersonal Voice**: Zero first-person pronouns (`I`, `me`, `my`, `we`, `our`, `us`).
   - **Zero Em-Dash Enforcement**: Eliminates `—`, `---`, and isolated `--` in prose while keeping hyphenated terms and negative numbers intact.

---

## Detector Calibration & Benchmark Results

![Offline Detector Calibration & Convergence](detector_calibration.svg)

### Observed Offline `PerplexityAnalyzerAdapter` Calibration
Measured offline (`0.60–3.52 ms` per document) against `ScoreThresholds` (`TARGET_AI_THRESHOLD = 0.10`, `FLAGGED_THRESHOLD = 0.15`, `IS_AI_THRESHOLD = 0.50`):

| Sample Category | Initial Score | Binary AI (`>= 0.50`) | Target Met (`< 0.10`) | Flagged Sentences | Latency (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Casual Human Prose | `0.0170` (1.70%) | No | Yes | 0 / 2 | `3.52` |
| Encyclopedic History | `0.0200` (2.00%) | No | Yes | 0 / 2 | `0.65` |
| IEEE/ACM GNN Abstract | `0.0200` (2.00%) | No | Yes | 0 / 5 | `1.05` |
| AI Boilerplate + Em-Dash + 1st Person | `0.9650` (96.50%) | Yes | No | 2 / 2 | `0.60` |

### Pipeline Convergence
- **Rule-Based Rephraser + `PerplexityAnalyzerAdapter` (5 iterations)**: Reduced AI Boilerplate score from `0.9650` to `0.2635` (**72.69% relative reduction**, `validation_passed = True`).
- **Deterministic `MockDetector` Trajectory**: Converged `[0.95 -> 0.45 -> 0.05]` in **2 iterations**, satisfying `< 0.10` target threshold.

---

## 4-Tier Opaque-Box E2E & Operational Verification

Executed via `python run_e2e_tests.py` (**146 / 146 tests passed**, 100% success):

| Suite / Tier | Tests | Passed | Failed | Elapsed (s) |
| :--- | :---: | :---: | :---: | :---: |
| Tier 1: Feature Coverage (10 Features) | 53 | 53 | 0 | `0.148` |
| Tier 2: Boundary & Corner Cases | 52 | 52 | 0 | `0.086` |
| Tier 3: Pairwise Combinations & Interactions | 12 | 12 | 0 | `0.079` |
| Tier 4: Realistic Real-World Scenarios | 5 | 5 | 0 | `0.295` |
| Operational Stress & Adversarial Suite | 24 | 24 | 0 | `0.077` |
| **Combined Total** | **146** | **146** | **0** | **`1.270`** |

---

## Repository Structure (Flat Root)

- [`detector_interface.py`](detector_interface.py) — `BaseDetector`, `DetectionResult`, `SentenceScore`, `TokenScore`, and `ScoreThresholds` contracts.
- [`rephrase_protocol.py`](rephrase_protocol.py) — `ScientificDetailShieldProtocol`, `ScientificValidatorProtocol`, `RephrasePipelineProtocol`, and `PipelineConfig`/`PipelineResult`.
- [`cli_interface.py`](cli_interface.py) — Unified CLI specification (`--file`, `--text`, `--detector`, `--provider`, `--target-score`, `--dry-run`, `--json`, `--diff`).
- [`benchmark_summary.json`](benchmark_summary.json) — Machine-readable E2E test results, offline perplexity calibration, and convergence trajectories.
- [`.env.example`](.env.example) — Sanitized environment variable template (Sapling & LLM provider placeholders).
- [`requirements.txt`](requirements.txt) — Core Python dependencies (`requests`, `python-dotenv`, `rich`, `colorama`).
- [`hero_banner.svg`](hero_banner.svg), [`architecture_diagram.svg`](architecture_diagram.svg), [`detector_calibration.svg`](detector_calibration.svg) — Pure Ligne-Claire SVG diagrams.
- [`explainer_demo.mp4`](explainer_demo.mp4) & [`explainer_preview.gif`](explainer_preview.gif) — 4:3 architecture explainer video and inline GIF preview.

---

## License

MIT License — see [`LICENSE`](LICENSE).
