import { BACKEND_URL } from "../config";

import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Sidebar() {

  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [loggingOut, setLoggingOut] = useState(false);

  if (!user) {
    return null;
  }

  const modules = [
    {
      name: "Hostel",
      path: "/hostel",
      icon: "🏠",
      department: "Hostel",
      student: true
    },
    {
      name: "Mess & Dining",
      path: "/mess",
      icon: "🍽️",
      department: "Mess",
      student: true
    },
    {
      name: "Security",
      path: "/security",
      icon: "🛡️",
      department: "Security",
      student: false
    },
    {
      name: "Repairs",
      path: "/repairs",
      icon: "🔧",
      department: "Repairs",
      student: true
    }
  ];

  const visibleModules = modules.filter(module => {

    if (user.role === "Admin") {
      return true;
    }

    if (user.role === "Staff") {
      return user.department === module.department;
    }

    if (user.role === "Student") {
      return module.student;
    }

    return false;
  });

  async function handleLogout() {

    setLoggingOut(true);

    try {

      await logout();

      navigate("/login", { replace: true });

    } catch {

      alert("Unable to logout. Please try again.");

    } finally {

      setLoggingOut(false);

    }
  }

  return (
    <aside className="hfms-sidebar">

      <div className="sidebar-profile">

        <div className="sidebar-avatar">
          {user.username.charAt(0).toUpperCase()}
        </div>

        <h3>{user.username}</h3>

        <span>{user.role}</span>

        {user.department && (
          <p>{user.department} Department</p>
        )}

      </div>

      <div className="sidebar-heading">
        MAIN MENU
      </div>

      <nav className="sidebar-menu">

        <NavLink to="/dashboard">
          📊 Dashboard
        </NavLink>

        {visibleModules.map(module => (

          <NavLink
            key={module.path}
            to={module.path}
          >
            {module.icon} {module.name}
          </NavLink>

        ))}

        <div className="sidebar-heading">
          ACCOUNT
        </div>

        <NavLink to="/notifications">
          🔔 Notifications
        </NavLink>

        <NavLink to="/privacy-requests">
          🔐 Personal Data Rights
        </NavLink>

        <a href={`${BACKEND_URL}/profile/`}>
          👤 My Profile
        </a>

        <a href={`${BACKEND_URL}/settings/`}>
          ⚙️ Settings
        </a>

        {user.role === "Admin" && (

          <>

            <div className="sidebar-heading">
              ADMINISTRATION
            </div>

            <NavLink to="/audit-logs">
              📋 Audit Logs
            </NavLink>

            <a href={`${BACKEND_URL}/create-account/`}>
              ➕ Create Account
            </a>

            <a href={`${BACKEND_URL}/manage-staff-departments/`}>
              👥 Manage Staff
            </a>

            <a href={`${BACKEND_URL}/privacy/manage/`}>
              🔒 Privacy Requests
            </a>

          </>

        )}

      </nav>

      <button
        className="sidebar-logout"
        onClick={handleLogout}
        disabled={loggingOut}
      >
        {loggingOut ? "Logging Out..." : "🚪 Logout"}
      </button>

    </aside>
  );
}