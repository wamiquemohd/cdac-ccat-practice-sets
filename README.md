# CDAC C-CAT Mock Test 🎯

> **Free, browser-based mock exams for C-CAT 2026 — no login, no install, just practice.**

[![Live Site](https://img.shields.io/badge/🔗_Live_Site-wamiquemohd.github.io-4CAF50?style=for-the-badge)](https://wamiquemohd.github.io/cdac-ccat-practice-sets/)
[![Sets Available](https://img.shields.io/badge/Practice_Sets-7_Available-2196F3?style=for-the-badge)](#practice-sets)
[![No Login](https://img.shields.io/badge/Access-No_Login_Required-FF9800?style=for-the-badge)](#how-to-use)

*Built and maintained by **Mohd Wamique (ex-CDACian)*** — someone who's been through the exam and wants to make your prep easier.

---

## What is C-CAT?

The **C-CAT (C-DAC Common Admission Test)** is a national-level entrance exam for admission to C-DAC's PG Diploma programmes — **PG-DAC**, **PG-DBDA**, **PG-DITISS**, **PG-DESD**, **PG-DVLSI**, **PG-DIoT**, and more.

| Section | Topics | Time |
|---------|--------|------|
| **A** | English, Quant, Reasoning | 1 hr |
| **B** | C, Data Structures, OOP, OS, Networking, Big Data & AI | 1 hr |
| **C** | Digital Electronics, Microprocessors, Embedded Systems *(DESD/DVLSI/DIoT only)* | 1 hr |

**Marking:** +3 for correct, −1 for wrong, 0 for skipped.

---

## Practice Sets

Eleven sets: eight full-length papers, progressively harder, plus three
section-only papers for practising one section at a time.

| # | Set | Difficulty | Sections | Questions | Time |
|---|-----|-----------|----------|-----------|------|
| 1 | Practice Set 1 | 🟢 Normal | A + B | 100 | 2 hrs |
| 2 | Practice Set 2 | 🟡 Advanced | A + B | 100 | 2 hrs |
| 3 | Practice Set 3 | 🟠 Advanced + C | A + B + C | 150 | 3 hrs |
| 4 | Practice Set 4 | 🟡 Advanced | A + B | 100 | 2 hrs |
| 5 | Practice Set 5 | 🟡 Advanced | A + B | 100 | 2 hrs |
| 6 | Practice Set 6 | 🔴 Advanced Pro | A + B | 100 | 2 hrs |
| 7 | Practice Set 7 | 🔥 Advanced Pro Max | A + B | 100 | 2 hrs |
| 8 | Section A Paper | 🎯 Section A only | A | 50 | 1 hr |
| 9 | Section B Paper | 🎯 Section B only | B | 50 | 1 hr |
| 10 | Section C Paper | 🎯 Section C only | C | 50 | 1 hr |
| 11 | Practice Set 11 | 🔵 Full mock | A + B | 100 | 2 hrs |

Sets 8, 9 and 10 follow the official C-CAT pattern for a single section: 50
questions, one hour, +3 for a correct answer and −1 for a wrong one, 150 marks.
The section contents come from CDAC's own admission booklet and website:

- **Section A** — English, Quantitative Aptitude, Reasoning, *Computer
  Fundamentals & Concepts of Programming*
- **Section B** — C Programming, Data Structures, OOP Concepts using C++,
  Operating Systems & Networking, Basics of Big Data & AI
- **Section C** — Computer Architecture, Digital Electronics, Microprocessors

Note that Computer Fundamentals belongs to **Section A**, not Section B — several
widely copied prep sites get this wrong. Every set here puts 12 of its 50 Section
A questions on that topic, matching the official list.

CDAC publishes no sample papers and no per-topic weightage, so the split within
each section is an informed estimate, not an official one.

**Set 11** follows the section blueprint used by a widely circulated third-party
2027 practice paper — Section A as 12 English, 13 Quantitative Aptitude, 13
Reasoning and 12 Computer Fundamentals; Section B as 13 C, 10 Data Structures,
10 OOP, 11 Operating Systems & Networking and 6 Big Data & AI. Only the layout
is borrowed; every question is original to this repository.

Every question in every set carries a written explanation of why the answer
is right, shown on the results page alongside your attempt.

Answer keys are balanced: in each set the correct answer falls on A, B, C and D
in equal measure, so guessing one letter throughout scores zero against the
-1 negative marking. Questions with numeric options list them in ascending
order, as a real paper does; questions whose options are positional
("None of the above", "Only I") keep the order they were written in.

All sets include:
- Reading Comprehension passages (Cloud, Neural Networks, AI Ethics)
- Big Data & AI questions (Hadoop, MapReduce, Spark, ML)
- Section C (Set 3) covers: Digital Electronics, 8085/8086, Embedded C, RTOS, ARM, I2C/SPI/UART/CAN, IoT

---

## Features

| Feature | Details |
|---------|---------|
| ⏱ **Timed sections** | 60-minute countdown per section, auto-submit on timeout |
| 🎨 **Question palette** | Colour-coded: Not Visited / Not Answered / Answered / Marked |
| 📊 **Results breakdown** | Score, section-wise analysis, time spent, and a written explanation for every question |
| 📄 **PDF export** | Save your results as a printable report |
| 🔒 **Answer obfuscation** | Answer keys are XOR + Base64 encoded and DevTools opening is detected during the exam. This deters casual peeking — it is not real security, since the page must decode the keys to mark your paper. |
| 📱 **Mobile friendly** | Works on phones and tablets — no app needed |
| 💾 **Mid-exam save** | Refreshing won't lose your progress |
| 🏷️ **Nickname** | Personalise your exam session and result card |

---

## How to Use

1. Go to **[wamiquemohd.github.io/cdac-ccat-practice-sets](https://wamiquemohd.github.io/cdac-ccat-practice-sets/)**
2. Pick a Practice Set (start with Set 1 if you're new, jump to Set 6–7 to
   stress-test yourself, or use Sets 8–10 to drill a single section)
3. Enter your nickname
4. Attempt Section A → Section B (→ Section C for Set 3; Sets 8–10 are a
   single section and go straight to the results)
5. View your detailed results and download the PDF

No signup. No ads. The exam itself runs entirely in your browser.

**One thing to know:** when you submit, a summary of your result — nickname,
score, correct/wrong/unattempted counts and time taken — is posted to
Formspree so the author can see how the sets are being used. No answers and
no personal details are sent. Everything else, including your in-progress
answers, stays in your browser's local storage.

---

## Tech Stack

- **Single-file** HTML/CSS/JS — no frameworks, no build tools, no dependencies
- Hosted on **GitHub Pages** (free, forever)
- Results submitted via **Formspree**
- Questions encoded and bundled by `generate.py` (Python 3)

```
├── index.html        ← The complete exam (all 11 sets, all logic, ~405 KB) — generated
├── generate.py       ← Question data for all 11 sets + the build script
├── explanations.py   ← Per-question explanations and reviewed answer-key corrections
└── README.md
```

`index.html` is a build output. Edit the questions in `generate.py` and the
explanations in `explanations.py`, then regenerate — don't hand-edit the
question data inside `index.html`.

To rebuild after editing questions:

```bash
python3 generate.py
```

---

## Disclaimer

Unofficial practice resource for educational purposes. Questions are based on the publicly known C-CAT syllabus — not sourced from official C-DAC papers. For official info, visit [cdac.in](https://www.cdac.in).
