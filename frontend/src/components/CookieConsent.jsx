import { BACKEND_URL } from "../config";

import { useState } from "react";

const STORAGE_KEY = "hfmsCookieConsentV1";
const VALIDITY = 180 * 24 * 60 * 60 * 1000;

function getSavedConsent() {
  try {
    const saved = JSON.parse(
      localStorage.getItem(STORAGE_KEY)
    );

    if (
      saved &&
      saved.version === 1 &&
      saved.expiresAt > Date.now()
    ) {
      return saved;
    }
  } catch {
    return null;
  }

  return null;
}

export default function CookieConsent() {

  const [saved] = useState(getSavedConsent);

  const [visible, setVisible] = useState(!saved);
  const [customize, setCustomize] = useState(false);

  const [analytics, setAnalytics] = useState(
    saved?.analytics === true
  );

  const [marketing, setMarketing] = useState(
    saved?.marketing === true
  );

  function savePreferences(allowAnalytics, allowMarketing) {

    const preferences = {
      version: 1,
      essential: true,
      analytics: allowAnalytics,
      marketing: allowMarketing,
      expiresAt: Date.now() + VALIDITY
    };

    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify(preferences)
      );
    } catch {
      // Preferences remain available for this session.
    }

    setAnalytics(allowAnalytics);
    setMarketing(allowMarketing);
    setVisible(false);
    setCustomize(false);
  }

  return (
    <>

      {!visible && (
        <button
          className="cookie-settings-button"
          onClick={() => {
            setCustomize(true);
            setVisible(true);
          }}
        >
          Cookie Settings
        </button>
      )}

      {visible && (

        <section
          className="cookie-banner"
          aria-label="Cookie preferences"
        >

          <h3>Cookie Preferences</h3>

          <p>
            HFMS uses essential cookies to provide secure
            login and website functionality. You can
            choose whether to allow optional cookies.
          </p>

          <p>
            Learn more in our{" "}
            <a href={`${BACKEND_URL}/privacy/`}>
              Privacy Policy
            </a>.
          </p>

          {customize && (

            <div className="cookie-options">

              <label>
                <input
                  type="checkbox"
                  checked
                  disabled
                />

                <span>
                  <strong>Essential Cookies</strong>
                  <small>
                    Required for authentication and security.
                  </small>
                </span>
              </label>

              <label>
                <input
                  type="checkbox"
                  checked={analytics}
                  onChange={event =>
                    setAnalytics(event.target.checked)
                  }
                />

                <span>
                  <strong>Analytics Cookies</strong>
                  <small>
                    Optional website usage measurement.
                  </small>
                </span>
              </label>

              <label>
                <input
                  type="checkbox"
                  checked={marketing}
                  onChange={event =>
                    setMarketing(event.target.checked)
                  }
                />

                <span>
                  <strong>Marketing Cookies</strong>
                  <small>
                    Optional personalized marketing.
                  </small>
                </span>
              </label>

            </div>

          )}

          <div className="cookie-actions">

            <button
              onClick={() =>
                savePreferences(false, false)
              }
            >
              Essential Only
            </button>

            <button
              onClick={() =>
                setCustomize(!customize)
              }
            >
              {customize ? "Hide Options" : "Customize"}
            </button>

            {customize && (
              <button
                className="primary-button"
                onClick={() =>
                  savePreferences(analytics, marketing)
                }
              >
                Save Preferences
              </button>
            )}

            <button
              className="primary-button"
              onClick={() =>
                savePreferences(true, true)
              }
            >
              Accept All
            </button>

          </div>

        </section>

      )}

    </>
  );
}