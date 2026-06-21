# Command Reference

> Copy-paste ready commands for every transcription scenario.

---

## Chinese Course Content
```bash
mlx_whisper video.mp4 \
  --model mlx-community/whisper-large-v3-mlx \
  --language zh \
  --temperature 0 \
  --initial-prompt "人名，品牌名，成語1，成語2" \
  --output-format txt \
  --output-dir ./output
```

## English Podcast (Clear Audio)
```bash
mlx_whisper podcast.mp3 \
  --model mlx-community/whisper-large-v3-turbo \
  --language en \
  --temperature 0 \
  --output-format txt
```

## English Tech Talk
```bash
mlx_whisper tech_talk.mp4 \
  --model mlx-community/whisper-large-v3-mlx \
  --language en \
  --temperature 0 \
  --initial-prompt "API, Kubernetes, Docker, CI/CD, TypeScript, React, Node.js" \
  --output-format txt
```

## English Business Meeting
```bash
mlx_whisper meeting.m4a \
  --model mlx-community/whisper-large-v3-mlx \
  --language en \
  --temperature 0 \
  --initial-prompt "ROI, KPI, OKR, stakeholder, pipeline, product-market fit" \
  --output-format txt
```

## Mixed Chinese-English
```bash
mlx_whisper mixed.mp4 \
  --model mlx-community/whisper-large-v3-mlx \
  --language zh \
  --temperature 0 \
  --initial-prompt "social ladder, make sense, showcase, 向上社交，供需關係" \
  --output-format txt
```

## Noisy Audio
```bash
# Step 1: Denoise
ffmpeg -i noisy.mp4 -ar 16000 -ac 1 -af "afftdn=nf=-25" -c:a flac clean.flac

# Step 2: Transcribe
mlx_whisper clean.flac \
  --model mlx-community/whisper-large-v3-mlx \
  --language zh \
  --temperature 0 \
  --hallucination-silence-threshold 0.5 \
  --no-speech-threshold 0.3 \
  --initial-prompt "your keywords..." \
  --output-format txt
```

## Full Pipeline (Best Quality)
```bash
python3 transcribe_pipeline.py video.mp4 --ollama-model qwen2.5:7b
```

## Whisper Only (Skip LLM)
```bash
python3 transcribe_pipeline.py video.mp4 --skip-llm
```

---

## Parameter Reference

| Parameter | Value | When to Use |
|-----------|-------|-------------|
| `--language zh` | `zh` | Chinese content |
| `--language en` | `en` | English content |
| `--temperature 0` | `0` | **Always** |
| `--initial-prompt` | keywords | Chinese (always), English (when jargon) |
| `--model` large-v3 | `mlx-community/whisper-large-v3-mlx` | Chinese / important / noisy |
| `--model` turbo | `mlx-community/whisper-large-v3-turbo` | Clear English |
| `--hallucination-silence-threshold` | `0.5` | Audio with long pauses |
| `--no-speech-threshold` | `0.3` | Noisy environments |
