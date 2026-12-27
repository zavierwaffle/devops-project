import { api, UserOut, StudentItem, GradeOut, StudentGroupOut } from "./api.js";

let currentUser: UserOut | null = null;
let currentGroupId: number | null = null;
let currentStudents: StudentItem[] = [];

type AnyEl = HTMLElement | HTMLSelectElement | HTMLInputElement;

function $<T extends AnyEl = HTMLElement>(s: string): T | null {
  return document.querySelector(s) as T | null;
}

function show(id: string): void {
  const sections = document.querySelectorAll("#app > section, #app > div.modal");
  sections.forEach((el) => {
    if ((el as HTMLElement).id === id) {
      (el as HTMLElement).style.display = "";
    } else if (el.classList.contains("modal")) {
      (el as HTMLElement).style.display = "none";
    } else {
      (el as HTMLElement).style.display = "none";
    }
  });
}

function toast(msg: string, type: "success" | "error" = "success"): void {
  const t = $("#toast");
  if (!t) return;
  t.textContent = msg;
  t.className = `toast ${type} show`;
  setTimeout(() => t.classList.remove("show"), 3000);
}

function esc(s: string): string {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}

async function login(username: string, password: string): Promise<void> {
  try {
    const data = await api.auth.login({ username, password });
    localStorage.setItem("token", data.access_token);
    await refreshUser();
    toast("Вход выполнен");
  } catch (e) {
    toast(e instanceof Error ? e.message : "Ошибка", "error");
  }
}

async function register(data: {
  username: string;
  email: string;
  password: string;
  role: string;
  first_name: string;
  last_name: string;
}): Promise<void> {
  try {
    await api.auth.register(data);
    toast("Регистрация успешна — войдите");
    switchView("login");
  } catch (e) {
    toast(e instanceof Error ? e.message : "Ошибка", "error");
  }
}

async function refreshUser(): Promise<void> {
  try {
    currentUser = await api.auth.me();
    const loginBtn = $("#btn-login");
    const regBtn = $("#btn-register");
    const navUser = $("#nav-user");
    const navLinks = $("#nav-links");
    const greeting = $("#user-greeting");

    if (loginBtn) loginBtn.style.display = "none";
    if (regBtn) regBtn.style.display = "none";
    if (navUser) navUser.style.display = "";
    if (navLinks) navLinks.style.display = "none";
    if (greeting) greeting.textContent = `${currentUser.first_name} ${currentUser.last_name}`;
    navigate();
  } catch {
    logout();
  }
}

function logout(): void {
  currentUser = null;
  localStorage.removeItem("token");
  const navUser = $("#nav-user");
  const navLinks = $("#nav-links");
  if (navUser) navUser.style.display = "none";
  if (navLinks) navLinks.style.display = "";
  switchView("home");
}

function switchView(name: string): void {
  show("home-section");
  ["login-section", "register-section", "student-section", "teacher-section"].forEach((id) => {
    const el = $(`#${id}`);
    if (el) el.style.display = "none";
  });
  const modalNewGroup = $("#modal-new-group");
  const modalGrade = $("#modal-grade");
  if (modalNewGroup) modalNewGroup.style.display = "none";
  if (modalGrade) modalGrade.style.display = "none";

  switch (name) {
    case "login":
      show("login-section");
      break;
    case "register":
      show("register-section");
      break;
    case "student":
      show("student-section");
      loadStudentData();
      break;
    case "teacher":
      show("teacher-section");
      loadTeacherGroups();
      break;
    default:
      show("home-section");
  }
}

function navigate(): void {
  if (!currentUser) return switchView("home");
  switchView(currentUser.role === "teacher" ? "teacher" : "student");
}

async function loadStudentData(): Promise<void> {
  try {
    const groups = await api.student.groups();
    const grades = await api.student.grades();
    renderStudentGroups(groups);
    renderStudentGrades(grades);
  } catch (e) {
    toast(e instanceof Error ? e.message : "Ошибка", "error");
  }
}

