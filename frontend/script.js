const API = "http://127.0.0.1:8000";
let currentUser = null;

async function register() {
  const name = document.getElementById("registerName").value;
  const email = document.getElementById("registerEmail").value;
  const password = document.getElementById("registerPassword").value;

  const response = await fetch(`${API}/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password })
  });

  const data = await response.json();
  document.getElementById("authMessage").innerText =
    response.ok ? "Registered successfully. Now login." : data.detail;
}

async function login() {
  const email = document.getElementById("loginEmail").value;
  const password = document.getElementById("loginPassword").value;

  const response = await fetch(`${API}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });

  const data = await response.json();

  if (!response.ok) {
    document.getElementById("authMessage").innerText = data.detail;
    return;
  }

  currentUser = data.user;
  document.getElementById("authCard").classList.add("hidden");
  document.getElementById("dashboardCard").classList.remove("hidden");
  document.getElementById("welcomeText").innerText = `Welcome, ${currentUser.name}`;

  loadDashboard();
  loadApplications();
}

async function loadDashboard() {
  const response = await fetch(`${API}/dashboard?user_id=${currentUser.id}`);
  const data = await response.json();

  document.getElementById("totalCount").innerText = data.total_applications;
  document.getElementById("appliedCount").innerText = data.Applied;
  document.getElementById("testCount").innerText = data.Test;
  document.getElementById("interviewCount").innerText = data.Interview;
  document.getElementById("offerCount").innerText = data.Offer;
  document.getElementById("rejectedCount").innerText = data.Rejected;
}

async function loadApplications() {
  const response = await fetch(`${API}/applications?user_id=${currentUser.id}`);
  const data = await response.json();
  const search = document.getElementById("searchBox").value.toLowerCase();

  const list = document.getElementById("applicationsList");
  list.innerHTML = "";

  data.applications
    .filter(app => app.company.toLowerCase().includes(search))
    .forEach(app => {
      list.innerHTML += `
        <div class="application">
          <strong>${app.company}</strong> - ${app.role}<br>
          Date: ${app.applied_date} | Status: <strong>${app.status}</strong><br>
          Notes: ${app.notes || "-"}<br><br>
          <button onclick="updateStatus(${app.id})">Mark Interview</button>
          <button onclick="deleteApplication(${app.id})">Delete</button>
        </div>
      `;
    });
}

async function addApplication() {
  const application = {
    user_id: currentUser.id,
    company: document.getElementById("company").value,
    role: document.getElementById("role").value,
    applied_date: document.getElementById("appliedDate").value,
    status: document.getElementById("status").value,
    notes: document.getElementById("notes").value
  };

  await fetch(`${API}/applications`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(application)
  });

  loadDashboard();
  loadApplications();
}

async function updateStatus(id) {
  await fetch(`${API}/applications/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: "Interview", notes: "Interview scheduled" })
  });

  loadDashboard();
  loadApplications();
}

async function deleteApplication(id) {
  if (!confirm("Delete this application?")) return;

  await fetch(`${API}/applications/${id}`, { method: "DELETE" });

  loadDashboard();
  loadApplications();
}

function logout() {
  currentUser = null;
  document.getElementById("dashboardCard").classList.add("hidden");
  document.getElementById("authCard").classList.remove("hidden");
}