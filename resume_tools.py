import os, re
SKILL_VOCAB = ["python","java","c++","sql","mysql","html","css","javascript","react","flask","fastapi",
"machine learning","deep learning","scikit-learn","pandas","numpy","excel","power bi","tableau","statistics",
"git","docker","aws","linux","networking","cybersecurity","communication","data analysis","nlp"]
def extract_resume_text(path):
    ext=os.path.splitext(path)[1].lower()
    if ext==".txt":
        with open(path,encoding="utf-8",errors="ignore") as f: return f.read()
    if ext==".pdf":
        try:
            import pypdf
            reader=pypdf.PdfReader(path)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception: return ""
    if ext==".docx":
        try:
            from docx import Document
            return "\n".join(p.text for p in Document(path).paragraphs)
        except Exception: return ""
    return ""
def extract_skills(text):
    low=text.lower()
    return sorted({s for s in SKILL_VOCAB if re.search(r"(?<![a-z0-9+#])"+re.escape(s)+r"(?![a-z0-9+#])",low)})
