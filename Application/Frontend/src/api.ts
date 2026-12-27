export interface UserRegister {
  username: string;
  email: string;
  password: string;
  role: string;
  first_name: string;
  last_name: string;
}

export interface UserLogin {
  username: string;
  password: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export interface UserOut {
  id: number;
  username: string;
  email: string;
  role: string;
  first_name: string;
  last_name: string;
}

export interface GroupCreate {
  name: string;
  subject: string;
  teacher_username: string;
}

export interface GroupOut {
  id: number;
  name: string;
  subject: string;
  teacher: string;
}

export interface GradeCreate {
  value: number;
  comment: string | null;
  date: string;
  student_id: number;
  group_id: number;
}

export interface GradeOut {
  id: number;
  value: number;
  comment: string | null;
  date: string;
  student_name: string;
  teacher_name: string;
  group_name?: string;
  subject?: string;
}

export interface StudentGroupOut {
  id: number;
  name: string;
  subject: string;
  teacher: string;
}

export interface StudentItem {
  id: number;
  name: string;
  username: string;
}

export interface AddStudentBody {
  student_id: number;
}

export interface ApiError {
  detail?: string;
}

const API = "/api";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const headersInit: Record<string, string> = { "Content-Type": "application/json" };
  const origHeaders = options?.headers;
  if (origHeaders instanceof Headers) {
    origHeaders.forEach((v, k) => { headersInit[k] = v; });
  } else if (typeof origHeaders === "object") {
    Object.assign(headersInit, origHeaders);
  }
  const token = localStorage.getItem("token");
  if (token) {
    headersInit["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(API + path, { ...options, headers: headersInit });
  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    const err = data as ApiError;
    throw new Error(err.detail || "Request failed");
  }
  return data as T;
}

export const api = {
  auth: {
    register: (data: UserRegister) =>
      apiFetch<UserOut>("/auth/register", { method: "POST", body: JSON.stringify(data) }),
    login: (data: UserLogin) =>
      apiFetch<Token>("/auth/login", { method: "POST", body: JSON.stringify(data) }),
    me: () => apiFetch<UserOut>("/auth/me"),
  },
  groups: {
    list: () => apiFetch<GroupOut[]>("/groups"),
    byId: (id: number) => apiFetch<{ id: number; name: string; subject: string; teacher: string; students: StudentItem[] }>(`/groups/${id}`),
    students: (id: number) => apiFetch<StudentItem[]>(`/groups/${id}/students`),
    addStudent: (gid: number, data: AddStudentBody) =>
      apiFetch<{ ok: boolean }>(`/groups/${gid}/students`, { method: "POST", body: JSON.stringify(data) }),
    create: (data: GroupCreate) =>
      apiFetch<GroupOut>("/groups", { method: "POST", body: JSON.stringify(data) }),
  },
  students: {
    list: () => apiFetch<StudentItem[]>("/students"),
  },
  student: {
    groups: () => apiFetch<StudentGroupOut[]>("/students/groups"),
    grades: () => apiFetch<GradeOut[]>("/students/grades"),
  },
  teacher: {
    groups: () => apiFetch<GroupOut[]>("/teacher/groups"),
    grades: (gid: number) => apiFetch<GradeOut[]>(`/teacher/groups/${gid}/grades`),
    addGrade: (gid: number, data: GradeCreate) =>
      apiFetch<GradeOut>(`/teacher/groups/${gid}/grades`, { method: "POST", body: JSON.stringify(data) }),
    updateGrade: (gid: number, data: GradeCreate) =>
      apiFetch<GradeOut>(`/teacher/grades/${gid}`, { method: "PUT", body: JSON.stringify(data) }),
    deleteGrade: (gid: number) =>
      apiFetch<{ ok: boolean }>(`/teacher/grades/${gid}`, { method: "DELETE" }),
  },
};
