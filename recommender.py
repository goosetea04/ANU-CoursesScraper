import json
import glob
import re

# -------------------------
# Load courses
# -------------------------
def load_courses(path_pattern="data/from_api/classes_*.json"):
    courses = []
    for file in glob.glob(path_pattern):
        with open(file, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                for c in data.get("Items", []):
                    courses.append({
                        "code": c.get("CourseCode", ""),
                        "title": c.get("CourseTitle", ""),
                        "career": c.get("Career", ""),
                        "description": c.get("CourseDescription", ""),
                        "units": c.get("Units", ""),
                        "year": c.get("Year", "")
                    })
            except json.JSONDecodeError as e:
                print(f"Error parsing {file}: {e}")
    return courses


# -------------------------
# Simple recommender
# -------------------------
def recommend_courses(courses, user_profile, top_n=10):
    """
    user_profile: dict with keys like
        {
          "interests": ["data science", "AI", "mathematics"],
          "career": "Undergraduate",
          "max_units": 6
        }
    """
    recommendations = []

    interests = [w.lower() for w in user_profile.get("interests", [])]
    desired_career = user_profile.get("career", "").lower()
    max_units = user_profile.get("max_units", None)

    for course in courses:
        score = 0

        # Match career (undergrad/postgrad)
        if desired_career and desired_career in course["career"].lower():
            score += 2

        # Keyword matching
        for interest in interests:
            if re.search(rf"\b{re.escape(interest)}\b", course["title"].lower()):
                score += 5
            elif interest in course["description"].lower():
                score += 3

        # Units preference
        if max_units and str(course["units"]).isdigit():
            if int(course["units"]) <= max_units:
                score += 1

        if score > 0:
            recommendations.append((score, course))

    # Sort by score, then by course code
    recommendations.sort(key=lambda x: (-x[0], x[1]["code"]))
    return [c for _, c in recommendations[:top_n]]


# -------------------------
# Example usage
# -------------------------
if __name__ == "__main__":
    courses = load_courses("data/from_api/classes_2026.json")

    user_profile = {
        "interests": ["data science", "machine learning", "AI"],
        "career": "Undergraduate",
        "max_units": 6
    }

    recs = recommend_courses(courses, user_profile, top_n=5)

    print("\nRecommended Courses:")
    for c in recs:
        print(f"- {c['code']} | {c['title']} ({c['units']} units)")
        print(f"  Career: {c['career']}")
        print(f"  {c['description'][:200]}...\n")
