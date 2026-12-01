import { useEffect, useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  AlertTriangle,
  ArrowRight,
  BarChart3,
  Bell,
  BriefcaseBusiness,
  CheckCircle2,
  Clock3,
  Download,
  FileSpreadsheet,
  FileText,
  LayoutDashboard,
  ShieldCheck,
  TrendingUp,
  Search,
  Database,
  Menu,
  X,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { NavLink, Route, Routes, useLocation, useNavigate, useSearchParams } from 'react-router-dom'

type WorkflowStep = {
  name: string
  status: 'pending' | 'in_progress' | 'completed' | 'failed'
}

type AuditStatus = {
  audit_id: string
  status: 'queued' | 'processing' | 'completed' | 'failed'
  progress: number
  stage?: string | null
  workflow: WorkflowStep[]
  dataset_name?: string
  error?: string | null
  report_path?: string | null
}

type AuditRecord = {
  audit_id: string
  status: 'queued' | 'processing' | 'completed' | 'failed'
  progress: number
  dataset_name?: string
  source_file?: string
  created_at: string
  updated_at: string
  summary?: Record<string, number | string | null>
  metadata?: Record<string, number | string | null>
  findings?: Array<Record<string, any>>
  risk_data?: Record<string, any>
  management_actions?: Array<Record<string, any>>
  narrative?: Record<string, any>
  validation?: Record<string, any>
  report_path?: string | null
  report_available?: boolean
  transaction_count?: number
  transactions?: Array<Record<string, any>>
  workflow?: WorkflowStep[]
  error?: string | null
}

type AuditHistoryResponse = {
  audits: AuditRecord[]
  total: number
  limit: number
  skip: number
}

type AuditTransactionsResponse = {
  audit_id: string
  transactions: Array<Record<string, any>>
  total: number
  skip: number
  limit: number
}

type ApiError = { detail?: string }

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const formatNumber = (value: number | string | null | undefined) => {
  const numeric = Number(value ?? 0)
  return new Intl.NumberFormat('en-IN').format(numeric)
}

const fetchJson = async <T,>(input: string): Promise<T> => {
  const response = await fetch(`${API_BASE}${input}`)
  if (!response.ok) {
    const errorBody: ApiError = await response.json().catch(() => ({}))
    throw new Error(errorBody.detail || 'Request failed')
  }
  return response.json() as Promise<T>
}

const getStoredAuditId = () => localStorage.getItem('audit-id')
const setStoredAuditId = (auditId: string) => localStorage.setItem('audit-id', auditId)

function useSelectedAuditId() {
  const [searchParams] = useSearchParams()
  return searchParams.get('audit_id') || getStoredAuditId()
}

const auditPath = (path: string, auditId: string) =>
  `${path}?audit_id=${encodeURIComponent(auditId)}`

const workflowLabel = [
  'Planner Agent',
  'Data Agent',
  'Risk Agent',
  'Findings Agent',
  'Report Writer Agent',
  'Validation Agent',
]

const statusColors: Record<string, string> = {
  completed: 'bg-emerald-100 text-emerald-700 ring-emerald-200',
  in_progress: 'bg-blue-100 text-blue-700 ring-blue-200',
  pending: 'bg-slate-100 text-slate-600 ring-slate-200',
  failed: 'bg-red-100 text-red-700 ring-red-200',
}

function useAudit(auditId?: string | null) {
  return useQuery({
    queryKey: ['audit', auditId],
    enabled: Boolean(auditId),
    queryFn: async () => {
      if (!auditId) throw new Error('Audit ID missing')
      return fetchJson<AuditRecord>(`/api/audits/${encodeURIComponent(auditId)}?include_transactions=false`)
    },
  })
}

function DashboardShell({ children }: { children: React.ReactNode }) {
  const [mobileOpen, setMobileOpen] = useState(false)
  const location = useLocation()

  const navItems = [
    { href: '/', label: 'Overview', Icon: LayoutDashboard },
    { href: '/dashboard', label: 'Dashboard', Icon: BarChart3 },
    { href: '/new-audit', label: 'New Audit', Icon: FileSpreadsheet },
    { href: '/audit-processing', label: 'Audit Processing', Icon: CheckCircle2 },
    { href: '/audit-results', label: 'Audit Results', Icon: TrendingUp },
    { href: '/findings', label: 'Findings', Icon: AlertTriangle },
    { href: '/transactions', label: 'Transaction Explorer', Icon: Database },
    { href: '/reports', label: 'Reports', Icon: FileText },
    { href: '/audit-history', label: 'Audit History', Icon: Clock3 },
  ]

  useEffect(() => {
    setMobileOpen(false)
  }, [location.pathname])

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">
      <div className="flex min-h-screen">
        <aside className="hidden w-72 shrink-0 border-r border-slate-200 bg-slate-950 text-slate-100 lg:block">
          <div className="flex h-20 items-center gap-3 border-b border-slate-800 px-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-lg font-semibold text-white">
              A
            </div>
            <div>
              <div className="text-xs uppercase tracking-[0.24em] text-slate-400">Audit</div>
              <div className="text-base font-semibold">Control Center</div>
            </div>
          </div>

          <nav className="space-y-2 px-4 py-6">
            {navItems.map(({ href, label, Icon }) => (
              <NavLink
                key={href}
                to={href}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                    isActive ? 'bg-blue-600 text-white' : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                {label}
              </NavLink>
            ))}
          </nav>
        </aside>

        <div className="flex min-w-0 flex-1 flex-col">
          <header className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-4 shadow-sm lg:px-8">
            <div className="flex items-center gap-3">
              <button
                type="button"
                className="inline-flex h-10 w-10 items-center justify-center rounded-lg border border-slate-200 text-slate-700 lg:hidden"
                onClick={() => setMobileOpen(true)}
                aria-label="Open menu"
              >
                <Menu className="h-5 w-5" />
              </button>
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Retail Audit</p>
                <h1 className="text-lg font-semibold text-slate-900">Enterprise Risk Monitoring</h1>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button type="button" className="inline-flex h-10 w-10 items-center justify-center rounded-full border border-slate-200 bg-slate-50 text-slate-600">
                <Bell className="h-4 w-4" />
              </button>
              <div className="hidden items-center gap-3 rounded-full border border-slate-200 bg-slate-50 px-3 py-2 md:flex">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-blue-600 text-sm font-semibold text-white">NB</div>
                <div>
                  <div className="text-sm font-semibold text-slate-800">Nayana B S</div>
                  <div className="text-xs text-slate-500">Risk Lead</div>
                </div>
              </div>
            </div>
          </header>

          {mobileOpen && (
            <div className="fixed inset-0 z-40 bg-slate-950/50 lg:hidden">
              <div className="absolute left-0 top-0 h-full w-72 bg-slate-950 p-4 text-slate-100">
                <div className="mb-6 flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 font-semibold">A</div>
                    <div>
                      <div className="text-xs uppercase tracking-[0.22em] text-slate-400">Audit</div>
                      <div className="font-semibold">Control Center</div>
                    </div>
                  </div>
                  <button type="button" onClick={() => setMobileOpen(false)} className="rounded-lg border border-slate-700 p-2 text-slate-200">
                    <X className="h-4 w-4" />
                  </button>
                </div>
                <nav className="space-y-2">
                  {navItems.map(({ href, label, Icon }) => (
                    <NavLink
                      key={href}
                      to={href}
                      className={({ isActive }) =>
                        `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium ${
                          isActive ? 'bg-blue-600 text-white' : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                        }`
                      }
                    >
                      <Icon className="h-4 w-4" />
                      {label}
                    </NavLink>
                  ))}
                </nav>
              </div>
            </div>
          )}

          <main className="flex-1 p-4 md:p-6 lg:p-8">{children}</main>
        </div>
      </div>
    </div>
  )
}

