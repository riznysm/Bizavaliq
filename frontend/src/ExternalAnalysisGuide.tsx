import { useState } from 'react'

const ANALYSIS_PROMPT = `Review the supplied business report.

1. Summarize revenue, expenses, profit and profit margin.
2. Identify the strongest and weakest products if product-level information is available.
3. Identify unusual changes only when comparable historical records are available.
4. Suggest practical actions to improve business performance.
5. Explain the limitations of the available information.

Use only the supplied data for financial facts.

Check calculations, distinguish facts from suggestions, and do not invent missing information.`

export default function ExternalAnalysisGuide() {
  const [status, setStatus] = useState('')

  async function copyPrompt() {
    try {
      await navigator.clipboard.writeText(
        ANALYSIS_PROMPT
      )

      setStatus(
        'Analysis prompt copied.'
      )
    } catch {
      setStatus(
        'Select and copy the prompt manually below.'
      )
    }
  }

  return (
    <section
      className="panel no-print"
      aria-labelledby="external-analysis-heading"
    >
      <div className="panel-heading">

        <span className="eyebrow">
          Report resources
        </span>

        <h2 id="external-analysis-heading">
          Independent report review
        </h2>

        <p>
          Export your business report for further
          review, documentation or discussion.
          You control how and where your exported
          information is used.
        </p>

      </div>

      <ol className="review-steps">

        <li>
          Download the CSV report or save
          the financial report as a PDF.
        </li>

        <li>
          Review the report and verify
          the financial calculations.
        </li>

        <li>
          Remove confidential information
          before sharing the report with others.
        </li>

        <li>
          Use the optional review prompt
          as a structured analysis checklist.
        </li>

      </ol>

      <div className="notice neutral">

        <strong>
          Your data remains under your control
        </strong>

        <p>
          Bizavaliq does not automatically
          transmit exported reports to third-party
          services. Review confidential financial
          records, customer details and personal
          information before sharing any report.
        </p>

      </div>

      <div className="upload-form report-review-form">

        <label htmlFor="external-analysis-prompt">
          Optional analysis prompt
        </label>

        <textarea
          id="external-analysis-prompt"
          value={ANALYSIS_PROMPT}
          readOnly
          rows={10}
        />

        <div className="actions">

          <button
            type="button"
            className="secondary-button"
            onClick={() => void copyPrompt()}
          >
            Copy analysis prompt
          </button>

        </div>

        <p
          className="muted report-review-status"
          role="status"
        >
          {status}
        </p>

        <small className="muted">
          This prompt contains no business data.
          Always verify financial conclusions
          against your original records.
        </small>

      </div>

    </section>
  )
}