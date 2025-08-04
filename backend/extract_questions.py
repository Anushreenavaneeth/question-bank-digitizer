# extract_questions.py
import pdfplumber
import re
import os
import json

print("🚀 Starting PDF extraction script...")

def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            print(f"Page {i+1} extracted: {'✅ Yes' if page_text else '❌ No text'}")
            if page_text:
                text += page_text + "\n"
    return text

def extract_questions_by_marks(raw_text):
    # You can change PART C to 14 Marks here if needed
    part_to_marks = {
        "PART A": "2 Marks",
        "PART B": "5 Marks",
        "PART C": "10 Marks"  # default 10, adjust as needed
    }

    questions_by_marks = {
        "2 Marks": [],
        "5 Marks": [],
        "10 Marks": [],
        "14 Marks": []
    }

    current_part = None

    lines = raw_text.split("\n")
    for line in lines:
        line = line.strip()

        # Detect part
        part_match = re.match(r'(PART [ABC])', line, re.IGNORECASE)
        if part_match:
            part_text = part_match.group(1).upper()
            current_part = part_to_marks.get(part_text)
            print(f"👉 Detected section: {part_text} -> {current_part}")
            continue

        # Detect questions
        question_match = re.match(r'(Q[\.\d]+\s*)(.+)', line, re.IGNORECASE)
        if question_match and current_part:
            question_text = question_match.group(2).strip()

            # Clean question text → remove trailing "digit K CO digit" part
            cleaned_question = re.sub(r'\d+\s*K\d+\s*CO\s*\d+', '', question_text).strip()

            # Also remove any remaining stray digits at end:
            cleaned_question = re.sub(r'\s*\d+\s*$', '', cleaned_question).strip()

            questions_by_marks[current_part].append(cleaned_question)

    return questions_by_marks

def save_output(questions_by_marks, out_path="../data/output.json"):
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions_by_marks, f, indent=2, ensure_ascii=False)

def process_pdf(pdf_path):
    print(f"📂 Extracting from: {pdf_path}")
    text = extract_text_from_pdf(pdf_path)
    questions = extract_questions_by_marks(text)
    save_output(questions)
    return questions

# Main runner
if __name__ == "__main__":
    uploads_dir = "../data/uploads"
    all_questions = {
        "2 Marks": [],
        "5 Marks": [],
        "10 Marks": [],
        "14 Marks": []
    }

    for filename in os.listdir(uploads_dir):
        if filename.lower().endswith(".pdf"):
            filepath = os.path.join(uploads_dir, filename)
            print(f"📄 Processing: {filename}")
            result = process_pdf(filepath)

            # Merge into combined bank
            for mark, questions in result.items():
                all_questions[mark].extend(questions)

    # Save combined output
    save_output(all_questions, "../data/output.json")

    print("\n✅ All papers processed. Combined question bank saved to ../data/output.json\n")

    # Preview
    for mark, questions in all_questions.items():
        print(f"{mark} ({len(questions)} questions):")
        for q in questions[:5]:
            print(f" - {q}")
        print("...")