function PageHeader({ title, subtitle }: { title: string; subtitle: string }) {
  return (
    <div className="mb-6">
      <p className="text-xs font-medium uppercase tracking-[0.22em] text-blue-600">Monitoring</p>
      <h2 className="mt-2 text-3xl font-semibold tracking-tight text-slate-900">{title}</h2>
      <p className="mt-2 text-sm text-slate-600">{subtitle}</p>
    </div>
  )
}

function StatCard({ title, value, detail, accent }: { title: string; value: string; detail: string; accent: string }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex items-center justify-between">
        <span className="text-sm font-medium text-slate-500">{title}</span>
        <span className={`inline-flex h-9 w-9 items-center justify-center rounded-xl ${accent}`}>
          <TrendingUp className="h-4 w-4" />
        </span>
      </div>
      <div className="text-3xl font-semibold tracking-tight text-slate-900">{value}</div>
      <div className="mt-2 text-xs text-slate-500">{detail}</div>
    </div>
  )
}

function SummarySection({ audit }: { audit?: AuditRecord | undefined }) {
  const summary = audit?.summary || audit?.metadata || {}
  const cards = [
    { title: 'Total Transactions', value: formatNumber(summary.report_population ?? summary.total_population ?? 0), detail: 'Current population', accent: 'bg-blue-100 text-blue-700' },
    { title: 'CA FAIL', value: formatNumber(summary.ca_fail ?? 0), detail: 'Control exceptions', accent: 'bg-red-100 text-red-700' },
    { title: 'CA PASS', value: formatNumber(summary.ca_pass ?? 0), detail: 'Successful checks', accent: 'bg-emerald-100 text-emerald-700' },
    { title: 'ML High', value: formatNumber(summary.ml_high ?? 0), detail: 'High-risk model score', accent: 'bg-amber-100 text-amber-700' },
    { title: 'Integrated High', value: formatNumber(summary.integrated_high ?? 0), detail: 'High-risk exposures', accent: 'bg-orange-100 text-orange-700' },
    { title: 'Average Risk Score', value: `${Number(summary.average_ml_risk_score ?? 0).toFixed(2)}`, detail: 'Mean ML risk score', accent: 'bg-violet-100 text-violet-700' },
  ]

  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      {cards.map((card) => (
        <StatCard key={card.title} {...card} />
      ))}
    </div>
  )
}

