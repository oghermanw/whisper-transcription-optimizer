#!/usr/bin/env python3
"""
🎙️ 兩階段本地語音轉錄 Pipeline
Stage 1: mlx-whisper (ASR 語音辨識) — 帶 prompt + language + temperature 優化
Stage 2: Local LLM 校對 (via Ollama) — 修正同音字/成語/專有名詞

用法:
    python3 transcribe_pipeline.py <音頻檔案路徑> [--skip-llm] [--model whisper模型] [--ollama-model ollama模型]

例子:
    python3 transcribe_pipeline.py video.mp4
    python3 transcribe_pipeline.py video.mp4 --skip-llm
    python3 transcribe_pipeline.py video.mp4 --ollama-model qwen2.5:7b
"""

import subprocess
import sys
import os
import json
import argparse
import tempfile

# ═══════════════════════════════════════════════════════════════
# 📝 PROMPT LIBRARY — 根據內容類型自動選擇最佳 prompt
# ═══════════════════════════════════════════════════════════════
#
# 🔑 prompt 設計原則（適用於所有語言）:
#   1. 列出會出現嘅專有名詞（人名、品牌、地名）
#   2. 列出容易聽錯嘅成語/固定搭配
#   3. 列出領域專業術語
#   4. 用目標語言寫 prompt（中文內容用中文 prompt）
#   5. 最多 224 tokens — 簡潔精準，唔好寫句子
#
# ═══════════════════════════════════════════════════════════════

CONTEXT_PROMPTS = {
    # ─── 你的 7 個課程 ─────────────────────────────────────
    "向": (
        "向上社交，社交槓桿，余敏洪，林書豪，阿那亞，蜻蜓FM，馮唐，"
        "孫子兵法，論語，聖經，納瓦爾，劉邦，項羽，孔子，PUA，showcase，"
        "盡信書則不如無書，趨利避害，化腐朽為神奇，分道揚鑣，"
        "甘之如飴，毅然決然，反求諸己，溜須拍馬，扪心自問，"
        "瑟瑟發抖，食之無味棄之可惜，善之善者無智名無勇功，"
        "不盡知用兵之害者則不能盡知用兵之利也，"
        "交個朋友，供需關係，價值觀，更優化，差異化，可持續性"
    ),
    "孫": (
        "孫子兵法，知己知彼百戰不殆，不戰而屈人之兵，"
        "兵者詭道也，上兵伐謀其次伐交其次伐兵其下攻城，"
        "以逸待勞，圍魏救趙，聲東擊西，欲擒故縱，"
        "勢者因利而制權也，廟算，五事七計"
    ),
    "心": (
        "阿德勒心理學，自卑與超越，課題分離，被討厭的勇氣，"
        "共同體感覺，目的論，原因論，社會興趣，生活風格，"
        "自卑感，優越感，補償作用，橫向關係，縱向關係"
    ),
    "持": (
        "持續力，習慣養成，刻意練習，心流，自律，自制力，"
        "延遲滿足，意志力，堅持，目標管理，覆盤"
    ),
    "習": (
        "學習方法，費曼學習法，刻意練習，間隔重複，"
        "主動學習，被動學習，知識管理，認知負荷，"
        "記憶宮殿，思維導圖，批判性思維"
    ),
    "自": (
        "自我認知，自我管理，情緒管理，元認知，"
        "內驅力，外驅力，自我效能感，心理韌性"
    ),
    "ip": (
        "個人IP，個人品牌，自媒體，內容創作，流量，"
        "粉絲，變現，商業模式，抖音，小紅書，公眾號，"
        "直播，短視頻，切片，MCN，KOL，KOC"
    ),

    # ─── 通用中文 ──────────────────────────────────────────
    "zh_general": (
        "繁體中文，口語對話風格"
    ),

    # ─── 英文（通常唔需要太多 prompt，但以下情況有幫助） ───
    "en_general": (
        "Punctuate properly with commas, periods, and question marks."
    ),
    "en_tech": (
        "API, GitHub, Kubernetes, Docker, CI/CD, TypeScript, React, Node.js, "
        "PostgreSQL, Redis, WebSocket, OAuth, JWT, REST, GraphQL, "
        "async/await, middleware, microservices, deployment"
    ),
    "en_business": (
        "ROI, KPI, OKR, stakeholder, pipeline, runway, burn rate, "
        "Series A, B2B, SaaS, churn rate, ARR, MRR, CAC, LTV, "
        "product-market fit, go-to-market, due diligence"
    ),

    # ─── 預設 ─────────────────────────────────────────────
    "default": (
        "繁體中文課程內容，口語對話風格"
    ),
}

