# FAQ Matching with Semantic Similarity

A professional NLP final-project chatbot that matches a student's differently worded question to the closest stored university FAQ and returns the answer with a similarity percentage.

## Problem

Students often ask the same university question in different words:

- Stored FAQ: **“What is the admission process?”**
- Student asks: **“How can I get admission?”**

A simple exact-keyword search can miss this match. This project uses text preprocessing, synonym/concept expansion, TF-IDF weighting and cosine similarity to rank the closest FAQs. A confidence threshold prevents the chatbot from guessing when a question is unrelated.

## Main features

- Chatbot-style message interface with user and assistant bubbles.
- Typed questions with sample-question chips and a one-click guided demo.
- Voice input through the browser Web Speech API when supported.
- Best FAQ answer with similarity percentage, category and confidence label.
- Top-three ranked matches with visual similarity bars.
- Method panel explaining preprocessing, concept expansion, TF-IDF and cosine similarity.
- Searchable FAQ bank.
- Admin control panel to add FAQs that become searchable immediately.
- Edit/delete for locally added FAQs.
- localStorage persistence for locally added FAQs.
- Export/import locally added FAQs as JSON.
- Reset button to restore the original demo dataset.
- Empty-input validation and a no-match state for unrelated questions.
- Standalone `index.html` for typed matching: no sign-in and no external calls.
- Clean Python implementation of the same core matching method.
- Automated tests for paraphrases, rejection, ordering and admin data operations.

## Dataset

The built-in dataset contains **36 sample/demo university FAQs** across **9 categories**:

- Admissions
- Fees
- Examinations
- Hostel
- Library
- Transport
- Scholarships
- IT Help Desk
- Academics

These are classroom demo answers, not verified information from a specific university. Replace them with an institution's verified FAQs before real deployment.

## How it works

```text
Student question (typed or voice transcript)
        ↓
Lowercase + punctuation removal
        ↓
Stop-word removal + simple stemming
        ↓
Synonym/concept expansion
  apply → admission concept
  tuition/payment → fee concept
  dormitory → hostel concept
  issue → library/borrow concept
        ↓
TF-IDF vectors for the question and every FAQ
        ↓
Cosine similarity ranking
        ↓
Best score ≥ 18%? ── Yes → Show matched FAQ + answer + top 3
        │
        └── No → Say no confident match; do not guess
```

### Similarity formula

```text
similarity(A, B) = (A · B) / (||A|| × ||B||)
```

### Honest method scope

This is **lightweight semantic-style matching**. It understands common alternative wording through a concept dictionary and TF-IDF, but it is not a large neural sentence-embedding model. That choice keeps the classroom demo fast, explainable and reliable without downloading a model.

## Voice input

Click **🎙 Voice**, allow microphone access, and speak a question. The transcript is placed into the same matching flow as typed input.

Important limitation: speech recognition uses the browser's Web Speech API. Availability, language support and whether recognition is processed by a browser service can depend on the browser, device, permissions and network. Therefore:

- Typed FAQ matching works offline from `index.html`.
- Voice recognition itself is **not claimed to be fully offline**.
- If voice is unsupported or fails, the app shows a clear message and typed input remains available.

For the safest classroom presentation, demonstrate typed input first and use voice only after testing it on the presentation computer/browser.

## Admin control panel

Open the **Admin** tab to add a FAQ with:

- Category (required)
- Question (required)
- Answer (required)
- Keywords (optional, comma-separated)

After saving, the FAQ is added to the search index immediately; there is no page reload. Locally added FAQs can be edited or deleted. They persist in the same browser through `localStorage`, can be exported/imported as JSON, and can be removed with **Reset demo data**.

This is a **local demo admin panel**, not real authentication or server-side security. A production system would need a backend database, authenticated admin accounts, authorization, audit logs and protected APIs.

## Run the web demo

### Easiest: open the file

Open `index.html` in a modern browser. Typed matching, FAQ bank and admin panel work without a server.

### Or run a local server

```bash
cd faq-matching-semantic-similarity
python3 -m http.server 8000
```

Then open:

```text
http://localhost:8000
```

A local server or HTTPS page may also be required by some browsers before microphone access is allowed.

## Run the Python version

Ask one question:

```bash
python3 src/faq_matcher.py "How can I get admission?"
```

Interactive mode:

