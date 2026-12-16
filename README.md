<div dir="rtl">

# מעגל תרגום שמוכיח את עצמו: Evals לסוכני AI

**תרגיל כיתה, שיעור 09 (Evals), קורס בינה מלאכותית, אוניברסיטת בר-אילן, ד"ר יורם סגל**
קוד קבוצה `biu-yayo` · הגשה אישית: **יואב הרמתי** (Yoav Haramaty)

> שלושה סוכני תרגום (haiku) מעבירים טקסט מאנגלית לצרפתית, לעברית ובחזרה לאנגלית. סוכן שופט (sonnet) בחדר נפרד בודק אם המשמעות נשמרה.
> הכנסנו רעש בכוונה, מדדנו באותיות, במשמעות ובמחוון, בדקנו את השופט מול תיוג אנושי, והשווינו שתי גרסאות הנחיה במבחן פרמוטציה.
> **כל מספר בדף הזה הגיע מקריאה אמיתית למודל, והוא רשום ביומן.**

</div>

<p align="center"><img src="results/noise-A.png" width="92%" alt="Quality vs noise, version A"/></p>

<div dir="rtl">

📋 **מסמך הדרישות:** [`PRD.md`](PRD.md) (מטרה, דרישות, תנאי קבלה וסטטוס) · 📝 **הרפלקציה:** [`evals.md`](evals.md)

## שלוש התוצאות

| | תוצאה | קובץ |
|---|---|---|
| 📉 **גרף איכות מול רעש** | רעש מילים פוגע יותר מרעש אותיות. ב-20% רעש מילים השופט נתן 1 מתוך 5 לכל ארבעת הטקסטים, בזמן ש-cosine עוד היה 0.72 | [`results/noise-A.png`](results/noise-A.png) |
| 🧮 **מטריצת בלבול** | השופט הסכים עם התוויות האנושיות ב-8 מתוך 10, ו-cosine≥0.85 ב-7. ב-`t4-char-0.2` הדמיון היה **0.96**, אבל השם *Eitan Ron* הפך ל-*Eyal Ravon* | [`results/confusion.md`](results/confusion.md) |
| ⚖️ **מבחן A/B** | "גרסה B **לא הוכחה** כטובה מגרסה A": שופט 2.05 → 2.20, ‏**p = 0.347**. ‏cosine‏ 0.738 → 0.760, ‏p = 0.382 | [`results/ab.md`](results/ab.md) |

## הארכיטקטורה

</div>

```text
run_loop.py (manager)            every step = a new, isolated `claude -p` process
  │  noise.py (seed 42) ── applied before translator-fr ONLY
  ├─► translator-fr  (haiku)  EN → FR ─┐
  ├─► translator-he  (haiku)  FR → HE  │  development team: each one sees only
  ├─► translator-en  (haiku)  HE → EN ─┘  the previous step's output
  │
  └─► judge (sonnet), in a separate room: ORIGINAL + FINAL + judge_tools.py metrics only
        → JSON {score 1-5, meaning_preserved, names_ok, numbers_ok, negation_ok, invented, ...}
        → results/<V>.csv  +  runs/log-<V>.jsonl (every intermediate text, tokens, cost, seconds)
```

<div dir="rtl">

**בידוד אמיתי, לא רק בשם.** כל קריאה רצה בתיקייה ריקה וזמנית, עם `--tools ""` ‏`--strict-mcp-config` ‏`--setting-sources ""` ו-`--no-session-persistence`. כך לסוכן אין כלים, אין MCP, אין הגדרות ואין זיכרון: הוא רואה רק את ההנחיה ואת הטקסט שקיבל ב-stdin ([`claude_cli.py`](claude_cli.py)).

## 12 השלבים: מה נעשה ואיפה ההוכחה

