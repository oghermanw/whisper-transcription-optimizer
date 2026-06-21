# Prompt Library for Whisper Transcription

> **Max 224 tokens per prompt. List keywords only, comma-separated.**

---

## Chinese Course Prompts (你的 7 個課程)

### 向 — 向上社交與社交槓桿
```
向上社交，社交槓桿，余敏洪，林書豪，阿那亞，蜻蜓FM，馮唐，
孫子兵法，論語，聖經，納瓦爾，劉邦，項羽，孔子，PUA，showcase，
盡信書則不如無書，趨利避害，化腐朽為神奇，分道揚鑣，
甘之如飴，毅然決然，反求諸己，溜須拍馬，扪心自問，
瑟瑟發抖，食之無味棄之可惜，善之善者無智名無勇功，
不盡知用兵之害者則不能盡知用兵之利也，
交個朋友，供需關係，價值觀，更優化，差異化，可持續性
```

### 孫 — 孫子兵法
```
孫子兵法，知己知彼百戰不殆，不戰而屈人之兵，
兵者詭道也，上兵伐謀其次伐交其次伐兵其下攻城，
以逸待勞，圍魏救趙，聲東擊西，欲擒故縱，
勢者因利而制權也，廟算，五事七計
```

### 心 — 阿德勒心理學
```
阿德勒心理學，自卑與超越，課題分離，被討厭的勇氣，
共同體感覺，目的論，原因論，社會興趣，生活風格，
自卑感，優越感，補償作用，橫向關係，縱向關係
```

### 持 — 持續力
```
持續力，習慣養成，刻意練習，心流，自律，自制力，
延遲滿足，意志力，堅持，目標管理，覆盤
```

### 習 — 學習方法
```
學習方法，費曼學習法，刻意練習，間隔重複，
主動學習，被動學習，知識管理，認知負荷，
記憶宮殿，思維導圖，批判性思維
```

### 自 — 自我認知
```
自我認知，自我管理，情緒管理，元認知，
內驅力，外驅力，自我效能感，心理韌性
```

### IP — 個人品牌
```
個人IP，個人品牌，自媒體，內容創作，流量，
粉絲，變現，商業模式，抖音，小紅書，公眾號，
直播，短視頻，切片，MCN，KOL，KOC
```

---

## English Prompts

### General (Clear Audio)
```
Punctuate properly with commas, periods, and question marks.
```

### Tech / Programming
```
API, GitHub, Kubernetes, Docker, CI/CD, TypeScript, React, Node.js,
PostgreSQL, Redis, WebSocket, OAuth, JWT, REST, GraphQL,
async/await, middleware, microservices, deployment
```

### Business / Finance
```
ROI, KPI, OKR, stakeholder, pipeline, runway, burn rate,
Series A, B2B, SaaS, churn rate, ARR, MRR, CAC, LTV,
product-market fit, go-to-market, due diligence
```

### AI / Machine Learning
```
LLM, GPT, transformer, fine-tuning, RAG, embeddings, vector database,
RLHF, inference, latency, throughput, quantization, LoRA,
attention mechanism, tokenizer, prompt engineering
```

---

## Mixed Chinese-English
```
social ladder, social status, efficient, make sense, doesn't make sense,
showcase, part of the deal, deadline, DEMO, respect, give it a shot,
向上社交，供需關係，價值觀，更優化，差異化，可持續性
```

---

## How to Write Your Own Prompt

### Step 1: Listen to first 2 minutes, note these categories:
```
- People names:     ___________________
- Brand/company:    ___________________
- Place names:      ___________________
- Technical terms:  ___________________
- Idioms/quotes:    ___________________
```

### Step 2: Combine into comma-separated list

### Step 3: Run → check errors → add missed terms → re-run

### Token Budget:
| Language | 224 tokens ≈ |
|----------|-------------|
| Chinese  | ~150-180 characters |
| English  | ~50-70 words |
