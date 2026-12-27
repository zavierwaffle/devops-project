from __future__ import annotations

from typing import Any

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Grade, Group, Subject, User
from schemas import (
	AddStudentBody,
	GradeCreate,
	GradeOut,
	GroupCreate,
	GroupOut,
	StudentGroupOut,
	Token,
	UserLogin,
	UserOut,
	UserRegister,
)
from auth import (
	check_teacher,
	create_access_token,
	get_current_user,
	get_password_hash,
	verify_password,
)

def seed() -> None:
	with engine.connect() as conn:
		admin = conn.execute(
			text('SELECT "Id" FROM "Users" WHERE "Username" = :u'),
			{"u": "admin"},
		).fetchone()
		if not admin:
			hashed: str = get_password_hash("admin")
			conn.execute(
				text(
					'INSERT INTO "Users" ("Username", "Email", "HashedPassword", '
					'"Role", "FirstName", "LastName") '
					"VALUES (:u, :e, :p, :r, :fn, :ln)"
				),
				{
					"u": "admin",
					"e": "admin@university.local",
					"p": hashed,
					"r": "teacher",
					"fn": "System",
					"ln": "Admin",
				},
			)
			conn.execute(
				text(
					'INSERT INTO "Subjects" ("Name") VALUES '
					"(:s1), (:s2), (:s3), (:s4)"
				),
				{"s1": "Mathematics", "s2": "Physics", "s3": "Computer Science", "s4": "English"},
			)
			conn.commit()


seed()

app = FastAPI(title = "Student Gradebook")

app.add_middleware(
	CORSMiddleware,
	allow_origins = ["*"],
	allow_methods = ["*"],
	allow_headers = ["*"],
)

@app.get("/health")
def health() -> dict[str, str]:
	"""Liveness probe — does not touch the database."""
	return {"status": "ok"}

@app.post("/auth/register", response_model = UserOut)
def register(user: UserRegister, db: Session = Depends(get_db)) -> UserOut:
	if db.query(User).filter(User.username == user.username).first():
		raise HTTPException(400, "Username taken")
	if db.query(User).filter(User.email == user.email).first():
		raise HTTPException(400, "Email taken")
	db_user: User = User(
		username = user.username,
		email = user.email,
		hashed_password = get_password_hash(user.password),
		role = user.role,
		first_name = user.first_name,
		last_name = user.last_name,
	)
	db.add(db_user)
	db.commit()
	db.refresh(db_user)
	return UserOut(
		id = db_user.id,
		username = db_user.username,
		email = db_user.email,
		role = db_user.role,
		first_name = db_user.first_name,
		last_name = db_user.last_name,
	)

@app.post("/auth/login", response_model = Token)
def login(user: UserLogin, db: Session = Depends(get_db)) -> Token:
	db_user: User | None = db.query(User).filter(User.username == user.username).first()
	if not db_user or not verify_password(user.password, db_user.hashed_password):
		raise HTTPException(401, "Invalid credentials")
	token: str = create_access_token({"sub": db_user.username})
	return Token(access_token = token, token_type = "bearer")

@app.get("/auth/me", response_model = UserOut)
def me(current_user: User = Depends(get_current_user)) -> UserOut:
	return UserOut(
		id = current_user.id,
		username = current_user.username,
		email = current_user.email,
		role = current_user.role,
		first_name = current_user.first_name,
		last_name = current_user.last_name,
	)

@app.get("/subjects", response_model = list[dict[str, Any]])
def list_subjects(db: Session = Depends(get_db)) -> list[dict[str, Any]]:
	return [{"id": s.id, "name": s.name} for s in db.query(Subject).all()]

@app.post("/groups", response_model = GroupOut)
def create_group(body: GroupCreate, db: Session = Depends(get_db)) -> GroupOut:
	teacher: User | None = db.query(User).filter(User.username == body.teacher_username).first()
	if not teacher or teacher.role != "teacher":
		raise HTTPException(400, "Invalid teacher")
	subj: Subject | None = db.query(Subject).filter(Subject.name == body.subject).first()
	if not subj:
		subj = Subject(name = body.subject)
		db.add(subj)
		db.flush()
	g: Group = Group(name = body.name, subject_id = subj.id, teacher_id = teacher.id)
	db.add(g)
	db.commit()
	db.refresh(g)
	return GroupOut(
		id = g.id,
		name = g.name,
		subject = subj.name,
		teacher = f"{teacher.first_name} {teacher.last_name}",
	)

