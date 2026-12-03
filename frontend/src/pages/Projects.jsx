
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import projectService from "../services/projectService";

export default function Projects() {
  const navigate = useNavigate();

  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [saving, setSaving] = useState(false);
  const [deletingId, setDeletingId] = useState(null);

  const [formData, setFormData] = useState({
    name: "",
    description: "",
  });

  // Fetch all projects
  const fetchProjects = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await projectService.getAll();

      const list = Array.isArray(response)
        ? response
        : response?.items || response?.projects || response?.data || [];

      setProjects(Array.isArray(list) ? list : []);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load projects."
      );
    } finally {
      setLoading(false);
    }
  };

  // Load projects when the page opens
  useEffect(() => {
    let cancelled = false;

    const loadProjects = async () => {
      try {
        const response = await projectService.getAll();

        const list = Array.isArray(response)
          ? response
          : response?.items || response?.projects || response?.data || [];

        if (!cancelled) {
          setProjects(Array.isArray(list) ? list : []);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err.response?.data?.detail || "Unable to load projects."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    loadProjects();

    return () => {
      cancelled = true;
    };
  }, []);

  // Handle form inputs
  const handleChange = (event) => {
    setFormData({
      ...formData,
      [event.target.name]: event.target.value,
    });
  };

  // Create project
  const handleCreate = async (event) => {
    event.preventDefault();
    setError("");

    if (!formData.name.trim()) {
      setError("Project name is required.");
      return;
    }

    setSaving(true);

    try {
      await projectService.create({
        name: formData.name.trim(),
        description: formData.description.trim(),
      });

      setFormData({
        name: "",
        description: "",
      });

      setShowForm(false);
      await fetchProjects();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to create project."
      );
    } finally {
      setSaving(false);
    }
  };

  // Delete project
  const handleDelete = async (projectId) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this project?"
    );

    if (!confirmed) return;

    setError("");
    setDeletingId(projectId);

    try {
      await projectService.delete(projectId);
      await fetchProjects();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to delete project."
      );
    } finally {
      setDeletingId(null);
    }
  };

  // Open project details
  const handleViewProject = (projectId) => {
    navigate(`/projects/${projectId}`);
  };

  return (
    <main className="projects-page">

      {/* Page Header */}
      <header className="projects-heading">
        <div>
          <h1>Projects</h1>
          <p>Organize your work and collaborate with your team.</p>
        </div>

        <button
          className="primary-button"
          onClick={() => {
            setError("");
            setShowForm(!showForm);
          }}
        >
          {showForm ? "Cancel" : "+ New Project"}
        </button>
      </header>

      {/* Error Message */}
      {error && (
        <div className="projects-error">
          {error}
        </div>
      )}

      {/* Create Project Form */}
      {showForm && (
        <form className="project-form" onSubmit={handleCreate}>
          <h2>Create a new project</h2>

          <label htmlFor="project-name">
            Project name
          </label>

          <input
            id="project-name"
            name="name"
            value={formData.name}
            onChange={handleChange}
            placeholder="Enter project name"
            maxLength={150}
            required
          />

          <label htmlFor="project-description">
            Description
          </label>

          <textarea
            id="project-description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            placeholder="What is this project about?"
            rows="3"
          />

          <button
            className="primary-button"
            type="submit"
            disabled={saving}
          >
            {saving ? "Creating..." : "Create Project"}
          </button>
        </form>
      )}

      {/* Loading State */}
      {loading ? (
        <p className="projects-message">
          Loading projects...
        </p>
      ) : projects.length === 0 ? (

        /* Empty State */
        <section className="projects-empty">
          <h2>No projects yet</h2>

          <p>
            Create your first project to start organizing your work.
          </p>

          <button
            className="primary-button"
            onClick={() => {
              setError("");
              setShowForm(true);
            }}
          >
            Create your first project
          </button>
        </section>

      ) : (

        /* Project Cards */
        <section className="projects-grid">
          {projects.map((project) => (
            <article
              className="project-card"
              key={project.id}
            >
              <div className="project-card-top">
                <span className="project-icon">▤</span>

                <span className="project-status">
                  {project.status || "Active"}
                </span>
              </div>

              <h2>
                {project.name || project.title}
              </h2>

              <p>
                {project.description || "No description provided."}
              </p>

              <p className="project-owner">Owner: {project.owner?.full_name || "Unknown"}</p>

              <div className="project-card-footer">
                <span>
                  {project.owner?.email || "Project workspace"}
                </span>

                <div className="project-actions">
                  <button
                    className="project-view-button"
                    onClick={() => handleViewProject(project.id)}
                  >
                    View Project →
                  </button>

                  <button
                    className="project-delete-button"
                    onClick={() => handleDelete(project.id)}
                    disabled={deletingId === project.id}
                  >
                    {deletingId === project.id
                      ? "Deleting..."
                      : "Delete"}
                  </button>
                </div>
              </div>
            </article>
          ))}
        </section>
      )}

    </main>
  );
}