function renderStudentGroups(groups: StudentGroupOut[]): void {
  const container = $("#student-groups-list");
  if (!container) return;
  if (!groups.length) {
    container.innerHTML = "<p>Вы не записаны ни в одну группу.</p>";
    return;
  }
  container.innerHTML = groups.map((g) =>
    `<div class="group-card" data-gid="${g.id}">
      <div class="info">
        <h3>${esc(g.name)}</h3>
        <p>${esc(g.subject)} — ${esc(g.teacher)}</p>
      </div>
      <span class="arrow">&rsaquo;</span>
    </div>`
  ).join("");
}

function renderStudentGrades(grades: GradeOut[]): void {
  const tbody = $("#grades-table-student tbody");
  const noGrades = $("#student-no-grades");
  if (!tbody) return;
  if (!grades.length) {
    tbody.innerHTML = "";
    if (noGrades) noGrades.style.display = "";
    return;
  }
  if (noGrades) noGrades.style.display = "none";
  tbody.innerHTML = grades.map((g) =>
    `<tr>
      <td>${esc(g.subject ?? "")}</td>
      <td>${esc(g.group_name ?? "")}</td>
      <td><strong>${g.value}</strong></td>
      <td>${esc(g.comment ?? "—")}</td>
      <td>${esc(g.date)}</td>
      <td>${esc(g.teacher_name)}</td>
    </tr>`
  ).join("");
}

async function loadTeacherGroups(): Promise<void> {
  try {
    const groups = await api.teacher.groups();
    renderTeacherGroups(groups);
    const detail = $("#group-detail");
    if (detail) detail.style.display = "none";
  } catch (e) {
    toast(e instanceof Error ? e.message : "Ошибка", "error");
  }
}

function renderTeacherGroups(groups: StudentGroupOut[]): void {
  const container = $("#groups-list");
  if (!container) return;
  if (!groups.length) {
    container.innerHTML = "<p>У вас нет групп. Создайте первую!</p>";
    return;
  }
  container.innerHTML = groups.map((g) =>
    `<div class="group-card" data-gid="${g.id}">
      <div class="info">
        <h3>${esc(g.name)}</h3>
        <p>${esc(g.subject)}</p>
      </div>
      <span class="arrow">&rsaquo;</span>
    </div>`
  ).join("");
}

async function openGroup(groupId: number): Promise<void> {
  currentGroupId = groupId;
  try {
    const group = await api.groups.byId(groupId);
    currentStudents = await api.groups.students(groupId);

    const detail = $("#group-detail");
    const groupsList = $("#groups-list");
    const title = $("#group-detail-title");
    if (detail) detail.style.display = "";
    if (groupsList) groupsList.style.display = "none";
    if (title) title.textContent = `${group.name} (${esc(group.subject)})`;

    // Populate student dropdown
    const allStudents = await api.students.list();
    const sel = $("#add-student-select") as HTMLSelectElement;
    if (sel) {
      const existingIds = new Set(currentStudents.map((s) => s.id));
      const available = allStudents.filter((s) => !existingIds.has(s.id));
      sel.innerHTML = available
        .map((s) => `<option value="${s.id}">${esc(s.name)}</option>`)
        .join("");
      if (!sel.options.length) {
        sel.innerHTML = "<option>— все добавлены —</option>";
      }
    }

    const stBody = $("#students-table tbody");
    if (stBody) {
      stBody.innerHTML = currentStudents.length
        ? currentStudents
          .map((s, i) => `<tr><td>${i + 1}</td><td>${esc(s.name)}</td><td>${esc(s.username)}</td></tr>`)
          .join("")
        : "<tr><td colspan='3'>Нет студентов</td></tr>";
    }

    loadTeacherGrades(groupId);
  } catch (e) {
    toast(e instanceof Error ? e.message : "Ошибка", "error");
  }
}

