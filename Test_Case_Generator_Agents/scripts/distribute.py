import json

session_dir = "output/session_20260508_120000"

with open(f"{session_dir}/test_cases.json", "r", encoding="utf-8") as f:
    tc_data = json.load(f)

all_tests = tc_data["test_cases"]
qa_team = ["QA_1", "QA_2"]

qa1_tests = []
qa2_tests = []
all_with_qa = []

for i, tc in enumerate(all_tests):
    tc_copy = list(tc)
    assigned = qa_team[i % 2]
    tc_copy[11] = assigned
    all_with_qa.append(tc_copy)
    if assigned == "QA_1":
        qa1_tests.append(tc_copy)
    else:
        qa2_tests.append(tc_copy)

distributed = {
    "session_id": "session_20260508_120000",
    "project_name": "Travel Agency API (Sprint 1)",
    "base_url": "http://localhost:8080/api/v1",
    "auth_type": "Bearer Token (JWT)",
    "testing_tool": "RestAssured (Java) + TestNG + Postman + BDD Cucumber",
    "distribution_strategy": "equal",
    "generated_at": tc_data["generated_at"],
    "total_count": len(all_with_qa),
    "technique_counts": tc_data["technique_counts"],
    "user_stories": tc_data["user_stories"],
    "qa_assignments": {
        "QA_1": {
            "assigned_count": len(qa1_tests),
            "test_cases": qa1_tests
        },
        "QA_2": {
            "assigned_count": len(qa2_tests),
            "test_cases": qa2_tests
        }
    },
    "all_test_cases": all_with_qa
}

with open(f"{session_dir}/distributed_tests.json", "w", encoding="utf-8") as f:
    json.dump(distributed, f, ensure_ascii=False)

print(f"distributed_tests.json written")
print(f"  Total : {len(all_with_qa)}")
print(f"  QA_1  : {len(qa1_tests)}")
print(f"  QA_2  : {len(qa2_tests)}")