# ═══════════════════════════════════════════════════════════════
# 🎛️ TECHNIQUE PROFILES — 每種場景嘅最佳參數組合
# ═══════════════════════════════════════════════════════════════
#
# 英文 vs 中文嘅關鍵差異：
#   英文：Whisper 本身就好準（WER ~5%），唔太需要 LLM 後處理
#   中文：同音字問題嚴重（WER ~15-25%），需要 prompt + LLM
#
# ═══════════════════════════════════════════════════════════════

TECHNIQUE_PROFILES = {
    "zh_course": {
        "description": "中文課程/講座（你嘅主要用途）",
        "language": "zh",
        "temperature": "0",
        "model": "mlx-community/whisper-large-v3-mlx",
        "need_llm": True,            # ← 中文一定要 LLM 校對
        "need_preprocess": True,
        "hallucination_silence_threshold": "1.0",
    },
    "zh_casual": {
        "description": "中文日常對話/播客",
        "language": "zh",
        "temperature": "0",
        "model": "mlx-community/whisper-large-v3-mlx",
        "need_llm": True,
        "need_preprocess": True,
        "hallucination_silence_threshold": "0.5",
    },
    "en_clear": {
        "description": "英文清晰語音（演講/課程/播客）",
        "language": "en",
        "temperature": "0",
        "model": "mlx-community/whisper-large-v3-turbo",  # ← turbo 夠用
        "need_llm": False,           # ← 英文唔需要 LLM！
        "need_preprocess": True,
        "hallucination_silence_threshold": "1.0",
    },
    "en_noisy": {
        "description": "英文嘈雜環境（會議/街頭/多人）",
        "language": "en",
        "temperature": "0",
        "model": "mlx-community/whisper-large-v3-mlx",    # ← 用完整版
        "need_llm": False,
        "need_preprocess": True,
        "hallucination_silence_threshold": "0.5",
    },
    "en_tech": {
        "description": "英文技術內容（coding/tech talks）",
        "language": "en",
        "temperature": "0",
        "model": "mlx-community/whisper-large-v3-mlx",
        "need_llm": False,
        "need_preprocess": True,
        "hallucination_silence_threshold": "1.0",
    },
    "mixed": {
        "description": "中英混合內容",
        "language": "zh",            # ← 用中文，Whisper 會自動處理英文部分
        "temperature": "0",
        "model": "mlx-community/whisper-large-v3-mlx",
        "need_llm": True,
        "need_preprocess": True,
        "hallucination_silence_threshold": "1.0",
    },
}

# ═══════════════════════════════════════════════════════════════
# 🧠 LLM 校對系統提示
# ═══════════════════════════════════════════════════════════════

LLM_SYSTEM_PROMPT_ZH = """你是一個專業的中文語音轉錄校對員。你的任務是修正語音辨識（ASR）的常見錯誤。

修正規則：
1. 修正同音字/近音字錯誤（例如：「歸人」→「貴人」，「淪語」→「論語」）
2. 修正成語和固定搭配（例如：「進行書則不如誤書」→「盡信書則不如無書」）
3. 修正人名和品牌名（例如：「青天FM」→「蜻蜓FM」，「安娜亞」→「阿那亞」）
4. 修正語義不通的地方（例如：「轉微微雞」→「轉危為機」）
5. 保持原文的口語風格，不要改變說話者的語氣
6. 不要刪除任何內容，不要增加任何內容
7. 不要改變句子結構，只修正用字錯誤
8. 如果不確定是否有錯，保持原文不變

直接輸出修正後的全文，不要加任何解釋或前言。"""