| שלב | מה | הוכחה |
|---|---|---|
| 1 | תיקיות, `uv`, מודל ההטמעה `paraphrase-multilingual-MiniLM-L12-v2` | נטען ב-`judge_tools.py` |
| 2 | ארבעה טקסטים בפסיכולוגיה, 79–85 מילים, שמות בדויים | [`texts/`](texts/) |
| 3 | שלושה מתרגמים (`tools: Read`, `model: haiku`) | [`.claude/agents/`](.claude/agents/), [`versions/A/`](versions/A/) |
| 4 | מעגל עיוור דרך סוכני משנה, מול תרגום באותה שיחה (זליגת הקשר) | [`runs/t1-loop.md`](runs/t1-loop.md) + תמלילים |
| 5 | `noise.py`: רעש אותיות ומילים, זרע קבוע | [`runs/noise-demo.txt`](runs/noise-demo.txt) |
| 6 | `judge_tools.py`: ‏Levenshtein ו-cosine, ‏`--selftest` | [`runs/selftest.txt`](runs/selftest.txt) |
| 7 | סוכן שופט (sonnet) ובדיקה על ORIG מול R3 | [`runs/judge-test.json`](runs/judge-test.json) |
| 8 | `run_loop.py`: ‏20 מעגלים, 4 במקביל, ניסיון חוזר עם השהיה | [`results/A.csv`](results/A.csv), [`runs/log-A.jsonl`](runs/log-A.jsonl) |
| 9 | `plot.py`: גרף איכות מול רעש | [`results/noise-A.png`](results/noise-A.png) |
| 10 | תיוג אנושי ומטריצות בלבול | [`results/human.csv`](results/human.csv), [`results/confusion.md`](results/confusion.md) |
| 11 | גרסה B ומבחן פרמוטציה מזווג (10,000 היפוכי סימן, זרע 0) | [`results/B.csv`](results/B.csv), [`results/ab.md`](results/ab.md) |
| 12 | רפלקציה וביקורת 10/90 | [`evals.md`](evals.md), [`results/audit.md`](results/audit.md) |

### שלב 3: הסוכנים

</div>

<p align="center"><img src="screenshots/agents-setup.png" width="85%" alt="The four sub-agent files"/></p>

<div dir="rtl">

### שלבים 5–7: רעש, "פרדוקס האותיות" והשופט

המספרים של טבלה 2 בחוברת שוחזרו בדיוק: Levenshtein מעדיף את המשפט **השגוי** R3 ‏(0.76 מול 0.73), ו-cosine מסדר אותם נכון (0.98 מול 0.68, מרחק 0.32). השופט קיבל את ORIG מול R3 והחזיר `score 1`, ‏`meaning_preserved: false`, והנימוק מזכיר את השלילה שאבדה. אותה פקודה עם `--seed 42` נותנת פלט זהה, ועם `--seed 7` פלט אחר.

</div>

<p align="center">
  <img src="screenshots/selftest.png" width="49%" alt="judge_tools self-test and judge test"/>
  <img src="screenshots/noise.png" width="49%" alt="noise.py demo"/>
</p>

<div dir="rtl">

### שלב 4: זליגת הקשר

במעגל העיוור (שלוש קריאות `Agent` נפרדות ל-`translator-fr/he/en`) "exam anxiety" הפך ל-"test anxiety". כשהסשן הראשי תרגם את אותה עברית בעצמו, אחרי שכבר ראה את המקור, חזר הביטוי המקורי "exam anxiety". זו זליגת הקשר: הסוף "באותה שיחה" קרוב יותר למקור, כי המתרגם ראה את התשובה.

### שלב 8: הסוכן המנהל רץ

</div>

<p align="center"><img src="screenshots/loop-run-A.png" width="85%" alt="run_loop.py version A console"/></p>

<div dir="rtl">

**ממצא לא מתוכנן: מסנן הבטיחות.** ב-40% רעש מילים ("cactus city of carpet trumpet...") ה-API סירב לתרגם, גם בניסיון חוזר. סירוב הוא כישלון של המוצר, ולכן לא עקפנו אותו: השרשרת נעצרת, ה-FINAL נרשם כ-`[no translation: ...]`, השופט נותן לו ציון, והיומן מסמן `refused: true`. בגרסה A זה קרה ב-2 מעגלים מתוך 20.

### שלב 10: שופטים את השופט

</div>

<p align="center"><img src="results/confusion.png" width="80%" alt="Confusion matrices"/></p>

<div dir="rtl">

> ⚠️ **שקיפות:** את 10 התוויות ב-`human.csv` קבע **יואב הרמתי**. התיוג **לא היה עיוור**: ההחלטות התקבלו לפי רשימת הבדלים בין המקור לתוצאה, ואחרי המלצה של מודל. לפני כן תייג מודל נפרד (claude-opus) את אותן 10 שורות בעיוורון ([`runs/labels-proxy.jsonl`](runs/labels-proxy.jsonl)), והתוויות זהות ב-10 מתוך 10. בגלל ההמלצה, ההסכמה הזו אינה ראיה עצמאית.

