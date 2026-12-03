
import { useEffect, useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import useAuth from "../hooks/useAuth";
import dashboardService from "../services/dashboardservice";

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const data = await dashboardService.getSummary();
        setSummary(data);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          "Unable to load dashboard statistics."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchSummary();
  }, []);

  const handleLogout = async () => {
    try {
      await logout();
    } finally {
      navigate("/login", { replace: true });
    }
  };

  const stats = [
    { label: "Total Projects", value: summary?.total_projects ?? 0 },
    { label: "Active Projects", value: summary?.active_projects ?? 0 },
    { label: "Total Tasks", value: summary?.total_tasks ?? 0 },
    { label: "Completed Tasks", value: summary?.completed_tasks ?? 0 },
    { label: "Pending Tasks", value: summary?.pending_tasks ?? 0 },
  ];

  return (
    <div className="dashboard-layout">
      <aside className="dashboard-sidebar">
        <div className="sidebar-brand"><span className="sidebar-brand-name">Project Management</span><span className="sidebar-brand-caption">Platform</span></div>

        <p className="sidebar-label">Workspace</p>

        <NavLink to="/dashboard" className="sidebar-link">
          <span>▦</span> Dashboard
        </NavLink>

        <NavLink to="/projects" className="sidebar-link">
          <span>▤</span> Projects
        </NavLink>

        <NavLink to="/profile" className="sidebar-link">
          <span>◉</span> Profile
        </NavLink>

        <div className="sidebar-bottom">
          <p className="sidebar-label">Account</p>
          <button className="sidebar-link" onClick={handleLogout}>
            <span>↪</span> Logout
          </button>
        </div>
      </aside>

      <main className="dashboard-main">
        <header className="dashboard-topbar">
          <div>
            <h1>Welcome, {user?.full_name || "User"}!</h1>
            <p>Here's an overview of your workspace.</p>
          </div>

          <button className="dashboard-logout" onClick={handleLogout}>
            Logout
          </button>
        </header>

        {loading ? (
          <p>Loading statistics...</p>
        ) : error ? (
          <p className="dashboard-error">{error}</p>
        ) : (
          <>
            <section className="dashboard-stats">
              {stats.map((stat) => (
                <article className="stat-card" key={stat.label}>
                  <h3>{stat.label}</h3>
                  <p>{stat.value}</p>
                </article>
              ))}
            </section>

            <section className="dashboard-section">
              <h2>Welcome to your workspace</h2>
              <p>
                Your projects and tasks will appear here as you start
                collaborating with your team.
              </p>
            </section>
          </>
        )}
      </main>
    </div>
  );
}
