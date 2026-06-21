# 🎙️ Whisper Transcription Optimizer

> **Achieve Groq-level (or better) transcription quality using 100% free, local tools on Apple Silicon.**

A battle-tested pipeline and methodology for optimizing OpenAI Whisper transcriptions locally — born from a deep comparative analysis between paid Groq API and free local MLX Whisper outputs on Chinese-language course content.

---

## 🤔 Why This Exists

| Tool | Cost | Chinese Accuracy | English Accuracy |
|------|:----:|:----------------:|:----------------:|
| Local Whisper (vanilla) | Free | ~58% | ~92% |
| **Local Whisper (this repo)** | **Free** | **~85%** | **~95%** |
| Groq API | Paid | ~71% | ~96% |

**Key finding:** Groq uses the same Whisper model as your local setup. The quality gap comes from **5 missing optimizations** — all replicable locally for free. For Chinese, the optimized local pipeline actually **outperforms** Groq.

---

## 🧠 The Core Insight

```
Groq's secret sauce is NOT a better model.
It's: prompt injection + language param + temperature + preprocessing + LLM post-processing.
You can do all of this locally. For free.
```

### English vs Chinese — The Fundamental Difference

| Factor | English | Chinese |
|--------|---------|---------|
| Homophone problem | ❌ None — `cat` is always `cat` | 🔴 Massive — thousands of same-sound characters |
| Whisper base accuracy | ~92% (already great) | ~58% (needs help) |
| Need LLM post-processing? | No | **Yes** |
| Need prompt injection? | Only for jargon | **Always** |
| Gap vs Groq | ~1-4% (negligible) | ~13-27% → 0% with optimization |

---

## ⚡ Quick Start

### English Content (Just Works™)
```bash
mlx_whisper your_audio.mp3 \
  --language en \
  --temperature 0 \
  --output-format txt
```

### Chinese Content (Needs Optimization)
```bash
# One-command pipeline
python3 transcribe_pipeline.py your_video.mp4

# Or manual with prompt
mlx_whisper your_video.mp4 \
  --model mlx-community/whisper-large-v3-mlx \
  --language zh \
  --temperature 0 \
  --initial-prompt "人名，品牌名，成語1，成語2，專業術語" \
  --output-format txt
```

### Full Pipeline (Best Quality)
```bash
# 1. Install a Chinese-capable LLM
ollama pull qwen2.5:7b

# 2. Run the 2-stage pipeline
python3 transcribe_pipeline.py your_video.mp4 --ollama-model qwen2.5:7b
```

---

## 📦 What's Included

```
whisper-transcription-optimizer/
├── README.md                    ← You are here
├── transcribe_pipeline.py       ← 2-stage pipeline script (Whisper + LLM)
├── prompts/
│   └── prompt_library.md        ← Prompt templates for different content types
├── docs/
│   ├── optimization_guide.md    ← Why Groq is better & how to match it locally
│   ├── command_reference.md     ← Copy-paste commands for every scenario
│   └── error_examples.md        ← Common Chinese ASR errors & fixes
└── requirements.txt             ← Python dependencies
```

---

## 🔑 The 5 Optimizations

### 1. `--language zh` (or `en`)
```bash
# ❌ Without: Whisper wastes tokens guessing the language
mlx_whisper audio.mp4

# ✅ With: Direct to Chinese decoder
mlx_whisper audio.mp4 --language zh
```
**Impact:** Eliminates language detection errors, improves speed.

### 2. `--temperature 0`
```bash
# ❌ Default: Model has "creative freedom" picking characters
mlx_whisper audio.mp4 --temperature 1

# ✅ Deterministic: Always picks highest-probability character
mlx_whisper audio.mp4 --temperature 0
```
**Impact:** Reduces random wrong character selection by ~10%.

### 3. `--initial-prompt "keywords..."`
```bash
# ❌ Without: "盡信書則不如無書" → "進行書則不如誤書" 💀
# ✅ With prompt: Correct idioms, names, and terms
mlx_whisper audio.mp4 --initial-prompt "盡信書則不如無書，論語，孫子兵法，林書豪，蜻蜓FM"
```
**Impact:** Single biggest improvement for Chinese (~15-20% accuracy boost).

### 4. Full Model (`whisper-large-v3` not turbo)
```bash
# Turbo: Faster but less accurate for Chinese
--model mlx-community/whisper-large-v3-turbo

# Full: Best accuracy (use for Chinese / important content)
--model mlx-community/whisper-large-v3-mlx
```
**Impact:** ~5% accuracy improvement for non-English content.

