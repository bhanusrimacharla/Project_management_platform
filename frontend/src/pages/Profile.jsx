import { Link } from "react-router-dom";
import useAuth from "../hooks/useAuth";

export default function Profile() {
  const { user } = useAuth();

  return (
    <main className="projects-page">
      <Link to="/dashboard" className="back-link">← Back to dashboard</Link>
      <header className="projects-heading">
        <div>
          <h1>Your profile</h1>
          <p>Account information associated with your workspace.</p>
        </div>
      </header>
      <section className="profile-card">
        <div className="profile-identity">
          <span className="profile-avatar">{user?.full_name?.split(/\s+/).map((part) => part[0]).slice(0, 2).join("").toUpperCase()}</span>
          <div><h2>{user?.full_name || "Your account"}</h2><p>{user?.email}</p></div>
          <span className={`profile-status ${user?.is_active ? "is-active" : "is-inactive"}`}>
            {user?.is_active ? "Active" : "Inactive"}
          </span>
        </div>
        <dl>
          <div><dt>Account ID</dt><dd>#{user?.id || "—"}</dd></div>
          <div><dt>Name</dt><dd>{user?.full_name || "—"}</dd></div>
          <div><dt>Email</dt><dd>{user?.email || "—"}</dd></div>
          <div><dt>Account status</dt><dd>{user?.is_active ? "Verified account" : "Inactive account"}</dd></div>
        </dl>
      </section>
    </main>
  );
}
