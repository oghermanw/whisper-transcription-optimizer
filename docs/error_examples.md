# Common Chinese ASR Errors & Fixes

> Reference table of real errors found comparing local Whisper MLX vs Groq API on Chinese course content.

---

## Homophones (同音字)

| Correct | Whisper Error | Pinyin | Fix Method |
|---------|--------------|--------|------------|
| 貴人 | 歸人 | guìrén | Add to prompt |
| 論語 | 淪語 | lúnyǔ | Add to prompt |
| 趨利避害 | 趨利必害 | qūlì bìhài | Add to prompt |
| 瑟瑟發抖 | 澀澀發抖 | sèsè fādǒu | Add to prompt |
| 向外歸因 | 向外歸陰 | guīyīn | LLM correction |
| 邏輯閉環 | 邏輯必還 | bìhuán | Add to prompt |
| 討好式 | 討好事 | tǎohǎo shì | LLM correction |
| 段位比你高 | 段偉畢你高 | duànwèi | LLM correction |

## Idioms (成語)

| Correct | Whisper Error | Impact |
|---------|--------------|--------|
| 盡信書則不如無書 | 進行書則不如誤書 | 🔴 Completely unreadable |
| 化腐朽為神奇 | 化復修衛生期 | 🔴 Completely unreadable |
| 分道揚鑣 | 分到揚標 | 🟡 Guessable |
| 轉危為機 | 轉微微雞 | 🔴 Completely unreadable |
| 毅然決然 | 依然居然 | 🔴 Meaning changed |
| 甘之如飴 | 甘肆如意 | 🟡 Guessable |
| 反求諸己 | 反求出擊 | 🔴 Meaning changed |
| 溜須拍馬 | 流血拍馬 | 🟡 Guessable |
| 扪心自問 | 門心自問 | 🟡 Close |
| 前途無量 | 前途污量 | 🟡 Guessable |
| 食之無味棄之可惜 | 實質無味氣質有肉 | 🔴 Completely wrong |

## Proper Nouns (專有名詞)

| Correct | Whisper Error | Type |
|---------|--------------|------|
| 蜻蜓FM | 青天FM | Brand |
| 阿那亞 | 安娜亞 | Place |
| 馮唐 | 馮堂 | Person |
| 項羽 | 相羽 | Historical figure |
| 孤獨圖書館 | 孤獨屠宛 | Landmark |
| 嫖娼 | 嫖生 | Term |
| showcase | 收 case | English term |

## Groq Also Gets Wrong

| Correct | Groq Error | Note |
|---------|-----------|------|
| 甘之如飴 | 甘之如一 | Both Whisper and Groq fail |
| 馮唐 | 馮棠/馮達爾 | Inconsistent |
| 阿那亞 | 安娜雅/安奈亞 | Inconsistent across mentions |
| 畢不了業 | 閉不了頁 | Close but wrong |
| PUA | POA | Both get wrong |

---

## Prevention Strategy

1. **Idioms**: Add ALL idioms to `--initial-prompt` → fixes 80%+
2. **Names**: Add ALL proper nouns to prompt → fixes 70%+
3. **Remaining errors**: LLM post-processing catches most
4. **Stubborn errors**: Manual spot-check on names (5 min)
