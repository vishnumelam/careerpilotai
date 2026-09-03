from pathlib import Path
import json, faiss, numpy as np
from app.core.config import get_settings

class FAISSStore:
    def __init__(self,user_id,resume_id):
        base=Path(get_settings().faiss_index_path)/user_id/resume_id
        base.mkdir(parents=True,exist_ok=True)
        self.index_path=base/"index.faiss"; self.meta_path=base/"metadata.json"
    def save(self,vectors,metadata):
        index=faiss.IndexFlatIP(vectors.shape[1]); index.add(vectors.astype(np.float32))
        faiss.write_index(index,str(self.index_path))
        self.meta_path.write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    def search(self,query,k=5):
        index=faiss.read_index(str(self.index_path))
        metadata=json.loads(self.meta_path.read_text(encoding="utf-8"))
        scores,ids=index.search(np.asarray([query],dtype=np.float32),min(k,index.ntotal))
        return [{**metadata[int(i)],"score":float(score)} for score,i in zip(scores[0],ids[0]) if i>=0]
