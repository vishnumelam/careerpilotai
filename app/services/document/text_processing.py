import re
ALIASES = {
    "summary":{"summary","professional summary","profile","objective"},
    "skills":{"skills","technical skills","core skills","technologies","technical expertise"},
    "experience":{"experience","work experience","professional experience","employment"},
    "education":{"education","academic background","academics"},
    "projects":{"projects","personal projects","academic projects","project experience"},
    "certifications":{"certifications","certificates","licenses"},
    "achievements":{"achievements","awards","honors"},
}
def clean_text(text):
    text = text.replace("\u00a0"," ").replace("\r\n","\n").replace("\r","\n")
    text = re.sub(r"[ \t]+"," ",text)
    return re.sub(r"\n{3,}","\n\n",text).strip()
def detect_sections(text):
    sections=[]; current="contact"; buf=[]
    def flush():
        nonlocal buf
        if buf: sections.append({"section":current,"text":"\n".join(buf).strip()}); buf=[]
    for line in text.splitlines():
        line=line.strip()
        if not line: continue
        n=re.sub(r"[^a-zA-Z ]","",line).strip().lower()
        n=re.sub(r"\s+"," ",n)
        found=next((k for k,v in ALIASES.items() if n in v),None)
        if found: flush(); current=found
        else: buf.append(line)
    flush()
    return sections
def chunk_sections(sections, chunk_size=1200, overlap=180):
    out=[]
    for section in sections:
        text=section["text"]; start=0
        while start < len(text):
            end=min(start+chunk_size,len(text)); chunk=text[start:end].strip()
            if chunk: out.append({"chunk_id":str(len(out)),"page_number":1,"section":section["section"],"text":chunk})
            if end>=len(text): break
            start=max(end-overlap,start+1)
    return out
