from ml_engine import train_or_load_model, predict_placement, recommend_roles, analyze_skill_gap
def test_model_probability_range():
    model, metrics = train_or_load_model()
    p = predict_placement(model, {"cgpa":8,"tenth":85,"twelfth":82,"internships":1,"projects":3,"coding_score":80,"communication_score":75})
    assert 0 <= p <= 1
def test_skill_gap():
    result = analyze_skill_gap(["python","sql"], "Python Developer")
    assert "git" in result["missing"]
def test_recommendations():
    assert recommend_roles(["python","sql"])[0]["score"] > 0