function LandingPage() {
  const navigate = useNavigate()
  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-slate-200 bg-gradient-to-r from-slate-900 via-slate-800 to-blue-900 p-8 text-white shadow-sm">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <p className="text-xs uppercase tracking-[0.22em] text-blue-200">Retail Trading Risk Copilot</p>
            <h2 className="mt-3 text-4xl font-semibold tracking-tight text-white">Agentic audit intelligence for faster, smarter control decisions.</h2>
            <p className="mt-4 max-w-xl text-sm text-slate-200">
              Monitor transaction risk, control failures, and management actions from one enterprise-grade control center.
            </p>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row">
            <button type="button" onClick={() => navigate('/new-audit')} className="inline-flex items-center justify-center rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-500">
              Start new audit
            </button>
            <button type="button" onClick={() => navigate('/dashboard')} className="inline-flex items-center justify-center rounded-xl border border-slate-600 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10">
              Open dashboard
            </button>
          </div>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <ShieldCheck className="mb-4 h-9 w-9 rounded-xl bg-blue-100 p-2 text-blue-700" />
          <div className="text-lg font-semibold text-slate-900">Continuous auditing</div>
          <p className="mt-2 text-sm text-slate-600">Monitor 14 active control rules for real-time assurance and operational risk exposure.</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <BriefcaseBusiness className="mb-4 h-9 w-9 rounded-xl bg-emerald-100 p-2 text-emerald-700" />
          <div className="text-lg font-semibold text-slate-900">ML-powered scoring</div>
          <p className="mt-2 text-sm text-slate-600">Combine model-driven risk scoring with control outcomes to surface high-risk transactions.</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <FileText className="mb-4 h-9 w-9 rounded-xl bg-violet-100 p-2 text-violet-700" />
          <div className="text-lg font-semibold text-slate-900">Board-ready reporting</div>
          <p className="mt-2 text-sm text-slate-600">Generate actionable findings, recommendations, and final audit reports without changing the underlying engine.</p>
        </div>
      </div>
    </div>
  )
}

function DashboardPage() {
  const auditId = getStoredAuditId()
  const { data: audit, isLoading, error } = useAudit(auditId)

  const riskData = useMemo(() => {
    const metadata = audit?.metadata || audit?.summary || {}
    return [
      { name: 'Integrated HIGH', value: Number(metadata.integrated_high ?? 0) },
      { name: 'Integrated LOW', value: Number(metadata.integrated_low ?? 0) },
    ]
  }, [audit])

  const ruleData = useMemo(() => {
    const metadata = audit?.metadata || audit?.summary || {}
    return [
      { name: 'CA FAIL', value: Number(metadata.ca_fail ?? 0) },
      { name: 'CA PASS', value: Number(metadata.ca_pass ?? 0) },
      { name: 'ML HIGH', value: Number(metadata.ml_high ?? 0) },
      { name: 'ML NORMAL', value: Number(metadata.ml_normal ?? 0) },
    ]
  }, [audit])

  if (isLoading) return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">Loading dashboard…</div>
  if (error || !audit) return <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-700">No audit data available. Upload an Excel file to begin.</div>

  const metadata = audit.metadata || audit.summary || {}

  return (
    <div className="space-y-6">
      <PageHeader title="Executive Dashboard" subtitle="Current audit health based on the live engine output and generated findings." />
      <SummarySection audit={audit} />

      <div className="grid gap-6 xl:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 text-sm font-semibold text-slate-700">Risk Distribution</div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={riskData} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={52} outerRadius={90}>
                  <Cell fill="#2563eb" />
                  <Cell fill="#94a3b8" />
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 text-sm font-semibold text-slate-700">Control Diagnostics</div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={ruleData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" radius={[8, 8, 0, 0]} fill="#2563eb" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <div className="text-sm font-semibold text-slate-700">Recent Audit Information</div>
          <div className="rounded-full bg-blue-50 px-2.5 py-1 text-xs font-medium text-blue-700">{audit.status}</div>
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border border-slate-200 p-4">
            <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Population</div>
            <div className="mt-2 text-2xl font-semibold text-slate-900">{formatNumber(metadata.report_population ?? metadata.total_population ?? 0)}</div>
          </div>
          <div className="rounded-xl border border-slate-200 p-4">
            <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Rule Failures</div>
            <div className="mt-2 text-2xl font-semibold text-slate-900">{formatNumber(metadata.rule_violations ?? 0)}</div>
          </div>
          <div className="rounded-xl border border-slate-200 p-4">
            <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Active Findings</div>
            <div className="mt-2 text-2xl font-semibold text-slate-900">{formatNumber(metadata.active_findings ?? 0)}</div>
          </div>
        </div>
      </div>
    </div>
  )
}

