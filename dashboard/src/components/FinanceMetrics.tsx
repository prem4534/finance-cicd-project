import { FinanceMetric } from '../types'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts'
import styles from './FinanceMetrics.module.css'

function TrendArrow({ trend, pct }: { trend: string; pct: number }) {
  const color = trend === 'up' ? '#22c55e' : trend === 'down' ? '#ef4444' : '#94a3b8'
  const arrow = trend === 'up' ? '▲' : trend === 'down' ? '▼' : '—'
  return (
    <span style={{ color, fontSize: '0.8rem', fontWeight: 600 }}>
      {arrow} {Math.abs(pct).toFixed(1)}%
    </span>
  )
}

function fmtValue(value: number, unit: string) {
  if (unit === 'USD') {
    return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(value)
  }
  return `${value.toLocaleString()} ${unit}`
}

export default function FinanceMetrics({ metrics }: { metrics: FinanceMetric[] }) {
  const chartData = metrics.map((m) => ({ name: m.label, value: Math.abs(m.value) }))

  return (
    <div className={styles.wrapper}>
      <div className={styles.card}>
        <h2 className={styles.title}>Finance KPIs</h2>
        <div className={styles.grid}>
          {metrics.map((m) => (
            <div key={m.label} className={styles.kpi}>
              <span className={styles.kpiLabel}>{m.label}</span>
              <span className={styles.kpiValue}>{fmtValue(m.value, m.unit)}</span>
              <TrendArrow trend={m.trend} pct={m.change_pct} />
            </div>
          ))}
        </div>
      </div>

      <div className={styles.card}>
        <h2 className={styles.title}>Metrics Overview</h2>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={chartData} margin={{ top: 4, right: 4, left: 0, bottom: 40 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} angle={-35} textAnchor="end" />
            <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} />
            <Tooltip
              contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
              labelStyle={{ color: '#e2e8f0' }}
            />
            <Bar dataKey="value" fill="#6366f1" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