async function loadTeacherGrades(groupId: number): Promise<void> {
  try {
    const grades = await api.teacher.grades(groupId);
    const tbody = $("#grades-table-teacher tbody");
    if (!tbody) return;
    if (!grades.length) {
      tbody.innerHTML = "<tr><td colspan='5'>Оценок пока нет</td></tr>";
      return;
    }
    tbody.innerHTML = grades.map((g) =>
      `<tr data-gid="${g.id}">
        <td>${esc(g.student_name)}</td>
        <td><strong>${g.value}</strong></td>
        <td>${esc(g.comment ?? "—")}</td>
        <td>${esc(g.date)}</td>
        <td>
          <button class="btn btn-danger btn-sm btn-del-grade">Удалить</button>
        </td>
      </tr>`
    ).join("");

    tbody.querySelectorAll(".btn-del-grade").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const row = btn.closest("tr");
        if (!row) return;
        const gid = (row as HTMLElement).dataset.gid;
        if (!gid) return;
        try {
          await api.teacher.deleteGrade(Number(gid));
          toast("Оценка удалена");
          if (currentGroupId) loadTeacherGrades(currentGroupId);
        } catch (e) {
          toast(e instanceof Error ? e.message : "Ошибка", "error");
        }
      });
    });
  } catch (e) {
    toast(e instanceof Error ? e.message : "Ошибка", "error");
  }
}

function openNewGroupModal(): void {
  const modal = $("#modal-new-group");
  const teacherInput = $("#ng-teacher") as HTMLInputElement | null;
  if (modal) modal.style.display = "";
  if (teacherInput && currentUser) teacherInput.value = currentUser.username;
}

function openGradeModal(): void {
  const sel = $("#grade-student");
  const modal = $("#modal-grade");
  if (!sel || !modal || currentGroupId === null) return;
  sel.innerHTML = currentStudents
    .map((s) => `<option value="${s.id}">${esc(s.name)}</option>`)
    .join("");
  const gidInput = $("#grade-group-id") as HTMLInputElement;
  const dateInput = $("#grade-date") as HTMLInputElement;
  if (gidInput) gidInput.value = String(currentGroupId);
  if (dateInput) dateInput.value = new Date().toISOString().split("T")[0];
  modal.style.display = "";
}

