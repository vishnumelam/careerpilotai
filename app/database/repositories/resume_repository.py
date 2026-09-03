import json, uuid
from sqlalchemy.orm import Session
from app.database.models import User, Resume, ResumeChunk

def ensure_user(session: Session, user_id: str):
    user = session.get(User, user_id)
    if not user:
        user = User(id=user_id)
        session.add(user)
        session.commit()
    return user

def save_resume(session: Session, user_id: str, filename: str, raw_text: str, parsed_data: dict, chunks: list[dict]):
    ensure_user(session, user_id)
    resume_id = str(uuid.uuid4())
    session.add(Resume(id=resume_id, user_id=user_id, filename=filename,
                       raw_text=raw_text, parsed_data=json.dumps(parsed_data, ensure_ascii=False)))
    for i, c in enumerate(chunks):
        session.add(ResumeChunk(id=str(uuid.uuid4()), resume_id=resume_id, chunk_index=i,
                                page_number=c["page_number"], section=c["section"], text=c["text"]))
    session.commit()
    return resume_id
