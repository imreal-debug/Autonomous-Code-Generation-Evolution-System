import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

export interface TaskResponse {
  task_id: string;
  status: string;
  message: string;
  created_at: string;
}

export interface PhaseInfo {
  name: string;
  status: string;
  duration_ms: number | null;
}

export interface TaskStatus {
  task_id: string;
  status: string;
  current_phase: string;
  progress: {
    total_phases: number;
    completed_phases: number;
    percentage: number;
  };
  phases: PhaseInfo[];
  retry_count: number;
  errors: string[];
}

export interface TaskReport {
  task_id: string;
  status: string;
  report_markdown: string;
  test_summary: {
    total: number;
    passed: number;
    failed: number;
  };
}

export interface FileInfo {
  path: string;
  size: number;
  modified: string;
}

export async function submitTask(requirement: string, options?: {
  max_retries?: number;
  llm_provider?: string;
  llm_model?: string;
}): Promise<TaskResponse> {
  const response = await api.post('/tasks', { requirement, options });
  return response.data;
}

export async function getTaskStatus(taskId: string): Promise<TaskStatus> {
  const response = await api.get(`/tasks/${taskId}`);
  return response.data;
}

export async function getTaskFiles(taskId: string): Promise<FileInfo[]> {
  const response = await api.get(`/tasks/${taskId}/files`);
  return response.data.files;
}

export async function getTaskFile(taskId: string, path: string): Promise<string> {
  const response = await api.get(`/tasks/${taskId}/file`, { params: { path } });
  return response.data.content;
}

export async function getTaskReport(taskId: string): Promise<TaskReport> {
  const response = await api.get(`/tasks/${taskId}/report`);
  return response.data;
}

export function createSSEConnection(
  taskId: string,
  onMessage: (data: Record<string, unknown>) => void,
  onError?: (error: Event) => void,
): EventSource {
  const eventSource = new EventSource(`/api/tasks/${taskId}/stream`);

  eventSource.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage(data);
    } catch {
      // ignore parse errors
    }
  };

  eventSource.onerror = (error) => {
    onError?.(error);
    eventSource.close();
  };

  return eventSource;
}
