import { useEffect, useRef, useState } from 'react'

import ExternalAnalysisGuide from './ExternalAnalysisGuide'

type RevenuePoint = {
  date: string
  revenue: number
}

type HistoryPoint = RevenuePoint & {
  expenses: number
}

type UnusualActivity = {
  date: string
  metric: string
  change: number
  score: number
}

type Analysis = {
  source: string

  history: HistoryPoint[]

  forecast: {
    method: string
    average_error: number
    rmse: number
    model_mae: number
    baseline_mae: number
    predictions: RevenuePoint[]
  }

  anomalies: UnusualActivity[]

  recommendations: string[]
}

type AssistantResponse = {
  answer: string
  source: string
  model: string
  mode: 'local'
}

type QuestionId =
  | 'summary'
  | 'profit'
  | 'loss'
  | 'improve'

const API_URL = (
  import.meta.env.VITE_API_URL ??
  'http://127.0.0.1:8000'
).replace(/\/+$/, '')

const QUESTIONS: {
  id: QuestionId
  text: string
}[] = [
  {
    id: 'summary',
    text: 'How is the sample business performing?'
  },
  {
    id: 'profit',
    text: 'Which sample product earns the most profit?'
  },
  {
    id: 'loss',
    text: 'Where is the sample business losing money?'
  },
  {
    id: 'improve',
    text: 'How can the sample business improve its profit?'
  }
]

function money(value: number) {
  return new Intl.NumberFormat('en-LK', {
    style: 'currency',
    currency: 'LKR',
    maximumFractionDigits: 0
  }).format(value)
}

function monthLabel(value: string) {
  return new Intl.DateTimeFormat('en', {
    month: 'short',
    year: 'numeric',
    timeZone: 'UTC'
  }).format(new Date(value))
}

async function readResponse<T>(
  response: Response
): Promise<T> {
  if (response.status === 401) {
    throw new Error(
      'Please sign in again to continue.'
    )
  }

  if (!response.ok) {
    const body = await response.json()
      .catch(() => null)

    throw new Error(
      typeof body?.detail === 'string'
        ? body.detail
        : 'Unable to complete the request.'
    )
  }

  return response.json()
}

function RevenueChart({
  history,
  forecast
}: {
  history: HistoryPoint[]
  forecast: RevenuePoint[]
}) {
  const recent = history.slice(-12)
  const points = [...recent, ...forecast]

  if (points.length === 0) {
    return (
      <p className="muted">
        No revenue data is available.
      </p>
    )
  }

  const maximum = Math.max(
    1,
    ...points.map(point => point.revenue)
  )

  function coordinates(
    point: RevenuePoint,
    index: number
  ) {
    const x =
      80 +
      index /
      Math.max(points.length - 1, 1) * 560

    const y =
      170 -
      point.revenue / maximum * 145

    return `${x},${y}`
  }

  const historicalLine = recent
    .map(coordinates)
    .join(' ')

  const forecastLine = points
    .map(coordinates)
    .slice(Math.max(recent.length - 1, 0))
    .join(' ')

  return (
    <>
      <svg
        viewBox="0 0 680 210"
        width="100%"
        role="img"
        aria-label="Past and expected revenue"
      >
        {[0, 1, 2, 3].map(index => {
          const y = 25 + index * 145 / 3

          const value =
            maximum * (1 - index / 3)

          return (
            <g key={index}>
              <line
                x1="80"
                x2="650"
                y1={y}
                y2={y}
                stroke="currentColor"
                opacity=".12"
              />

              <text
                x="70"
                y={y + 4}
                fill="currentColor"
                fontSize="10"
                textAnchor="end"
              >
                {new Intl.NumberFormat('en', {
                  notation: 'compact',
                  maximumFractionDigits: 1
                }).format(value)}
              </text>
            </g>
          )
        })}

        <polyline
          points={historicalLine}
          fill="none"
          stroke="#2563eb"
          strokeWidth="3"
          strokeLinejoin="round"
        />

        <polyline
          points={forecastLine}
          fill="none"
          stroke="#16866a"
          strokeWidth="3"
          strokeDasharray="6 5"
          strokeLinejoin="round"
        />

        <text
          x="80"
          y="195"
          fontSize="10"
          fill="currentColor"
        >
          {monthLabel(points[0].date)}
        </text>

        <text
          x="640"
          y="195"
          fontSize="10"
          textAnchor="end"
          fill="currentColor"
        >
          {monthLabel(
            points[points.length - 1].date
          )}
        </text>
      </svg>

      <p className="muted">
        <span style={{ color: '#2563eb' }}>
          Past revenue — solid line
        </span>

        {' · '}

        <span style={{ color: '#16866a' }}>
          Expected revenue — dashed line
        </span>
      </p>
    </>
  )
}

