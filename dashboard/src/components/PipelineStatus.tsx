import { PipelineRun } from '../types'
import styles from './PipelineStatus.module.css'

const STATUS_LABEL: Record<string, string> = {
  success: 'Success',
  failure: 'Failed',
  running: 'Running',
  pending: 'Pending',
}

function StatusBadge({ status }: { status: string }) {
  return <span className={`${styles.badge} ${styles[status]}`}>{STATUS_LABEL[status] ?? status}</span>
}

function fmtDuration(s: number | null) {
  if (s === null) return '—'
  if (s < 60) return `${s}s`
  return `${Math.floor(s / 60)}m ${s % 60}s`
}

function fmtDate(iso: string) {
  return new Date(iso).toLocaleString()
}

export default function PipelineStatus({ runs }: { runs: PipelineRun[] }) {
  return (
    <div className={styles.card}>
      <h2 className={styles.title}>CI/CD Pipelines</h2>
      <div className={styles.list}>
        {runs.length === 0 && <p className={styles.empty}>No pipeline runs found.</p>}
        {runs.map((run) => (
          <div key={run.id} className={styles.row}>
            <div className={styles.left}>
              <StatusBadge status={run.status} />
              <span className={styles.name}>{run.name}</span>
            </div>
            <div className={styles.right}>
              <span className={styles.branch}>🌿 {run.branch}</span>
              <span className={styles.meta}>{fmtDuration(run.duration_seconds)}</span>
              <span className={styles.meta}>{fmtDate(run.triggered_at)}</span>
              {run.url && (
                <a href={run.url} target="_blank" rel="noreferrer" className={styles.link}>
                  View ↗
                </a>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
