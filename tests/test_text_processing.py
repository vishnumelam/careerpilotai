from app.services.document.text_processing import clean_text,detect_sections,chunk_sections
def test_sections():
    s=detect_sections("John Doe\n\nSkills\nPython\n\nExperience\nAI Intern")
    assert any(x["section"]=="skills" for x in s)
    assert any(x["section"]=="experience" for x in s)
def test_chunks():
    assert chunk_sections([{"section":"skills","text":"Python FastAPI"}])
