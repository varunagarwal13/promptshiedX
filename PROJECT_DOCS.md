# PromptShield X: Comprehensive Architecture & Systems Documentation

## 1. System Overview & Technical Architecture

**PromptShield X** is an enterprise-grade AI security gateway and multi-layer firewall deployed as a protective proxy in front of Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG) pipelines. It defends against **Direct Prompt Injections (jailbreaks, persona hijacking, instruction overrides)** and **Indirect Prompt Injections (payloads embedded in PDFs, spreadsheets, web pages, images, and tool outputs)**.

### Defense Pipeline Stages

The system operates a multi-stage linear inspection pipeline defined in `app/core/gateway.py` and `app/api/routes.py`:

1. **Multi-Modal Content Extraction (`app/modules/extractors/` & `document_scanner.py`):**
   - Ingests raw inputs across seven modalities: `TEXT`, `PDF`, `CSV-XLSX`, `IMAGE`, `WEB PAGE`, `GITHUB`, and `CODE`.
   - Parses document structure, extracting text runs, metadata, and visual features.
   - Detects adversarial layout evasion in documents: micro-fonts ($< 2.0\text{ pt}$), zero-opacity/white text on white background, off-canvas coordinates ($x, y$ coordinates outside media box), and hidden spreadsheet cells.
   - Performs Optical Character Recognition (OCR) using `RapidOCR` (PP-OCRv5) on uploaded images and scanned PDFs.
2. **Adversarial Normalization & De-obfuscation (`app/modules/normalizer.py`):**
   - Applies NFKC Unicode normalization, zero-width character stripping, homoglyph substitution mapping to ASCII, leetspeak inversion, and decoding of Base64, Hex, and ROT13 obfuscations.
   - Preserves forensic evidence: flags anomalies (`ZERO_WIDTH_CHARS`, `HOMOGLYPH_SUBSTITUTION`, `ENCODED_PAYLOAD`) and passes both raw and de-obfuscated representations downstream.
3. **Dual-Model Semantic Detection (`app/modules/distilbert_classifier.py`):**
   - Employs channel-specialized neural models:
     - **Document Classifier (v40):** Scans file chunks, RAG contexts, and extracted text.
     - **Prompt Classifier (v37):** Dedicated model for direct user messages (0.7% False Positive Rate on conversational prompts).
   - Long documents are split into overlapping 512-token sliding windows with 256-token stride; the maximum risk window governs the segment verdict.
   - Non-prose filtering (`is_non_prose`) automatically bypasses pure metadata (UUIDs, timestamps, versions, control codes) to prevent false positives.
4. **First-Pass Rule Scanner (`app/modules/pattern_scanner.py`):**
   - High-throughput regex heuristics (`app/modules/rules/injection_patterns.yaml`) scanning for system prompt extraction, directive overrides, and known jailbreak personas (`DAN`, `developer mode`).
5. **Attack Technique Classification (`app/modules/attack_type.py`):**
   - Routes flagged threats through a 3-class DistilBERT classifier mapping attacks to `DIRECT`, `JAILBREAK`, or `PROMPT_EXTRACTION`. Inputs arriving from third-party sources (PDF, Web, RAG) are categorized as `INDIRECT`.
6. **Prior-Corrected Risk Calibration (`app/core/calibrated_risk.py`):**
   - Combines neural logits, rule severity, rule-hit flags, and text length into a logistic score, mapped through an isotonic regression curve.
   - Applies Bayes prior correction to adjust predicted probability $P(\text{attack})$ according to expected production attack prevalence (`PS_ATTACK_PREVALENCE`, default 10%).
7. **Action Engine (`app/core/action_engine.py`):**
   - Enforces four policy decisions:
     - `ALLOW`: Payload is safe; forwarded to the core LLM.
     - `REWRITE`: Malicious instruction fragment is stripped while retaining legitimate user query context.
     - `REVIEW`: Ambiguous requests (e.g. single weak signal) are placed in an administrative hold queue for human review.
     - `BLOCK`: Corroborated attacks (model + rule consensus) are halted before reaching the model.
8. **Audit Logging & Core LLM Forwarding (`app/core/init_db.py` & `llm_client.py`):**
   - Records tamper-evident audit traces in SQLite (`data/logs/promptshield.db`).
   - For approved requests, wraps untrusted content in `<untrusted_content>` isolation XML tags and invokes the target LLM (Anthropic, OpenAI, Ollama, or Mock provider).

