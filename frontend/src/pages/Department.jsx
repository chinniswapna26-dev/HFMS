import { BACKEND_URL } from "../config";

import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { apiRequest } from "../services/api";

const departments = {
  Hostel: [
    { name: "Students", endpoint: "/students/" },
    { name: "Rooms", endpoint: "/rooms/", staffOnly: true },
    { name: "Allocations", endpoint: "/allocations/" }
  ],

  Mess: [
    { name: "Menus", endpoint: "/menus/" },
    { name: "Meal Records", endpoint: "/meals/" },
    { name: "Feedback", endpoint: "/feedback/" }
  ],

  Security: [
    { name: "Visitors", endpoint: "/visitors/" },
    { name: "Incidents", endpoint: "/incidents/" }
  ],

  Repairs: [
    { name: "Maintenance Requests", endpoint: "/repairs/" }
  ]
};

export default function Department({ department }) {
  const { user } = useAuth();

  const modules = departments[department].filter(
    item => !item.staffOnly || user?.role !== "Student"
  );

  const [selected, setSelected] = useState(modules[0]);
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [hasNext, setHasNext] = useState(false);

  useEffect(() => {
    let active = true;

    setLoading(true);
    setError("");
    setRecords([]);

    apiRequest(`${selected.endpoint}?page=${page}`)
      .then(data => {
        if (!active) return;

        setRecords(data.results || data);
        setHasNext(Boolean(data.next));
      })
      .catch(err => {
        if (!active) return;

        setError(
          err.status === 403
            ? "Access denied."
            : "Unable to load records."
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [selected, page]);

  const filteredRecords = records.filter(record =>
    Object.values(record).some(value =>
      String(value ?? "")
        .toLowerCase()
        .includes(search.toLowerCase())
    )
  );

  const columns = records.length
    ? Object.keys(records[0])
    : [];

  function formatLabel(label) {
    return label
      .replace(/_/g, " ")
      .replace(/\b\w/g, char => char.toUpperCase());
  }

  function formatValue(value) {
    if (value === null || value === "") return "-";
    if (value === true) return "Yes";
    if (value === false) return "No";
    if (typeof value === "object") {
      return JSON.stringify(value);
    }
    return String(value);
  }

  return (
    <main className="department-page">

      <section className="dashboard-header">
        <h1>{department} Management</h1>
        <p>View and manage department records.</p>
      </section>

      <div className="department-tabs">

        {modules.map(module => (
          <button
            key={module.name}
            className={
              selected.name === module.name
                ? "active-tab"
                : ""
            }
            onClick={() => {
              setSelected(module);
              setPage(1);
              setSearch("");
            }}
          >
            {module.name}
          </button>
        ))}

      </div>

      <div className="table-header">

        <h2>{selected.name}</h2>

        <input
          type="search"
          placeholder="Search current page..."
          value={search}
          onChange={event =>
            setSearch(event.target.value)
          }
        />

        <a
          className="primary-button"
          href={
            `${BACKEND_URL}/${department.toLowerCase()}/`
          }
        >
          Manage Records
        </a>

      </div>

      {loading && <p>Loading records...</p>}

      {error && (
        <p className="error-message">{error}</p>
      )}

      {!loading && !error && (
        <>
          {filteredRecords.length === 0 ? (
            <p>No records found.</p>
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
                  </tr>
                </thead>

                <tbody>
                  {filteredRecords.map((record, index) => (
                    <tr key={record.id ?? index}>

                      {columns.map(column => (
                        <td key={column}>
                          {formatValue(record[column])}
                        </td>
                      ))}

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