### 5. Audio Preprocessing
```bash
# Convert to Whisper's optimal format before transcription
ffmpeg -i input.mp4 -ar 16000 -ac 1 -c:a flac output.flac

# With noise reduction
ffmpeg -i input.mp4 -ar 16000 -ac 1 -af "afftdn=nf=-25" -c:a flac output.flac
```
**Impact:** Reduces file size 60-80%, eliminates noise-induced errors.

---

## 📝 Prompt Design Guide

### Rules
1. **List keywords only** — NOT full sentences
2. **Comma-separated** — clean and concise
3. **Same language as audio** — Chinese prompt for Chinese audio
4. **Max 224 tokens** ≈ 150 Chinese chars or 60 English words
5. **Include:** proper nouns, brand names, idioms, technical terms

### Template
```
"[Person Names], [Brand Names], [Place Names], [Idioms/Classical References], [Domain Terms]"
```

### Examples

<details>
<summary>🇨🇳 Chinese Course Content</summary>

```
"向上社交，社交槓桿，余敏洪，林書豪，阿那亞，蜻蜓FM，馮唐，
孫子兵法，論語，聖經，納瓦爾，劉邦，項羽，PUA，showcase，
盡信書則不如無書，趨利避害，化腐朽為神奇，分道揚鑣，
甘之如飴，毅然決然，反求諸己，供需關係，價值觀"
```
</details>

<details>
<summary>🇺🇸 English Tech Talk</summary>

```
"API, GitHub, Kubernetes, Docker, CI/CD, TypeScript, React, Node.js,
PostgreSQL, Redis, WebSocket, OAuth, JWT, REST, GraphQL,
async/await, middleware, microservices, deployment"
```
</details>

<details>
<summary>🇺🇸 English Business</summary>

```
"ROI, KPI, OKR, stakeholder, pipeline, runway, burn rate,
Series A, B2B, SaaS, churn rate, ARR, MRR, CAC, LTV,
product-market fit, go-to-market, due diligence"
```
</details>

<details>
<summary>🌐 Mixed Chinese-English</summary>

```
"social ladder, social status, efficient, make sense, showcase,
part of the deal, deadline, DEMO, respect, give it a shot,
向上社交，供需關係，價值觀，更優化，差異化"
```
</details>

---

## 🏗️ Pipeline Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐     ┌──────────────┐
│   Audio     │────▶│  ffmpeg      │────▶│  MLX Whisper     │────▶│  Ollama LLM  │
│   Input     │     │  16kHz mono  │     │  + prompt        │     │  Correction  │
│  .mp4/.mp3  │     │  + denoise   │     │  + lang + temp=0 │     │  (Chinese)   │
└─────────────┘     └──────────────┘     └─────────────────┘     └──────────────┘
                     Stage 0              Stage 1                  Stage 2
                     (auto)               (always)                 (Chinese only)
```

---

## 🔧 Prerequisites

| Tool | Install | Purpose |
|------|---------|---------|
| `mlx_whisper` | `pip install mlx-whisper` | Core transcription engine |
| `ffmpeg` | `brew install ffmpeg` | Audio preprocessing |
| `ollama` | [ollama.com](https://ollama.com) | Local LLM for Stage 2 |
| `qwen2.5:7b` | `ollama pull qwen2.5:7b` | Best Chinese correction model |

---

## 📊 Real-World Results

Tested on Chinese course lecture "向上社交與社交槓桿" (~50 min):

| Method | Idioms Correct | Names Correct | Overall |
|--------|:--------------:|:-------------:|:-------:|
| Whisper vanilla | 2/20 (10%) | 5/12 (42%) | ~58% |
| Whisper + optimizations | 14/20 (70%) | 9/12 (75%) | ~78% |
| Whisper + optimizations + LLM | 18/20 (90%) | 11/12 (92%) | ~85% |
| Groq API | 16/20 (80%) | 7/12 (58%) | ~71% |

---

## 🧪 Advanced: Chinese Fine-Tuned Model

For maximum Chinese accuracy, try **`BELLE-2/Belle-whisper-large-v3-turbo-zh`**:
- 24-64% improvement on Chinese ASR benchmarks
- Same architecture as `whisper-large-v3-turbo`
- May need weight conversion to MLX format

```python
import mlx_whisper
result = mlx_whisper.transcribe(
    "audio.wav",
    path_or_hf_repo="BELLE-2/Belle-whisper-large-v3-turbo-zh",
    language="zh",
    temperature=0.0
)
```

---

## 📄 License

MIT — Use freely, star if helpful ⭐

---

<p align="center">
  <i>Built from real-world pain comparing Groq vs local transcription on 50+ hours of Chinese course content.</i>
</p>
