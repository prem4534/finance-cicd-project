export interface PipelineRun {
  id: string
  name: string
  status: 'success' | 'failure' | 'running' | 'pending'
  branch: string
  triggered_at: string
  duration_seconds: number | null
  url: string | null
}

export interface FinanceMetric {
  label: string
  value: number
  unit: string
  trend: 'up' | 'down' | 'flat'
  change_pct: number
}

export interface AgentLogEntry {
  id: string
  timestamp: string
  level: 'info' | 'tool_call' | 'error' | 'result'
  message: string
  tool_name?: string
}

export interface DashboardData {
  pipelines: PipelineRun[]
  finance_metrics: FinanceMetric[]
  agent_logs: AgentLogEntry[]
}
