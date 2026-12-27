import os

import requests

BASE_URL = os.environ.get("BASE_URL", "http://backend:8000")
API = BASE_URL
HEADERS = {"Content-Type": "application/json"}

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin"

def _login(username: str, password: str) -> str:
	r = requests.post(f"{API}/auth/login", json = {"username": username, "password": password})
	assert r.status_code == 200, f"Login failed: {r.text}"
	token: str = r.json()["access_token"]
	return token

def _auth_headers(token: str) -> dict[str, str]:
	return {**HEADERS, "Authorization": f"Bearer {token}"}

def test_register_and_login() -> None:
	r = requests.post(f"{API}/auth/register", json = {
		"username": "autotestuser",
		"email": "autotest@example.com",
		"password": "password123",
		"role": "student",
		"first_name": "Auto",
		"last_name": "Tester",
	})
	assert r.status_code == 200
	data = r.json()
	assert data["username"] == "autotestuser"
	assert data["role"] == "student"

	r2 = requests.post(f"{API}/auth/login", json = {
		"username": "autotestuser", "password": "password123"
	})
	assert r2.status_code == 200
	assert "access_token" in r2.json()

def test_login_invalid() -> None:
	r = requests.post(f"{API}/auth/login", json = {
		"username": "autotestuser", "password": "wrongpass"
	})
	assert r.status_code == 401

def test_me() -> None:
	token = _login(ADMIN_USERNAME, ADMIN_PASSWORD)
	r = requests.get(f"{API}/auth/me", headers = _auth_headers(token))
	assert r.status_code == 200
	data = r.json()
	assert data["username"] == ADMIN_USERNAME
	assert data["role"] == "teacher"

def test_list_subjects() -> None:
	r = requests.get(f"{API}/subjects")
	assert r.status_code == 200
	assert len(r.json()) > 0

def test_create_group() -> None:
	token = _login(ADMIN_USERNAME, ADMIN_PASSWORD)
	r = requests.post(
		f"{API}/groups",
		json = {
			"name": "Group-A",
			"subject": "Mathematics",
			"teacher_username": ADMIN_USERNAME,
		},
		headers = _auth_headers(token),
	)
	assert r.status_code == 200
	data = r.json()
	assert data["name"] == "Group-A"
	assert data["subject"] == "Mathematics"

def test_list_groups() -> None:
	r = requests.get(f"{API}/groups")
	assert r.status_code == 200
	assert isinstance(r.json(), list)

def test_get_group() -> None:
	token = _login(ADMIN_USERNAME, ADMIN_PASSWORD)
	r = requests.post(
		f"{API}/groups",
		json = {"name": "Group-B", "subject": "Physics", "teacher_username": ADMIN_USERNAME},
		headers = _auth_headers(token),
	)
	gid = r.json()["id"]

	r2 = requests.get(f"{API}/groups/{gid}")
	assert r2.status_code == 200
	assert r2.json()["name"] == "Group-B"

def test_get_group_404() -> None:
	r = requests.get(f"{API}/groups/999999")
	assert r.status_code == 404

def test_list_students() -> None:
	r = requests.get(f"{API}/students")
	assert r.status_code == 200
	assert isinstance(r.json(), list)

def test_add_student_to_group() -> None:
	token = _login(ADMIN_USERNAME, ADMIN_PASSWORD)

	# Create group
	r = requests.post(
		f"{API}/groups",
		json = {"name": "Group-C", "subject": "Chemistry", "teacher_username": ADMIN_USERNAME},
		headers = _auth_headers(token),
	)
	gid = r.json()["id"]

	# Register student
	requests.post(f"{API}/auth/register", json = {
		"username": "autostudent2",
		"email": "autostudent2@example.com",
		"password": "password456",
		"role": "student",
		"first_name": "Auto",
		"last_name": "Student2",
	})

	r2 = requests.get(f"{API}/students")
	students = r2.json()
	sid = next(s["id"] for s in students if s["username"] == "autostudent2")

	# Add student
	r3 = requests.post(
		f"{API}/groups/{gid}/students",
		json = {"student_id": sid},
		headers = _auth_headers(token),
	)
	assert r3.status_code == 200
	assert r3.json()["ok"] is True

def test_teacher_my_groups() -> None:
	token = _login(ADMIN_USERNAME, ADMIN_PASSWORD)
	r = requests.get(f"{API}/teacher/groups", headers = _auth_headers(token))
	assert r.status_code == 200
	assert isinstance(r.json(), list)