document.addEventListener("DOMContentLoaded", () => {
  const btnLogin = $("#btn-login");
  const btnRegister = $("#btn-register");
  const btnLogout = $("#btn-logout");
  const loginForm = $("#login-form") as HTMLFormElement;
  const registerForm = $("#register-form") as HTMLFormElement;
  const groupsList = $("#groups-list");
  const btnNewGroup = $("#btn-new-group");
  const btnCloseModal = $("#btn-close-modal");
  const btnCloseGradeModal = $("#btn-close-grade-modal");
  const btnBackGroup = $("#btn-back-group");
  const btnAddStudent = $("#btn-add-student");
  const btnAddGrade = $("#btn-add-grade");
  const formNewGroup = $("#form-new-group") as HTMLFormElement;
  const formGrade = $("#form-grade") as HTMLFormElement;

  if (btnLogin) btnLogin.addEventListener("click", () => switchView("login"));
  if (btnRegister) btnRegister.addEventListener("click", () => switchView("register"));
  if (btnLogout) btnLogout.addEventListener("click", logout);

  if (loginForm) {
    loginForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const usernameInput = $("#login-username") as HTMLInputElement;
      const passwordInput = $("#login-password") as HTMLInputElement;
      if (usernameInput && passwordInput) login(usernameInput.value, passwordInput.value);
    });
  }

  if (registerForm) {
    registerForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const u = $("#reg-username") as HTMLInputElement;
      const em = $("#reg-email") as HTMLInputElement;
      const p = $("#reg-password") as HTMLInputElement;
      const r = $("#reg-role") as HTMLSelectElement;
      const fn = $("#reg-firstname") as HTMLInputElement;
      const ln = $("#reg-lastname") as HTMLInputElement;
      if (u && em && p && r && fn && ln) {
        register({
          username: u.value,
          email: em.value,
          password: p.value,
          role: r.value,
          first_name: fn.value,
          last_name: ln.value,
        });
      }
    });
  }

  if (groupsList) {
    groupsList.addEventListener("click", (e) => {
      const card = (e.target as HTMLElement).closest(".group-card") as HTMLElement | null;
      if (!card) return;
      const gid = card.dataset.gid;
      if (gid) openGroup(Number(gid));
    });
  }

  if (btnNewGroup) btnNewGroup.addEventListener("click", openNewGroupModal);

  if (btnCloseModal) {
    btnCloseModal.addEventListener("click", () => {
      const modal = $("#modal-new-group");
      if (modal) modal.style.display = "none";
    });
  }
  if (btnCloseGradeModal) {
    btnCloseGradeModal.addEventListener("click", () => {
      const modal = $("#modal-grade");
      if (modal) modal.style.display = "none";
    });
  }
  if (btnBackGroup) {
    btnBackGroup.addEventListener("click", () => {
      const detail = $("#group-detail");
      const gl = $("#groups-list");
      if (detail) detail.style.display = "none";
      if (gl) gl.style.display = "";
      currentGroupId = null;
    });
  }
  if (btnAddStudent) {
    btnAddStudent.addEventListener("click", async () => {
      const sel = $("#add-student-select") as HTMLSelectElement;
      if (!sel || currentGroupId === null) return;
      const studentId = parseInt(sel.value);
      if (!studentId) return;
      try {
        await api.groups.addStudent(currentGroupId, { student_id: studentId });
        toast("Студент добавлен");
        openGroup(currentGroupId);
      } catch (e) {
        toast(e instanceof Error ? e.message : "Ошибка", "error");
      }
    });
  }
  if (btnAddGrade) btnAddGrade.addEventListener("click", openGradeModal);

  if (formNewGroup) {
    formNewGroup.addEventListener("submit", async (e) => {
      e.preventDefault();
      const nameEl = $("#ng-name") as HTMLInputElement;
      const subjEl = $("#ng-subject") as HTMLInputElement;
      const teacherEl = $("#ng-teacher") as HTMLInputElement;
      try {
        await api.groups.create({
          name: nameEl?.value ?? "",
          subject: subjEl?.value ?? "",
          teacher_username: teacherEl?.value ?? "",
        });
        toast("Группа создана");
        const modal = $("#modal-new-group");
        if (modal) modal.style.display = "none";
        if (nameEl) nameEl.value = "";
        if (subjEl) subjEl.value = "";
        loadTeacherGroups();
      } catch (err) {
        toast(err instanceof Error ? err.message : "Ошибка", "error");
      }
    });
  }

  if (formGrade) {
    formGrade.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (currentGroupId === null) return;
      const gidInput = $("#grade-group-id") as HTMLInputElement;
      const gid = parseInt(gidInput?.value ?? "0");
      if (!gid) return;
      const studentEl = $("#grade-student") as HTMLSelectElement;
      const valueEl = $("#grade-value") as HTMLInputElement;
      const commentEl = $("#grade-comment") as HTMLInputElement;
      const dateEl = $("#grade-date") as HTMLInputElement;
      try {
        await api.teacher.addGrade(gid, {
          student_id: parseInt(studentEl?.value ?? "0"),
          value: parseFloat(valueEl?.value ?? "0"),
          comment: commentEl?.value || null,
          date: dateEl?.value ?? "",
          group_id: gid,
        });
        toast("Оценка добавлена");
        const modal = $("#modal-grade");
        if (modal) modal.style.display = "none";
        loadTeacherGrades(gid);
      } catch (err) {
        toast(err instanceof Error ? err.message : "Ошибка", "error");
      }
    });
  }

  // Init
  switchView("home");
  refreshUser();
});
