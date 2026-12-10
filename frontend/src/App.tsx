
import { useEffect, useState } from 'react'

import {
  ApiError,
  getDatasets,
  getCurrentUser,
  logoutAccount,
  SESSION_EXPIRED_EVENT
} from './api'

import type {
  Dataset,
  User
} from './api'

import AuthPage from './components/AuthPage'

import Datasets from './components/Datasets'

import Overview from './components/Overview'

import DashboardSkeleton from './components/DashboardSkeleton'

import './App.css'

import './Auth.css'


type View = 'overview' | 'datasets'

type Theme = 'light' | 'dark'


type Session =
  | { status: 'loading' }
  | { status: 'signing-out' }
  | {
      status: 'signed-out'
      notice: string
    }
  | {
      status: 'signed-in'
      user: User
    }
  | {
      status: 'error'
      message: string
    }


type WorkspaceProps = {
  user: User
  theme: Theme
  onToggleTheme: () => void
  onSignOut: () => void
}


function AccountMenu({
  user,
  importing,
  onSignOut
}: {
  user: User
  importing: boolean
  onSignOut: () => void
}) {

  const initials = user.full_name

    .trim()

    .split(/\s+/)

    .slice(0, 2)

    .map(part =>
      part.charAt(0).toUpperCase()
    )

    .join('')


  return (

    <details className="account-menu">

      <summary>
        <span className="account-menu-label">Account menu</span>

        <span
          className="account-avatar"
          aria-hidden="true"
        >

          {initials}

        </span>


        <span className="account-name">

          {user.full_name}

        </span>


        <svg
          className="account-chevron"
          viewBox="0 0 24 24"
          aria-hidden="true"
        >

          <path d="m6 9 6 6 6-6" />

        </svg>

      </summary>


      <div className="account-popover">

        <strong>{user.full_name}</strong>

        <small>{user.email}</small>

        <button
          type="button"
          className="secondary-button"
          disabled={importing}
          onClick={onSignOut}
        >

          Sign out

        </button>

        {importing && (

          <small>

            Finish importing your dataset
            before signing out.

          </small>

        )}

      </div>

    </details>
  )
}