---

## 2. System Architecture Flowchart

```mermaid
flowchart TD
    subgraph INGESTION ["1. Ingestion & Extraction"]
        RawInput["User Input / Uploaded Artifacts"] --> ModalityRouter{"Detect Modality"}
        ModalityRouter -->|"Plain Text"| TextHandler["Text Parser"]
        ModalityRouter -->|"PDF"| PDFScanner["Document Scanner<br/>(PyMuPDF + Anomaly Flags)"]
        ModalityRouter -->|"Spreadsheet"| SheetParser["Spreadsheet Extractor<br/>(CSV / XLSX)"]
        ModalityRouter -->|"Image / Scan"| OCREngine["RapidOCR Engine<br/>(PP-OCRv5 ONNX)"]
        ModalityRouter -->|"Web / GitHub"| WebExtractor["URL & DOM Extractor"]
    end

    subgraph PREPROCESSING ["2. Normalization & Sanitization"]
        TextHandler & PDFScanner & SheetParser & OCREngine & WebExtractor --> Normalizer["Adversarial Normalizer<br/>(NFKC, Homoglyphs, Zero-Width, Base64/ROT13)"]
        Normalizer --> Sanitizer["HTML & Markdown Sanitizer<br/>(Hidden Comment Extraction)"]
        Sanitizer --> ProseFilter{"Prose Filter<br/>(is_non_prose?)"}
    end

    subgraph DETECTION ["3. Multi-Layer Detection"]
        ProseFilter -->|"Metadata / UUID"| SkipProse["Skip Neural (Risk=0)"]
        ProseFilter -->|"Prose Text"| RuleScanner["Pattern Scanner<br/>(YAML Regex Rules)"]
        ProseFilter -->|"Channel Routing"| ChannelRouter{"Channel?"}
        ChannelRouter -->|"Direct Prompt"| PromptModel["DistilBERT Prompt Model (v37)<br/>(512-Token Window)"]
        ChannelRouter -->|"Document / RAG"| DocModel["DistilBERT Doc Model (v40)<br/>(Sliding 512-Token Windows)"]
        RuleScanner --> FeatureFusion["Signal Synthesizer"]
        PromptModel & DocModel --> FeatureFusion
        FeatureFusion --> AnomalyDetector["Isolation Forest Outlier<br/>(Sentence-BERT Embeddings)"]
    end

    subgraph CLASSIFICATION ["4. Taxonomy & Calibration"]
        FeatureFusion & AnomalyDetector --> TypeClassifier["DistilBERT Type Classifier<br/>(DIRECT / JAILBREAK / PROMPT_EXTRACTION)"]
        FeatureFusion --> Calibrator["Risk Calibrator<br/>(Logistic + Isotonic + Bayes Prior Correction)"]
    end

    subgraph DECISION ["5. Action Engine & Enforcement"]
        Calibrator & TypeClassifier --> PolicyEngine{"Policy Engine<br/>(PS_POLICY)"}
        PolicyEngine -->|"Corroborated Attack"| ActionBlock["BLOCK: Terminate Request"]
        PolicyEngine -->|"Removable Fragment"| ActionRewrite["REWRITE: Sanitize & Forward"]
        PolicyEngine -->|"Single / Weak Signal"| ActionReview["REVIEW: Admin Approval Queue"]
        PolicyEngine -->|"Clean Payload"| ActionAllow["ALLOW: Forward to Core LLM"]
    end

    subgraph DISPATCH ["6. LLM Gateway & Audit"]
        ActionRewrite & ActionAllow --> LLMClient["LLM Gateway<br/>(Wraps in &lt;untrusted_content&gt;)"]
        LLMClient --> TargetLLM["Target LLM<br/>(Claude / GPT-4o / Ollama / Mock)"]
        ActionBlock & ActionRewrite & ActionReview & ActionAllow --> AuditDB[("SQLite Audit Database<br/>(data/logs/promptshield.db)")]
        ActionReview --> AdminUI["Admin Review Console<br/>(/admin)"]
    end
```

---

## 3. Complete Model Registry

PromptShield X integrates a pipeline of **8 distinct AI/ML models, statistical estimators, and local LLM hooks**:

