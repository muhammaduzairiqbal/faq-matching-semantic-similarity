# Speaker Script and Viva Q&A

## One-line explanation

> “Our chatbot understands a student question written in different words, converts it and every stored FAQ into TF-IDF vectors, ranks them with cosine similarity, and returns the closest answer only when the score reaches our safety threshold.”

## Simple analogy

Think of every question as a bag of important words. TF-IDF gives rare, meaningful words more weight. Cosine similarity checks how closely the student's bag of words points in the same direction as each FAQ's bag of words. Concept expansion is like a small dictionary that knows **apply** and **admission**, or **tuition payment** and **fee**, are related.

## Slide-by-slide speaker script

### Slide 1 — Title

“Assalam-o-Alaikum. Our NLP final project is FAQ Matching with Semantic Similarity. We built a university FAQ chatbot that can answer a question even when the student uses different words from the stored FAQ.”

### Slide 2 — Introduction and problem

“University offices receive repeated questions about admissions, fees, examinations, hostel, library and other services. Students do not always use the exact wording of an official FAQ. For example, the stored question is ‘What is the admission process?’ but a student may ask, ‘How can I get admission?’ Our system finds the closest meaning instead of requiring exact words.”

### Slide 3 — Objectives and features

“Our objectives were to build a chatbot-style interface, match differently worded questions, show the similarity percentage and top three matches, reject unrelated questions, support voice input where the browser allows it, and provide an admin panel for adding new FAQs.”

### Slide 4 — Dataset

“We created 36 sample/demo university FAQs in nine categories: admissions, fees, examinations, hostel, library, transport, scholarships, IT help desk and academics. Each FAQ has a category, question, answer and supporting keywords. The data is labelled as demo data and can be replaced with verified university information.”

### Slide 5 — Methodology

“First, the system cleans the question by lowercasing it, removing punctuation and stop words, and applying simple stemming. Second, related words are expanded to shared concepts. Third, TF-IDF converts the question and FAQs into vectors. Fourth, cosine similarity ranks the FAQs. Finally, an 18 percent threshold decides whether the best answer is safe to show.”

### Slide 6 — TF-IDF and cosine similarity

“TF-IDF means important and uncommon words receive more weight. Cosine similarity measures the angle between two vectors. A higher percentage means the student's question and the FAQ are closer. We also show matched terms so the result is explainable instead of being a black box.”

### Slide 7 — Working chatbot

“Here is the working chatbot. When we ask, ‘How can I get admission?’ it matches ‘What is the admission process?’ with 67.7 percent similarity. The answer, category, confidence and top three matches are visible.”

### Slide 8 — Voice, admin and no-match safety

“The admin panel lets an authorised demo user add a category, question, answer and keywords. The new FAQ becomes searchable immediately and is saved in localStorage. Voice input uses the browser Web Speech API when supported; typed input is always the fallback. For an unrelated cricket question, the closest score is 0.0 percent, so the chatbot safely says it does not know instead of guessing.”

### Slide 9 — Testing and measured results

“We ran 10 automated tests and all 10 passed. They cover admission, fee, hostel and library paraphrases, unrelated rejection, empty input, match ordering, dataset coverage and admin add, edit, delete and reset logic. In the live examples, admission matched at 67.7 percent and tuition payment matched at 73.9 percent.”

### Slide 10 — Limitations and future work

“This is lightweight semantic-style matching, not a large neural embedding model. The concept dictionary covers common university wording, but not every paraphrase. Voice recognition depends on browser and microphone support, and the admin panel is local to one browser rather than a secure server system. Future work includes verified data, Urdu and Roman Urdu support, sentence embeddings, secure backend authentication and analytics for unanswered questions.”

### Slide 11 — Conclusion

“In conclusion, the project provides a fast, explainable and classroom-safe FAQ chatbot. It handles different wording, shows why an answer was selected, rejects unrelated questions, supports voice where available, and allows new FAQs to be added through the admin panel. Thank you. We welcome your questions.”

## Live demo order

1. Ask: **“How can I get admission?”**
2. Point to **67.7%**, the matched FAQ and the top-three ranking.
3. Ask: **“I want to submit my tuition payment. What should I do?”**
4. Open **Method** and explain the five steps briefly.
5. Ask: **“Who won the cricket match yesterday?”** to show safe rejection.
6. Open **Admin**, add a new FAQ, then ask the chatbot about it immediately.
7. Use **Voice** only if it was tested successfully on the presentation computer. Otherwise, state the browser limitation and continue typing.
8. If manual steps fail, click **One-click demo**.

## Likely viva questions and short answers

### 1. What is semantic similarity?

It measures how close two texts are in meaning, not only whether they contain exactly the same words.

### 2. Why did you use TF-IDF?

TF-IDF is simple, fast, explainable and works well for a small FAQ dataset. It gives more weight to important, uncommon words.

### 3. What does cosine similarity calculate?

It calculates the angle between two text vectors. A smaller angle means higher similarity, which we display as a percentage.

### 4. How does the system match different words?

Related words are mapped to shared concepts. For example, apply and admission share an admission concept; tuition, payment and fee share a fee concept.

### 5. Is this a neural embedding model?

No. It is lightweight semantic-style matching using concept expansion and TF-IDF. We state that limitation honestly. A future version can compare sentence embeddings.

### 6. Why do you need a threshold?

Without a threshold, the chatbot would always return the closest FAQ even for an unrelated question. Our 18 percent threshold prevents guessing.

### 7. Why show the top three matches?

The top three make the ranking transparent and help the user or evaluator see why the first answer was selected.

### 8. What happens if the input is empty?

The interface shows a validation message and does not run matching.

### 9. How does voice input work?

The browser Web Speech API converts speech to text when supported. That transcript then uses the same FAQ matching pipeline as typed input.

### 10. Is voice recognition fully offline?

No, we do not claim that. Typed matching is offline, but speech recognition availability and processing depend on the browser, device, permission and possibly a browser service.

### 11. How does the admin panel update search?

When a FAQ is added or edited, the app rebuilds the TF-IDF search index immediately, so the chatbot can find it without reloading.

### 12. Where are admin FAQs stored?

They are stored in the browser's localStorage. Export and import JSON are also available.

### 13. Is the admin panel secure?

It is a local demo panel, not real authentication. A production version needs a backend, login, authorization and a shared database.

### 14. How many FAQs and categories are included?

There are 36 sample/demo FAQs in nine categories.

### 15. How did you test the project?

We ran 10 automated tests covering paraphrase matching, unrelated rejection, empty input, ranking order, dataset coverage and admin operations. All 10 passed.

### 16. What accuracy do you claim?

We do not claim a general accuracy percentage from this small demo dataset. We report measured example similarities and automated test results. Real accuracy would require evaluation on many real student questions.

### 17. What are the main limitations?

Demo data, a limited concept dictionary, no deep contextual understanding, browser-dependent voice recognition and local-only admin storage.

### 18. How can this project be improved?

Use verified university FAQs, add Urdu/Roman Urdu, evaluate with real questions, compare transformer embeddings, add secure backend admin accounts and track unanswered questions.

## Lines to know cold

- **Problem:** Students ask the same FAQ in different words.
- **Method:** Clean → expand concepts → TF-IDF → cosine ranking → threshold.
- **Safety:** Below 18%, the chatbot does not guess.
- **Voice:** Browser-dependent; typed input is the reliable fallback.
- **Admin:** New FAQs are searchable immediately and stored locally.
- **Honest scope:** Semantic-style TF-IDF matching, not a large neural embedding model.