function Workspace({
  user,
  theme,
  onToggleTheme,
  onSignOut
}: WorkspaceProps) {

  const [view, setView] =
    useState<View>('overview')

  const [datasets, setDatasets] =
    useState<Dataset[]>([])

  const [selectedId, setSelectedId] =
    useState<number | null>(null)

  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [refresh, setRefresh] = useState(0)
  const [loaded, setLoaded] = useState(false)
  const [importing, setImporting] = useState(false)


  useEffect(() => {

    const controller = new AbortController()

    getDatasets(controller.signal)

      .then(items => {

        if (controller.signal.aborted) return

        setDatasets(items)

        setError('')

        setSelectedId(current =>

          items.some(
            item => item.dataset_id === current
          )

            ? current

            : items[0]?.dataset_id ?? null

        )

        setLoaded(true)

      })

      .catch(error => {

        if (controller.signal.aborted) return

        setError(
          error instanceof Error
            ? error.message
            : 'Unable to load datasets.'
        )

        setLoaded(true)

      })

    return () => controller.abort()

  }, [refresh])


  function refreshLibrary() {

    setLoaded(false)

    setError('')

    setRefresh(value => value + 1)
  }


  function openReport(id: number) {

    setSelectedId(id)

    setView('overview')
  }


  function handleImported(id: number) {

    setNotice('Dataset imported successfully.')

    refreshLibrary()

    openReport(id)
  }


  const selected = datasets.find(
    dataset => dataset.dataset_id === selectedId
  )


  return (

    <div
      className="app-shell"
      data-theme={theme}
    >

      <a
        className="skip-link"
        href="#main-content"
      >

        Skip to content

      </a>


      <aside className="sidebar no-print">

        <div className="brand">

          <img
            src="/bizavaliq.svg"
            width="34"
            height="34"
            alt=""
          />

          <span>Bizavaliq</span>

        </div>


        <p className="nav-label">

          Workspace

        </p>


        <nav aria-label="Main navigation">

          <button
            className={
              `nav ${
                view === 'overview' ? 'active' : ''
              }`
            }

            aria-current={
              view === 'overview'
                ? 'page'
                : undefined
            }

            disabled={importing}

            onClick={() => setView('overview')}
          >

            <svg
              viewBox="0 0 24 24"
              aria-hidden="true"
            >

              <rect
                x="3"
                y="3"
                width="7"
                height="7"
                rx="1"
              />

              <rect
                x="14"
                y="3"
                width="7"
                height="7"
                rx="1"
              />

              <rect
                x="3"
                y="14"
                width="7"
                height="7"
                rx="1"
              />

              <rect
                x="14"
                y="14"
                width="7"
                height="7"
                rx="1"
              />

            </svg>

            Overview

          </button>


          <button
            className={
              `nav ${
                view === 'datasets' ? 'active' : ''
              }`
            }

            aria-current={
              view === 'datasets'
                ? 'page'
                : undefined
            }

            disabled={importing}

            onClick={() => setView('datasets')}
          >

            <svg
              viewBox="0 0 24 24"
              aria-hidden="true"
            >

              <ellipse
                cx="12"
                cy="5"
                rx="8"
                ry="3"
              />

              <path
                d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"
              />

            </svg>

            Datasets

          </button>

        </nav>


        <div className="sidebar-footer">

          Private workspace

          <small>Bizavaliq Business Intelligence</small>

        </div>

      </aside>


      <main
        id="main-content"
        className="main-content"
      >

        <header className="topbar no-print">

          <span className="muted">

            Workspace / {
              view === 'overview'
                ? 'Overview'
                : 'Datasets'
            }

          </span>


          <div className="account-controls">

            <button
              type="button"
              className="secondary-button"
              onClick={onToggleTheme}
            >

              {theme === 'light'

                ? 'Dark mode'

                : 'Light mode'}

            </button>


            <AccountMenu
              user={user}
              importing={importing}
              onSignOut={onSignOut}
            />

          </div>

        </header>


        <div className="page-heading no-print">

          <div>

            <h1>

              {view === 'overview'

                ? 'Business overview'

                : 'Datasets'}

            </h1>

            <p className="muted">

              {view === 'overview'

                ? 'Review your financial performance.'

                : 'Import and manage your business information.'}

            </p>

          </div>


          {view === 'overview' && (

            <button
              className="primary-button"
              disabled={importing}

              onClick={() =>
                setView('datasets')
              }
            >

              Import dataset

            </button>

          )}

        </div>


        {notice && (

          <div
            className="success-notice no-print"
            role="status"
          >

            {notice}

            <button
              className="secondary-button"
              onClick={() => setNotice('')}
            >

              Dismiss

            </button>

          </div>

        )}


        {error && (

          <div
            className="form-error no-print"
            role="alert"
          >

            {error}

            <button
              className="secondary-button"
              onClick={refreshLibrary}
            >

              Retry

            </button>

          </div>

        )}


        {view === 'overview' ? (

          <>

            <div className="dataset-selector no-print">

              <label htmlFor="selected-dataset">

                Dataset

              </label>


              <select
                id="selected-dataset"

                value={selected?.dataset_id ?? ''}

                disabled={
                  !loaded || !datasets.length
                }

                onChange={event =>
                  setSelectedId(
                    Number(event.target.value)
                  )
                }
              >

                {!selected && (

                  <option value="">

                    {loaded

                      ? 'No dataset selected'

                      : 'Loading datasets...'}

                  </option>

                )}


                {datasets.map(dataset => (

                  <option
                    key={dataset.dataset_id}
                    value={dataset.dataset_id}
                  >

                    {dataset.dataset_name}

                  </option>

                ))}

              </select>

            </div>


            {!loaded ? (

              <DashboardSkeleton />

            ) : selected ? (

              <Overview
                key={selected.dataset_id}
                dataset={selected}
              />

            ) : !error && (

              <section className="panel empty-state">

                <h2>No datasets yet</h2>

                <p className="muted">

                  Import your first business dataset
                  to create a report.

                </p>

                <button
                  className="primary-button"
                  onClick={() => setView('datasets')}
                >

                  Import dataset

                </button>

              </section>

            )}

          </>

        ) : (

          <Datasets
            datasets={datasets}
            uploading={importing}
            loading={!loaded}
            listFailed={Boolean(error)}
            onBusyChange={setImporting}
            onImported={handleImported}
            onSelect={openReport}
          />

        )}

      </main>

    </div>

  )
}


