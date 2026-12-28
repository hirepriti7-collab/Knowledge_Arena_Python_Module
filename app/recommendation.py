from .performance import performance_report

def make_recommendations(db, user_id: str):
    report = performance_report(db, user_id)
    recommendations = []
    for topic, stats in report["topic_performance"].items():
        accuracy = stats["accuracy"]
        if stats["attempted"] < 3:
            level, reason = "medium", "Collect more attempts to estimate this topic."
        elif accuracy < 60:
            level, reason = "easy", "Build the basics in this weak topic; then progress to medium."
        elif accuracy < 80:
            level, reason = "medium", "Practice this topic to improve accuracy."
        else:
            level, reason = "hard", "Good accuracy; try challenging questions."
        recommendations.append({
            "topic": topic,
            "recommended_difficulty": level,
            "accuracy": accuracy,
            "reason": reason
        })
    return {"user_id": user_id, "recommendations": recommendations}
