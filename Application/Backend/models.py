from __future__ import annotations

from typing import List, Optional

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from database import Base

class Association(Base):
	"""Many-to-many: students ↔ groups."""

	__tablename__ = "StudentGroups"

	student_id: Mapped[int] = mapped_column("StudentId", ForeignKey("Users.Id"), primary_key = True)
	group_id: Mapped[int] = mapped_column("GroupId", ForeignKey("Groups.Id"), primary_key = True)

class User(Base):
	__tablename__ = "Users"

	id: Mapped[int] = mapped_column("Id", primary_key = True, index = True)
	username: Mapped[str] = mapped_column("Username", String, unique = True, index = True)
	email: Mapped[str] = mapped_column("Email", String, unique = True, index = True)
	hashed_password: Mapped[str] = mapped_column("HashedPassword", String)
	role: Mapped[str] = mapped_column("Role", String)
	first_name: Mapped[str] = mapped_column("FirstName", String)
	last_name: Mapped[str] = mapped_column("LastName", String)

	grades_teacher: Mapped[List[Grade]] = relationship(
		"Grade", back_populates = "teacher", foreign_keys = "[Grade.teacher_id]"
	)
	grades: Mapped[List[Grade]] = relationship(
		"Grade", back_populates = "student", foreign_keys = "[Grade.student_id]"
	)
	groups: Mapped[List[Group]] = relationship(
		"Group", secondary = "StudentGroups", back_populates = "students"
	)
	groups_owned: Mapped[List[Group]] = relationship(
		"Group", back_populates = "teacher"
	)

class Subject(Base):
	__tablename__ = "Subjects"

	id: Mapped[int] = mapped_column("Id", primary_key = True, index = True)
	name: Mapped[str] = mapped_column("Name", String, unique = True)

	groups: Mapped[List[Group]] = relationship("Group", back_populates = "subject")

class Group(Base):
	__tablename__ = "Groups"

	id: Mapped[int] = mapped_column("Id", primary_key = True, index = True)
	name: Mapped[str] = mapped_column("Name", String)
	subject_id: Mapped[int] = mapped_column("SubjectId", ForeignKey("Subjects.Id"))
	teacher_id: Mapped[int] = mapped_column("TeacherId", ForeignKey("Users.Id"))

	subject: Mapped[Subject] = relationship("Subject", back_populates = "groups")
	teacher: Mapped[User] = relationship("User", back_populates = "groups_owned")
	students: Mapped[List[User]] = relationship(
		"User", secondary = "StudentGroups", back_populates = "groups"
	)
	grades: Mapped[List[Grade]] = relationship("Grade", back_populates = "group")

class Grade(Base):
	__tablename__ = "Grades"

	id: Mapped[int] = mapped_column("Id", primary_key = True, index = True)
	value: Mapped[float] = mapped_column("Value", Float)
	comment: Mapped[Optional[str]] = mapped_column("Comment", String, default = None)
	date: Mapped[str] = mapped_column("Date", String)
	student_id: Mapped[int] = mapped_column("StudentId", ForeignKey("Users.Id"))
	group_id: Mapped[int] = mapped_column("GroupId", ForeignKey("Groups.Id"))
	teacher_id: Mapped[int] = mapped_column("TeacherId", ForeignKey("Users.Id"))

	student: Mapped[User] = relationship(
		"User", back_populates = "grades", foreign_keys = "[Grade.student_id]"
	)
	group: Mapped[Group] = relationship("Group", back_populates = "grades")
	teacher: Mapped[User] = relationship(
		"User", foreign_keys = "[Grade.teacher_id]", back_populates = "grades_teacher"
	)
