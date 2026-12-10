
import { useState } from 'react'

import type { FormEvent } from 'react'

import {
  loginAccount,
  registerAccount,
  getCurrentUser,
  MIN_PASSWORD_LENGTH,
  MAX_PASSWORD_LENGTH
} from '../api'

import type { User } from '../api'


type Mode = 'login' | 'register'

type Theme = 'light' | 'dark'


type Props = {
  theme: Theme
  onToggleTheme: () => void
  onSignedIn: (user: User) => void
  initialNotice?: string
}


export default function AuthPage({
  theme,
  onToggleTheme,
  onSignedIn,
  initialNotice = ''
}: Props) {

  const [mode, setMode] =
    useState<Mode>('login')

  const [email, setEmail] = useState('')

  const [showPassword, setShowPassword] =
    useState(false)

  const [busy, setBusy] = useState(false)

  const [error, setError] = useState('')

  const [notice, setNotice] =
    useState(initialNotice)


  const registering = mode === 'register'


  function changeMode(next: Mode) {

    if (busy) return

    setMode(next)

    setError('')
    setNotice('')
    setShowPassword(false)
  }


  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault()

    if (busy) return

    setError('')
    setNotice('')

    const form = event.currentTarget

    const data = new FormData(form)

    const fullName =
      String(data.get('full_name') ?? '').trim()

    const submittedEmail =
      String(data.get('email') ?? '').trim()

    const password =
      String(data.get('password') ?? '')

    const confirmation =
      String(data.get('confirmation') ?? '')


    if (registering && !fullName) {

      setError('Enter your full name.')

      return
    }


    if (!submittedEmail) {

      setError('Enter your email address.')

      return
    }


    if (
      registering &&
      password.length < MIN_PASSWORD_LENGTH
    ) {

      setError(
        `Use at least ${MIN_PASSWORD_LENGTH} characters for your password.`
      )

      return
    }


    if (
      !password ||
      password.length > MAX_PASSWORD_LENGTH
    ) {

      setError('Enter a valid password.')

      return
    }


    if (
      registering &&
      password !== confirmation
    ) {

      setError('Passwords do not match.')

      return
    }


    setBusy(true)


    try {

      if (registering) {

        await registerAccount({
          full_name: fullName,
          email: submittedEmail,
          password
        })

        form.reset()

        setEmail(submittedEmail)

        setMode('login')

        setShowPassword(false)

        setNotice(
          'Your account is ready. Sign in to access your workspace.'
        )

      } else {

        await loginAccount({
          email: submittedEmail,
          password
        })

        const user = await getCurrentUser()

        form.reset()

        onSignedIn(user)
      }

    } catch (error) {

      setError(
        error instanceof Error
          ? error.message
          : 'Unable to complete your request.'
      )

    } finally {

      setBusy(false)
    }
  }


  return (

    <div
      className="auth-shell"
      data-theme={theme}
    >

      <aside className="auth-brand-panel">

        <div className="auth-brand">

          <img
            src="/bizavaliq.svg"
            width="38"
            height="38"
            alt=""
          />

          <span>Bizavaliq</span>

        </div>


        <div className="auth-brand-content">

          <span className="auth-kicker">

            Business intelligence

          </span>

          <h2>

            Understand your business.

          </h2>

          <p>

            Financial reporting and data analysis
            in one private workspace.

          </p>


          <div className="auth-feature-list">

            <div className="auth-feature">

              <svg
                viewBox="0 0 24 24"
                aria-hidden="true"
              >

                <path d="M3 3v18h18" />

                <path d="M7 15l4-5 4 3 6-8" />

              </svg>

              <span>Financial analytics</span>

            </div>


            <div className="auth-feature">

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

              <span>Dataset management</span>

            </div>


            <div className="auth-feature">

              <svg
                viewBox="0 0 24 24"
                aria-hidden="true"
              >

                <rect
                  x="5"
                  y="10"
                  width="14"
                  height="11"
                  rx="2"
                />

                <path
                  d="M8 10V7a4 4 0 0 1 8 0v3"
                />

              </svg>

              <span>Private workspace</span>

            </div>

          </div>

        </div>


        <footer className="auth-brand-footer">

          Turn data into decisions.

        </footer>

      </aside>


      <main className="auth-main">

        <header className="auth-topbar">

          <div className="auth-mobile-brand">

            <img
              src="/bizavaliq.svg"
              width="30"
              height="30"
              alt=""
            />

            <strong>Bizavaliq</strong>

          </div>


          <button
            type="button"
            className="auth-theme-button"
            onClick={onToggleTheme}
          >

            {theme === 'light'
              ? 'Dark mode'
              : 'Light mode'}

          </button>

        </header>


        <section className="auth-content">

          <div className="auth-heading">

            <h1>

              {registering
                ? 'Create an account'
                : 'Sign in'}

            </h1>

            <p>

              {registering

                ? 'Set up your private business workspace.'

                : 'Access your Bizavaliq workspace.'}

            </p>

          </div>


          {notice && (

            <div
              className="auth-notice"
              role="status"
            >

              {notice}

            </div>

          )}


          {error && (

            <div
              className="auth-error"
              role="alert"
            >

              {error}

            </div>

          )}


          <form
            key={mode}
            className="auth-form"
            onSubmit={handleSubmit}
          >

            <fieldset disabled={busy}>

              {registering && (

                <div className="auth-field">

                  <label htmlFor="full-name">

                    Full name

                  </label>

                  <input
                    id="full-name"
                    name="full_name"
                    type="text"
                    autoComplete="name"
                    maxLength={100}
                    placeholder="Your full name"
                    required
                  />

                </div>

              )}


              <div className="auth-field">

                <label htmlFor="auth-email">

                  Email address

                </label>

                <input
                  id="auth-email"
                  name="email"
                  type="email"
                  autoComplete="username"
                  placeholder="you@company.com"
                  maxLength={254}
                  value={email}

                  onChange={event =>
                    setEmail(event.target.value)
                  }

                  required
                />

              </div>


              <div className="auth-field">

                <label htmlFor="auth-password">

                  Password

                </label>

                <div className="password-field">

                  <input
                    id="auth-password"
                    name="password"

                    type={
                      showPassword
                        ? 'text'
                        : 'password'
                    }

                    autoComplete={
                      registering
                        ? 'new-password'
                        : 'current-password'
                    }

                    placeholder="Enter your password"

                    minLength={
                      registering
                        ? MIN_PASSWORD_LENGTH
                        : 1
                    }

                    maxLength={MAX_PASSWORD_LENGTH}

                    aria-describedby={
                      registering
                        ? 'password-hint'
                        : undefined
                    }

                    required
                  />


                  <button
                    className="password-toggle"
                    type="button"

                    onClick={() =>
                      setShowPassword(value => !value)
                    }

                    aria-label={
                      showPassword
                        ? 'Hide password'
                        : 'Show password'
                    }

                    aria-controls={
                      registering
                        ? 'auth-password auth-confirmation'
                        : 'auth-password'
                    }
                  >

                    {showPassword
                      ? 'Hide'
                      : 'Show'}

                  </button>

                </div>


                {registering && (

                  <small id="password-hint">

                    Use 8–128 characters.
                    A longer, unique password is safer.

                  </small>

                )}

              </div>


              {registering && (

                <div className="auth-field">

                  <label htmlFor="auth-confirmation">

                    Confirm password

                  </label>

                  <input
                    id="auth-confirmation"
                    name="confirmation"

                    type={
                      showPassword
                        ? 'text'
                        : 'password'
                    }

                    autoComplete="new-password"
                    placeholder="Re-enter your password"
                    minLength={MIN_PASSWORD_LENGTH}
                    maxLength={MAX_PASSWORD_LENGTH}
                    required
                  />

                </div>

              )}


              <button
                className="auth-submit"
                type="submit"
              >

                {busy && (

                  <span
                    className="auth-spinner"
                    aria-hidden="true"
                  />

                )}

                {busy

                  ? registering
                    ? 'Creating account...'
                    : 'Signing in...'

                  : registering
                    ? 'Create account'
                    : 'Sign in'}

              </button>

            </fieldset>

          </form>


          <div className="auth-switch">

            <span>

              {registering

                ? 'Already registered?'

                : 'New to Bizavaliq?'}

            </span>

            <button
              type="button"
              disabled={busy}

              onClick={() =>
                changeMode(
                  registering
                    ? 'login'
                    : 'register'
                )
              }
            >

              {registering

                ? 'Sign in'

                : 'Create an account'}

            </button>

          </div>

        </section>


        <footer className="auth-footer">

          Bizavaliq · Business intelligence platform

        </footer>

      </main>

    </div>

  )
}
