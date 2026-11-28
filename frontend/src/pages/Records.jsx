import { BACKEND_URL } from "../config";

import { useEffect, useState } from "react";
import { apiRequest } from "../services/api";

const configurations = {
  notifications: {
    title: "Notifications",
    endpoint: "/notifications/"
  },

  privacy: {
    title: "Personal Data Rights",
    endpoint: "/privacy-requests/"
  },

  audit: {
    title: "Audit Logs",
    endpoint: "/audit-logs/"
  }
};

export default function Records({ type }) {
  const config = configurations[type];

  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [page, setPage] = useState(1);
  const [hasNext, setHasNext] = useState(false);

  async function loadRecords() {
    setLoading(true);
    setError("");

    try {
      const data = await apiRequest(
        `${config.endpoint}?page=${page}`
      );

      setRecords(data.results || data);
      setHasNext(Boolean(data.next));

    } catch (err) {
      setError(
        err.status === 403
          ? "Access denied."
          : "Unable to load records."
      );

    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadRecords();
  }, [type, page]);

  async function markRead(id) {
    try {
      await apiRequest(
        `/notifications/${id}/read/`,
        { method: "POST" }
      );

      await loadRecords();

    } catch {
      setError("Unable to update notification.");
    }
  }

  async function markAllRead() {
    try {
      await apiRequest(
        "/notifications/read-all/",
        { method: "POST" }
      );

      await loadRecords();

    } catch {
      setError("Unable to update notifications.");
    }
  }

  function formatLabel(label) {
    return label
      .replace(/_/g, " ")
      .replace(/\b\w/g, char => char.toUpperCase());
  }

  function formatValue(value) {
    if (value === null || value === "") return "-";
    if (value === true) return "Yes";
    if (value === false) return "No";
    return String(value);
  }

  const columns = records.length
    ? Object.keys(records[0])
    : [];

  return (
    <main className="department-page">

      <section className="dashboard-header">
        <h1>{config.title}</h1>
        <p>Hostel and Campus Facility Management System</p>
      </section>

      <div className="table-header">

        <h2>{config.title}</h2>

        {type === "notifications" && (
          <button
            className="primary-button"
            onClick={markAllRead}
            disabled={loading}
          >
            Mark All as Read
          </button>
        )}

        {type === "privacy" && (
          <a
            className="primary-button"
            href={`${BACKEND_URL}/privacy/rights/`}
          >
            Submit Privacy Request
          </a>
        )}

      </div>

      {loading && <p>Loading records...</p>}

      {error && (
        <p className="error-message">{error}</p>
      )}

      {!loading && !error && (
        <>
          {records.length === 0 ? (
            <p>No records available.</p>
          ) : (
            <div className="table-container">

              <table className="data-table">

                <thead>
                  <tr>

                    {columns.map(column => (
                      <th key={column}>
                        {formatLabel(column)}
                      </th>
                    ))}

                    {type === "notifications" && (
                      <th>Action</th>
                    )}

                  </tr>
                </thead>

                <tbody>

                  {records.map(record => (
                    <tr key={record.id}>

                      {columns.map(column => (
                        <td key={column}>
                          {formatValue(record[column])}
                        </td>
                      ))}

                      {type === "notifications" && (
                        <td>

                          {record.is_read ? (
                            <span>Read</span>
                          ) : (
                            <button
                              onClick={() =>
                                markRead(record.id)
                              }
                            >
                              Mark as Read
                            </button>
                          )}

                        </td>
                      )}

                    </tr>
                  ))}

                </tbody>

              </table>

            </div>
          )}

          <div className="pagination">

            <button
              disabled={page === 1}
              onClick={() => setPage(page - 1)}
            >
              Previous
            </button>

            <span>Page {page}</span>

            <button
              disabled={!hasNext}
              onClick={() => setPage(page + 1)}
            >
              Next
            </button>

          </div>
        </>
      )}

    </main>
  );
}