def test_full_grade_flow() -> None:
	token = _login(ADMIN_USERNAME, ADMIN_PASSWORD)

	# Create group
	r = requests.post(
		f"{API}/groups",
		json = {"name": "Group-D", "subject": "Biology", "teacher_username": ADMIN_USERNAME},
		headers = _auth_headers(token),
	)
	gid = r.json()["id"]

	# Register student
	requests.post(f"{API}/auth/register", json = {
		"username": "autostudent3",
		"email": "autostudent3@example.com",
		"password": "pass789",
		"role": "student",
		"first_name": "Auto",
		"last_name": "Student3",
	})

	r2 = requests.get(f"{API}/students")
	students = r2.json()
	sid = next(s["id"] for s in students if s["username"] == "autostudent3")

	# Add student to group
	requests.post(
		f"{API}/groups/{gid}/students",
		json = {"student_id": sid},
		headers = _auth_headers(token),
	)

	# Add grade
	r3 = requests.post(
		f"{API}/teacher/groups/{gid}/grades",
		json = {"value": 9.5, "comment": "Great work", "date": "2025-03-15", "student_id": sid, "group_id": gid},
		headers = _auth_headers(token),
	)
	assert r3.status_code == 200
	grade = r3.json()
	assert grade["value"] == 9.5
	assert grade["student_name"] == "Auto Student3"
	grade_id = grade["id"]

	# Get group grades
	r4 = requests.get(f"{API}/teacher/groups/{gid}/grades", headers = _auth_headers(token))
	assert r4.status_code == 200
	assert len(r4.json()) > 0

	# Update grade
	r5 = requests.put(
		f"{API}/teacher/grades/{grade_id}",
		json = {"value": 10.0, "comment": "Perfect!", "date": "2025-03-15", "student_id": sid, "group_id": gid},
		headers = _auth_headers(token),
	)
	assert r5.status_code == 200
	assert r5.json()["value"] == 10.0

	# Delete grade
	r6 = requests.delete(f"{API}/teacher/grades/{grade_id}", headers = _auth_headers(token))
	assert r6.status_code == 200
	assert r6.json()["ok"] is True

	# Verify grade is gone
	r7 = requests.get(f"{API}/teacher/groups/{gid}/grades", headers = _auth_headers(token))
	assert len(r7.json()) == 0

def test_student_my_groups() -> None:
	# Register & login as student
	requests.post(f"{API}/auth/register", json = {
		"username": "autostudent4",
		"email": "autostudent4@example.com",
		"password": "pass111",
		"role": "student",
		"first_name": "Auto",
		"last_name": "Student4",
	})
	r = requests.post(f"{API}/auth/login", json = {
		"username": "autostudent4", "password": "pass111"
	})
	token = r.json()["access_token"]

	# Student has no groups yet
	r2 = requests.get(f"{API}/students/groups", headers = _auth_headers(token))
	assert r2.status_code == 200
	assert r2.json() == []

def test_student_my_grades() -> None:
	# Login as student with no grades
	r = requests.post(f"{API}/auth/login", json = {
		"username": "autostudent3", "password": "pass789"
	})
	token = r.json()["access_token"]

	r2 = requests.get(f"{API}/students/grades", headers = _auth_headers(token))
	assert r2.status_code == 200
	# Student3's grade was deleted in test_full_grade_flow, so should be empty
	assert r2.json() == []

def test_student_cannot_access_teacher_endpoint() -> None:
	# Register student
	requests.post(f"{API}/auth/register", json = {
		"username": "roguestudent",
		"email": "rogue@example.com",
		"password": "roguepass",
		"role": "student",
		"first_name": "Rogue",
		"last_name": "Student",
	})
	r = requests.post(f"{API}/auth/login", json = {
		"username": "roguestudent", "password": "roguepass"
	})
	token = r.json()["access_token"]

	# Student tries to access teacher groups
	r2 = requests.get(f"{API}/teacher/groups", headers = _auth_headers(token))
	assert r2.status_code == 403

def test_non_teacher_cannot_create_group() -> None:
	# Register student
	requests.post(f"{API}/auth/register", json = {
		"username": "roguestudent2",
		"email": "rogue2@example.com",
		"password": "rogue2pass",
		"role": "student",
		"first_name": "Rogue2",
		"last_name": "Student2",
	})
	r = requests.post(f"{API}/auth/login", json = {
		"username": "roguestudent2", "password": "rogue2pass"
	})
	token = r.json()["access_token"]

	# Student tries to create group
	r2 = requests.post(
		f"{API}/groups",
		json = {"name": "Evil", "subject": "Dark Arts", "teacher_username": "roguestudent2"},
		headers = _auth_headers(token),
	)
	assert r2.status_code == 400
