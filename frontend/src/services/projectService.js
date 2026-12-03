
import api from "./api";

const projectService = {
  getAll: async () => {
    const response = await api.get("/projects/");
    return response.data;
  },

  getById: async (id) => {
    const response = await api.get(`/projects/${id}`);
    return response.data;
  },

  create: async (projectData) => {
    const response = await api.post("/projects/", projectData);
    return response.data;
  },

  update: async (id, projectData) => {
    const response = await api.put(`/projects/${id}`, projectData);
    return response.data;
  },

  delete: async (id) => {
    const response = await api.delete(`/projects/${id}`);
    return response.data;
  },

  addMember: async (projectId, email) => {
    const response = await api.post(`/projects/${projectId}/members`, {
      email: email.trim(),
    });
    return response.data;
  },

  getMembers: async (projectId) => {
    const response = await api.get(`/projects/${projectId}/members`);
    return response.data;
  },

  removeMember: async (projectId, memberId) => {
    const response = await api.delete(
      `/projects/${projectId}/members/${memberId}`
    );
    return response.data;
  },
};

export default projectService;
