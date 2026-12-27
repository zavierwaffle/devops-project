from __future__ import annotations

from typing import Optional

from pydantic import BaseModel

class UserRegister(BaseModel):
	username: str
	email: str
	password: str
	role: str
	first_name: str
	last_name: str

class UserLogin(BaseModel):
	username: str
	password: str

class Token(BaseModel):
	access_token: str
	token_type: str

class UserOut(BaseModel):
	id: int
	username: str
	email: str
	role: str
	first_name: str
	last_name: str

	model_config = {"from_attributes": True}

class GroupCreate(BaseModel):
	name: str
	subject: str
	teacher_username: str

class GroupOut(BaseModel):
	id: int
	name: str
	subject: str
	teacher: str

	model_config = {"from_attributes": True}

class GradeCreate(BaseModel):
	value: float
	comment: Optional[str] = None
	date: str
	student_id: int
	group_id: int

class GradeOut(BaseModel):
	id: int
	value: float
	comment: Optional[str]
	date: str
	student_name: str
	teacher_name: str

	model_config = {"from_attributes": True}

class StudentGroupOut(BaseModel):
	id: int
	name: str
	subject: str
	teacher: str

	model_config = {"from_attributes": True}

class AddStudentBody(BaseModel):
	student_id: int
