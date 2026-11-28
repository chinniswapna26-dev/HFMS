import { BACKEND_URL } from "../config";

import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Landing() {

  const { user } = useAuth();

  const [stats, setStats] = useState(null);
  const [statsError, setStatsError] = useState(false);

  useEffect(() => {

    const controller = new AbortController();

    async function loadStatistics() {

      try {

        const response = await fetch(
          `${BACKEND_URL}/api/public-statistics/`,
          { signal: controller.signal }
        );

        if (!response.ok) {
          throw new Error("Unable to load statistics");
        }

        const data = await response.json();

        setStats(data);
        setStatsError(false);

      } catch (error) {

        if (error.name !== "AbortError") {
          setStatsError(true);
        }

      }

    }

    loadStatistics();

    return () => controller.abort();

  }, []);

  const features = [
    {
      icon: "🏠",
      title: "Hostel Management",
      description:
        "Manage student records, hostel rooms and room allocations."
    },
    {
      icon: "🍽️",
      title: "Mess Management",
      description:
        "Manage daily menus, meal attendance and student feedback."
    },
    {
      icon: "🛡️",
      title: "Campus Security",
      description:
        "Monitor visitor records and campus security incidents."
    },
    {
      icon: "🔧",
      title: "Repairs Management",
      description:
        "Submit, manage and track maintenance requests."
    }
  ];

  return (
    <main className="landing">

      <section className="hero">

        <span className="hero-label">
          SMART CAMPUS MANAGEMENT
        </span>

        <h1>
          Hostel and Campus Facility
          Management System
        </h1>

        <p>
          A centralized digital platform for managing
          hostel facilities, mess services, campus
          security and maintenance operations.
        </p>

        <div className="hero-actions">

          <Link
            to={user ? "/dashboard" : "/login"}
            className="primary-button"
          >
            {user ? "Open Dashboard" : "Get Started"}
          </Link>

          <a
            href="#features"
            className="secondary-button"
          >
            Explore Features
          </a>

        </div>

      </section>

      <section className="landing-stats">

        <div>
          <strong>
            {stats?.departments ?? 4}
          </strong>
          <p>Department Modules</p>
        </div>

        <div>
          <strong>
            {stats?.hostel_buildings ?? "—"}
          </strong>
          <p>Hostel Buildings</p>
        </div>

        <div>
          <strong>
            {stats?.hostel_rooms ?? "—"}
          </strong>
          <p>Hostel Rooms</p>
        </div>

        <div>
          <strong>
            {stats?.user_roles ?? 3}
          </strong>
          <p>User Roles</p>
        </div>

      </section>

      {statsError && (
        <p style={{
          textAlign: "center",
          color: "#64748b",
          padding: "10px"
        }}>
          Live facility statistics are temporarily unavailable.
        </p>
      )}

      <section id="features" className="features">

        <h2>Our Features</h2>

        <p>
          Everything you need for efficient
          campus facility management.
        </p>

        <div className="module-grid">

          {features.map(feature => (

            <article
              className="module-card"
              key={feature.title}
            >

              <span className="module-icon">
                {feature.icon}
              </span>

              <h3>{feature.title}</h3>

              <p>{feature.description}</p>

            </article>

          ))}

        </div>

      </section>

      <section id="about" className="about-section">

        <h2>About HFMS</h2>

        <p>
          HFMS simplifies campus administration
          by replacing manual processes with
          a centralized digital system.
        </p>

        <p>
          Built using React, Django REST Framework
          and PostgreSQL with role-based access
          control and data privacy features.
        </p>

        <Link
          to={user ? "/dashboard" : "/login"}
          className="primary-button"
        >
          Access HFMS
        </Link>

      </section>

      <footer className="footer">

        <p>
          © {new Date().getFullYear()} HFMS.
          All rights reserved.
        </p>

        <div className="footer-links">

          <a href={`${BACKEND_URL}/privacy/`}>
            Privacy Policy
          </a>

          <a href={`${BACKEND_URL}/terms/`}>
            Terms and Conditions
          </a>

          <a href={`${BACKEND_URL}/privacy/rights/`}>
            Personal Data Rights
          </a>

        </div>

      </footer>

    </main>
  );
}