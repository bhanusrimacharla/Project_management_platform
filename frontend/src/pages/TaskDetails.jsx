import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import taskService from "../services/taskservice";

export default function TaskDetails() {
  const { taskId } = useParams();
  const [task, setTask] = useState(null);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    taskService.getById(taskId)
      .then((data) => {
        if (!cancelled) {
          setTask(data);
          setStatus(data.status);
        }
      })
      .catch((err) => {
        if (!cancelled) setError(err.response?.data?.detail || "Unable to load task.");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, [taskId]);

  const saveStatus = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      const updated = await taskService.update(taskId, { status });
      setTask(updated);
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to update task.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <main className="projects-page"><p>Loading task…</p></main>;
  if (!task) return <main className="projects-page"><p className="projects-error">{error || "Task not found."}</p></main>;

  return (
    <main className="projects-page">
      <Link to={`/projects/${task.project_id}`} className="back-link">← Back to project</Link>
      <header className="projects-heading">
        <div><span className="details-eyebrow">TASK DETAILS</span><h1>{task.title}</h1></div>
        <span className="project-status">{task.status}</span>
      </header>
      {error && <div className="projects-error">{error}</div>}
      <section className="profile-card task-detail-card">
        <p>{task.description || "No description provided."}</p>
        <dl>
          <div><dt>Priority</dt><dd>{task.priority}</dd></div>
          <div><dt>Assignee</dt><dd>{task.assignee ? `${task.assignee.full_name} · ${task.assignee.email}` : "Unassigned"}</dd></div>
          <div><dt>Created by</dt><dd>{task.creator.full_name} · {task.creator.email}</dd></div>
          <div><dt>Due date</dt><dd>{task.due_date ? new Date(task.due_date).toLocaleDateString() : "Not set"}</dd></div>
          <div><dt>Created</dt><dd>{new Date(task.created_at).toLocaleString()}</dd></div>
        </dl>
        <form className="task-detail-status" onSubmit={saveStatus}>
          <label htmlFor="task-status">Update status</label>
          <select id="task-status" value={status} onChange={(event) => setStatus(event.target.value)}>
            <option>Todo</option><option>In Progress</option><option>Completed</option>
          </select>
          <button className="primary-button" type="submit" disabled={saving || status === task.status}>{saving ? "Saving…" : "Save status"}</button>
        </form>
      </section>
    </main>
  );
}
