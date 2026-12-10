
import type { Report } from './api'


export function money(value: string): string {

  const match =
    /^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(value)

  if (!match) {
    return 'Rs. ' + value
  }

  const [, sign, whole, fraction = ''] = match

  const grouped = whole.replace(
    /\B(?=(\d{3})+(?!\d))/g,
    ','
  )

  return `${sign}Rs. ${grouped}.${fraction.padEnd(2, '0')}`
}


export function dateLabel(value: string): string {

  const date = new Date(value)

  return Number.isNaN(date.getTime())
    ? 'Date unavailable'
    : date.toLocaleDateString('en-GB', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        timeZone: 'Asia/Colombo'
      })
}


function csvText(value: string): string {

  const safe =
    /^[\s\uFEFF]*[=+\-@]/.test(value) ||
    /^[\t\r\n]/.test(value)
      ? "'" + value
      : value

  return '"' + safe.replace(/"/g, '""') + '"'
}


export function reportCsv(report: Report): string {

  return '\uFEFF' + [

    'Product,Revenue (LKR),Expenses (LKR),Profit (LKR),Status',

    ...report.products.map(product => [

      csvText(product.name),
      product.revenue,
      product.expenses,
      product.profit,
      csvText(product.status)

    ].join(','))

  ].join('\r\n') + '\r\n'
}


export function downloadReport(
  report: Report,
  datasetId: number
) {

  const blob = new Blob(
    [reportCsv(report)],
    {
      type: 'text/csv;charset=utf-8'
    }
  )

  const url = URL.createObjectURL(blob)

  const link = document.createElement('a')

  link.href = url

  link.download =
    `bizavaliq-dataset-${datasetId}.csv`

  document.body.append(link)

  link.click()

  link.remove()

  window.setTimeout(
    () => URL.revokeObjectURL(url),
    1000
  )
}
