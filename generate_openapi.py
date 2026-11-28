"""Generates frontend/public/openapi.json (served at https://www.rateprof.tech/openapi.json).

Run from the repo root:  python docs/generate_openapi.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "frontend", "public", "openapi.json")

ERR = {"$ref": "#/components/schemas/Error"}
def resp(desc, schema=None, example=None):
    c = {"application/json": {"schema": schema or {"type": "object"}}}
    if example is not None:
        c["application/json"]["example"] = example
    return {"description": desc, "content": c}
def err(desc):
    return resp(desc, ERR)

STD_ERRORS = {"400": err("Invalid input"), "429": err("Rate limited"), "503": err("Server busy (load shedding)")}
AUTH_ERRORS = {"401": err("Missing or invalid session token"), "403": err("Signed in but not allowed (wrong role or not eligible)")}

def body(props, required, example):
    return {"required": True, "content": {"application/json": {
        "schema": {"type": "object", "properties": props, "required": required},
        "example": example}}}

def path_param(name, desc, schema=None):
    return {"name": name, "in": "path", "required": True, "description": desc, "schema": schema or {"type": "string"}}
def query(name, desc, schema=None, required=False):
    return {"name": name, "in": "query", "required": required, "description": desc, "schema": schema or {"type": "string"}}

INT_ID = {"type": "integer", "minimum": 1}
paths = {}
def op(method, path, tag, summary, auth=None, params=None, req=None, ok=None, extra=None, desc=None):
    o = {"tags": [tag], "summary": summary, "operationId": f"{method}_{path.strip('/').replace('/', '_').replace('{', '').replace('}', '')}",
         "responses": {"200": ok or resp("OK")}}
    if desc: o["description"] = desc
    if params: o["parameters"] = params
    if req: o["requestBody"] = req
    if auth:
        o["security"] = [{"bearerAuth": []}]
        o["x-required-role"] = auth
        o["responses"].update(AUTH_ERRORS)
    o["responses"].update(STD_ERRORS)
    if extra: o["responses"].update(extra)
    paths.setdefault(path, {})[method] = o

EMAIL = {"type": "string", "format": "email", "pattern": "@thapar\\.edu$", "maxLength": 254}
PASSWORD = {"type": "string", "minLength": 6, "maxLength": 128}
OTP = {"type": "string", "pattern": "^[0-9]{6}$"}

# ---------------- Auth ----------------
op("post", "/auth/check-email", "Auth", "Check whether an email is registered and its detected role",
   req=body({"email": EMAIL}, ["email"], {"email": "student_be24@thapar.edu"}))
op("post", "/auth/send-otp", "Auth", "Send a 6-digit sign-up code to a @thapar.edu address",
   req=body({"email": EMAIL}, ["email"], {"email": "student_be24@thapar.edu"}),
   desc="Rate limited to 15 requests per 15 minutes per client. Sends a real email.")
op("post", "/auth/signup", "Auth", "Create an account with the emailed code",
   req=body({"email": EMAIL, "password": PASSWORD, "otp": OTP}, ["email", "password", "otp"],
            {"email": "student_be24@thapar.edu", "password": "s3cret-pass", "otp": "123456"}))
op("post", "/auth/login", "Auth", "Log in with email and password",
   req=body({"email": EMAIL, "password": PASSWORD}, ["email", "password"],
            {"email": "student_be24@thapar.edu", "password": "s3cret-pass"}),
   ok=resp("Session token and user", example={"token": "<jwt>", "user": {"id": "uuid", "role": "STUDENT"}}),
   desc="Rate limited to 60 attempts per 15 minutes per client.")
op("get", "/auth/me", "Auth", "Current signed-in user", auth="ANY")
op("post", "/auth/forgot-password/send-otp", "Auth", "Send a password reset code",
   req=body({"email": EMAIL}, ["email"], {"email": "student_be24@thapar.edu"}))
op("post", "/auth/forgot-password/reset", "Auth", "Reset password with the emailed code",
   req=body({"email": EMAIL, "otp": OTP, "newPassword": {"type": "string", "minLength": 8, "maxLength": 128}}, ["email", "otp", "newPassword"],
            {"email": "student_be24@thapar.edu", "otp": "123456", "newPassword": "new-s3cret"}))
op("post", "/auth/change-password/send-otp", "Auth", "Send a code to change the signed-in user's password", auth="ANY")
op("post", "/auth/change-password/verify-and-update", "Auth", "Change password with the emailed code", auth="ANY",
   req=body({"otp": OTP, "newPassword": {"type": "string", "minLength": 8, "maxLength": 128}}, ["otp", "newPassword"], {"otp": "123456", "newPassword": "new-s3cret"}))

# ---------------- Profiles ----------------
TEACHER = {"type": "object", "properties": {
    "id": {"type": "string", "format": "uuid"}, "userId": {"type": "string", "format": "uuid"},
    "fullName": {"type": "string"}, "department": {"type": "string"}, "designation": {"type": "string"},
    "photoUrl": {"type": "string", "nullable": True}}}
op("get", "/profiles/teachers", "Profiles", "List all faculty (public, cached ~60 s)",
   ok=resp("Teachers", {"type": "object", "properties": {"teachers": {"type": "array", "items": TEACHER}}}))
op("get", "/profiles/teachers/{id}", "Profiles", "One faculty profile with course offerings (public)",
   params=[path_param("id", "Teacher profile id, user id or name slug", {"type": "string", "example": "836eb46b-68ed-448f-90eb-c1183f6e755f"})],
   extra={"404": err("Teacher not found")})
op("get", "/profiles/teachers/{id}/photo", "Profiles", "Faculty photo image (public)",
   params=[path_param("id", "Teacher profile id")],
   ok={"description": "Image", "content": {"image/jpeg": {}, "image/png": {}}}, extra={"404": err("No photo")})
op("post", "/profiles/teachers/{id}/suggest-name", "Profiles", "Suggest a correction to a teacher's name or details", auth="ANY",
   params=[path_param("id", "Teacher profile id")],
   req=body({"suggestedName": {"type": "string", "maxLength": 200}, "suggestedDept": {"type": "string"},
             "suggestedCourseCode": {"type": "string"}, "suggestedCourseName": {"type": "string"}, "suggestedLtp": {"type": "string"},
             "suggestedBatchTaught": {"type": "string"}, "suggestedBranchTaught": {"type": "string"}, "courseOfferingId": {"type": "string"},
             "notes": {"type": "string", "maxLength": 1000}, "suggestedRoomNo": {"type": "string"}, "suggestedLinkedIn": {"type": "string"},
             "suggestedThaparProfileUrl": {"type": "string"}, "suggestedPhotoUrl": {"type": "string", "description": "Optional data URL; this route accepts up to 2 MB"}},
            [], {"suggestedName": "Dr. Jane Doe", "notes": "Name spelling"}))
op("get", "/profiles/students/leaderboard", "Profiles", "Top student contributors by XP", auth="ANY")
op("post", "/profiles/student", "Profiles", "Complete student onboarding", auth="STUDENT",
   req=body({"fullName": {"type": "string", "maxLength": 200}, "rollNumber": {"type": "string", "pattern": "^10[0-9]{8}$"},
             "branch": {"type": "string"}, "batch": {"type": "string", "example": "3Q11"}, "yearOfStudy": {"type": "integer", "minimum": 1, "maximum": 5},
             "selectedElectives": {"type": "array", "items": {"type": "string"}}},
            ["fullName", "rollNumber", "branch", "batch"],
            {"fullName": "Test Student", "rollNumber": "1024170001", "branch": "COE", "batch": "3Q11", "yearOfStudy": 3, "selectedElectives": []}))
op("put", "/profiles/student/electives", "Profiles", "Update chosen electives", auth="STUDENT",
   req=body({"selectedElectives": {"type": "array", "items": {"type": "string"}}}, ["selectedElectives"], {"selectedElectives": ["UCS654"]}))
op("post", "/profiles/student/request-batch-change", "Profiles", "Ask the CR/admin to move you to another batch", auth="STUDENT",
   req=body({"requestedBatch": {"type": "string"}, "requestedBranch": {"type": "string"}, "reason": {"type": "string", "maxLength": 500}},
            ["requestedBatch"], {"requestedBatch": "3Q12", "requestedBranch": "COE", "reason": "Wrong batch at sign-up"}))
op("get", "/profiles/student/batch-requests", "Profiles", "Your batch change requests", auth="STUDENT")
op("get", "/profiles/student/cr/batch-requests", "Profiles", "Batch change requests for your batch (class representatives)", auth="STUDENT")
op("post", "/profiles/teacher", "Profiles", "Complete faculty onboarding", auth="TEACHER",
   req=body({"fullName": {"type": "string"}, "department": {"type": "string"}, "designation": {"type": "string"},
             "offerings": {"type": "array", "items": {"type": "object"}}}, ["fullName"],
            {"fullName": "Dr. Jane Doe", "department": "CSED", "designation": "Assistant Professor", "offerings": []}))

# ---------------- Courses ----------------
OFFERING_BODY = body({"courseCode": {"type": "string", "example": "UCS503"}, "courseName": {"type": "string"},
                      "batchTaught": {"type": "string"}, "branchTaught": {"type": "string"}, "academicYear": {"type": "string"}},
                     ["courseCode", "courseName", "batchTaught"],
                     {"courseCode": "UCS503", "courseName": "Software Engineering", "batchTaught": "3Q11", "branchTaught": "COE", "academicYear": "2026-27"})
op("get", "/courses/electives", "Courses", "Elective courses for a branch and year (public)",
   params=[query("branch", "Branch code", {"type": "string", "example": "COE"}), query("year", "Year of study", {"type": "integer", "example": 3})])
op("get", "/courses/eligible-teachers", "Courses", "Teachers who teach a batch (public)",
   params=[query("batch", "Batch code", {"type": "string", "example": "3Q11"}), query("branch", "Branch code"),
           query("electives", "Comma-separated elective course codes")])
op("get", "/courses/check-eligibility", "Courses", "Can the signed-in student review this teacher/course?", auth="STUDENT",
   params=[query("teacherId", "Teacher user id", required=True), query("courseCode", "Course code")])
op("get", "/courses/my-offerings", "Courses", "Courses the signed-in teacher teaches", auth="TEACHER")
op("post", "/courses/offerings", "Courses", "Add a course offering", auth="TEACHER", req=OFFERING_BODY)
op("put", "/courses/offerings/{id}", "Courses", "Edit a course offering", auth="TEACHER", params=[path_param("id", "Offering id")], req=OFFERING_BODY)
op("delete", "/courses/offerings/{id}", "Courses", "Delete a course offering", auth="TEACHER", params=[path_param("id", "Offering id")])

# ---------------- Reviews ----------------
REVIEW = {"type": "object", "properties": {
    "id": {"type": "integer"}, "revieweeId": {"type": "string"}, "rating": {"type": "integer", "minimum": 1, "maximum": 5},
    "reviewText": {"type": "string"}, "courseCode": {"type": "string"}, "tags": {"type": "array", "items": {"type": "string"}},
    "createdAt": {"type": "string", "format": "date-time"}}, "description": "Reviewer identity is never included for non-admins."}
op("post", "/reviews", "Reviews", "Submit a review (verified, eligible student; one per course every 21 days)", auth="STUDENT",
   req=body({"reviewee": {"type": "object", "properties": {"userId": {"type": "string", "maxLength": 100}}, "required": ["userId"]},
             "rating": {"type": "integer", "minimum": 1, "maximum": 5},
             "reviewText": {"type": "string", "minLength": 1, "maxLength": 3000},
             "courseCode": {"type": "string", "maxLength": 200}, "courseName": {"type": "string", "maxLength": 200},
             "context": {"type": "string", "maxLength": 200},
             "tags": {"type": "array", "maxItems": 20, "items": {"type": "string", "maxLength": 100}}},
            ["reviewee", "rating", "reviewText"],
            {"reviewee": {"userId": "d5743c63-8f15-4e3f-be35-9ea41f15044b"}, "rating": 4,
             "reviewText": "Clear lectures and fair grading.", "courseCode": "UCS503", "courseName": "Software Engineering",
             "context": "Batch 3Q11 - COE", "tags": ["Clear Explanations"]}),
   ok=resp("Created", {"type": "object", "properties": {"review": REVIEW}}),
   extra={"201": resp("Created", {"type": "object", "properties": {"review": REVIEW}})},
   desc="Returns 400 with a cooldown message if the student reviewed this course in the last 21 days, and 403 if they are not eligible. Write endpoints under /reviews are limited to 15 per 10 minutes per user.")
op("get", "/reviews/tags", "Reviews", "Community tag list (public)")
op("get", "/reviews/reviewee/{id}", "Reviews", "Reviews for a teacher, paginated (public)",
   params=[path_param("id", "Teacher user id", {"type": "string", "example": "d5743c63-8f15-4e3f-be35-9ea41f15044b"}),
           query("page", "Page number", {"type": "integer", "minimum": 1, "default": 1}),
           query("limit", "Page size", {"type": "integer", "minimum": 1, "maximum": 50, "default": 20})],
   ok=resp("Reviews", {"type": "object", "properties": {"reviews": {"type": "array", "items": REVIEW}, "totalReviews": {"type": "integer"}}}))
op("get", "/reviews/{id}", "Reviews", "One review (public)", params=[path_param("id", "Review id", INT_ID)], extra={"404": err("Not found")})
op("get", "/reviews/teachers/{teacherId}/tags", "Reviews", "Tag statistics for a teacher (public; needs 5 tagged reviews)",
   params=[path_param("teacherId", "Teacher user id")])
op("get", "/reviews/teachers/{teacherId}/ai-summary", "Reviews", "AI summary of a teacher's reviews (public, cached)",
   params=[path_param("teacherId", "Teacher user id")],
   desc="Calls Google Gemini on a cache miss. Returns summary unavailable when the AI feature is switched off.")
op("post", "/reviews/{id}/vote", "Reviews", "Vote a review helpful (UP) or not (DOWN); same vote again removes it", auth="ANY",
   params=[path_param("id", "Review id", INT_ID)],
   req=body({"vote": {"type": "object", "properties": {"type": {"type": "string", "enum": ["UP", "DOWN"]}}, "required": ["type"]}}, ["vote"], {"vote": {"type": "UP"}}))
op("post", "/reviews/{id}/flag", "Reviews", "Report a review to moderators", auth="ANY",
   params=[path_param("id", "Review id", INT_ID)],
   req=body({"reason": {"type": "string", "maxLength": 500}}, [], {"reason": "Abusive language"}), extra={"201": resp("Reported")})
op("get", "/reviews/{id}/replies", "Reviews", "Replies under a review (public; student authors anonymised)", params=[path_param("id", "Review id", INT_ID)])
op("post", "/reviews/{id}/replies", "Reviews", "Reply to a review (faculty replies get a verified badge)", auth="ANY",
   params=[path_param("id", "Review id", INT_ID)],
   req=body({"replyText": {"type": "string", "minLength": 1, "maxLength": 1500}, "parentReplyId": {"type": "integer", "minimum": 1, "nullable": True}},
            ["replyText"], {"replyText": "Thanks, I will slow down in the next lectures.", "parentReplyId": None}),
   extra={"201": resp("Created")})
op("post", "/reviews/replies/{replyId}/vote", "Reviews", "Vote on a reply", auth="ANY",
   params=[path_param("replyId", "Reply id", INT_ID)],
   req=body({"vote": {"type": "object", "properties": {"type": {"type": "string", "enum": ["UP", "DOWN"]}}, "required": ["type"]}}, ["vote"], {"vote": {"type": "UP"}}))
op("get", "/reviews/flags", "Moderation", "List reported reviews", auth="ADMIN")
op("post", "/reviews/flags/{id}/resolve", "Moderation", "Resolve a report", auth="ADMIN",
   params=[path_param("id", "Flag id", INT_ID)],
   req=body({"action": {"type": "string", "enum": ["dismiss", "delete_review"]}}, ["action"], {"action": "dismiss"}))

# ---------------- Ratings ----------------
RATING = {"type": "object", "properties": {"overallRating": {"type": "number"}, "recentRating": {"type": "number"}, "totalReviews": {"type": "integer"}},
          "description": "overallRating weighs each review by 1/(1 + age_days/30); recentRating uses only the last 180 days."}
op("get", "/ratings/batch/summary", "Ratings", "Ratings of all teachers (public, cached)",
   ok=resp("Ratings keyed by teacher user id", {"type": "object", "properties": {"ratings": {"type": "object", "additionalProperties": RATING}}}))
op("get", "/ratings/{userId}", "Ratings", "Rating of one teacher (public)",
   params=[path_param("userId", "Teacher user id", {"type": "string", "example": "d5743c63-8f15-4e3f-be35-9ea41f15044b"})],
   ok=resp("Rating", RATING))

# ---------------- Support forum ----------------
op("get", "/support/posts", "Support", "Ask & Discuss feed", auth="ANY",
   params=[query("page", "Page", {"type": "integer", "minimum": 1, "default": 1}), query("limit", "Page size", {"type": "integer", "minimum": 1, "maximum": 100, "default": 30})])
op("post", "/support/posts", "Support", "Create a post (optionally anonymous)", auth="ANY",
   req=body({"content": {"type": "string", "minLength": 1, "maxLength": 2000}, "isAnonymous": {"type": "boolean"}}, ["content"],
            {"content": "Which electives are good for ML?", "isAnonymous": True}))
op("post", "/support/posts/{id}/upvote", "Support", "Upvote a post (toggle)", auth="ANY", params=[path_param("id", "Post id")])
op("post", "/support/posts/{id}/comments", "Support", "Comment on a post", auth="ANY", params=[path_param("id", "Post id")],
   req=body({"content": {"type": "string", "minLength": 1, "maxLength": 1000}, "isAnonymous": {"type": "boolean"}}, ["content"],
            {"content": "UCS654 is a good one.", "isAnonymous": False}))

# ---------------- Admin ----------------
admin = [
    ("get", "/admin/analytics", "Campus analytics", None, None),
    ("get", "/admin/semester-stats", "Semester statistics", None, None),
    ("post", "/admin/rollover-semester", "Start a new semester", None, None),
    ("get", "/admin/tags", "List community tags", None, None),
    ("post", "/admin/tags", "Create a community tag", None, body({"name": {"type": "string"}, "type": {"type": "string", "enum": ["POSITIVE", "CONSTRUCTIVE"]}, "opposite": {"type": "string"}}, ["name", "type"], {"name": "Punctual", "type": "POSITIVE", "opposite": "Often Late"})),
    ("put", "/admin/tags/{id}", "Edit a community tag", "Tag id", None),
    ("delete", "/admin/tags/{id}", "Delete a community tag", "Tag id", None),
    ("get", "/admin/students", "List students", None, None),
    ("put", "/admin/students/{id}", "Edit a student", "Student id", None),
    ("patch", "/admin/students/{id}/toggle-cr", "Toggle class representative", "Student id", None),
    ("delete", "/admin/students/{id}/profile", "Delete a student profile", "Student id", None),
    ("patch", "/admin/users/{id}/ban", "Ban or unban a user", "User id", None),
    ("post", "/admin/register-teacher", "Register a teacher", None, body({"fullName": {"type": "string"}, "email": EMAIL, "department": {"type": "string"}, "designation": {"type": "string"}}, ["fullName", "email"], {"fullName": "Dr. Jane Doe", "email": "jane.doe@thapar.edu", "department": "CSED", "designation": "Assistant Professor"})),
    ("put", "/admin/teachers/{id}", "Edit a teacher", "Teacher id", None),
    ("delete", "/admin/teachers/{id}", "Delete a teacher", "Teacher id", None),
    ("get", "/admin/teachers/{id}/courses", "A teacher's courses", "Teacher id", None),
    ("post", "/admin/teachers/{id}/courses", "Add a course to a teacher", "Teacher id", OFFERING_BODY),
    ("put", "/admin/courses/{courseId}", "Edit a course offering", "Offering id", OFFERING_BODY),
    ("delete", "/admin/courses/{courseId}", "Delete a course offering", "Offering id", None),
    ("get", "/admin/teacher-suggestions", "Pending teacher corrections", None, None),
    ("post", "/admin/teacher-suggestions/{id}/approve", "Approve a correction", "Suggestion id", None),
    ("post", "/admin/teacher-suggestions/{id}/reject", "Reject a correction", "Suggestion id", None),
    ("get", "/admin/batch-requests", "Pending batch change requests", None, None),
    ("post", "/admin/batch-requests/{id}/approve", "Approve a batch change", "Request id", None),
    ("post", "/admin/batch-requests/{id}/reject", "Reject a batch change", "Request id", None),
]
for m, p, s, pdesc, rb in admin:
    name = "courseId" if "{courseId}" in p else "id"
    op(m, p, "Admin", s, auth="ADMIN", params=[path_param(name, pdesc)] if pdesc else None, req=rb)

spec = {
    "openapi": "3.0.3",
    "info": {
        "title": "RateProf API (Campus Feedback System)",
        "version": "1.0.0",
        "description": (
            "Public API of RateProf, the verified faculty feedback platform for Thapar Institute (UCS503, Team TechNova).\n\n"
            "**Auth:** endpoints with a lock need `Authorization: Bearer <token>` (a Clerk session token or the token from `POST /auth/login`). "
            "Only OTP-verified `@thapar.edu` accounts can get one. `x-required-role` on each operation says which role is needed.\n\n"
            "**Limits (per signed-in user, or per client IP when signed out):** 300 requests/minute and 10,000 per 15 minutes overall; "
            "15 review writes per 10 minutes; 60 logins and 15 OTP emails per 15 minutes. Past 250 concurrent requests the gateway answers `503` with `Retry-After`. "
            "A `429` or `503` under heavy load is the intended behaviour, not a failure.\n\n"
            "**Errors** are always JSON: `{\"error\": \"message\"}`. Request bodies are limited to 100 kB.\n\n"
            "**Safe to load test:** the public GET endpoints (teachers, tags, ratings, reviews, electives). Please do not flood `send-otp` or "
            "`forgot-password` endpoints: they send real emails to students."
        ),
        "contact": {"name": "Team TechNova", "url": "https://github.com/kchhabra777/RateProf"},
        "license": {"name": "MIT", "url": "https://github.com/kchhabra777/RateProf/blob/main/LICENSE"},
    },
    "servers": [{"url": "https://www.rateprof.tech/api", "description": "Production (through Vercel)"},
                {"url": "https://api.rateprof.tech/api", "description": "Production (direct to the API gateway)"}],
    "tags": [{"name": n} for n in ["Auth", "Profiles", "Courses", "Reviews", "Ratings", "Support", "Moderation", "Admin"]],
    "paths": dict(sorted(paths.items())),
    "components": {
        "securitySchemes": {"bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}},
        "schemas": {"Error": {"type": "object", "properties": {"error": {"type": "string"}}, "required": ["error"],
                              "example": {"error": "Rating must be an integer between 1 and 5"}}},
    },
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(spec, f, indent=2)
ops = sum(len(v) for v in paths.values())
print(f"wrote {OUT}: {len(paths)} paths, {ops} operations")
