import React, { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import { useAuth } from '../AuthContext';
import { tasksAPI } from '../api';
import TaskModal from '../components/TaskModal';

function Dashboard() {
  const { user, logout } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [filters, setFilters] = useState({
    status: '',
    priority: '',
    search: '',
  });
  const [showModal, setShowModal] = useState(false);
  const [editingTask, setEditingTask] = useState(null);

  useEffect(() => {
    loadTasks();
    loadStatistics();
  }, [page, filters]);

  const loadTasks = async () => {
    try {
      const params = {
        page,
        page_size: 10,
        ...filters,
      };

      // Remove empty filters
      Object.keys(params).forEach(key => {
        if (!params[key]) delete params[key];
      });

      const response = await tasksAPI.getTasks(params);
      setTasks(response.data.tasks);
      setTotalPages(response.data.total_pages);
    } catch (error) {
      toast.error('Failed to load tasks');
    } finally {
      setLoading(false);
    }
  };

  const loadStatistics = async () => {
    try {
      const response = await tasksAPI.getStatistics();
      setStatistics(response.data);
    } catch (error) {
      console.error('Failed to load statistics');
    }
  };

  const handleCreateTask = () => {
    setEditingTask(null);
    setShowModal(true);
  };

  const handleEditTask = (task) => {
    setEditingTask(task);
    setShowModal(true);
  };

  const handleDeleteTask = async (taskId) => {
    if (!window.confirm('Are you sure you want to delete this task?')) {
      return;
    }

    try {
      await tasksAPI.deleteTask(taskId);
      toast.success('Task deleted successfully');
      loadTasks();
      loadStatistics();
    } catch (error) {
      toast.error('Failed to delete task');
    }
  };

  const handleTaskSaved = () => {
    setShowModal(false);
    setEditingTask(null);
    loadTasks();
    loadStatistics();
  };

  const handleFilterChange = (e) => {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value,
    });
    setPage(1);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

  return (
    <div>
      {/* Navigation */}
      <nav className="navbar">
        <div className="navbar-content">
          <h1>📋 Task Manager</h1>
          <div className="navbar-right">
            <div className="user-info">
              {user?.full_name || user?.username}
              <span className="user-role">{user?.role}</span>
            </div>
            <button onClick={logout} className="btn btn-secondary btn-sm">
              Logout
            </button>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="container">
        <div className="dashboard">
          {/* Header */}
          <div className="dashboard-header">
            <h2>My Tasks</h2>
            <button onClick={handleCreateTask} className="btn btn-primary">
              + New Task
            </button>
          </div>

          {/* Statistics */}
          {statistics && (
            <div className="stats-grid">
              <div className="stat-card">
                <h3>Total Tasks</h3>
                <div className="stat-value">{statistics.total_tasks}</div>
              </div>
              <div className="stat-card">
                <h3>Completed</h3>
                <div className="stat-value">{statistics.completed_tasks}</div>
              </div>
              <div className="stat-card">
                <h3>Pending</h3>
                <div className="stat-value">{statistics.pending_tasks}</div>
              </div>
              <div className="stat-card">
                <h3>In Progress</h3>
                <div className="stat-value">{statistics.by_status?.in_progress || 0}</div>
              </div>
            </div>
          )}

          {/* Filters */}
          <div className="filters">
            <input
              type="text"
              name="search"
              placeholder="Search tasks..."
              value={filters.search}
              onChange={handleFilterChange}
            />
            <select name="status" value={filters.status} onChange={handleFilterChange}>
              <option value="">All Status</option>
              <option value="todo">To Do</option>
              <option value="in_progress">In Progress</option>
              <option value="done">Done</option>
            </select>
            <select name="priority" value={filters.priority} onChange={handleFilterChange}>
              <option value="">All Priority</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>

          {/* Tasks */}
          {loading ? (
            <div className="loading">Loading tasks...</div>
          ) : tasks.length === 0 ? (
            <div className="empty-state">
              <h3>No tasks found</h3>
              <p>Create your first task to get started!</p>
            </div>
          ) : (
            <>
              <div className="task-grid">
                {tasks.map((task) => (
                  <div key={task.id} className="task-card">
                    <div className="task-header">
                      <h3>{task.title}</h3>
                      <div className="task-badges">
                        <span className={`badge badge-${task.status}`}>
                          {task.status.replace('_', ' ')}
                        </span>
                        <span className={`badge badge-${task.priority}`}>
                          {task.priority}
                        </span>
                      </div>
                    </div>
                    {task.description && (
                      <p className="task-description">{task.description}</p>
                    )}
                    <div className="task-footer">
                      <span className="task-date">Created: {formatDate(task.created_at)}</span>
                      <div className="task-actions">
                        <button
                          onClick={() => handleEditTask(task)}
                          className="btn btn-secondary btn-sm"
                        >
                          Edit
                        </button>
                        <button
                          onClick={() => handleDeleteTask(task.id)}
                          className="btn btn-danger btn-sm"
                        >
                          Delete
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Pagination */}
              {totalPages > 1 && (
                <div className="pagination">
                  <button
                    onClick={() => setPage(page - 1)}
                    disabled={page === 1}
                  >
                    Previous
                  </button>
                  <span>
                    Page {page} of {totalPages}
                  </span>
                  <button
                    onClick={() => setPage(page + 1)}
                    disabled={page === totalPages}
                  >
                    Next
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* Task Modal */}
      {showModal && (
        <TaskModal
          task={editingTask}
          onClose={() => setShowModal(false)}
          onSave={handleTaskSaved}
        />
      )}
    </div>
  );
}

export default Dashboard;
