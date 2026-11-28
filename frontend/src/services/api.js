import { BACKEND_URL } from "../config";

const API_BASE = import.meta.env.VITE_API_BASE ||
  `${BACKEND_URL}/api`;

function getCSRFToken() {
  const cookie = document.cookie
    .split(";")
    .map(item => item.trim())
    .find(item => item.startsWith("csrftoken="));

  return cookie
    ? decodeURIComponent(cookie.substring(10))
    : "";
}

export async function apiRequest(endpoint, options = {}) {

  const method = (options.method || "GET").toUpperCase();

  const headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    ...options.headers
  };

  if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
    headers["X-CSRFToken"] = getCSRFToken();
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    method,
    headers,
    credentials: "include"
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {

    const error = new Error(
      data?.error ||
      data?.detail ||
      `Request failed: ${response.status}`
    );

    error.status = response.status;

    throw error;
  }

  return data;
}


// Authentication

export const initializeCSRF = () =>
  apiRequest("/auth/csrf/");


export async function loginUser(username, password) {

  await initializeCSRF();

  return apiRequest("/auth/login/", {
    method: "POST",
    body: JSON.stringify({
      username,
      password
    })
  });
}


export async function logoutUser() {

  await initializeCSRF();

  return apiRequest("/auth/logout/", {
    method: "POST"
  });
}


// User and Dashboard

export const getCurrentUser = () =>
  apiRequest("/me/");

export const getDashboard = () =>
  apiRequest("/dashboard/");


// Hostel

export const getStudents = () =>
  apiRequest("/students/");

export const getRooms = () =>
  apiRequest("/rooms/");

export const getAllocations = () =>
  apiRequest("/allocations/");


// Mess

export const getMenus = () =>
  apiRequest("/menus/");

export const getMeals = () =>
  apiRequest("/meals/");

export const getFeedback = () =>
  apiRequest("/feedback/");


// Security

export const getVisitors = () =>
  apiRequest("/visitors/");

export const getIncidents = () =>
  apiRequest("/incidents/");


// Repairs

export const getRepairs = () =>
  apiRequest("/repairs/");


// Notifications

export const getNotifications = () =>
  apiRequest("/notifications/");


// Privacy

export const getPrivacyRequests = () =>
  apiRequest("/privacy-requests/");


// Audit Logs

export const getAuditLogs = () =>
  apiRequest("/audit-logs/");