function ForecastResults({
  analysis
}: {
  analysis: Analysis
}) {
  const forecast = analysis.forecast

  const total = forecast.predictions.reduce(
    (sum, point) => sum + point.revenue,
    0
  )

  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>Revenue forecast</h2>

        <p>
          Expected revenue based on historical
          business performance.
        </p>
      </div>

      <section className="metrics">
        <article className="metric">
          <span className="metric-label">
            Total expected revenue
          </span>

          <strong className="metric-value">
            {money(total)}
          </strong>
        </article>

        <article className="metric">
          <span className="metric-label">
            Average forecast error
          </span>

          <strong className="metric-value">
            {money(forecast.average_error)}
          </strong>

          <small className="muted">
            Average difference during validation.
          </small>
        </article>
      </section>

      <RevenueChart
        history={analysis.history}
        forecast={forecast.predictions}
      />

      <div className="table-wrapper">
        <table aria-label="Expected monthly revenue">
          <thead>
            <tr>
              <th scope="col">
                Month
              </th>

              <th scope="col">
                Expected revenue
              </th>
            </tr>
          </thead>

          <tbody>
            {forecast.predictions.map(point => (
              <tr key={point.date}>
                <td>
                  {monthLabel(point.date)}
                </td>

                <td>
                  {money(point.revenue)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <details style={{ marginTop: 20 }}>
        <summary>
          How is this forecast calculated?
        </summary>

        <p className="muted">
          Forecasting approach: {forecast.method}.
        </p>

        <p className="muted">
          We compare forecasting methods using the
          most recent six months of historical data.
          Actual future revenue may differ.
        </p>
      </details>
    </section>
  )
}

function ActivityResults({
  anomalies
}: {
  anomalies: UnusualActivity[]
}) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>Unusual business activity</h2>

        <p>
          Monthly changes that may require
          your attention.
        </p>
      </div>

      {anomalies.length === 0 ? (
        <div className="notice neutral">
          <strong>
            No unusual changes were detected.
          </strong>

          <p>
            Continue monitoring your business
            performance regularly.
          </p>
        </div>
      ) : (
        <div className="table-wrapper">
          <table aria-label="Unusual monthly changes">
            <thead>
              <tr>
                <th scope="col">Month</th>
                <th scope="col">Category</th>
                <th scope="col">Change</th>
              </tr>
            </thead>

            <tbody>
              {anomalies.map(item => (
                <tr
                  key={`${item.date}-${item.metric}`}
                >
                  <td>
                    {monthLabel(item.date)}
                  </td>

                  <td>
                    {item.metric}
                  </td>

                  <td>
                    {item.change >= 0
                      ? 'Increase of '
                      : 'Decrease of '}

                    {money(Math.abs(item.change))}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <p
        className="muted"
        style={{ marginTop: 16 }}
      >
        Unusual changes are signals for review,
        not proof of errors or fraud.
      </p>
    </section>
  )
}

function Recommendations({
  items
}: {
  items: string[]
}) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>Recommended actions</h2>

        <p>
          Practical suggestions based on the
          historical records you analysed.
        </p>
      </div>

      {items.length === 0 ? (
        <p className="muted">
          No additional actions were identified.
        </p>
      ) : (
        <div style={{ display: 'grid', gap: 12 }}>
          {items.map((item, index) => (
            <article
              key={`${index}-${item}`}
              className="notice neutral"
            >
              <strong>
                Action {index + 1}
              </strong>

              <p>{item}</p>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

function BusinessAssistant() {
  const [question, setQuestion] = useState('')

  const [result, setResult] =
    useState<AssistantResponse | null>(null)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const requestRef =
    useRef<AbortController | null>(null)

  useEffect(() => {
    return () => requestRef.current?.abort()
  }, [])

  async function ask(
    id: QuestionId,
    text: string
  ) {
    if (loading) return

    const controller = new AbortController()

    requestRef.current = controller

    setQuestion(text)
    setResult(null)
    setError('')
    setLoading(true)

    try {
      const response = await fetch(
        `${API_URL}/api/assistant/ask`,
        {
          method: 'POST',
          credentials: 'include',

          headers: {
            'Content-Type': 'application/json'
          },

          body: JSON.stringify({
            question_id: id
          }),

          signal: controller.signal
        }
      )

      const data =
        await readResponse<AssistantResponse>(
          response
        )

      if (!controller.signal.aborted) {
        setResult(data)
      }

    } catch (err) {
      if (!controller.signal.aborted) {
        setError(
          err instanceof Error
            ? err.message
            : 'Unable to get an answer.'
        )
      }

    } finally {
      if (!controller.signal.aborted) {
        setLoading(false)
      }
    }
  }

  return (
    <section
      className="panel"
      aria-busy={loading}
    >
      <div className="panel-heading">
        <h2>Sample business insights</h2>

        <p>
          Explore the financial performance
          of a sample business.
          Answers are calculated locally.
        </p>
      </div>

      <div className="notice neutral">
        <strong>
          Sample business demonstration
        </strong>

        <p>
          These questions use fixed sample
          records, not your imported financial
          data. No external AI service is contacted.
        </p>
      </div>

      <div
        style={{
          display: 'grid',
          gap: 10,
          marginTop: 20
        }}
      >
        {QUESTIONS.map(item => (
          <button
            key={item.id}
            type="button"
            className="secondary-button"
            disabled={loading}
            onClick={() => void ask(
              item.id,
              item.text
            )}
            style={{
              textAlign: 'left',
              whiteSpace: 'normal'
            }}
          >
            {item.text}
          </button>
        ))}
      </div>

      {loading && (
        <p role="status">
          Preparing business insights...
        </p>
      )}

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {result && (
        <div
          className="notice neutral"
          aria-live="polite"
          style={{ marginTop: 20 }}
        >
          <strong>{question}</strong>

          <p
            style={{
              whiteSpace: 'pre-wrap',
              lineHeight: 1.8
            }}
          >
            {result.answer}
          </p>

          <small className="muted">
            Calculated from {result.source.toLowerCase()}.
            Suggestions are educational, not predictions.
          </small>
        </div>
      )}
    </section>
  )
}

export default function AnalyticsPanel() {
  const [file, setFile] =
    useState<File | null>(null)

  const [months, setMonths] = useState(6)

  const [analysis, setAnalysis] =
    useState<Analysis | null>(null)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const requestRef =
    useRef<AbortController | null>(null)

  useEffect(() => {
    return () => requestRef.current?.abort()
  }, [])

  async function runAnalysis(
    useSample: boolean
  ) {
    if (loading) return

    if (!useSample && !file) {
      setError(
        'Please select a historical CSV file.'
      )

      return
    }

    const controller = new AbortController()

    requestRef.current = controller

    setLoading(true)
    setError('')
    setAnalysis(null)

    try {
      let response: Response

      if (useSample) {
        response = await fetch(
          `${API_URL}/api/analytics/demo?months=${months}`,
          {
            credentials: 'include',
            signal: controller.signal
          }
        )

      } else {
        const form = new FormData()

        form.append('file', file as File)

        response = await fetch(
          `${API_URL}/api/analytics/history?months=${months}`,
          {
            method: 'POST',
            credentials: 'include',
            body: form,
            signal: controller.signal
          }
        )
      }

      const data =
        await readResponse<Analysis>(response)

      if (!controller.signal.aborted) {
        setAnalysis(data)
      }

    } catch (err) {
      if (!controller.signal.aborted) {
        setError(
          err instanceof Error
            ? err.message
            : 'Unable to analyse your business data.'
        )
      }

    } finally {
      if (!controller.signal.aborted) {
        setLoading(false)
      }
    }
  }

  return (
    <div
      style={{
        display: 'grid',
        gap: 24
      }}
    >
      <section
        className="panel"
        aria-busy={loading}
      >
        <div className="panel-heading">
          <span className="eyebrow">
            Business intelligence
          </span>

          <h2>
            Plan your business ahead
          </h2>

          <p>
            Understand historical performance,
            identify unusual changes and explore
            expected revenue.
          </p>
        </div>

        <div className="upload-form">
          <label htmlFor="historical-file">
            Historical business data
          </label>

          <input
            id="historical-file"
            type="file"
            accept=".csv"
            disabled={loading}
            onChange={event => {
              setFile(
                event.target.files?.[0] ?? null
              )

              setAnalysis(null)
              setError('')
            }}
          />

          <small className="muted">
            CSV file, up to 2 MiB. Provide at least
            24 consecutive months of records.
          </small>

          <details>
            <summary>
              Required file format
            </summary>

            <pre
              style={{
                overflowX: 'auto',
                fontSize: 12
              }}
            >
              {'date,name,revenue,expenses\n'}
              {'2024-01-01,Laptop,150000,105000\n'}
              {'2024-02-01,Laptop,165000,115000'}
            </pre>

            <p className="muted">
              Use complete monthly records.
              The example above shows only
              the required format.
            </p>
          </details>

          <label htmlFor="advanced-period">
            Forecast period
          </label>

          <select
            id="advanced-period"
            value={months}
            disabled={loading}
            onChange={event => {
              setMonths(
                Number(event.target.value)
              )

              setAnalysis(null)
              setError('')
            }}
          >
            <option value={3}>
              3 months
            </option>

            <option value={6}>
              6 months
            </option>

            <option value={12}>
              12 months
            </option>
          </select>

          <div className="actions">
            <button
              type="button"
              className="primary-button"
              disabled={loading || !file}
              onClick={() =>
                void runAnalysis(false)
              }
            >
              Analyse business data
            </button>

            <button
              type="button"
              className="secondary-button"
              disabled={loading}
              onClick={() =>
                void runAnalysis(true)
              }
            >
              Try sample data
            </button>
          </div>
        </div>

        {loading && (
          <p role="status">
            Analysing historical business
            performance...
          </p>
        )}

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        {analysis && (
          <div className="notice neutral">
            <strong>{analysis.source}</strong>

            <p>
              {analysis.history.length} months
              analysed successfully.
            </p>
          </div>
        )}
      </section>

      {analysis && (
        <>
          <ForecastResults
            analysis={analysis}
          />

          <ActivityResults
            anomalies={analysis.anomalies}
          />

          <Recommendations
            items={analysis.recommendations}
          />
        </>
      )}

      <BusinessAssistant />

      <ExternalAnalysisGuide />
    </div>
  )
}