
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import projectService from "../services/projectService";
import taskService from "../services/taskservice";
import useAuth from "../hooks/useAuth";

export default function ProjectDetails() {
  const { projectId } = useParams();
  const { user } = useAuth();

  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);

  const [pagination, setPagination] = useState({
    total: 0,
    page: 1,
    page_size: 10,
    total_pages: 0,
  });

  const [loading, setLoading] = useState(true);
  const [taskLoading, setTaskLoading] = useState(true);
  const [error, setError] = useState("");

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [page, setPage] = useState(1);

  const [showTaskForm, setShowTaskForm] = useState(false);
  const [savingTask, setSavingTask] = useState(false);

  const [taskForm, setTaskForm] = useState({
    title: "",
    description: "",
    priority: "Medium",
    assignee_id: "",
    due_date: "",
  });

  const [memberEmail, setMemberEmail] = useState("");
  const [addingMember, setAddingMember] = useState(false);
  const [memberMessage, setMemberMessage] = useState("");
  const [members, setMembers] = useState([]);

  const [editingTask, setEditingTask] = useState(null);
  const [editStatus, setEditStatus] = useState("");

  // Fetch project information
  useEffect(() => {
    let cancelled = false;

    const loadProject = async () => {
      try {
        const data = await projectService.getById(projectId);

        if (!cancelled) {
          setProject(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err.response?.data?.detail || "Unable to load project."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    loadProject();

    return () => {
      cancelled = true;
    };
  }, [projectId]);

  // Fetch tasks with filters and pagination
  useEffect(() => {
    let cancelled = false;

    const loadTasks = async () => {
      setTaskLoading(true);

      try {
        const params = {
          page,
          page_size: 10,
        };

        if (search.trim()) params.search = search.trim();
        if (statusFilter) params.status = statusFilter;
        if (priorityFilter) params.priority = priorityFilter;

        const data = await taskService.getByProject(projectId, params);

        if (!cancelled) {
          setTasks(data.items || []);

          setPagination({
            total: data.total ?? 0,
            page: data.page ?? page,
            page_size: data.page_size ?? 10,
            total_pages: data.total_pages ?? 0,
          });

          setError("");
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err.response?.data?.detail || "Unable to load tasks."
          );
        }
      } finally {
        if (!cancelled) {
          setTaskLoading(false);
        }
      }
    };

    loadTasks();

    return () => {
      cancelled = true;
    };
  }, [projectId, page, search, statusFilter, priorityFilter]);

  // Reusable function to refresh tasks after create, update or delete
  const fetchTasks = async () => {
    setTaskLoading(true);
    setError("");

    try {
      const params = {
        page,
        page_size: 10,
      };

      if (search.trim()) params.search = search.trim();
      if (statusFilter) params.status = statusFilter;
      if (priorityFilter) params.priority = priorityFilter;

      const data = await taskService.getByProject(projectId, params);

      setTasks(data.items || []);

      setPagination({
        total: data.total ?? 0,
        page: data.page ?? page,
        page_size: data.page_size ?? 10,
        total_pages: data.total_pages ?? 0,
      });
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load tasks."
      );
    } finally {
      setTaskLoading(false);
    }
  };

  // Handle task form inputs
  const handleTaskChange = (event) => {
    setTaskForm({
      ...taskForm,
      [event.target.name]: event.target.value,
    });
  };

  // Create task
  const handleCreateTask = async (event) => {
    event.preventDefault();

    setSavingTask(true);
    setError("");

    try {
      const payload = {
        title: taskForm.title.trim(),
        description: taskForm.description.trim(),
        priority: taskForm.priority,
        assignee_id: taskForm.assignee_id
          ? Number(taskForm.assignee_id)
          : null,
        due_date: taskForm.due_date || null,
      };

      await taskService.create(projectId, payload);

      setTaskForm({
        title: "",
        description: "",
        priority: "Medium",
        assignee_id: "",
        due_date: "",
      });

      setShowTaskForm(false);
      setPage(1);

      // Refresh task list
      if (page === 1) {
        await fetchTasks();
      }
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to create task."
      );
    } finally {
      setSavingTask(false);
    }
  };

  // Update task status
  const handleUpdateStatus = async (taskId) => {
    if (!editStatus) return;

    setError("");

    try {
      await taskService.update(taskId, {
        status: editStatus,
      });

      setEditingTask(null);
      setEditStatus("");

      await fetchTasks();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to update task."
      );
    }
  };

  // Delete task
  const handleDeleteTask = async (taskId) => {
    if (!window.confirm("Are you sure you want to delete this task?")) {
      return;
    }

    setError("");

    try {
      await taskService.delete(taskId);
      await fetchTasks();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to delete task."
      );
    }
  };

  // Add project member
  const handleAddMember = async (event) => {
    event.preventDefault();

    if (!memberEmail.trim()) {
      setMemberMessage("Enter the email address of a registered user.");
      return;
    }

    setAddingMember(true);
    setMemberMessage("");

    try {
      await projectService.addMember(projectId, memberEmail);

      setMemberMessage("Member added successfully.");
      setMemberEmail("");
      setMembers(await projectService.getMembers(projectId));
    } catch (err) {
      setMemberMessage(
        err.response?.data?.detail || "Unable to add member."
      );
    } finally {
      setAddingMember(false);
    }
  };

  const handleRemoveMember = async (userId) => {
    if (!window.confirm("Remove this member from the project?")) return;
    setMemberMessage("");
    try {
      await projectService.removeMember(projectId, userId);
      setMembers((current) => current.filter((member) => member.user_id !== userId));
      setMemberMessage("Member removed successfully.");
    } catch (err) {
      setMemberMessage(err.response?.data?.detail || "Unable to remove member.");
    }
  };

  useEffect(() => {
    if (!project) return;
    let cancelled = false;
    projectService.getMembers(projectId)
      .then((data) => { if (!cancelled) setMembers(data); })
      .catch(() => {})
      .finally(() => { if (cancelled) return; });
    return () => { cancelled = true; };
  }, [project, projectId]);

  // Loading state
  if (loading) {
    return (
      <main className="project-details-page">
        Loading project...
      </main>
    );
  }

  // Project not found
  if (!project) {
    return (
      <main className="project-details-page">
        <p className="projects-error">
          {error || "Project not found or you don't have access."}
        </p>

        <Link to="/projects">Back to Projects</Link>
      </main>
    );
  }

  return (
    <main className="project-details-page">
      <Link to="/projects" className="back-link">
        ← Back to Projects
      </Link>

      {/* Project information */}
      <header className="details-heading">
        <div>
          <span className="details-eyebrow">PROJECT WORKSPACE</span>

          <h1>{project.name}</h1>

          <p>
            {project.description || "No project description provided."}
          </p>
        </div>

        <span className="project-status">
          {project.status}
        </span>
      </header>

      {error && (
        <div className="projects-error">
          {error}
        </div>
      )}

      {/* Project members */}
      <section className="member-panel">
        <div>
          <h2>Project Members</h2>
        <p>Invite a registered user by email address.</p>
        </div>

        {project.owner_id === user?.id && <form onSubmit={handleAddMember} className="member-form">
          <input
            type="email"
            placeholder="teammate@example.com"
            value={memberEmail}
            onChange={(event) => setMemberEmail(event.target.value)}
            required
          />

          <button type="submit" disabled={addingMember}>
            {addingMember ? "Adding..." : "Add Member"}
          </button>
        </form>}

        <ul className="member-list">
          {members.map((member) => (
            <li key={member.user_id}>
              <span className="member-identity">
                <span className="member-avatar">{member.full_name.split(/\s+/).map((part) => part[0]).slice(0, 2).join("").toUpperCase()}</span>
                <span><strong>{member.full_name}{member.role === "owner" && member.user_id === user?.id ? " (you)" : ""}</strong><small>{member.email}</small></span>
              </span>
              <span className="member-row-actions">
                <span className="member-owner">{member.role === "owner" ? "Owner" : "Member"}</span>
                {member.role !== "owner" && project.owner_id === user?.id && <button type="button" className="member-remove" onClick={() => handleRemoveMember(member.user_id)}>Remove</button>}
              </span>
            </li>
          ))}
        {members.length <= 1 && <li className="member-list-empty">No other members yet.</li>}
        </ul>

        {memberMessage && (
          <p className="member-message">{memberMessage}</p>
        )}
      </section>

      {/* Tasks section */}
      <section className="tasks-section">
        <header className="tasks-heading">
          <div>
            <h2>Tasks</h2>
            <p>{pagination.total} tasks in this project</p>
          </div>

          <button
            className="primary-button"
            onClick={() => setShowTaskForm(!showTaskForm)}
          >
            {showTaskForm ? "Cancel" : "+ Create Task"}
          </button>
        </header>

        {/* Create task form */}
        {showTaskForm && (
          <form className="task-form" onSubmit={handleCreateTask}>
            <h3>Create a new task</h3>

            <label htmlFor="task-title">Task title</label>

            <input
              id="task-title"
              name="title"
              value={taskForm.title}
              onChange={handleTaskChange}
              placeholder="Enter task title"
              minLength={2}
              maxLength={200}
              required
            />

            <label htmlFor="task-description">Description</label>

            <textarea
              id="task-description"
              name="description"
              value={taskForm.description}
              onChange={handleTaskChange}
              placeholder="Describe the task"
              rows="3"
              required
            />

            <div className="task-form-grid">
              <div>
                <label htmlFor="task-priority">Priority</label>

                <select
                  id="task-priority"
                  name="priority"
                  value={taskForm.priority}
                  onChange={handleTaskChange}
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                </select>
              </div>

              <div>
                <label htmlFor="task-assignee">Assignee</label>

                <select
                  id="task-assignee"
                  name="assignee_id"
                  value={taskForm.assignee_id}
                  onChange={handleTaskChange}
                >
                  <option value="">Unassigned</option>
                  {members.map((member) => (
                    <option key={member.user_id} value={member.user_id}>
                      {member.full_name} · {member.email}{member.role === "owner" ? " (Owner)" : ""}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="task-due-date">Due date</label>

                <input
                  id="task-due-date"
                  name="due_date"
                  type="date"
                  value={taskForm.due_date}
                  onChange={handleTaskChange}
                />
              </div>
            </div>

            <button
              className="primary-button"
              type="submit"
              disabled={savingTask}
            >
              {savingTask ? "Creating..." : "Create Task"}
            </button>
          </form>
        )}

        {/* Search and filters */}
        <div className="task-filters">
          <input
            type="search"
            placeholder="Search tasks..."
            value={search}
            onChange={(event) => {
              setSearch(event.target.value);
              setPage(1);
            }}
          />

          <select
            value={statusFilter}
            onChange={(event) => {
              setStatusFilter(event.target.value);
              setPage(1);
            }}
          >
            <option value="">All statuses</option>
            <option value="Todo">Todo</option>
            <option value="In Progress">In Progress</option>
            <option value="Completed">Completed</option>
          </select>

          <select
            value={priorityFilter}
            onChange={(event) => {
              setPriorityFilter(event.target.value);
              setPage(1);
            }}
          >
            <option value="">All priorities</option>
            <option value="Low">Low</option>
            <option value="Medium">Medium</option>
            <option value="High">High</option>
          </select>
        </div>

        {/* Task list */}
        {taskLoading ? (
          <p className="projects-message">Loading tasks...</p>
        ) : tasks.length === 0 ? (
          <div className="tasks-empty">
            <h3>No tasks found</h3>
            <p>Create a task or change your filters.</p>
          </div>
        ) : (
          <div className="tasks-list">
            {tasks.map((task) => (
              <article className="task-card" key={task.id}>
                <div className="task-card-content">
                  <h3>{task.title}</h3>
                  <Link className="task-detail-link" to={`/tasks/${task.id}`}>View task details →</Link>
                  <p>{task.description}</p>

                  <div className="task-metadata">
                    <span className={`priority-${task.priority.toLowerCase()}`}>
                      {task.priority} Priority
                    </span>

                    <span className="task-status">
                      {task.status}
                    </span>

                    <span>
                      Assignee: {task.assignee?.full_name || "Unassigned"}
                    </span>

                    <span>
                      Due:{" "}
                      {task.due_date
                        ? new Date(`${task.due_date}T00:00:00`).toLocaleDateString()
                        : "Not set"}
                    </span>
                  </div>
                </div>

                <div className="task-actions">
                  {editingTask === task.id ? (
                    <>
                      <select
                        value={editStatus}
                        onChange={(event) => setEditStatus(event.target.value)}
                      >
                        <option value="">Choose status</option>
                        <option value="Todo">Todo</option>
                        <option value="In Progress">In Progress</option>
                        <option value="Completed">Completed</option>
                      </select>

                      <button
                        type="button"
                        onClick={() => handleUpdateStatus(task.id)}
                      >
                        Save
                      </button>

                      <button
                        type="button"
                        className="cancel-task-button"
                        onClick={() => setEditingTask(null)}
                      >
                        Cancel
                      </button>
                    </>
                  ) : (
                    <button
                      type="button"
                      className="task-edit-button"
                      onClick={() => {
                        setEditingTask(task.id);
                        setEditStatus(task.status);
                      }}
                    >
                      Update Status
                    </button>
                  )}

                  <button
                    type="button"
                    className="task-delete-button"
                    onClick={() => handleDeleteTask(task.id)}
                  >
                    Delete
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}

        {/* Pagination */}
        {pagination.total_pages > 1 && (
          <div className="pagination">
            <button
              disabled={page <= 1}
              onClick={() => setPage((current) => current - 1)}
            >
              Previous
            </button>

            <span>
              Page {pagination.page} of {pagination.total_pages}
            </span>

            <button
              disabled={page >= pagination.total_pages}
              onClick={() => setPage((current) => current + 1)}
            >
              Next
            </button>
          </div>
        )}
      </section>
    </main>
  );
}
