import { Component } from "react";

export default class ErrorBoundary extends Component {

  constructor(props) {
    super(props);

    this.state = {
      hasError: false
    };
  }

  static getDerivedStateFromError() {
    return {
      hasError: true
    };
  }

  componentDidCatch(error, errorInfo) {
    console.error("HFMS application error", error, errorInfo);
  }

  render() {

    if (this.state.hasError) {

      return (
        <main className="error-page">

          <div className="error-card">

            <span className="error-icon">⚠️</span>

            <h1>Oops!</h1>

            <h2>Something Went Wrong</h2>

            <p>
              An unexpected error occurred.
              Please reload the page or return to the home page.
            </p>

            <div className="hero-actions">

              <button
                className="primary-button"
                onClick={() => window.location.reload()}
              >
                Reload Page
              </button>

              <a
                href="/"
                className="secondary-button"
              >
                Back to Home
              </a>

            </div>

          </div>

        </main>
      );
    }

    return this.props.children;
  }
}