function NewAuditPage() {
  const navigate = useNavigate()
  const [file, setFile] = useState<File | null>(null)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!file) {
      setMessage('Please select an Excel file first.')
      return
    }

    setLoading(true)
    setMessage('Uploading and starting the audit workflow…')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch(`${API_BASE}/api/audits`, {
        method: 'POST',
        body: formData,
      })

      const data = await response.json().catch(() => ({}))

      if (!response.ok) {
        throw new Error(data.detail || 'Upload failed')
      }

      const auditId = data.audit_id as string
      setStoredAuditId(auditId)
      setMessage('Audit started successfully. Redirecting to processing status…')
      navigate('/audit-processing')
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Audit could not be started.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="New Audit" subtitle="Upload a fresh retail dataset and start the live Agentic AI audit workflow." />

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <form onSubmit={handleSubmit} className="space-y-6">
          <label className="block rounded-2xl border-2 border-dashed border-slate-300 p-8 text-center transition hover:border-blue-400 hover:bg-blue-50/30">
            <input type="file" accept=".xlsx,.xls" className="hidden" onChange={(event) => setFile(event.target.files?.[0] ?? null)} />
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-xl bg-blue-100 text-blue-700">
              <FileSpreadsheet className="h-6 w-6" />
            </div>
            <div className="mt-4 text-lg font-semibold text-slate-900">Drag and drop or browse Excel files</div>
            <div className="mt-2 text-sm text-slate-500">Supported formats: .xlsx and .xls</div>
            <div className="mt-4 text-sm font-medium text-blue-700">{file ? file.name : 'No file selected'}</div>
          </label>

          <div className="flex flex-wrap items-center gap-3">
            <button type="submit" disabled={loading || !file} className="inline-flex items-center justify-center rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-300">
              {loading ? 'Running audit…' : 'Run Audit'}
            </button>
            {file && (
              <span className="text-sm text-slate-500">{file.size} bytes</span>
            )}
          </div>

          {message && <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">{message}</div>}
        </form>
      </div>
    </div>
  )
}

