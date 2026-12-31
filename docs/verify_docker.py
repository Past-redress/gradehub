import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("VERIFY_BASE_URL", "http://127.0.0.1:8088")


def request(method, path, payload=None, token=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            raw = response.read()
            try:
                body = json.loads(raw.decode("utf-8"))
            except Exception:
                body = raw.decode("utf-8", errors="replace")[:160]
            return response.status, body
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            body = raw.decode("utf-8", errors="replace")[:160]
        return exc.code, body


def login(username, password):
    status, body = request("POST", "/api/auth/login", {"username": username, "password": password})
    assert status == 200, f"login {username} failed: {status} {body}"
    return body["token"], body["user"]


report = {"frontend": {}, "admin": {}, "student": {}, "errors": []}
for path in ["/", "/admin/students"]:
    status, body = request("GET", path)
    report["frontend"][path] = {"status": status, "isHtml": isinstance(body, str) and "<!doctype html>" in body.lower()}

admin_token, admin_user = login("admin", "Admin@123")
report["admin"]["login"] = {"username": admin_user["username"], "realName": admin_user["realName"], "role": admin_user["role"]}
status, dashboard = request("GET", "/api/admin/dashboard", token=admin_token)
report["admin"]["dashboard"] = {
    "status": status,
    "studentCount": dashboard["studentCount"],
    "teacherCount": dashboard["teacherCount"],
    "courseCount": dashboard["courseCount"],
    "offeringCount": dashboard["offeringCount"],
    "publishedRecordCount": dashboard["publishedRecordCount"],
    "failCount": dashboard["failCount"],
    "averageScore": dashboard["averageScore"],
    "passRate": dashboard["passRate"],
}
status, offerings = request("GET", "/api/admin/offerings", token=admin_token)
courses = {item["courseName"] for item in offerings}
report["admin"]["offeringNames"] = sorted(courses)[:4]
report["admin"]["offeringTotal"] = len(offerings)
status_counts = {}
for item in offerings:
    status_counts[item["gradeStatus"]] = status_counts.get(item["gradeStatus"], 0) + 1
report["admin"]["offeringStatusCounts"] = status_counts

student_token, student_user = login("2024010101", "Student@123")
report["student"]["login"] = {"username": student_user["username"], "realName": student_user["realName"], "role": student_user["role"]}
status, student_dashboard = request("GET", "/api/student/dashboard", token=student_token)
report["student"]["dashboard"] = {
    "status": status,
    "realName": student_dashboard["student"]["name"],
    "publishedCourseCount": student_dashboard["summary"]["courseCount"],
    "gpa": student_dashboard["summary"]["gpa"],
}
status, transcript = request("GET", "/api/student/transcript", token=student_token)
report["student"]["transcript"] = {
    "status": status,
    "courseCount": transcript["summary"]["courseCount"],
    "records": len(transcript["records"]),
    "firstCourseName": transcript["records"][0]["courseName"],
}

status, body = request("GET", "/api/not-exists", token=admin_token)
report["errors"].append({"path": "/api/not-exists", "status": status, "message": body.get("message") if isinstance(body, dict) else body})

json.dump(report, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(report, ensure_ascii=True, indent=2))
