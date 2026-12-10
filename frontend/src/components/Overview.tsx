import { useEffect, useState } from 'react'

import { getReport } from '../api'
import type { Dataset, Product, Report } from '../api'

import {
  money,
  dateLabel,
  downloadReport
} from '../format'

import DashboardSkeleton from './DashboardSkeleton'
import ForecastPanel from '../ForecastPanel'

type SortKey =
  | 'name'
  | 'revenue'
  | 'expenses'
  | 'profit'
  | 'status'

type ChartMetric =
  | 'profit'
  | 'revenue'
  | 'expenses'

type Sort = {
  key: SortKey
  descending: boolean
}

const CHART_METRICS: ChartMetric[] = [
  'profit',
  'revenue',
  'expenses'
]

const COLUMNS: {
  key: SortKey
  label: string
}[] = [
  { key: 'name', label: 'Product' },
  { key: 'revenue', label: 'Revenue' },
  { key: 'expenses', label: 'Expenses' },
  { key: 'profit', label: 'Profit' },
  { key: 'status', label: 'Status' }
]

function Metric({
  label,
  value,
  tone = ''
}: {
  label: string
  value: string
  tone?: string
}) {
  return (
    <article className="metric">
      <span className="metric-label">
        {label}
      </span>

      <strong className={`metric-value ${tone}`}>
        {value}
      </strong>
    </article>
  )
}

function ProfitChart({
  report
}: {
  report: Report
}) {
  const [metric, setMetric] =
    useState<ChartMetric>('profit')

  const [active, setActive] =
    useState<string | null>(null)

  const products = [...report.products]
    .sort(
      (a, b) =>
        Math.abs(Number(b[metric])) -
        Math.abs(Number(a[metric]))
    )
    .slice(0, 8)

  const max = Math.max(
    1,
    ...products.map(
      product => Math.abs(Number(product[metric]))
    )
  )

  const diverging =
    metric === 'profit' &&
    products.some(
      product => Number(product.profit) < 0
    )

  const selected = products.find(
    product => product.name === active
  )

  return (
    <section className="panel chart-panel">

      <div className="table-heading">

        <div className="panel-heading">
          <h2>Product comparison</h2>

          <p>
            Top 8 products by absolute selected value · LKR
          </p>
        </div>

        <div
          className="chart-options"
          aria-label="Chart metric"
        >
          {CHART_METRICS.map(value => (
            <button
              key={value}
              type="button"
              className={
                metric === value ? 'selected' : ''
              }
              aria-pressed={metric === value}
              onClick={() => {
                setMetric(value)
                setActive(null)
              }}
            >
              {value.charAt(0).toUpperCase() +
                value.slice(1)}
            </button>
          ))}
        </div>

      </div>

      <div className="chart-axis">
        <span />

        <div className="axis-labels">
          {diverging && (
            <span>{money(String(-max))}</span>
          )}

          <span>0</span>
          <span>{money(String(max))}</span>
        </div>

        <span />
      </div>

      <div className="chart">

        {products.map(product => {
          const value = Number(product[metric])

          const width =
            `${Math.abs(value) / max * 100}%`

          return (
            <button
              key={product.name}
              type="button"
              className={`chart-row ${
                active === product.name
                  ? 'chart-active'
                  : ''
              }`}
              aria-pressed={
                active === product.name
              }
              onClick={() =>
                setActive(current =>
                  current === product.name
                    ? null
                    : product.name
                )
              }
              title={
                `${product.name}: ${money(product[metric])}`
              }
            >

              <span className="chart-name">
                {product.name}
              </span>

              <span
                className={`chart-track ${
                  diverging ? 'diverging' : ''
                }`}
                aria-hidden="true"
              >

                {diverging && (
                  <span className="chart-negative">
                    {value < 0 && (
                      <span
                        className="bar loss"
                        style={{ width }}
                      />
                    )}
                  </span>
                )}

                <span className="chart-positive">
                  {value >= 0 && (
                    <span
                      className="bar gain"
                      style={{ width }}
                    />
                  )}
                </span>

              </span>

              <span
                className={
                  value < 0 ? 'negative' : ''
                }
              >
                {money(product[metric])}
              </span>

            </button>
          )
        })}

      </div>

      <div
        className="chart-detail"
        aria-live="polite"
      >
        {selected ? (
          <>
            <strong>{selected.name}</strong>

            <span>
              Revenue {money(selected.revenue)}
              {' · '}
              Expenses {money(selected.expenses)}
              {' · '}
              Profit {money(selected.profit)}
            </span>
          </>
        ) : (
          <span className="muted">
            Select a product to review its financial details.
          </span>
        )}
      </div>

    </section>
  )
}

