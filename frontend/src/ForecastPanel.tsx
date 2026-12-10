import { API_URL } from './api'
import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'

import AnalyticsPanel from './AnalyticsPanel'

type AnswerMode = 'local' | 'cloud'

type Reference = {
  title: string
  content: string
}

type KnowledgeResponse = {
  answer: string
  references: Reference[]
  model: string
  mode: AnswerMode
  retrieval: 'local' | 'vector'
  notice: string
}

const SUGGESTIONS = [
  'How can I improve business profit?',
  'Why is cash flow important?',
  'How can I reduce unnecessary expenses?',
  'How should I investigate unusual business activity?'
]

function KnowledgeAssistant() {
  const [question, setQuestion] = useState('')
  const [submitted, setSubmitted] = useState('')

  const [result, setResult] =
    useState<KnowledgeResponse | null>(null)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const requestRef =
    useRef<AbortController | null>(null)

  useEffect(() => {
    return () => requestRef.current?.abort()
  }, [])

  const canAsk = !loading

  async function ask(text: string) {
    const value = text.trim()

    if (
      !canAsk ||
      value.length < 3 ||
      value.length > 500
    ) {
      return
    }

    const controller = new AbortController()
    requestRef.current = controller

    setQuestion(value)
    setSubmitted(value)
    setResult(null)
    setError('')
    setLoading(true)

    try {
      const response = await fetch(
        `${API_URL}/api/knowledge/ask`,
        {
          method: 'POST',
          credentials: 'include',

          headers: {
            'Content-Type': 'application/json'
          },

          body: JSON.stringify({
            question: value,
            mode: 'local'
          }),

          signal: controller.signal
        }
      )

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
            : 'Unable to retrieve business guidance.'
        )
      }

      const data: KnowledgeResponse =
        await response.json()

      if (!controller.signal.aborted) {
        setResult(data)
      }

    } catch (err) {
      if (!controller.signal.aborted) {
        setError(
          err instanceof Error
            ? err.message
            : 'Unable to reach the knowledge service.'
        )
      }

    } finally {
      if (!controller.signal.aborted) {
        setLoading(false)
      }
    }
  }

  function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()
    void ask(question)
  }

  return (
    <section
      className="panel"
      style={{ marginTop: 24 }}
      aria-labelledby="knowledge-heading"
      aria-busy={loading}
    >
      <div className="panel-heading">
        <span className="eyebrow">
          Business knowledge
        </span>

        <h2 id="knowledge-heading">
          Business Assistant
        </h2>

        <p>
          Search the built-in knowledge library for general business guidance.
        </p>
      </div>

      <form
        className="upload-form"
        onSubmit={handleSubmit}
      >
        <label htmlFor="knowledge-question">
          What would you like to understand?
        </label>

        <textarea
          id="knowledge-question"
          rows={4}
          maxLength={500}
          minLength={3}
          required
          value={question}
          disabled={loading}
          placeholder="Ask a question about business performance..."
          onChange={event =>
            setQuestion(event.target.value)
          }
          style={{
            width: '100%',
            boxSizing: 'border-box',
            padding: 14,
            borderRadius: 7,
            border: '1px solid var(--border)',
            background: 'var(--surface)',
            color: 'var(--text)',
            font: 'inherit',
            resize: 'vertical'
          }}
        />

        <small className="muted">
          {question.length}/500 characters
        </small>

        <button
          className="primary-button"
          type="submit"
          disabled={
            !canAsk ||
            question.trim().length < 3
          }
        >
          {loading
            ? 'Preparing guidance...'
            : 'Get business guidance'}
        </button>
      </form>

      <div style={{ marginTop: 24 }}>
        <strong>Suggested questions</strong>

        <div
          style={{
            display: 'grid',
            gap: 8,
            marginTop: 12
          }}
        >
          {SUGGESTIONS.map(item => (
            <button
              key={item}
              type="button"
              className="secondary-button"
              disabled={!canAsk}
              onClick={() => void ask(item)}
              style={{
                textAlign: 'left',
                whiteSpace: 'normal'
              }}
            >
              {item}
            </button>
          ))}
        </div>
      </div>

      {loading && (
        <p
          role="status"
          style={{ marginTop: 20 }}
        >
          Finding relevant business guidance.
        </p>
      )}

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {result && (
        <div
          aria-live="polite"
          style={{ marginTop: 24 }}
        >
          {result.notice && (
            <div className="notice neutral">
              {result.notice}
            </div>
          )}

          <small className="muted">
            {result.mode === 'cloud'
              ? 'Enhanced AI answer'
              : 'Local knowledge answer'}
          </small>

          <h3 style={{ marginTop: 8 }}>
            {submitted}
          </h3>

          <p
            style={{
              whiteSpace: 'pre-wrap',
              lineHeight: 1.8
            }}
          >
            {result.answer}
          </p>

          {result.references.length > 0 && (
            <>
              <h3>Reference material</h3>

              {result.references.map(
                (reference, index) => (
                  <details
                    key={`${reference.title}-${index}`}
                    style={{
                      padding: '12px 0',
                      borderBottom:
                        '1px solid var(--border)'
                    }}
                  >
                    <summary style={{
                      cursor: 'pointer'
                    }}>
                      {reference.title}
                    </summary>

                    <p className="muted">
                      {reference.content}
                    </p>
                  </details>
                )
              )}
            </>
          )}

          <p
            className="muted"
            style={{
              marginTop: 20,
              fontSize: 12
            }}
          >
            Educational guidance only.
            Review the reference material before
            making important business decisions.
          </p>
        </div>
      )}
    </section>
  )
}

export default function ForecastPanel() {
  return (
    <>
      <AnalyticsPanel />

      <KnowledgeAssistant />
    </>
  )
}