function App() {

  const [theme, setTheme] = useState<Theme>(

    () =>
      localStorage.getItem('bizavaliq-theme') === 'dark'
        ? 'dark'
        : 'light'
  )


  const [session, setSession] =
    useState<Session>({
      status: 'loading'
    })


  const [attempt, setAttempt] = useState(0)


  useEffect(() => {

    function handleExpiredSession() {

      setSession(current => {

        if (current.status !== 'signed-in') {

          return current
        }

        return {

          status: 'signed-out',

          notice:
            'Your session has ended. Sign in to continue.'

        }
      })
    }


    window.addEventListener(
      SESSION_EXPIRED_EVENT,
      handleExpiredSession
    )


    return () => {

      window.removeEventListener(
        SESSION_EXPIRED_EVENT,
        handleExpiredSession
      )
    }

  }, [])


  useEffect(() => {

    const controller = new AbortController()

    getCurrentUser(controller.signal)

      .then(user => {

        if (controller.signal.aborted) return

        setSession({
          status: 'signed-in',
          user
        })

      })

      .catch(error => {

        if (controller.signal.aborted) return

        if (
          error instanceof ApiError &&
          error.status === 401
        ) {

          setSession({
            status: 'signed-out',
            notice: ''
          })

          return
        }


        setSession({

          status: 'error',

          message:
            error instanceof Error
              ? error.message
              : 'Unable to check your session.'

        })

      })

    return () => controller.abort()

  }, [attempt])


  function toggleTheme() {

    const next =
      theme === 'light'
        ? 'dark'
        : 'light'

    setTheme(next)

    localStorage.setItem(
      'bizavaliq-theme',
      next
    )
  }


  function handleSignedIn(user: User) {

    setSession({
      status: 'signed-in',
      user
    })
  }


  function retrySession() {

    setSession({
      status: 'loading'
    })

    setAttempt(value => value + 1)
  }


  async function handleSignOut() {

    setSession({
      status: 'signing-out'
    })

    try {

      await logoutAccount()

      setSession({

        status: 'signed-out',

        notice: 'You have signed out successfully.'

      })

    } catch (error) {

      setSession({

        status: 'error',

        message:
          error instanceof Error
            ? `Sign out could not be confirmed. ${error.message}`
            : 'Sign out could not be confirmed.'

      })
    }
  }


  if (session.status === 'signed-in') {

    return (

      <Workspace
        key={session.user.user_id}
        user={session.user}
        theme={theme}
        onToggleTheme={toggleTheme}
        onSignOut={handleSignOut}
      />

    )
  }


  if (session.status === 'signed-out') {

    return (

      <AuthPage
        theme={theme}
        onToggleTheme={toggleTheme}
        onSignedIn={handleSignedIn}
        initialNotice={session.notice}
      />

    )
  }


  return (

    <div
      className="auth-status-shell"
      data-theme={theme}
    >

      <section className="auth-status-card">

        <img
          src="/bizavaliq.svg"
          width="48"
          height="48"
          alt="Bizavaliq"
        />


        {session.status === 'error' ? (

          <>

            <h1>Connection unavailable</h1>

            <p role="alert">

              {session.message}

            </p>

            <button
              className="auth-submit"
              onClick={retrySession}
            >

              Try again

            </button>

          </>

        ) : (

          <div role="status">

            <h1>

              {session.status === 'signing-out'

                ? 'Signing out...'

                : 'Opening Bizavaliq...'}

            </h1>

            <p>

              {session.status === 'signing-out'

                ? 'Ending your current session.'

                : 'Checking your workspace session.'}

            </p>

            <span
              className="auth-spinner"
              aria-hidden="true"
            />

          </div>

        )}

      </section>

    </div>

  )
}


export default App
