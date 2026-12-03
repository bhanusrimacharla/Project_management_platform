
import api from "./api";

const taskService = {
  getByProject: async (projectId, params = {}) => {
    const response = await api.get(
      `/projects/${projectId}/tasks`,
      { params }
    );
    return response.data;
  },

  getById: async (id) => {
    const response = await api.get(`/tasks/${id}`);
    return response.data;
  },

  create: async (projectId, taskData) => {
    const response = await api.post(
      `/projects/${projectId}/tasks`,
      taskData
    );
    return response.data;
  },

  update: async (id, taskData) => {
    const response = await api.put(`/tasks/${id}`, taskData);
    return response.data;
  },

  delete: async (id) => {
    const response = await api.delete(`/tasks/${id}`);
    return response.data;
  },
};

export default taskService;
