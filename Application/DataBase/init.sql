CREATE TABLE IF NOT EXISTS "Users" (
    "Id"              SERIAL PRIMARY KEY,
    "Username"        VARCHAR(100) NOT NULL UNIQUE,
    "Email"           VARCHAR(200) NOT NULL UNIQUE,
    "HashedPassword"  TEXT         NOT NULL,
    "Role"            VARCHAR(20)  NOT NULL CHECK ("Role" IN ('teacher', 'student')),
    "FirstName"       VARCHAR(100) NOT NULL,
    "LastName"        VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS "Subjects" (
    "Id"   SERIAL PRIMARY KEY,
    "Name" VARCHAR(200) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS "Groups" (
    "Id"         SERIAL PRIMARY KEY,
    "Name"       VARCHAR(100) NOT NULL,
    "SubjectId"  INTEGER NOT NULL REFERENCES "Subjects"("Id"),
    "TeacherId"  INTEGER NOT NULL REFERENCES "Users"("Id")
);

CREATE TABLE IF NOT EXISTS "StudentGroups" (
    "StudentId" INTEGER NOT NULL REFERENCES "Users"("Id"),
    "GroupId"   INTEGER NOT NULL REFERENCES "Groups"("Id"),
    PRIMARY KEY ("StudentId", "GroupId")
);

CREATE TABLE IF NOT EXISTS "Grades" (
    "Id"         SERIAL PRIMARY KEY,
    "Value"      FLOAT  NOT NULL,
    "Comment"    TEXT,
    "Date"       VARCHAR(20) NOT NULL,
    "StudentId"  INTEGER NOT NULL REFERENCES "Users"("Id"),
    "GroupId"    INTEGER NOT NULL REFERENCES "Groups"("Id"),
    "TeacherId"  INTEGER NOT NULL REFERENCES "Users"("Id")
);

CREATE INDEX IF NOT EXISTS "IdxUsersUsername" ON "Users"("Username");
CREATE INDEX IF NOT EXISTS "IdxUsersEmail"    ON "Users"("Email");
CREATE INDEX IF NOT EXISTS "IdxSubjectsName"  ON "Subjects"("Name");
CREATE INDEX IF NOT EXISTS "IdxGroupsSubject" ON "Groups"("SubjectId");
CREATE INDEX IF NOT EXISTS "IdxGroupsTeacher" ON "Groups"("TeacherId");
CREATE INDEX IF NOT EXISTS "IdxGradesStudent" ON "Grades"("StudentId");
CREATE INDEX IF NOT EXISTS "IdxGradesGroup"   ON "Grades"("GroupId");
CREATE INDEX IF NOT EXISTS "IdxGradesTeacher" ON "Grades"("TeacherId");
