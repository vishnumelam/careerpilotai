def test_real_agent_graph():
    from app.agents.orchestrator.graph import build_graph
    nodes=set(build_graph().nodes.keys())
    assert {"resume_intelligence","job_matching","skill_gap","career_recommendation","interview"} <= nodes
