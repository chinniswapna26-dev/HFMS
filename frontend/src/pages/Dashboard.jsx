import { BACKEND_URL } from "../config";

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getDashboard, getAuditLogs } from "../services/api";

export default function Dashboard() {

  const { user } = useAuth();

  const [data, setData] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [auditLogs, setAuditLogs] = useState([]);
  const [auditLoading, setAuditLoading] = useState(true);
  const [auditError, setAuditError] = useState("");

  useEffect(() => {

    getDashboard()
      .then(setData)
      .catch(() => {
        setError("Unable to load dashboard data.");
      })
      .finally(() => setLoading(false));

  }, []);

  useEffect(() => {

    let active = true;

    setAuditLogs([]);
    setAuditError("");

    if (user?.role !== "Admin") {
      setAuditLoading(false);
      return;
    }

    setAuditLoading(true);

    getAuditLogs()
      .then(response => {

        const records = Array.isArray(response)
          ? response
          : response.results || [];

        if (active) {
          setAuditLogs(records.slice(0, 5));
        }

      })
      .catch(() => {

        if (active) {
          setAuditError("Unable to load recent audit activity.");
        }

      })
      .finally(() => {

        if (active) {
          setAuditLoading(false);
        }

      });

    return () => {
      active = false;
    };

  }, [user?.id, user?.role]);

  const modules = [
    {
      name: "Hostel Management",
      description: "Students, rooms and allocations",
      path: "/hostel",
      department: "Hostel",
      icon: "🏠",
      student: true
    },
    {
      name: "Mess Management",
      description: "Menus, meals and feedback",
      path: "/mess",
      department: "Mess",
      icon: "🍽️",
      student: true
    },
    {
      name: "Security Management",
      description: "Visitors and security incidents",
      path: "/security",
      department: "Security",
      icon: "🛡️",
      student: false
    },
    {
      name: "Repairs Management",
      description: "Maintenance and complaints",
      path: "/repairs",
      department: "Repairs",
      icon: "🔧",
      student: true
    }
  ];

  const visibleModules = modules.filter(module => {

    if (user?.role === "Admin") return true;

    if (user?.role === "Staff") {
      return user.department === module.department;
    }

    if (user?.role === "Student") {
      return module.student;
    }

    return false;

  });

  const statistics = Object.entries(data).filter(
    ([key, value]) => typeof value === "number"
  );

  function formatLabel(label) {

    return label
      .replace(/_/g, " ")
      .replace(/\b\w/g, char => char.toUpperCase());

  }

  function formatDate(value) {

    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
      return "—";
    }

    return date.toLocaleString("en-IN", {
      timeZone: "Asia/Kolkata",
      dateStyle: "medium",
      timeStyle: "short"
    });

  }

  return (
    <main className="dashboard">

      <section className="dashboard-header">

        <h1>Welcome, {user?.username}</h1>

        <p>
          {user?.role}
          {user?.department
            ? ` | ${user.department} Department`
            : ""}
        </p>

        <p>
          Hostel and Campus Facility Management System
        </p>

      </section>

      <h2>Dashboard Overview</h2>

      {loading && <p>Loading dashboard...</p>}

      {error && (
        <p className="error-message">{error}</p>
      )}

      <div className="kpi-grid">

        {statistics.map(([key, value]) => (

          <div className="kpi-card" key={key}>

            <h3>{formatLabel(key)}</h3>

            <strong>{value}</strong>

          </div>

        ))}

      </div>

      <h2>Department Modules</h2>

      <div className="module-grid">

        {visibleModules.map(module => (

          <Link
            to={module.path}
            className="module-card"
            key={module.name}
          >

            <span className="module-icon">
              {module.icon}
            </span>

            <h3>{module.name}</h3>

            <p>{module.description}</p>

            <span>Open Module →</span>

          </Link>

        ))}

      </div>

      <h2>Quick Actions</h2>

      <div className="quick-actions">

        <Link to="/notifications">
          Notifications
        </Link>

        <Link to="/privacy-requests">
          Personal Data Rights
        </Link>

        <a href={`${BACKEND_URL}/profile/`}>
          My Profile
        </a>

        <a href={`${BACKEND_URL}/settings/`}>
          Settings
        </a>

        {user?.role === "Admin" && (

          <>

            <Link to="/audit-logs">
              Audit Logs
            </Link>

            <a href={`${BACKEND_URL}/create-account/`}>
              Create Account
            </a>

            <a href={`${BACKEND_URL}/manage-staff-departments/`}>
              Manage Staff
            </a>

          </>

        )}

      </div>

      {user?.role === "Admin" && (

        <section style={{ marginTop: "35px" }}>

          <div className="table-header">

            <h2>Recent Audit Activity</h2>

            <Link
              to="/audit-logs"
              className="primary-button"
            >
              View All Audit Logs
            </Link>

          </div>

          <p>
            Latest five activities recorded in the system.
          </p>

          {auditLoading && (
            <p>Loading recent activities...</p>
          )}

          {auditError && (
            <p className="error-message">
              {auditError}
            </p>
          )}

          {!auditLoading &&
            !auditError &&
            auditLogs.length === 0 && (

              <p>No audit activities recorded yet.</p>

          )}

          {!auditLoading &&
            !auditError &&
            auditLogs.length > 0 && (

              <div className="table-container">

                <table className="data-table">

                  <thead>

                    <tr>
                      <th>Username</th>
                      <th>Action</th>
                      <th>Department</th>
                      <th>Description</th>
                      <th>Date and Time (IST)</th>
                    </tr>

                  </thead>

                  <tbody>

                    {auditLogs.map(log => (

                      <tr key={log.id}>

                        <td>
                          {log.username || "System"}
                        </td>

                        <td>
                          <strong>
                            {log.action}
                          </strong>
                        </td>

                        <td>
                          {log.department}
                        </td>

                        <td>
                          {log.description}
                        </td>

                        <td>
                          {formatDate(log.created_at)}
                        </td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

          )}

        </section>

      )}

    </main>
  );
}