```bash
python3 src/faq_matcher.py
```

Example measured output:

```text
Question: How can I get admission?
Best match (67.7%): What is the admission process?
Category: Admissions
Answer: Complete the online application, upload the required documents, pay the application fee if applicable, and wait for the merit list or admission confirmation from the university.
Matched terms: admission
```

## Run tests

```bash
python3 -m unittest discover -s tests -v
```

Measured result during package verification:

```text
Ran 10 tests
OK
```

The tests cover:

- Admission paraphrase
- Fees paraphrase
- Hostel paraphrase
- Library paraphrase
- Unrelated-question rejection
- Empty-input validation
- Top-match ordering
- Admin add/search/edit/delete/reset logic
- Admin required-field validation
- Dataset coverage

## Measured demo examples

| Student question | Matched FAQ | Similarity | Result |
|---|---|---:|---|
| How can I get admission? | What is the admission process? | 67.7% | Accepted |
| I want to submit my tuition payment. What should I do? | How can I pay my tuition fee? | 73.9% | Accepted |
| Who won the cricket match yesterday? | No confident FAQ | 0.0% closest | Rejected |

These are observed outputs from the included dataset and algorithm, not a claim of general accuracy on unseen real student questions.

## Project structure

```text
faq-matching-semantic-similarity/
├── index.html                         # Standalone chatbot web demo
├── README.md
├── Speaker-Script-and-Viva-QA.md
├── test-results.json
├── data/
│   └── faqs.json                      # 36 sample/demo FAQs
├── src/
│   └── faq_matcher.py                 # Python TF-IDF/cosine implementation
├── tests/
│   └── test_faq_matcher.py            # Automated tests
├── screenshots/
│   ├── 01-chat-home.png
│   ├── 02-successful-admission-match.png
│   ├── 03-method-and-top-matches.png
│   ├── 04-unrelated-no-match.png
│   └── 05-admin-panel.png
└── presentation/
    ├── build_presentation.py
    ├── FAQ-Matching-Semantic-Similarity-Presentation.pptx
    └── FAQ-Matching-Semantic-Similarity-Presentation.pdf
```

## Presentation demo script

1. Open `index.html`.
2. Ask: **“How can I get admission?”**
   - Point out the 67.7% match to “What is the admission process?”
3. Ask: **“I want to submit my tuition payment. What should I do?”**
   - Show that tuition/payment match the fee FAQ.
4. Open **Method** and explain cleaning, concept expansion, TF-IDF, cosine similarity and threshold.
5. Ask: **“Who won the cricket match yesterday?”**
   - Show the safe no-match response.
6. Open **Admin**, add a new FAQ, then immediately ask the chatbot about it.
7. If voice was tested successfully on that computer, click **Voice** and ask one short question. Otherwise, explain the browser-support limitation and continue with typed input.

The **One-click demo** button runs the main typed examples automatically as a classroom safety net.

## Regenerate the presentation

Install the presentation dependency:

```bash
python3 -m pip install python-pptx Pillow
```

Build with the default title-slide subtitle:

```bash
python3 presentation/build_presentation.py
```

Build with a presenter name:

```bash
python3 presentation/build_presentation.py --presenter "Presenter Name"
```

The script writes the PPTX beside itself. Convert it to PDF with LibreOffice if a fresh PDF backup is needed:

```bash
libreoffice --headless --convert-to pdf --outdir presentation presentation/FAQ-Matching-Semantic-Similarity-Presentation.pptx
```

## Limitations

- The FAQ answers are sample/demo data.
- Concept expansion covers common university wording, not every possible paraphrase.
- TF-IDF does not understand deep context like a transformer embedding model.
- The 18% threshold is a project setting and should be tuned with real student questions.
- Voice recognition depends on browser/device/service support and microphone permission.
- Admin changes are local to one browser; there is no shared database or real authentication.
- The chatbot returns stored answers only; it does not generate new factual answers.

## Future work

- Replace demo FAQs with verified university data.
- Add Urdu and Roman Urdu question support.
- Evaluate with real anonymised student questions and tune the threshold.
- Compare TF-IDF with sentence embeddings such as a multilingual transformer model.
- Add a secure backend with authenticated admins and a shared database.
- Add analytics for unanswered questions so admins know which FAQs to add.
- Add text-to-speech for spoken answers.
