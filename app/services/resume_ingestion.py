import re,uuid
from pathlib import Path
from app.core.config import get_settings
from app.services.document.pdf_parser import extract_text_from_pdf
from app.services.document.text_processing import clean_text,detect_sections,chunk_sections
from app.services.embeddings.embedding_service import embed_texts
from app.services.vectorstore.faiss_store import FAISSStore
from app.database.repositories.resume_repository import save_resume

def ingest(uploaded_file,user_id,session):
    s=get_settings()
    if Path(uploaded_file.name).suffix.lower()!=".pdf": raise ValueError("Only PDF resumes are supported.")
    data=uploaded_file.getvalue()
    if not data or len(data)>s.max_upload_mb*1024*1024: raise ValueError("Invalid or oversized PDF.")
    safe=re.sub(r"[^A-Za-z0-9._-]","_",Path(uploaded_file.name).name)
    temp=Path(s.upload_dir)/f"{uuid.uuid4()}_{safe}"; temp.write_bytes(data)
    try:
        parsed=extract_text_from_pdf(str(temp),s.max_resume_pages)
        text=clean_text(parsed["full_text"]); sections=detect_sections(text); chunks=chunk_sections(sections)
        vectors=embed_texts([c["text"] for c in chunks])
        rid=save_resume(session,user_id,safe,text,{"page_count":parsed["page_count"],"sections":sections},chunks)
        FAISSStore(user_id,rid).save(vectors,[{**c,"resume_id":rid,"user_id":user_id} for c in chunks])
        return {"resume_id":rid,"text":text,"sections":sections,"page_count":parsed["page_count"],"chunk_count":len(chunks)}
    finally: temp.unlink(missing_ok=True)