@app.get("/groups", response_model = list[GroupOut])
def list_groups(db: Session = Depends(get_db)) -> list[GroupOut]:
	groups: list[Group] = db.query(Group).all()
	return [
		GroupOut(
			id = g.id,
			name = g.name,
			subject = g.subject.name,
			teacher = f"{g.teacher.first_name} {g.teacher.last_name}",
		)
		for g in groups
	]

@app.get("/groups/{group_id}", response_model = dict[str, Any])
def get_group(group_id: int, db: Session = Depends(get_db)) -> dict[str, Any]:
	g: Group | None = db.query(Group).filter(Group.id == group_id).first()
	if not g:
		raise HTTPException(404, "Group not found")
	return {
		"id": g.id,
		"name": g.name,
		"subject": g.subject.name,
		"teacher": f"{g.teacher.first_name} {g.teacher.last_name}",
		"students": [
			{"id": s.id, "name": f"{s.first_name} {s.last_name}", "username": s.username}
			for s in g.students
		],
	}

@app.get("/groups/{group_id}/students", response_model = list[dict[str, str | int]])
def group_students(group_id: int, db: Session = Depends(get_db)) -> list[dict[str, str | int]]:
	g: Group | None = db.query(Group).filter(Group.id == group_id).first()
	if not g:
		raise HTTPException(404, "Group not found")
	return [
		{"id": s.id, "name": f"{s.first_name} {s.last_name}", "username": s.username}
		for s in g.students
	]

@app.get("/students", response_model = list[dict[str, str | int]])
def list_all_students(db: Session = Depends(get_db)) -> list[dict[str, str | int]]:
	return [
		{"id": s.id, "name": f"{s.first_name} {s.last_name}", "username": s.username}
		for s in db.query(User).filter(User.role == "student").all()
	]

@app.post("/groups/{group_id}/students", response_model = dict[str, bool])
def add_student_to_group(
	group_id: int,
	body: AddStudentBody,
	db: Session = Depends(get_db),
	current_user: User = Depends(get_current_user),
) -> dict[str, bool]:
	check_teacher(db, current_user)
	g: Group | None = db.query(Group).filter(
		Group.id == group_id, Group.teacher_id == current_user.id
	).first()
	if not g:
		raise HTTPException(404, "Group not found or not yours")
	student: User | None = db.query(User).filter(User.id == body.student_id).first()
	if not student:
		raise HTTPException(404, "Student not found")
	if student not in g.students:
		g.students.append(student)
		db.commit()
	return {"ok": True}