LLM_SYSTEM_PROMPT_EN = """You are a professional transcription proofreader. Fix common ASR errors:
1. Fix misheard proper nouns and technical terms
2. Fix punctuation and sentence boundaries  
3. Do NOT change the speaker's tone or style
4. Do NOT add or remove any content
5. Output the corrected text directly, no explanations."""

# For backwards compatibility
LLM_SYSTEM_PROMPT = LLM_SYSTEM_PROMPT_ZH


def preprocess_audio(input_path, output_path=None):
    """Stage 0: 音頻預處理 — 轉成 16kHz mono FLAC"""
    if output_path is None:
        output_path = tempfile.mktemp(suffix=".flac")

    print(f"  🔧 預處理: {os.path.basename(input_path)} → 16kHz mono FLAC")
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-ar", "16000",   # 16kHz 採樣率
        "-ac", "1",       # mono 單聲道
        "-map", "0:a",    # 只取音頻軌
        "-c:a", "flac",   # FLAC 無損壓縮
        output_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ⚠️  ffmpeg 預處理失敗，使用原始檔案: {result.stderr[:200]}")
        return input_path

    original_size = os.path.getsize(input_path) / (1024 * 1024)
    new_size = os.path.getsize(output_path) / (1024 * 1024)
    print(f"  ✅ 預處理完成: {original_size:.1f}MB → {new_size:.1f}MB ({new_size/original_size*100:.0f}%)")
    return output_path


def transcribe_whisper(audio_path, model="mlx-community/whisper-large-v3-mlx",
                       prompt="", language="zh"):
    """Stage 1: MLX Whisper 轉錄"""
    print(f"\n🎙️  Stage 1: MLX Whisper 轉錄中...")
    print(f"  模型: {model}")
    print(f"  語言: {language}")
    print(f"  Prompt: {prompt[:80]}..." if len(prompt) > 80 else f"  Prompt: {prompt}")

    # 用 CLI 方式調用（更穩定）
    output_dir = tempfile.mkdtemp()
    cmd = [
        "mlx_whisper",
        audio_path,
        "--model", model,
        "--language", language,
        "--temperature", "0",
        "--output-dir", output_dir,
        "--output-format", "txt",
    ]

    if prompt:
        cmd.extend(["--initial-prompt", prompt])

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"  ❌ Whisper 轉錄失敗!")
        print(f"  stderr: {result.stderr[:500]}")
        return None

    # 讀取輸出
    txt_files = [f for f in os.listdir(output_dir) if f.endswith(".txt")]
    if not txt_files:
        print(f"  ❌ 找不到輸出檔案")
        return None

    output_path = os.path.join(output_dir, txt_files[0])
    with open(output_path, "r", encoding="utf-8") as f:
        text = f.read().strip()

    print(f"  ✅ 轉錄完成: {len(text)} 字")
    return text


def correct_with_llm(raw_text, model="llama3.2"):
    """Stage 2: LLM 校對 — 用 Ollama 本地模型"""
    print(f"\n🧠  Stage 2: LLM 校對中 (模型: {model})...")

    # 將長文本分段處理（每段約 2000 字，避免超出 context window）
    max_chunk = 2000
    chunks = []
    for i in range(0, len(raw_text), max_chunk):
        chunks.append(raw_text[i:i + max_chunk])

    corrected_parts = []
    for i, chunk in enumerate(chunks):
        if len(chunks) > 1:
            print(f"  📄 處理第 {i+1}/{len(chunks)} 段...")

        try:
            result = subprocess.run(
                ["ollama", "run", model],
                input=f"請校對以下語音轉錄文字，直接輸出修正後的全文：\n\n{chunk}",
                capture_output=True,
                text=True,
                timeout=300,  # 5 分鐘超時
                env={**os.environ, "OLLAMA_SYSTEM": LLM_SYSTEM_PROMPT}
            )

            if result.returncode == 0 and result.stdout.strip():
                corrected_parts.append(result.stdout.strip())
            else:
                print(f"  ⚠️  LLM 校對失敗，保留原文")
                corrected_parts.append(chunk)

        except subprocess.TimeoutExpired:
            print(f"  ⚠️  LLM 校對超時，保留原文")
            corrected_parts.append(chunk)

    corrected_text = "\n".join(corrected_parts)
    print(f"  ✅ 校對完成: {len(corrected_text)} 字")
    return corrected_text


