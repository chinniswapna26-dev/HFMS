import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ErrorPage({ code = 404 }) {
  const { user } = useAuth();
  const [search, setSearch] = useState("");

  const isForbidden = code === 403;

  const links = [
    { name: "Home", path: "/" },
    ...(user
      ? [
          { name: "Dashboard", path: "/dashboard" },
          { name: "Notifications", path: "/notifications" },
          { name: "Personal Data Rights", path: "/privacy-requests" }
        ]
      : [
          { name: "Login", path: "/login" }
        ])
  ];

  const filteredLinks = links.filter(item =>
    item.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <main className="error-page">

      <div className="error-card">

        <span className="error-icon">
          {isForbidden ? "🔒" : "🔍"}
        </span>

        <h1>{code}</h1>

        <h2>
          {isForbidden
            ? "Access Denied"
            : "Page Not Found"}
        </h2>

        <p>
          {isForbidden
            ? "You do not have permission to access this page. Please contact your administrator if you require access."
            : "The page you are looking for does not exist or may have been moved."}
        </p>

        {!isForbidden && (
          <div className="error-search">

            <input
              type="search"
              placeholder="Search available pages..."
              value={search}
              onChange={event =>
                setSearch(event.target.value)
              }
            />

            <div className="quick-actions">

              {filteredLinks.map(item => (
                <Link key={item.path} to={item.path}>
                  {item.name}
                </Link>
              ))}

              {filteredLinks.length === 0 && (
                <p>No matching pages found.</p>
              )}

            </div>

          </div>
        )}

        <div className="hero-actions">

          <Link to="/" className="secondary-button">
            Back to Home
          </Link>

          <Link
            to={user ? "/dashboard" : "/login"}
            className="primary-button"
          >
            {user ? "Go to Dashboard" : "Login"}
          </Link>

        </div>

      </div>

    </main>
  );
}