function compare(
  a: Product,
  b: Product,
  key: SortKey
) {
  if (key === 'name' || key === 'status') {
    return a[key].localeCompare(b[key])
  }

  return (
    Math.round(Number(a[key]) * 100) -
    Math.round(Number(b[key]) * 100)
  )
}

export default function Overview({
  dataset
}: {
  dataset: Dataset
}) {
  const [report, setReport] =
    useState<Report | null>(null)

  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)
  const [search, setSearch] = useState('')

  const [onlyLosses, setOnlyLosses] =
    useState(false)

  const [sort, setSort] = useState<Sort>({
    key: 'profit',
    descending: true
  })

  useEffect(() => {
    const controller = new AbortController()

    getReport(
      dataset.dataset_id,
      controller.signal
    )
      .then(value => {
        if (!controller.signal.aborted) {
          setReport(value)
        }
      })
      .catch(error => {
        if (!controller.signal.aborted) {
          setError(
            error instanceof Error
              ? error.message
              : 'Unable to load report.'
          )
        }
      })

    return () => controller.abort()

  }, [dataset.dataset_id, attempt])

  if (error) {
    return (
      <section
        className="panel error-state"
        role="alert"
      >
        <h2>Report unavailable</h2>

        <p>{error}</p>

        <button
          className="secondary-button"
          onClick={() => {
            setError('')
            setReport(null)
            setAttempt(value => value + 1)
          }}
        >
          Try again
        </button>

      </section>
    )
  }

  if (!report) {
    return <DashboardSkeleton />
  }

  const visible = report.products
    .filter(
      product =>
        product.name
          .toLowerCase()
          .includes(search.trim().toLowerCase()) &&
        (
          !onlyLosses ||
          Number(product.profit) < 0
        )
    )
    .sort(
      (a, b) =>
        compare(a, b, sort.key) *
        (sort.descending ? -1 : 1)
    )

  const top = [...report.products]
    .sort(
      (a, b) => compare(b, a, 'revenue')
    )[0]

  return (
    <div className="report-content">

      <div className="report-heading">

        <div>
          <span className="eyebrow">
            Financial report
          </span>

          <h2>{dataset.dataset_name}</h2>

          <p className="muted">
            Imported {dateLabel(dataset.created_at)}
            {' · '}
            {report.total_products} products
            {' · LKR'}
          </p>
        </div>

        <div className="actions no-print">

          <button
            className="secondary-button"
            onClick={() =>
              downloadReport(
                report,
                dataset.dataset_id
              )
            }
          >
            Download CSV
          </button>

          <button
            className="secondary-button"
            onClick={() => window.print()}
          >
            Print / Save PDF
          </button>

        </div>

      </div>

      <section className="metrics">

        <Metric
          label="Total revenue"
          value={money(report.total_revenue)}
        />

        <Metric
          label="Total expenses"
          value={money(report.total_expenses)}
        />

        <Metric
          label="Net profit"
          value={money(report.total_profit)}
          tone={
            Number(report.total_profit) < 0
              ? 'negative'
              : 'positive'
          }
        />

        <Metric
          label="Profit margin"
          value={
            report.profit_margin === null
              ? 'N/A'
              : `${report.profit_margin}%`
          }
        />

      </section>

      <div className="analysis-grid">

        <ProfitChart report={report} />

        <section className="panel">

          <div className="panel-heading">
            <h2>Business health</h2>

            <p>
              Summary of the selected dataset
            </p>
          </div>

          <div className="health-row">
            <span>Overall status</span>

            <strong>
              {report.business_status}
            </strong>
          </div>

          <div className="health-row">
            <span>Highest revenue product</span>

            <strong>
              {top?.name ?? 'N/A'}
            </strong>
          </div>

          <div className="health-row">
            <span>Loss-making products</span>

            <strong
              className={
                report.loss_products.length
                  ? 'negative'
                  : 'positive'
              }
            >
              {report.loss_products.length}
            </strong>
          </div>

          {report.loss_products.length > 0 ? (
            <div className="notice">

              <strong>Requires attention</strong>

              <p>
                {report.loss_products.join(', ')}
                {' recorded a loss.'}
              </p>

            </div>
          ) : (
            <div className="notice neutral">

              <strong>
                No loss-making products
              </strong>

              <p>
                All recorded products broke even
                or generated a profit.
              </p>

            </div>
          )}

        </section>

      </div>

      <div className="no-print">
        <ForecastPanel />
      </div>

      <section className="panel product-panel">

        <div className="table-heading">

          <div className="panel-heading">
            <h2>Product performance</h2>

            <p>
              {visible.length} of{' '}
              {report.products.length} products
            </p>
          </div>

          <div className="actions no-print">

            <input
              className="search"
              type="search"
              aria-label="Search products"
              placeholder="Search products..."
              value={search}
              onChange={event =>
                setSearch(event.target.value)
              }
            />

            <label className="filter">

              <input
                type="checkbox"
                checked={onlyLosses}
                onChange={event =>
                  setOnlyLosses(event.target.checked)
                }
              />

              Losses only

            </label>

          </div>

        </div>

        <div className="table-wrapper">

          <table aria-label="Product performance">

            <thead>
              <tr>

                {COLUMNS.map(column => (
                  <th
                    key={column.key}
                    scope="col"
                    aria-sort={
                      sort.key === column.key
                        ? (
                            sort.descending
                              ? 'descending'
                              : 'ascending'
                          )
                        : 'none'
                    }
                  >

                    <button
                      className="sort-button"
                      onClick={() =>
                        setSort(current => ({
                          key: column.key,

                          descending:
                            current.key === column.key
                              ? !current.descending
                              : ![
                                  'name',
                                  'status'
                                ].includes(column.key)
                        }))
                      }
                    >

                      {column.label}

                      <span aria-hidden="true">
                        {sort.key === column.key
                          ? (
                              sort.descending
                                ? '↓'
                                : '↑'
                            )
                          : '↕'}
                      </span>

                    </button>

                  </th>
                ))}

              </tr>
            </thead>

            <tbody>

              {visible.map(product => (
                <tr key={product.name}>

                  <td>{product.name}</td>

                  <td>
                    {money(product.revenue)}
                  </td>

                  <td>
                    {money(product.expenses)}
                  </td>

                  <td
                    className={
                      Number(product.profit) < 0
                        ? 'negative'
                        : 'positive'
                    }
                  >
                    {money(product.profit)}
                  </td>

                  <td>{product.status}</td>

                </tr>
              ))}

            </tbody>

          </table>

          {!visible.length && (
            <p className="library-empty muted">
              No matching products.
            </p>
          )}

        </div>

        <small className="muted no-print">
          CSV includes every product.
          Printed report includes the currently
          displayed table rows.
        </small>

      </section>

      <footer className="report-footer muted">
        Bizavaliq · Financial summary based on
        imported product records. Revenue forecasts
        use a separate demonstration dataset.
      </footer>

    </div>
  )
}