@app.get("/students/groups", response_model = list[StudentGroupOut])
def student_my_groups(
	current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[StudentGroupOut]:
	if current_user.role != "student":
		raise HTTPException(403, "Students only")
	return [
		StudentGroupOut(
			id = g.id,
			name = g.name,
			subject = g.subject.name,
			teacher = f"{g.teacher.first_name} {g.teacher.last_name}",
		)
		for g in current_user.groups
	]

@app.get("/students/grades", response_model = list[dict[str, Any]])
def student_my_grades(
	current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[dict[str, Any]]:
	if current_user.role != "student":
		raise HTTPException(403, "Students only")
	grades: list[Grade] = (
		db.query(Grade).filter(Grade.student_id == current_user.id).all()
	)
	return [
		{
			"id": gr.id,
			"value": gr.value,
			"comment": gr.comment,
			"date": gr.date,
			"group_name": gr.group.name,
			"subject": gr.group.subject.name,
			"teacher_name": f"{gr.teacher.first_name} {gr.teacher.last_name}",
		}
		for gr in grades
	]

@app.get("/teacher/groups", response_model = list[GroupOut])
def teacher_my_groups(
	current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[GroupOut]:
	check_teacher(db, current_user)
	return [
		GroupOut(
			id = g.id,
			name = g.name,
			subject = g.subject.name,
			teacher = f"{current_user.first_name} {current_user.last_name}",
		)
		for g in current_user.groups_owned
	]

@app.get("/teacher/groups/{group_id}/grades", response_model = list[GradeOut])
def teacher_group_grades(
	group_id: int,
	current_user: User = Depends(get_current_user),
	db: Session = Depends(get_db),
) -> list[GradeOut]:
	check_teacher(db, current_user)
	g: Group | None = db.query(Group).filter(
		Group.id == group_id, Group.teacher_id == current_user.id
	).first()
	if not g:
		raise HTTPException(404, "Group not found or not yours")
	return [
		GradeOut(
			id = gr.id,
			value = gr.value,
			comment = gr.comment,
			date = gr.date,
			student_name = f"{gr.student.first_name} {gr.student.last_name}",
			teacher_name = f"{current_user.first_name} {current_user.last_name}",
		)
		for gr in db.query(Grade).filter(Grade.group_id == group_id).all()
	]

@app.post("/teacher/groups/{group_id}/grades", response_model = GradeOut)
def add_grade(
	body: GradeCreate,
	group_id: int,
	current_user: User = Depends(get_current_user),
	db: Session = Depends(get_db),
) -> GradeOut:
	check_teacher(db, current_user)
	g: Group | None = db.query(Group).filter(
		Group.id == group_id, Group.teacher_id == current_user.id
	).first()
	if not g:
		raise HTTPException(404, "Group not found or not yours")
	student: User | None = db.query(User).filter(User.id == body.student_id).first()
	if not student or body.group_id != group_id:
		raise HTTPException(400, "Invalid student or group mismatch")
	grade: Grade = Grade(
		value = body.value,
		comment = body.comment,
		date = body.date,
		student_id = body.student_id,
		group_id = body.group_id,
		teacher_id = current_user.id,
	)
	db.add(grade)
	db.commit()
	db.refresh(grade)
	return GradeOut(
		id = grade.id,
		value = grade.value,
		comment = grade.comment,
		date = grade.date,
		student_name = f"{grade.student.first_name} {grade.student.last_name}",
		teacher_name = f"{current_user.first_name} {current_user.last_name}",
	)

@app.put("/teacher/grades/{grade_id}", response_model = GradeOut)
def update_grade(
	grade_id: int,
	body: GradeCreate,
	current_user: User = Depends(get_current_user),
	db: Session = Depends(get_db),
) -> GradeOut:
	check_teacher(db, current_user)
	grade: Grade | None = db.query(Grade).filter(Grade.id == grade_id).first()
	if not grade:
		raise HTTPException(404, "Grade not found")
	g: Group | None = db.query(Group).filter(
		Group.id == grade.group_id, Group.teacher_id == current_user.id
	).first()
	if not g:
		raise HTTPException(403, "Not your group")
	grade.value = body.value
	grade.comment = body.comment
	grade.date = body.date
	db.commit()
	db.refresh(grade)
	return GradeOut(
		id = grade.id,
		value = grade.value,
		comment = grade.comment,
		date = grade.date,
		student_name = f"{grade.student.first_name} {grade.student.last_name}",
		teacher_name = f"{current_user.first_name} {current_user.last_name}",
	)

@app.delete("/teacher/grades/{grade_id}", response_model = dict[str, bool])
def delete_grade(
	grade_id: int,
	current_user: User = Depends(get_current_user),
	db: Session = Depends(get_db),
) -> dict[str, bool]:
	check_teacher(db, current_user)
	grade: Grade | None = db.query(Grade).filter(Grade.id == grade_id).first()
	if not grade:
		raise HTTPException(404, "Grade not found")
	g: Group | None = db.query(Group).filter(
		Group.id == grade.group_id, Group.teacher_id == current_user.id
	).first()
	if not g:
		raise HTTPException(403, "Not your group")
	db.delete(grade)
	db.commit()
	return {"ok": True}