### שלב 11: גרסה B ומבחן A/B

</div>

<p align="center"><img src="screenshots/loop-run-B-ab.png" width="85%" alt="Version B and the A/B test"/></p>

<div dir="rtl">

**השערת האפס:** גרסה B אינה טובה מגרסה A. ‏p = 0.347 פירושו שאם אין הבדל אמיתי, מקרה לבדו מייצר פער כזה או גדול ממנו בכ-35% מהפעמים. לכן **לא הוכח שיפור**, וזה לא אומר ש-B גרועה. ב-15 מתוך 20 הזוגות ציון השופט זהה. B עזרה בעיקר בלי רעש וברעש אותיות (cosine‏ 0.87 מול 0.78 ב-40%), ולא ברעש מילים.

</div>

<p align="center"><img src="results/noise-B.png" width="80%" alt="Quality vs noise, version B"/></p>

<div dir="rtl">

### שלב 12: ביקורת 10/90

| | עלות | חלק |
|---|---|---|
| מוצר: מתרגמי גרסה A (56 קריאות) | $0.033 | 8% |
| בדיקה: שופט A, כל גרסה B, שופט B | $0.366 | 92% |
| מחוץ ל-CSV: הדגמת שלב 4, תיוג עיוור, בדיקת שופט | $0.37 | |

**סה"כ: כ-$0.77, ובגרסאות A ו-B יחד כ-316 אלף טוקנים.** בערך עשירית לבנייה ותשע עשיריות לבדיקה, כמו בהרצאה. הפירוט ב-[`results/audit.md`](results/audit.md).

## הרצה מחדש

דרישות: Windows או macOS או Linux, ‏[uv](https://docs.astral.sh/uv/), ‏[Claude Code](https://claude.com/claude-code) מחובר (`claude auth login`). אין צורך במפתח API בקוד.

</div>

```powershell
uv run judge_tools.py --selftest      # the ORIG/R1/R3 paradox
uv run noise.py texts/t4.txt --type word --level 0.4 --seed 42
uv run judge_test.py                  # the judge on ORIG vs R3
uv run run_loop.py --version A        # 20 loops, ~2-4 min, ~$0.20 (add --resume after an interruption)
uv run run_loop.py --version B
uv run plot.py A; uv run make_sheet.py; uv run confusion.py
uv run ab_test.py; uv run audit.py
```

<div dir="rtl">

## מבנה התיקייה

</div>

```text
.claude/agents/   translator-fr|he|en.md (haiku) · judge.md (sonnet)
versions/         A/ · B/ (prompts read by run_loop.py) · judge.md
texts/            t1..t4.txt
noise.py · judge_tools.py · claude_cli.py · run_loop.py      (each file <= 150 lines)
plot.py · make_sheet.py · label_proxy.py · confusion.py · ab_test.py · audit.py · judge_test.py
runs/     t1-loop.md (+ transcripts) · log-A.jsonl · log-B.jsonl · console logs · selftest · judge-test
results/  A.csv · B.csv · noise-A.png · noise-B.png · human.csv · confusion.md/.png · ab.md · audit.md
screenshots/      PNGs rendered verbatim from the console logs (make_screenshots.py)
PRD.md            goal, requirements, acceptance criteria, status
evals.md          the one-page reflection
```

<div dir="rtl">

## מגבלות (Red Team)

- ‏4 טקסטים, זרע אחד וחזרה אחת: 20 זוגות. טווח הטעות רחב, ופער קטן מחצי נקודת שופט הוא רעש.
- את התוויות קבע אדם אחד, לא בעיוורון ואחרי המלצה של מודל, ולכן ייתכן שהן מוטות לכיוון המודל. גם השופט הוא Claude.
- המסנן סירב לחלק מהקלטים הרועשים, ולכן ב-40% רעש מילים הציון מודד גם "האם ה-API מסכים לענות".
- `cost_usd` הוא `total_cost_usd` שמדווח ה-CLI. קריאות האבחון של המסנן לא נרשמו (סנטים בודדים).

</div>
