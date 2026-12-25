"""Build the FAQ Matching presentation.

Usage:
    python3 presentation/build_presentation.py
    python3 presentation/build_presentation.py --presenter "Presenter Name"

Requires: python-pptx and Pillow.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
PRESENTATION_DIR = Path(__file__).resolve().parent
SCREENSHOTS = ROOT / "screenshots"
RESULTS = json.loads((ROOT / "test-results.json").read_text(encoding="utf-8"))

INK = RGBColor(0x10, 0x2A, 0x43)
MUTED = RGBColor(0x5B, 0x71, 0x86)
TEAL = RGBColor(0x08, 0x7F, 0x7A)
TEAL_DARK = RGBColor(0x05, 0x64, 0x5F)
BLUE = RGBColor(0x17, 0x69, 0xAA)
SKY = RGBColor(0xE8, 0xF4, 0xF8)
MINT = RGBColor(0xE7, 0xF6, 0xF3)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
AMBER = RGBColor(0xB7, 0x79, 0x1F)
AMBER_BG = RGBColor(0xFF, 0xF6, 0xDF)
LINE = RGBColor(0xD7, 0xE5, 0xEC)


def set_background(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape(slide, shape, x, y, w, h, fill, line=None, radius=None):
    item = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    item.fill.solid()
    item.fill.fore_color.rgb = fill
    item.line.color.rgb = line or fill
    item.line.width = Pt(1)
    if radius is not None:
        try:
            item.adjustments[0] = radius
        except Exception:
            pass
    return item


def add_text(slide, text, x, y, w, h, size=20, bold=False, color=INK,
             alignment=PP_ALIGN.LEFT, font_name="Calibri"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    paragraph.font.name = font_name
    paragraph.alignment = alignment
    paragraph.line_spacing = 1.08
    return box


def add_bullets(slide, items, x, y, w, h, size=21, color=INK, spacing=13):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        if isinstance(item, tuple):
            lead, rest = item
            run = paragraph.add_run()
            run.text = "•  " + lead
            run.font.bold = True
            run.font.size = Pt(size)
            run.font.color.rgb = TEAL_DARK
            run.font.name = "Calibri"
            run = paragraph.add_run()
            run.text = rest
            run.font.size = Pt(size)
            run.font.color.rgb = color
            run.font.name = "Calibri"
        else:
            paragraph.text = "•  " + item
            paragraph.font.size = Pt(size)
            paragraph.font.color.rgb = color
            paragraph.font.name = "Calibri"
        paragraph.space_after = Pt(spacing)
        paragraph.line_spacing = 1.12
    return box


def add_notes(slide, text):
    slide.notes_slide.placeholders[1].text = text


def content_slide(prs, number, eyebrow, title, notes):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 0.12, TEAL)
    add_text(slide, eyebrow.upper(), 0.62, 0.34, 8.5, 0.32, 12, True, TEAL)
    add_text(slide, title, 0.62, 0.68, 11.9, 0.72, 34, True, INK)
    add_text(slide, f"{number:02d}", 12.25, 7.08, 0.45, 0.3, 12, True, MUTED, PP_ALIGN.RIGHT)
    add_text(slide, "FAQ Matching with Semantic Similarity", 0.62, 7.1, 5.5, 0.3, 11, False, MUTED)
    add_notes(slide, notes)
    return slide


def add_card(slide, x, y, w, h, heading, body, fill=MINT, heading_color=TEAL_DARK):
    card = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, LINE, 0.08)
    card.shadow.inherit = False
    add_text(slide, heading, x + 0.28, y + 0.24, w - 0.56, 0.45, 20, True, heading_color)
    add_text(slide, body, x + 0.28, y + 0.78, w - 0.56, h - 0.95, 17, False, INK)
    return card


def add_screenshot(slide, path, x, y, w, h, label):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h + 0.48, WHITE, LINE, 0.04)
    picture = slide.shapes.add_picture(str(path), Inches(x + 0.08), Inches(y + 0.08), Inches(w - 0.16), Inches(h - 0.16))
    # Crop the large page heading/footer so the working UI is larger in the collage.
    picture.crop_top = 0.13
    picture.crop_bottom = 0.06
    add_text(slide, label, x + 0.16, y + h + 0.08, w - 0.32, 0.32, 14, True, TEAL_DARK, PP_ALIGN.CENTER)


def build(presenter: str | None, output: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "FAQ Matching with Semantic Similarity"
    prs.core_properties.subject = "NLP Final Project"
    if presenter:
        prs.core_properties.author = presenter

    # 1 — Title
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, INK)
    add_shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, 0.22, 7.5, TEAL)
    add_shape(slide, MSO_SHAPE.OVAL, 9.7, -1.5, 4.8, 4.8, TEAL_DARK)
    add_shape(slide, MSO_SHAPE.OVAL, 11.0, 4.9, 3.4, 3.4, BLUE)
    add_text(slide, "NATURAL LANGUAGE PROCESSING · FINAL PROJECT", 0.85, 0.78, 8.5, 0.4, 14, True, RGBColor(0x8E, 0xD8, 0xD2))
    add_text(slide, "FAQ Matching with\nSemantic Similarity", 0.85, 1.35, 9.4, 1.9, 48, True, WHITE)
    add_text(slide, "A university FAQ chatbot that understands differently worded questions, explains its match, supports voice input, and lets admins add FAQs instantly.", 0.88, 3.55, 8.4, 1.05, 21, False, RGBColor(0xD7, 0xE5, 0xEC))
    subtitle = f"Presented by {presenter}" if presenter else "NLP Final Project"
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.88, 5.25, 4.7, 0.62, WHITE, WHITE, 0.18)
    add_text(slide, subtitle, 1.08, 5.4, 4.3, 0.36, 17, True, TEAL_DARK, PP_ALIGN.CENTER)
    add_text(slide, "TF-IDF  ·  Cosine Similarity  ·  Voice Input  ·  Admin Panel", 0.9, 6.35, 9.5, 0.4, 15, True, RGBColor(0xB9, 0xD2, 0xDC))
    add_notes(slide, "Introduce the project as a university FAQ chatbot. It answers differently worded questions, shows similarity and top matches, supports voice where the browser allows it, and includes an admin panel.")

    # 2 — Problem
    slide = content_slide(prs, 2, "Introduction", "Students ask the same question in different words",
        "Explain the exact-word problem with the admission example. The goal is meaning-based matching, not memorising one wording.")
    add_card(slide, 0.72, 1.75, 5.75, 1.65, "Stored FAQ", "“What is the admission process?”", SKY, BLUE)
    add_card(slide, 6.85, 1.75, 5.75, 1.65, "Student asks", "“How can I get admission?”", MINT, TEAL_DARK)
    add_text(slide, "→", 6.38, 2.22, 0.58, 0.55, 34, True, TEAL, PP_ALIGN.CENTER)
    add_bullets(slide, [
        ("Repeated questions: ", "admissions, fees, exams, hostel, library, transport and IT support."),
        ("Exact search is fragile: ", "different wording can hide the correct FAQ."),
        ("Our solution: ", "rank stored FAQs by meaning and return the closest answer with a similarity score."),
    ], 0.82, 3.85, 11.65, 2.55, 22)

    # 3 — Objectives/features
    slide = content_slide(prs, 3, "Objectives", "A complete, explainable FAQ chatbot",
        "Walk through the feature set. Emphasise chatbot UI, ranked matches, safe rejection, voice fallback and admin updates.")
    features = [
        ("💬 Chatbot UI", "Typed questions, sample chips and one-click demo."),
        ("🎯 Ranked answers", "Best answer, similarity %, category and top 3 matches."),
        ("🎙 Voice input", "Web Speech API where supported; typing always works."),
        ("🛠 Admin panel", "Add, edit, delete, import/export and reset FAQs."),
        ("🛡 Safe rejection", "Below 18%, the bot says it does not know."),
        ("🔍 FAQ bank", "Search and browse all built-in categories."),
    ]
    for index, (heading, body) in enumerate(features):
        x = 0.72 + (index % 3) * 4.12
        y = 1.72 + (index // 3) * 2.18
        add_card(slide, x, y, 3.82, 1.82, heading, body, MINT if index % 2 == 0 else SKY,
                 TEAL_DARK if index % 2 == 0 else BLUE)

    # 4 — Dataset
    slide = content_slide(prs, 4, "Dataset", "36 sample/demo FAQs across 9 categories",
        "State clearly that this is sample/demo data. Each record has category, question, answer and keywords; verified institutional data can replace it.")
    categories = ["Admissions", "Fees", "Examinations", "Hostel", "Library", "Transport", "Scholarships", "IT Help Desk", "Academics"]
    for index, category in enumerate(categories):
        x = 0.72 + (index % 3) * 4.12
        y = 1.72 + (index // 3) * 1.12
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 3.82, 0.82, SKY if index % 2 else MINT, LINE, 0.14)
        add_text(slide, category, x + 0.25, y + 0.22, 3.32, 0.4, 19, True, INK, PP_ALIGN.CENTER)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.72, 5.35, 11.88, 1.05, AMBER_BG, RGBColor(0xEF, 0xD2, 0x8A), 0.08)
    add_text(slide, "Each FAQ stores category + question + answer + keywords.  Demo answers must be replaced with verified university information before real use.",
             1.05, 5.62, 11.2, 0.58, 19, True, RGBColor(0x6F, 0x53, 0x12), PP_ALIGN.CENTER)

    # 5 — Methodology
    slide = content_slide(prs, 5, "Methodology", "Five-step NLP pipeline",
        "Teach one step at a time: clean, expand concepts, TF-IDF, cosine ranking, threshold. This is the core viva explanation.")
    steps = [
        ("1", "Clean", "Lowercase, remove punctuation/stop words, stem."),
        ("2", "Expand meaning", "apply → admission; tuition/payment → fee."),
        ("3", "TF-IDF vectors", "Important uncommon words get more weight."),
        ("4", "Cosine ranking", "Compare question vector with every FAQ."),
        ("5", "Threshold", "Accept only scores of at least 18%."),
    ]
    for index, (number, heading, body) in enumerate(steps):
        x = 0.62 + index * 2.52
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, 1.9, 2.28, 3.15, MINT if index % 2 == 0 else SKY, LINE, 0.07)
        add_shape(slide, MSO_SHAPE.OVAL, x + 0.72, 2.18, 0.82, 0.82, TEAL if index % 2 == 0 else BLUE)
        add_text(slide, number, x + 0.72, 2.36, 0.82, 0.45, 24, True, WHITE, PP_ALIGN.CENTER)
        add_text(slide, heading, x + 0.18, 3.25, 1.92, 0.55, 19, True, INK, PP_ALIGN.CENTER)
        add_text(slide, body, x + 0.2, 3.88, 1.88, 1.0, 15, False, MUTED, PP_ALIGN.CENTER)
        if index < 4:
            add_text(slide, "›", x + 2.28, 3.18, 0.28, 0.45, 30, True, TEAL, PP_ALIGN.CENTER)
    add_text(slide, "Question  →  cleaned terms  →  concept expansion  →  TF-IDF vector  →  ranked FAQs  →  answer or safe rejection",
             0.85, 5.65, 11.65, 0.5, 19, True, TEAL_DARK, PP_ALIGN.CENTER)

    # 6 — Formula / explainability
    slide = content_slide(prs, 6, "Methodology", "TF-IDF + cosine similarity, explained simply",
        "TF-IDF weights important words. Cosine similarity measures vector angle. Matched terms make the result explainable.")
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.72, 1.72, 11.88, 1.18, INK, INK, 0.08)
    add_text(slide, "similarity(A, B)  =  (A · B) / (||A|| × ||B||)", 1.05, 2.08, 11.2, 0.55, 28, True, WHITE, PP_ALIGN.CENTER, "Consolas")
    add_card(slide, 0.72, 3.28, 3.82, 2.45, "TF-IDF", "Rare, meaningful words such as “hostel” or “tuition” receive more weight than common words.", MINT)
    add_card(slide, 4.76, 3.28, 3.82, 2.45, "Cosine similarity", "A smaller angle between vectors means the question and FAQ are closer in meaning.", SKY, BLUE)
    add_card(slide, 8.8, 3.28, 3.82, 2.45, "Explainability", "The UI shows similarity %, category, confidence, matched terms and the top three FAQs.", MINT)
    add_text(slide, "Honest scope: lightweight semantic-style matching — not a large neural embedding model.",
             0.85, 6.12, 11.65, 0.45, 18, True, AMBER, PP_ALIGN.CENTER)

    # 7 — Screenshot collage 1
    slide = content_slide(prs, 7, "Working demo", "Chatbot answer and method detail",
        "Point to the user question, assistant answer, 67.7% score and top matches. Then explain the method panel and matched terms.")
    add_screenshot(slide, SCREENSHOTS / "02-successful-admission-match.png", 0.58, 1.58, 6.02, 4.72,
                   "Successful paraphrase match · 67.7%")
    add_screenshot(slide, SCREENSHOTS / "03-method-and-top-matches.png", 6.74, 1.58, 6.02, 4.72,
                   "Method panel · matched terms · 73.9% fee match")

    # 8 — Screenshot collage 2
    slide = content_slide(prs, 8, "Working demo", "Admin updates and safe no-match handling",
        "Admin-added FAQs become searchable immediately and persist locally. Voice is browser-dependent. Unrelated questions are rejected below threshold.")
    add_screenshot(slide, SCREENSHOTS / "05-admin-panel.png", 0.58, 1.58, 6.02, 4.72,
                   "Admin panel · add/edit/delete/import/export/reset")
    add_screenshot(slide, SCREENSHOTS / "04-unrelated-no-match.png", 6.74, 1.58, 6.02, 4.72,
                   "Unrelated question · closest 0.0% · no guessing")

    # 9 — Results
    slide = content_slide(prs, 9, "Results & testing", "Measured demo results",
        "Report only measured results: 10 of 10 tests passed and the three observed example scores. Do not claim general accuracy.")
    add_card(slide, 0.72, 1.72, 3.82, 1.72, f"{RESULTS['tests_passed']}/{RESULTS['tests_run']} tests passed",
             "Paraphrases, rejection, empty input, ordering, dataset coverage and admin operations.", MINT)
    add_card(slide, 4.76, 1.72, 3.82, 1.72, "67.7% admission match",
             "“How can I get admission?” → “What is the admission process?”", SKY, BLUE)
    add_card(slide, 8.8, 1.72, 3.82, 1.72, "73.9% fee match",
             "Tuition payment wording → “How can I pay my tuition fee?”", MINT)
    add_bullets(slide, [
        ("Safe rejection: ", "cricket question closest score 0.0%, below the 18% threshold."),
        ("Admin verified by tests: ", "add → search → edit → delete → reset logic."),
        ("No invented accuracy: ", "real accuracy needs evaluation on many real student questions."),
    ], 0.82, 3.95, 11.65, 2.25, 21)

    # 10 — Limitations/future
    slide = content_slide(prs, 10, "Limitations & future work", "Honest limits, clear next steps",
        "Be direct about demo data, concept dictionary limits, voice browser dependence and local admin storage. Then give future improvements.")
    add_card(slide, 0.72, 1.72, 5.78, 4.55, "Current limitations",
             "• Sample/demo FAQ answers\n• Limited concept dictionary\n• No deep contextual understanding\n• Voice depends on browser/service\n• Admin data is local to one browser", AMBER_BG, AMBER)
    add_card(slide, 6.83, 1.72, 5.78, 4.55, "Future work",
             "• Verified university dataset\n• Urdu and Roman Urdu support\n• Sentence-embedding comparison\n• Secure backend + admin login\n• Analytics for unanswered questions", MINT, TEAL_DARK)

    # 11 — Conclusion
    slide = content_slide(prs, 11, "Conclusion", "Fast, explainable and classroom-safe",
        "Close with the one-line summary and invite questions. If demonstrating again, use the one-click demo as the safety net.")
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.82, 1.72, 11.68, 1.55, MINT, LINE, 0.08)
    add_text(slide, "“The chatbot understands different wording, ranks the closest FAQs, explains the match, and refuses to guess when similarity is too low.”",
             1.25, 2.02, 10.85, 0.95, 25, True, TEAL_DARK, PP_ALIGN.CENTER)
    add_bullets(slide, [
        ("Working product: ", "chatbot UI, voice input, FAQ bank and admin panel."),
        ("NLP core: ", "preprocessing, concept expansion, TF-IDF and cosine similarity."),
        ("Reliability: ", "offline typed matching, one-click demo and 10/10 automated tests."),
    ], 1.05, 3.75, 11.2, 2.1, 22)
    add_text(slide, "Thank you — questions are welcome.", 0.85, 6.18, 11.65, 0.5, 24, True, BLUE, PP_ALIGN.CENTER)

    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    return len(prs.slides)


def main():
    parser = argparse.ArgumentParser(description="Build the FAQ Matching presentation.")
    parser.add_argument("--presenter", help="Presenter name for the title slide.")
    parser.add_argument(
        "--output",
        type=Path,
        default=PRESENTATION_DIR / "FAQ-Matching-Semantic-Similarity-Presentation.pptx",
        help="Output PPTX path.",
    )
    args = parser.parse_args()
    count = build(args.presenter, args.output)
    print(f"Created {args.output} with {count} slides.")


if __name__ == "__main__":
    main()
