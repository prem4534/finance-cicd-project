import { useEffect, useState, useCallback } from 'react'
import { DashboardData } from './types'
import PipelineStatus from './components/PipelineStatus'
import FinanceMetrics from './components/FinanceMetrics'
import AgentPanel from './components/AgentPanel'
import styles from './App.module.css'

const API = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const EMPTY: DashboardData = { pipelines: [], finance_metrics: [], agent_logs: [] }

export default function App() {
  const [data, setData] = useState<DashboardData>(EMPTY)
  const [loading, setLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [error, setError] = useState<string | null>(null)

  const fetchData = useCallback(async () => {
    try {
      const res = await fetch(`${API}/dashboard`)
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const json: DashboardData = await res.json()
      setData(json)
      setLastUpdated(new Date())
      setError(null)
    } catch (e) {
      setError('Could not reach the backend. Is the API running?')
    } finally {
      setLoading(false)
    }
  }, [])

  // Initial load + poll every 30s
  useEffect(() => {
    fetchData()
    const id = setInterval(fetchData, 30_000)
    return () => clearInterval(id)
  }, [fetchData])

  return (
    <div className={styles.layout}>
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          <span className={styles.logo}>⚡</span>
          <h1 className={styles.appTitle}>Finance CI/CD Dashboard</h1>
        </div>
        <div className={styles.headerRight}>
          {error && <span className={styles.errorBadge}>⚠ {error}</span>}
          {lastUpdated && !error && (
            <span className={styles.updated}>
              Last updated: {lastUpdated.toLocaleTimeString()}
            </span>
          )}
          <button className={styles.refreshBtn} onClick={fetchData} disabled={loading}>
            {loading ? '…' : '↻ Refresh'}
          </button>
        </div>
      </header>

      <main className={styles.main}>
        {/* Summary bar */}
        <div className={styles.summaryBar}>
          <SummaryCard
            label="Pipelines"
            value={data.pipelines.length}
            sub={`${data.pipelines.filter(p => p.status === 'success').length} passing`}
            color="var(--success)"
          />
          <SummaryCard
            label="Failures"
            value={data.pipelines.filter(p => p.status === 'failure').length}
            sub="need attention"
            color="var(--danger)"
          />
          <SummaryCard
            label="Running"
            value={data.pipelines.filter(p => p.status === 'running').length}
            sub="in progress"
            color="var(--info)"
          />
          <SummaryCard
            label="Agent Logs"
            value={data.agent_logs.length}
            sub="total entries"
            color="var(--accent)"
          />
        </div>

        {/* CI/CD + Agent side-by-side */}
        <div className={styles.row}>
          <div className={styles.col2}>
            <PipelineStatus runs={data.pipelines} />
          </div>
          <div className={styles.col1}>
            <AgentPanel initialLogs={data.agent_logs} />
          </div>
        </div>

        {/* Finance metrics full width */}
        <FinanceMetrics metrics={data.finance_metrics} />
      </main>
    </div>
  )
}

function SummaryCard({
  label, value, sub, color,
}: { label: string; value: number; sub: string; color: string }) {
  return (
    <div className={styles.summaryCard}>
      <span className={styles.summaryValue} style={{ color }}>{value}</span>
      <span className={styles.summaryLabel}>{label}</span>
      <span className={styles.summarySub}>{sub}</span>
    </div>
  )
}
