from app.schemas.career import CandidateProfile,JobMatch
def test_defaults():
    assert CandidateProfile().skills==[]
def test_match_bounds():
    m=JobMatch(overall_score=80,recommendation="Strong match",
               experience_alignment="good",education_alignment="good",explanation="grounded")
    assert m.overall_score==80