def detect_course(filename):
    """根據檔案名稱自動選擇 prompt"""
    filename_lower = filename.lower()
    for key in CONTEXT_PROMPTS:
        if key in filename_lower:
            return key
    return "default"


def main():
    parser = argparse.ArgumentParser(
        description="🎙️ 兩階段本地語音轉錄 Pipeline (Whisper + LLM)"
    )
    parser.add_argument("audio", help="音頻/視頻檔案路徑")
    parser.add_argument("--skip-llm", action="store_true",
                        help="跳過 LLM 校對步驟（只跑 Whisper）")
    parser.add_argument("--skip-preprocess", action="store_true",
                        help="跳過音頻預處理步驟")
    parser.add_argument("--model", default="mlx-community/whisper-large-v3-mlx",
                        help="Whisper 模型 (default: whisper-large-v3-mlx)")
    parser.add_argument("--ollama-model", default="llama3.2",
                        help="Ollama 模型 (default: llama3.2)")
    parser.add_argument("--language", default="zh",
                        help="語言代碼 (default: zh)")
    parser.add_argument("--prompt", default=None,
                        help="自定義 initial prompt（不填則根據檔名自動選擇）")
    parser.add_argument("--output", default=None,
                        help="輸出檔案路徑（不填則自動生成）")

    args = parser.parse_args()

    if not os.path.exists(args.audio):
        print(f"❌ 找不到檔案: {args.audio}")
        sys.exit(1)

    print("=" * 60)
    print("🎙️  兩階段本地語音轉錄 Pipeline")
    print("=" * 60)
    print(f"📁 輸入: {args.audio}")

    # 自動選擇 prompt
    if args.prompt:
        prompt = args.prompt
    else:
        course_key = detect_course(os.path.basename(args.audio))
        prompt = CONTEXT_PROMPTS.get(course_key, CONTEXT_PROMPTS["default"])
        print(f"🔍 自動選擇 prompt: [{course_key}]")

    # Stage 0: 音頻預處理
    audio_path = args.audio
    temp_audio = None
    if not args.skip_preprocess:
        temp_audio = tempfile.mktemp(suffix=".flac")
        audio_path = preprocess_audio(args.audio, temp_audio)

    # Stage 1: Whisper 轉錄
    raw_text = transcribe_whisper(
        audio_path,
        model=args.model,
        prompt=prompt,
        language=args.language,
    )

    if not raw_text:
        print("❌ 轉錄失敗，退出")
        sys.exit(1)

    # 保存原始轉錄結果
    base_name = os.path.splitext(args.audio)[0]
    raw_output = base_name + "_whisper_raw.txt"
    with open(raw_output, "w", encoding="utf-8") as f:
        f.write(raw_text)
    print(f"📄 原始轉錄已保存: {raw_output}")

    # Stage 2: LLM 校對
    if not args.skip_llm:
        corrected_text = correct_with_llm(raw_text, model=args.ollama_model)

        output_path = args.output or (base_name + "_corrected.txt")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(corrected_text)
        print(f"\n📄 校對後結果已保存: {output_path}")
    else:
        print("\n⏭️  已跳過 LLM 校對步驟")

    # 清理臨時檔案
    if temp_audio and os.path.exists(temp_audio):
        os.remove(temp_audio)

    print("\n" + "=" * 60)
    print("✅ 完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