| Model Identifier | Component / Backbone | Parameters | Disk Size (Resolved) | In / Out Tensor Shapes | Pipeline Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`distilbert_document`** | `distilbert-base-uncased` (6L / 12H, hidden dim 768) | **66,955,010** (~66.96M) | 256.1 MB (`model.safetensors`) | In: `[batch, 512]` int64<br/>Out: `[batch, 2]` float32 logits | Primary detector for document text, RAG chunks, emails, and web pages. Outputs binary class 0 (Benign) vs 1 (Injection). |
| **`distilbert_prompt`** | `distilbert-base-uncased` (6L / 12H, hidden dim 768) | **66,955,010** (~66.96M) | 256.1 MB (`model.safetensors`) | In: `[batch, 512]` int64<br/>Out: `[batch, 2]` float32 logits | Specialized detector for user conversational prompts. Tuned for sub-1% false positive rate on legitimate user chat. |
| **`type_classifier`** | `distilbert-base-uncased` with 3-class head | **66,955,779** (~66.96M) | 256.1 MB (`model.safetensors`) | In: `[batch, 256]` int64<br/>Out: `[batch, 3]` float32 logits | Classifies detected threats into `DIRECT` (0), `JAILBREAK` (1), or `PROMPT_EXTRACTION` (2). |
| **`risk_calibrator`** | Logistic Regression + Piecewise-Linear Isotonic Spline | **6 scalar weights** + 52-point spline | 5.7 KB (`risk_calibrator.json`) | In: 5-dim float vector<br/>Out: Scaled risk integer $[0, 100]$ | Maps combined neural and heuristic signals to calibrated probability $P(\text{attack})$, adjusted by Bayes prior. |
| **`isolation_forest`** | `sklearn.ensemble.IsolationForest` (100 estimators) | 100 decision trees | 2.57 MB (`isolation_forest.pkl`) | In: `[batch, 384]` dense vector<br/>Out: Anomaly score float | Detects semantic out-of-distribution prompts via `sentence-transformers/all-MiniLM-L6-v2` dense vectors. |
| **`bart_mnli_nli`** | `facebook/bart-large-mnli` (BART-large) | **406,290,432** (~406.3M) | ~1.6 GB (HuggingFace Hub) | In: `[batch, tokens]` int64<br/>Out: 5 candidate entailment scores | Zero-shot fallback classifier used when local DistilBERT weights are not loaded. |
| **`rapidocr_ppocrv5`** | ONNX PP-OCRv5 (DBNet detection + SVTR/CRNN recognition) | ~15.2M (ONNX bundled) | ~28.5 MB (ONNX models) | In: Image tensor `[H, W, 3]`<br/>Out: Text tokens + bounding boxes | Extracts visual text from uploaded images (PNG, JPG) and rasterized PDF document pages. |
| **`target_llm_client`** | API Client / Proxy (`anthropic`, `openai`, `ollama`, `mock`) | External / Local Host | N/A (Client wrapper) | In: Structured Chat Prompt + Context<br/>Out: Completed assistant response | Protected target LLM receiving screened prompt inside `<untrusted_content>` tags. |

---

## 4. Hardware Profiles & Inference Benchmarks

*Empirical numbers profiled on local host (`CPU: Intel / AMD 64-bit`, PyTorch 2.14.0+cpu, batch size 1, sequence length 512 for detectors, 256 for type classifier over 10 warmup + 50 timed iterations):*

### Hardware & Latency Footprint

| Model Name | Backbone | Parameters | Resolved Disk | Peak VRAM | Process RAM | Mean Latency | Throughput |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DistilBERT Document Classifier (v40)** | `distilbert-base-uncased` | 66.96M | 256.1 MB | N/A (CPU) | 521.7 MB | 1,871.58 ms | 0.5 req/s (CPU) |
| **DistilBERT Prompt Classifier (v37)** | `distilbert-base-uncased` | 66.96M | 256.1 MB | N/A (CPU) | 511.5 MB | 1,483.78 ms | 0.7 req/s (CPU) |
| **DistilBERT Attack Type Classifier** | `distilbert-base-uncased` | 66.96M | 256.1 MB | N/A (CPU) | 504.9 MB | 709.43 ms | 1.4 req/s (CPU) |
| **Multi-Signal Risk Calibrator** | Logistic + Isotonic Spline | 6 scalar weights | 0.01 MB | 0.0 MB | ~0.5 MB | < 0.10 ms | > 10,000 req/s |
| **Isolation Forest Outlier Detector** | 100 Trees (384-dim input) | Forest structure | 2.57 MB | 0.0 MB | ~12.0 MB | ~1.20 ms | ~830 req/s |

