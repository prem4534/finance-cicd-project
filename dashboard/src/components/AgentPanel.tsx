import { useEffect, useRef, useState } from 'react'
import { AgentLogEntry } from '../types'
import styles from './AgentPanel.module.css'

const LEVEL_COLOR: Record<string, string> = {
  info:      '#94a3b8',
  tool_call: '#6366f1',
  result:    '#22c55e',
  error:     '#ef4444',
}

const API = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const WS  = API.replace(/^http/, 'ws')

export default function AgentPanel({ initialLogs }: { initialLogs: AgentLogEntry[] }) {
  const [logs, setLogs] = useState<AgentLogEntry[]>(initialLogs)
  const [instruction, setInstruction] = useState('')
  const [running, setRunning] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    setLogs(initialLogs)
  }, [initialLogs])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  function runAgent() {
    if (!instruction.trim() || running) return
    setRunning(true)

    const ws = new WebSocket(`${WS}/ws/agent`)
    ws.onopen = () => ws.send(JSON.stringify({ instruction }))
    ws.onmessage = (e) => {
      const entry = JSON.parse(e.data)
      if (entry.type === 'done') { setRunning(false); ws.close(); return }
      setLogs((prev) => [...prev.slice(-199), entry])
    }
    ws.onerror = () => setRunning(false)
    ws.onclose = () => setRunning(false)
  }

  return (
    <div className={styles.card}>
      <h2 className={styles.title}>Agent</h2>

      <div className={styles.inputRow}>
        <input
          className={styles.input}
          value={instruction}
          onChange={(e) => setInstruction(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && runAgent()}
          placeholder="e.g. Deploy to staging and check budget variance…"
          disabled={running}
        />
        <button className={styles.btn} onClick={runAgent} disabled={running}>
          {running ? 'Running…' : 'Run'}
        </button>
      </div>

      <div className={styles.logBox}>
        {logs.length === 0 && (
          <p className={styles.empty}>No logs yet. Run an instruction above.</p>
        )}
        {logs.map((log) => (
          <div key={log.id} className={styles.logLine}>
            <span className={styles.ts}>{new Date(log.timestamp).toLocaleTimeString()}</span>
            <span className={styles.level} style={{ color: LEVEL_COLOR[log.level] ?? '#e2e8f0' }}>
              [{log.level.toUpperCase()}]
            </span>
            {log.tool_name && (
              <span className={styles.tool}>{log.tool_name}</span>
            )}
            <span className={styles.msg}>{log.message}</span>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
    </div>
  )
}
