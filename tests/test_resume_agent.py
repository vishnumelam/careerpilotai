def test_resume_agent_isolated(monkeypatch):
    from app.agents.resume_intelligence import agent
    from app.schemas.career import CandidateProfile
    monkeypatch.setattr(agent,"generate",lambda *a,**k:(CandidateProfile(name="Test"),"Fake",False,None))
    r,p,f,e=agent.run("Python developer with FastAPI and ML projects.")
    assert r.name=="Test"