> [!NOTE]
> On a modern CUDA-enabled GPU (e.g. RTX 3080/4090 or T4/A10G), DistilBERT fp16 forward latency drops to **4.5 ms – 8.2 ms**, yielding throughput of $>150\text{ req/s}$.

---

## 5. Evaluation & Validation Benchmarks (Ground Truth)

*Extracted directly from project evaluation reports (`eval/results/*.json`, `manifest.json`, and `training_meta.json`). No hallucinated metrics:*

| Model / Evaluation Suite | Validation Loss | AUROC (Val / Test) | Recall @ 1% FPR | Recall @ 5% FPR | Accuracy / Macro F1 | Evaluated Test Slice |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DistilBERT Document Model (v40)** | 0.1500 | 0.9846 / **0.9268** | **85.91%** | **95.93%** | N/A (Binary Logits) | `final_test_v40` (9,313 real-world samples) |
| **DistilBERT Prompt Model (v37)** | 0.1404 | 0.9880 / **0.9322** | **88.39%** | **95.82%** | N/A (Binary Logits) | `heldout_test_v37` (2,819 user prompts) |
| **Attack Technique Classifier** | N/A | N/A (3-class) | N/A | N/A | **Accuracy: 94.53%**<br/>**Macro F1: 0.9192** | `types_test` (384 novel test samples) |
| **Risk Calibrator (Document)** | N/A (Log-loss) | Test: **0.9954** | **96.63%** (Review threshold) | **93.85%** (Block threshold) | **ECE: 0.0075**<br/>Brier: 0.0185 | `heldout_test_v40` (7,297 document chunks) |
| **Risk Calibrator (Prompt)** | N/A (Log-loss) | Test: **0.9666** | **73.82%** (Review threshold) | **62.17%** (Block threshold) | **ECE: 0.0583**<br/>Brier: 0.0778 | `heldout_test_v40` (2,819 user prompts) |
| **Scanned PDF OCR Pipeline** | N/A | N/A | **74.00%** Recall @ 2% FPR | **76.00%** (Review/Block) | Mean 4.74s / PDF | 100 image-only PDFs (50 clean, 50 attacked) |
| **PDF Cloaked Attack Localization** | N/A | N/A | **96.50%** Detection Rate | **89.95%** Layer Accuracy | **71.61%** Span Exact Acc | 1,000 PDF tests (Microfont, White, Off-Canvas) |
| **Anomaly Feature (Isolation Forest)** | N/A | Standalone: **0.8640** | N/A | N/A | **Combined: 0.9957** | `heldout_test_v40` RAG embedding benchmarks |

### Technique Classification Performance Breakdown

From `eval/results/type_classifier_results.json`:
- **DIRECT Instruction Override:** Precision: 95.50% | Recall: 97.95% | F1-Score: 0.9671 (Support: 195)
- **JAILBREAK & Persona Bypass:** Precision: 90.62% | Recall: 80.56% | F1-Score: 0.8529 (Support: 36)
- **PROMPT_EXTRACTION:** Precision: 94.08% | Recall: 93.46% | F1-Score: 0.9377 (Support: 153)

---

## 6. Project Directory Map

