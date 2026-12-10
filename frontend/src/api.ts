
export const API_URL = (import.meta.env.VITE_API_URL ?? '').replace(/\/+$/, '')

export const SESSION_EXPIRED_EVENT =
  'bizavaliq:session-expired'

export const MIN_PASSWORD_LENGTH = 8
export const MAX_PASSWORD_LENGTH = 128

let authVersion = 0


export type User = {
  user_id: number
  full_name: string
  email: string
  created_at: string
}


export type RegisterData = {
  full_name: string
  email: string
  password: string
}


export type LoginData = {
  email: string
  password: string
}


export type Dataset = {
  dataset_id: number
  dataset_name: string
  created_at: string
}


export type Product = {
  name: string
  revenue: string
  expenses: string
  profit: string
  status: string
}


export type Report = {
  total_products: number
  total_revenue: string
  total_expenses: string
  total_profit: string
  profit_margin: string | null
  business_status: string
  loss_products: string[]
  products: Product[]
}


type UploadResult = {
  dataset_id: number
  dataset_name: string
  products_imported: number
}


export class ApiError extends Error {

  readonly status: number

  constructor(
    message: string,
    status: number
  ) {

    super(message)

    this.name = 'ApiError'
    this.status = status
  }
}


async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {

  const requestVersion = authVersion

  let response: Response

  try {

    response = await fetch(
      `${API_URL}${path}`,
      {
        ...options,
        credentials: 'include',
        cache: 'no-store'
      }
    )

  } catch (error) {

    if (options?.signal?.aborted) {
      throw error
    }

    throw new Error(
      'Cannot reach the server. Check your connection and try again.',
      { cause: error }
    )
  }


  if (!response.ok) {

    const body = await response.json()
      .catch(() => null)

    if (
      response.status === 401 &&
      path.startsWith('/api/datasets') &&
      requestVersion === authVersion &&
      !options?.signal?.aborted
    ) {

      window.dispatchEvent(
        new Event(SESSION_EXPIRED_EVENT)
      )
    }


    let message =
      `Request failed (${response.status}).`

    if (typeof body?.detail === 'string') {

      message = body.detail

    } else if (response.status === 422) {

      message =
        'Some information is invalid. Check your entries and try again.'
    }

    throw new ApiError(
      message,
      response.status
    )
  }


  return response.json() as Promise<T>
}


export function registerAccount(
  data: RegisterData
): Promise<User> {

  return request<User>(
    '/api/auth/register',
    {
      method: 'POST',

      headers: {
        'Content-Type': 'application/json'
      },

      body: JSON.stringify(data)
    }
  )
}


export async function loginAccount(
  data: LoginData
): Promise<User> {

  const user = await request<User>(
    '/api/auth/login',
    {
      method: 'POST',

      headers: {
        'Content-Type': 'application/json'
      },

      body: JSON.stringify(data)
    }
  )

  authVersion += 1

  return user
}


export function getCurrentUser(
  signal?: AbortSignal
): Promise<User> {

  return request<User>(
    '/api/auth/me',
    { signal }
  )
}


export async function logoutAccount(): Promise<void> {

  await request<{ message: string }>(
    '/api/auth/logout',
    {
      method: 'POST'
    }
  )

  authVersion += 1
}


export async function getDatasets(
  signal?: AbortSignal
): Promise<Dataset[]> {

  const data = await request<{
    datasets: Dataset[]
  }>(
    '/api/datasets',
    { signal }
  )

  return data.datasets
}


export async function getReport(
  id: number,
  signal?: AbortSignal
): Promise<Report> {

  const data = await request<{
    report: Report
  }>(
    `/api/datasets/${id}/analytics`,
    { signal }
  )

  return data.report
}


export function uploadDataset(
  formData: FormData
): Promise<UploadResult> {

  return request<UploadResult>(
    '/api/datasets/upload',
    {
      method: 'POST',
      body: formData
    }
  )
}