function AuditProcessingPage() {
  const auditId = getStoredAuditId()
  const navigate = useNavigate()
  const [status, setStatus] = useState<AuditStatus | null>(null)

  useEffect(() => {
    if (!auditId) return

    const poll = async () => {
      try {
        const next = await fetchJson<AuditStatus>(`/api/audits/${auditId}/status`)
        setStatus(next)
      } catch (error) {
        console.error(error)
      }
    }

    poll()
    const interval = window.setInterval(poll, 2000)
    return () => window.clearInterval(interval)
  }, [auditId])

  const workflow = status?.workflow?.length ? status.workflow : workflowLabel.map((name) => ({ name, status: 'pending' }))
  const isDone = status?.status === 'completed'

  return (
    <div className="space-y-6">
      <PageHeader title="Audit Processing" subtitle="The system is executing the live six-agent workflow against the uploaded dataset." />

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="text-xs uppercase tracking-[0.22em] text-slate-500">Current Audit</div>
            <div className="mt-1 text-xl font-semibold text-slate-900">{status?.dataset_name || 'Awaiting dataset'}</div>
          </div>
          <div className="inline-flex items-center rounded-full bg-blue-100 px-3 py-1 text-sm font-medium text-blue-700">
            {status?.status || 'queued'}
          </div>
        </div>

        <div className="mb-6">
          <div className="mb-2 flex items-center justify-between text-sm text-slate-600">
            <span>Workflow progress</span>
            <span>{status?.progress ?? 0}%</span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
            <div className="h-full rounded-full bg-blue-600 transition-all" style={{ width: `${status?.progress ?? 0}%` }} />
          </div>
        </div>

        <div className="space-y-3">
          {workflow.map((step) => (
            <div key={step.name} className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 p-3">
              <div className="flex items-center gap-3">
                <span className={`inline-flex h-7 w-7 items-center justify-center rounded-full text-xs font-semibold ${statusColors[step.status] || 'bg-slate-100 text-slate-600'}`}>
                  {step.status === 'completed' ? '✓' : step.status === 'in_progress' ? '…' : step.status === 'failed' ? '!' : '•'}
                </span>
                <span className="font-medium text-slate-800">{step.name}</span>
              </div>
              <span className={`rounded-full px-2 py-1 text-[11px] font-medium ring-1 ring-inset ${statusColors[step.status] || 'bg-slate-100 text-slate-600 ring-slate-200'}`}>
                {step.status}
              </span>
            </div>
          ))}
        </div>

        {status?.error && <div className="mt-6 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{status.error}</div>}
        {isDone && (
          <div className="mt-6 flex flex-wrap gap-3">
            <button type="button" onClick={() => navigate('/audit-results')} className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white">
              Review results <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

function AuditResultsPage() {
  const auditId = useSelectedAuditId()
  const navigate = useNavigate()
  const { data: audit, isLoading, error } = useAudit(auditId)

  if (isLoading) return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">Loading results…</div>
  if (error || !audit) return <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-700">No audit results found yet.</div>

  const metadata = audit.metadata || audit.summary || {}
  const riskChart = [
    { name: 'HIGH', value: Number(metadata.integrated_high ?? 0) },
    { name: 'LOW', value: Number(metadata.integrated_low ?? 0) },
  ]
  const caChart = [
    { name: 'FAIL', value: Number(metadata.ca_fail ?? 0) },
    { name: 'PASS', value: Number(metadata.ca_pass ?? 0) },
  ]
  const mlChart = [
    { name: 'High', value: Number(metadata.ml_high ?? 0) },
    { name: 'Normal', value: Number(metadata.ml_normal ?? 0) },
  ]

  return (
    <div className="space-y-6">
      <PageHeader title="Audit Results" subtitle={`Saved summary and risk metrics for ${audit.dataset_name || audit.audit_id}.`} />
      <div className="flex flex-wrap gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <button type="button" onClick={() => navigate(auditPath('/findings', audit.audit_id))} className="rounded-xl border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">View Findings</button>
        <button type="button" onClick={() => navigate(auditPath('/transactions', audit.audit_id))} className="rounded-xl border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">Explore Transactions</button>
        {audit.report_available !== false && audit.report_path && (
          <a href={`${API_BASE}/api/audits/${encodeURIComponent(audit.audit_id)}/report`} className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white">
            <Download className="h-4 w-4" /> Download Report
          </a>
        )}
      </div>
      <SummarySection audit={audit} />

      <div className="grid gap-6 xl:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 text-sm font-semibold text-slate-700">Integrated Risk</div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={riskChart}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#2563eb" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 text-sm font-semibold text-slate-700">CA Results</div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={caChart}>
                <defs>
                  <linearGradient id="ca-gradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#16a34a" stopOpacity={0.7} />
                    <stop offset="95%" stopColor="#16a34a" stopOpacity={0.1} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Area type="monotone" dataKey="value" stroke="#16a34a" fill="url(#ca-gradient)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 text-sm font-semibold text-slate-700">ML Results</div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={mlChart}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#8b5cf6" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="mb-4 text-sm font-semibold text-slate-700">Audit Metadata</div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <div><div className="text-xs uppercase tracking-[0.2em] text-slate-500">Source File</div><div className="mt-2 text-sm text-slate-900">{audit.source_file || metadata.source_file || '—'}</div></div>
          <div><div className="text-xs uppercase tracking-[0.2em] text-slate-500">Status</div><div className="mt-2 text-sm text-slate-900">{audit.status}</div></div>
          <div><div className="text-xs uppercase tracking-[0.2em] text-slate-500">Average Risk</div><div className="mt-2 text-sm text-slate-900">{Number(metadata.average_ml_risk_score ?? 0).toFixed(2)}</div></div>
          <div><div className="text-xs uppercase tracking-[0.2em] text-slate-500">QC</div><div className="mt-2 text-sm text-slate-900">{metadata.qc_status || 'PASSED'}</div></div>
        </div>
      </div>
    </div>
  )
}

function FindingsPage() {
  const auditId = useSelectedAuditId()
  const { data: audit, isLoading, error } = useAudit(auditId)
  const [query, setQuery] = useState('')

  if (isLoading) return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">Loading findings…</div>
  if (error || !audit) return <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-700">No findings available for the current audit.</div>

  const findings = (audit.findings || []).filter((finding) => {
    const text = `${finding.Rule || finding.rule || ''} ${finding.Severity || finding.severity || ''} ${finding.Recommended_Action || finding.recommended_action || ''}`.toLowerCase()
    return text.includes(query.toLowerCase())
  })

  return (
    <div className="space-y-6">
      <PageHeader title="Findings" subtitle={`Saved findings for ${audit.dataset_name || audit.audit_id}.`} />

      <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input value={query} onChange={(event) => setQuery(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-10 pr-3 text-sm text-slate-700 outline-none ring-0 placeholder:text-slate-400 focus:border-blue-400" placeholder="Search findings, rule IDs, or recommendations" />
        </div>
      </div>

      <div className="space-y-4">
        {findings.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">No findings match the current filter.</div>
        ) : findings.map((finding, index) => (
          <div key={`${finding.Finding_ID || finding.finding_id || index}`} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
              <div>
                <div className="text-xs uppercase tracking-[0.2em] text-slate-500">{finding.Rule || finding.rule || 'Rule'}</div>
                <div className="mt-1 text-xl font-semibold text-slate-900">{finding.Finding_ID || finding.finding_id || `Finding ${index + 1}`}</div>
              </div>
              <span className="inline-flex w-fit rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-700 ring-1 ring-inset ring-amber-200">
                {finding.Severity || finding.severity || 'Medium'}
              </span>
            </div>
            <div className="mt-5 grid gap-4 md:grid-cols-3">
              <div>
                <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Affected Transactions</div>
                <div className="mt-2 text-lg font-semibold text-slate-900">{finding.Affected_Transactions ?? finding.affected_transactions ?? 0}</div>
              </div>
              <div>
                <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Affected Percentage</div>
                <div className="mt-2 text-lg font-semibold text-slate-900">{Number(finding.Affected_Percentage ?? finding.affected_percentage ?? 0).toFixed(2)}%</div>
              </div>
              <div>
                <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Responsible Function</div>
                <div className="mt-2 text-lg font-semibold text-slate-900">{finding.Responsible_Function || finding.responsible_function || 'Operations'}</div>
              </div>
            </div>
            <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Significance</div>
              <div className="mt-2 text-sm text-slate-700">{finding.Audit_Significance || finding.audit_significance || 'Management attention required.'}</div>
            </div>
            <div className="mt-4 rounded-xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Recommendation</div>
              <div className="mt-2 text-sm text-slate-700">{finding.Recommended_Action || finding.recommended_action || 'Review the affected transactions and initiate corrective controls.'}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

function TransactionsPage() {
  const auditId = useSelectedAuditId()
  const [query, setQuery] = useState('')
  const [page, setPage] = useState(0)
  const pageSize = 50
  const { data, isLoading, error } = useQuery({
    queryKey: ['transactions', auditId, page],
    enabled: Boolean(auditId),
    queryFn: async () => {
      if (!auditId) throw new Error('Audit ID missing')
      return fetchJson<AuditTransactionsResponse>(
        `/api/audits/${encodeURIComponent(auditId)}/transactions?skip=${page * pageSize}&limit=${pageSize}`,
      )
    },
  })

  if (isLoading) return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">Loading transactions…</div>
  if (error) return <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-700">{error instanceof Error ? error.message : 'Could not load transactions.'}</div>
  if (!auditId) return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">Select an audit from Audit History to view its transactions.</div>

  const transactions = (data?.transactions || []).filter((row) => {
    const text = JSON.stringify(row).toLowerCase()
    return text.includes(query.toLowerCase())
  })

  const columns = Object.keys(data?.transactions[0] || {}).slice(0, 8)

  return (
    <div className="space-y-6">
      <PageHeader title="Transaction Explorer" subtitle={`Viewing a page of transactions for audit ${auditId}.`} />

      <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input value={query} onChange={(event) => setQuery(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-10 pr-3 text-sm text-slate-700 outline-none focus:border-blue-400" placeholder="Search this page by ID, status, or amount" />
        </div>
      </div>

      {data?.total === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">No transactions are stored for this audit.</div>
      ) : (
      <div className="rounded-2xl border border-slate-200 bg-white p-3 shadow-sm">
        <div className="table-scroll">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                {columns.map((column) => (
                  <th key={column} className="px-4 py-3 font-medium">{column}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {transactions.length === 0 ? (
                <tr><td colSpan={Math.max(columns.length, 1)} className="px-4 py-6 text-center text-slate-500">No transactions on this page match the search.</td></tr>
              ) : transactions.map((row, index) => (
                <tr key={`${row.Transaction_ID || row.transaction_id || index}`} className="bg-white hover:bg-slate-50">
                  {columns.map((column) => (
                    <td key={`${column}-${index}`} className="px-4 py-3 text-slate-700">
                      {String(row[column] ?? '—')}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 px-4 py-3 text-sm text-slate-600">
          <span>
            Showing {data ? data.skip + 1 : 0}–{Math.min((data?.skip || 0) + (data?.transactions.length || 0), data?.total || 0)} of {formatNumber(data?.total || 0)} transactions
            {query && `; ${formatNumber(transactions.length)} match this page`}
          </span>
          <div className="flex gap-2">
            <button type="button" disabled={page === 0} onClick={() => setPage((current) => Math.max(0, current - 1))} className="rounded-lg border border-slate-200 px-3 py-1.5 disabled:cursor-not-allowed disabled:opacity-50">Previous</button>
            <button type="button" disabled={(data?.skip || 0) + (data?.transactions.length || 0) >= (data?.total || 0)} onClick={() => setPage((current) => current + 1)} className="rounded-lg border border-slate-200 px-3 py-1.5 disabled:cursor-not-allowed disabled:opacity-50">Next</button>
          </div>
        </div>
      </div>
      )}
    </div>
  )
}

function ReportsPage() {
  const auditId = useSelectedAuditId()
  const { data: audit, isLoading, error } = useAudit(auditId)

  if (isLoading) return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">Loading report metadata…</div>
  if (error || !audit) return <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-700">No report is available yet.</div>

  return (
    <div className="space-y-6">
      <PageHeader title="Reports" subtitle="View or download the existing DOCX report created by the validated audit flow." />

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="text-xs uppercase tracking-[0.22em] text-slate-500">Report Status</div>
            <div className="mt-1 text-xl font-semibold text-slate-900">{audit.status === 'completed' ? 'Generated successfully' : 'Not yet generated'}</div>
          </div>
          {audit.report_path && (
            <a href={`${API_BASE}/api/audits/${auditId}/report`} target="_blank" rel="noreferrer" className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white">
              <Download className="h-4 w-4" />
              Download DOCX
            </a>
          )}
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border border-slate-200 p-4">
            <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Dataset</div>
            <div className="mt-2 text-sm text-slate-900">{audit.dataset_name || audit.source_file || '—'}</div>
          </div>
          <div className="rounded-xl border border-slate-200 p-4">
            <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Generated</div>
            <div className="mt-2 text-sm text-slate-900">{audit.updated_at ? new Date(audit.updated_at).toLocaleString() : '—'}</div>
          </div>
          <div className="rounded-xl border border-slate-200 p-4">
            <div className="text-xs uppercase tracking-[0.2em] text-slate-500">Findings</div>
            <div className="mt-2 text-sm text-slate-900">{(audit.findings || []).length}</div>
          </div>
        </div>
      </div>
    </div>
  )
}

function AuditHistoryPage() {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const pageSize = 10
  const { data, isLoading, error, refetch, isFetching } = useQuery({
    queryKey: ['audit-history', page],
    queryFn: () => fetchJson<AuditHistoryResponse>(`/api/audits?limit=${pageSize}&skip=${page * pageSize}`),
  })
  const audits = data?.audits || []
  const total = data?.total || 0
  const pageCount = Math.max(1, Math.ceil(total / pageSize))

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <PageHeader title="Audit History" subtitle="Browse audit runs saved in MongoDB and open results, findings, transactions, or reports for a specific run." />
        <button type="button" onClick={() => void refetch()} disabled={isFetching} className="mb-6 inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 shadow-sm hover:bg-slate-50 disabled:opacity-60">
          <Database className="h-4 w-4" /> {isFetching ? 'Refreshing…' : 'Refresh'}
        </button>
      </div>

      {isLoading ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 text-slate-600">Loading saved audits…</div>
      ) : error ? (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-700">
          <div>{error instanceof Error ? error.message : 'Could not load audit history.'}</div>
          <button type="button" onClick={() => void refetch()} className="mt-3 rounded-lg border border-red-200 bg-white px-3 py-1.5 text-sm font-semibold">Try again</button>
        </div>
      ) : total === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
          <FileText className="mx-auto h-8 w-8 text-slate-400" />
          <div className="mt-3 font-semibold text-slate-900">No audits yet</div>
          <p className="mt-1 text-sm text-slate-600">Completed and in-progress audits will appear here after they are saved.</p>
        </div>
      ) : (
        <>
          <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
            <table className="min-w-[1050px] divide-y divide-slate-200 text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-4 py-3 font-medium">Dataset / Audit ID</th>
                  <th className="px-4 py-3 font-medium">Audit date</th>
                  <th className="px-4 py-3 font-medium">Status</th>
                  <th className="px-4 py-3 font-medium">Transactions</th>
                  <th className="px-4 py-3 font-medium">CA fail / pass</th>
                  <th className="px-4 py-3 font-medium">ML high / avg risk</th>
                  <th className="px-4 py-3 font-medium">Report</th>
                  <th className="px-4 py-3 font-medium">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {audits.map((audit) => {
                  const summary = audit.summary || audit.metadata || {}
                  const createdAt = audit.created_at ? new Date(audit.created_at) : null
                  const dateLabel = createdAt && !Number.isNaN(createdAt.getTime()) ? createdAt.toLocaleString() : '—'
                  const statusStyle = audit.status === 'completed'
                    ? 'bg-emerald-100 text-emerald-700'
                    : audit.status === 'failed'
                      ? 'bg-red-100 text-red-700'
                      : 'bg-blue-100 text-blue-700'

                  return (
                    <tr key={audit.audit_id} className="align-top hover:bg-slate-50/70">
                      <td className="max-w-64 px-4 py-4">
                        <div className="font-semibold text-slate-900">{audit.dataset_name || audit.source_file || 'Unnamed dataset'}</div>
                        <div className="mt-1 break-all font-mono text-xs text-slate-500" title={audit.audit_id}>{audit.audit_id}</div>
                      </td>
                      <td className="whitespace-nowrap px-4 py-4 text-slate-600">{dateLabel}</td>
                      <td className="px-4 py-4"><span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${statusStyle}`}>{audit.status}</span></td>
                      <td className="px-4 py-4 font-medium text-slate-800">{formatNumber(audit.transaction_count)}</td>
                      <td className="whitespace-nowrap px-4 py-4 text-slate-700">{formatNumber(summary.ca_fail ?? summary.ca_fail_transactions)} / {formatNumber(summary.ca_pass ?? summary.ca_pass_transactions)}</td>
                      <td className="whitespace-nowrap px-4 py-4 text-slate-700">{formatNumber(summary.ml_high ?? summary.ml_high_risk_transactions)} / {Number(summary.average_ml_risk_score ?? 0).toFixed(2)}</td>
                      <td className="px-4 py-4">
                        {audit.report_available ? <span className="font-medium text-emerald-700">Available</span> : <span className="text-slate-500">Unavailable</span>}
                      </td>
                      <td className="px-4 py-4">
                        <div className="flex flex-wrap gap-2">
                          <button type="button" onClick={() => navigate(auditPath('/audit-results', audit.audit_id))} className="rounded-lg bg-blue-600 px-2.5 py-1.5 text-xs font-semibold text-white hover:bg-blue-500">View Details</button>
                          <button type="button" onClick={() => navigate(auditPath('/findings', audit.audit_id))} className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100">Findings</button>
                          <button type="button" onClick={() => navigate(auditPath('/transactions', audit.audit_id))} className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100">Transactions</button>
                          {audit.report_available && (
                            <a href={`${API_BASE}/api/audits/${encodeURIComponent(audit.audit_id)}/report`} className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100">
                              <Download className="h-3.5 w-3.5" /> Report
                            </a>
                          )}
                        </div>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-600">
            <span>Showing {data!.skip + 1}–{Math.min(data!.skip + audits.length, total)} of {formatNumber(total)} audits</span>
            <div className="flex items-center gap-2">
              <button type="button" disabled={page === 0} onClick={() => setPage((current) => Math.max(0, current - 1))} className="rounded-lg border border-slate-200 px-3 py-1.5 disabled:cursor-not-allowed disabled:opacity-50">Previous</button>
              <span>Page {page + 1} of {pageCount}</span>
              <button type="button" disabled={page + 1 >= pageCount} onClick={() => setPage((current) => current + 1)} className="rounded-lg border border-slate-200 px-3 py-1.5 disabled:cursor-not-allowed disabled:opacity-50">Next</button>
            </div>
          </div>
        </>
      )}
    </div>
  )
}

function App() {
  return (
    <DashboardShell>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/new-audit" element={<NewAuditPage />} />
        <Route path="/audit-processing" element={<AuditProcessingPage />} />
        <Route path="/audit-results" element={<AuditResultsPage />} />
        <Route path="/findings" element={<FindingsPage />} />
        <Route path="/transactions" element={<TransactionsPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/audit-history" element={<AuditHistoryPage />} />
      </Routes>
    </DashboardShell>
  )
}

export default App