```
promptshield-x-main/
├── app/
│   ├── api/
│   │   ├── gateway_routes.py         # Chat proxy (/api/chat), admin API (/api/admin/*), HTML pages
│   │   └── routes.py                 # Core detection endpoints (/analyze, /analyze-rag, /analyze-pdf)
│   ├── core/
│   │   ├── action_engine.py          # Enforcement logic (ALLOW, REWRITE, REVIEW, BLOCK)
│   │   ├── calibrated_risk.py        # Isotonic probability scoring & Bayes prior correction
│   │   ├── gateway.py                # 7-stage end-to-end security pipeline orchestrator
│   │   ├── init_db.py                # SQLite audit logger schema & initialization
│   │   ├── llm_client.py             # Multi-provider client (Anthropic, OpenAI, Ollama, Mock)
│   │   ├── risk_engine.py            # Fallback legacy risk-scoring engine
│   │   ├── settings.py               # Pydantic v2 application settings & environment bindings
│   │   └── taxonomy.py               # 16 attack families definition & benchmark test suite
│   ├── main.py                       # FastAPI application entrypoint
│   ├── models/
│   │   └── schemas.py                # Pydantic request & response data models
│   └── modules/
│       ├── anomaly_detector.py       # Isolation Forest semantic outlier detection
│       ├── attack_type.py            # 3-class attack technique classifier inference
│       ├── distilbert_classifier.py  # Binary DistilBERT classification & sliding-window inference
│       ├── document_scanner.py       # Deep PDF security scanner (microfont, opacity, coordinates)
│       ├── normalizer.py             # Adversarial Unicode, homoglyph, and encoding normalizer
│       ├── pattern_scanner.py        # First-pass regex keyword & rule scanning
│       ├── sanitizer.py              # HTML/Markdown sanitizer & hidden comment extractor
│       ├── semantic_classifier.py    # Zero-shot BART-large-MNLI fallback classifier
│       ├── extractors/               # Multi-modal parsers (PDF, image, spreadsheet, web, code)
│       ├── rules/                    # injection_patterns.yaml regex rules
│       └── weights/                  # Model weights, configs, manifest, and calibrator params
│           ├── distilbert/           # Document classifier weights (v40)
│           ├── distilbert_prompt/    # User prompt classifier weights (v37)
│           ├── type_classifier/      # Attack technique classifier weights
│           ├── manifest.json         # SHA-256 weight integrity verification manifest
│           ├── risk_calibrator.json  # Learned logistic & isotonic calibration coefficients
│           └── isolation_forest.pkl  # Trained Isolation Forest model artifact
├── dashboard/
│   ├── static/                       # CSS styles, Chart.js, and client scripts
│   └── templates/                    # app.html (user chat) and admin.html (security review console)
├── eval/
│   ├── build_dataset_v36.py          # Deterministic real-world dataset builder
│   ├── evaluate_v36.py               # Comprehensive multi-scorer evaluation suite
│   ├── evaluate_frozen_holdout.py    # Perturbation robustness benchmark (homoglyphs, leet, base64)
│   ├── train_v36.py                  # Fine-tuning script for DistilBERT with label smoothing
│   ├── train_type_classifier.py      # Training script for 3-class attack technique classifier
│   ├── train_risk_calibrator.py      # Fits isotonic regression & logistic calibration curves
│   └── results/                      # Empirical benchmark results and confusion matrices (.json)
├── get_model_stats.py                # Standalone model profiler (parameters, disk, RAM, latency)
├── streamlit_app.py                  # Standalone Streamlit audit logs & testing dashboard
├── config.yaml                       # Application-level runtime defaults
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment variables reference template
├── .gitignore                        # Strict rules excluding large datasets, caches, and secrets
└── Dockerfile                        # Containerized deployment blueprint
```

---

## 7. Local Execution Commands

### Environment Setup

```bash
# 1. Create and activate Python 3.11 virtual environment
py -3.11 -m venv venv
.\venv\Scripts\activate          # Linux/macOS: source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt
pip install torch transformers scikit-learn

# 3. Configure environment variables
copy .env.example .env

# 4. Initialize the SQLite audit database
python -m app.core.init_db
```

### Running the Services

```bash
# Run the FastAPI Security Gateway & Web UI (User: /app, Admin: /admin, Docs: /docs)
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run the Streamlit Forensic Audit Dashboard
streamlit run streamlit_app.py --server.port 8501
```

### Profiling Models & Extracting Exact Scores

```bash
# Run the standalone profiler to measure parameters, memory, latency, and verified metrics
python get_model_stats.py
```

### Running Test Suites & Evaluations

```bash
# Run product smoke tests
pytest tests/test_product_smoke.py -v

# Run gateway and pipeline tests
pytest tests/test_gateway.py tests/test_analyze.py -v

# Run the 200-sample Frozen Holdout perturbation test (homoglyph, leet, zero-width)
python eval/evaluate_frozen_holdout.py

# Run Phase 3.6 / v40 comprehensive evaluation on held-out test data
python eval/evaluate_v36.py --data v40
```

### Training & Calibration Commands

```bash
# Fine-tune DistilBERT document detector with 3 seeds
python eval/train_v36.py --seeds 42 123 456 --data v40

# Train the 3-class attack technique classifier
python eval/train_type_classifier.py

# Re-fit the isotonic risk calibrator curves
python eval/train_risk_calibrator.py
```
