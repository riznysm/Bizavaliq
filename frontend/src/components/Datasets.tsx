
import { useState } from 'react'
import type { FormEvent, DragEvent } from 'react'

import { uploadDataset } from '../api'
import type { Dataset } from '../api'

import { dateLabel } from '../format'


const MAX_FILE_SIZE = 5 * 1024 * 1024


type Props = {
  datasets: Dataset[]
  uploading: boolean
  loading: boolean
  listFailed: boolean
  onBusyChange: (busy: boolean) => void
  onImported: (id: number) => void
  onSelect: (id: number) => void
}


export default function Datasets({
  datasets,
  uploading,
  loading,
  listFailed,
  onBusyChange,
  onImported,
  onSelect
}: Props) {

  const [file, setFile] = useState<File | null>(null)
  const [name, setName] = useState('')
  const [search, setSearch] = useState('')
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)


  function selectFiles(files: FileList | null) {

    if (!files?.length || uploading) return

    setError('')
    setFile(null)

    if (files.length !== 1) {
      setError('Select one file at a time.')
      return
    }

    const selected = files[0]

    if (!/\.(csv|xlsx)$/i.test(selected.name)) {
      setError('Choose a CSV or XLSX file.')
      return
    }

    if (!selected.size) {
      setError('The selected file is empty.')
      return
    }

    if (selected.size > MAX_FILE_SIZE) {
      setError('The file must not exceed 5 MiB.')
      return
    }

    setFile(selected)

    setName(current =>
      current.trim() ||
      selected.name
        .replace(/\.(csv|xlsx)$/i, '')
        .replace(/[-_]+/g, ' ')
        .slice(0, 150)
    )
  }


  function handleDrop(
    event: DragEvent<HTMLLabelElement>
  ) {

    event.preventDefault()

    setDragging(false)

    selectFiles(event.dataTransfer.files)
  }


  async function handleUpload(
    event: FormEvent<HTMLFormElement>
  ) {

    event.preventDefault()

    if (uploading) return

    setError('')

    if (!file) {
      setError('Select a business data file first.')
      return
    }

    if (!name.trim() || name.trim().length > 150) {
      setError(
        'Enter a dataset name of 1 to 150 characters.'
      )
      return
    }

    const form = new FormData()

    form.append('file', file)
    form.append('dataset_name', name.trim())

    onBusyChange(true)

    try {

      const result = await uploadDataset(form)

      onImported(result.dataset_id)

    } catch (error) {

      setError(
        error instanceof Error
          ? error.message
          : 'Unable to import the dataset.'
      )

    } finally {

      onBusyChange(false)
    }
  }


  const filtered = datasets.filter(dataset =>
    dataset.dataset_name
      .toLowerCase()
      .includes(search.trim().toLowerCase())
  )


  return (

    <div className="dataset-layout">

      <section className="panel">

        <div className="panel-heading">

          <h2>Import a dataset</h2>

          <p>
            Add a product-level sales summary
            to generate a report.
          </p>

        </div>


        <form
          className="upload-form"
          onSubmit={handleUpload}
        >

          <label htmlFor="dataset-name">
            Dataset name
          </label>

          <input
            id="dataset-name"
            value={name}
            onChange={event =>
              setName(event.target.value)
            }
            placeholder="e.g. December sales"
            maxLength={150}
            disabled={uploading}
            required
          />


          <label
            className={
              `dropzone ${dragging ? 'drag-active' : ''}`
            }

            onDragOver={event => {

              event.preventDefault()

              event.dataTransfer.dropEffect =
                uploading ? 'none' : 'copy'

              if (!uploading) {
                setDragging(true)
              }
            }}

            onDragLeave={event => {

              if (
                !(
                  event.relatedTarget instanceof Node &&
                  event.currentTarget.contains(
                    event.relatedTarget
                  )
                )
              ) {
                setDragging(false)
              }
            }}

            onDrop={handleDrop}
          >

            <input
              className="file-input"
              type="file"
              accept=".csv,.xlsx"
              aria-label="Choose business data file"
              aria-describedby="file-requirements"
              disabled={uploading}

              onChange={event => {

                selectFiles(event.target.files)

                event.target.value = ''
              }}
            />

            <svg
              width="28"
              height="28"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <path d="M12 16V4m-5 5 5-5 5 5M4 16v4h16v-4" />
            </svg>

            <strong>
              {file
                ? 'Choose a different file'
                : 'Choose a file'}
            </strong>

            <span className="muted">
              or drag and drop it here
            </span>

            <small
              id="file-requirements"
              className="muted"
            >
              CSV or XLSX · Up to 5 MiB
            </small>

          </label>


          {file && (

            <div className="selected-file">

              <div
                className="file-info"
                role="status"
              >

                <strong>{file.name}</strong>

                <small className="muted">

                  {(file.size / 1024).toFixed(1)} KB
                  {' · Ready to import'}

                </small>

              </div>

              <button
                className="secondary-button"
                type="button"
                disabled={uploading}
                onClick={() => {

                  setFile(null)
                  setError('')

                }}
              >

                Remove

              </button>

            </div>

          )}


          <div className="format-guide">

            <strong>File requirements</strong>

            <div className="column-tags">

              <code>name</code>
              <code>revenue</code>
              <code>expenses</code>

            </div>

            <small className="muted">

              One summary row per product.
              Use non-negative monetary values
              with up to two decimal places.

            </small>

            <a
              className="text-link"
              href="/sample-sales.csv"
              download
            >

              Download sample CSV

            </a>

          </div>


          <button
            className="primary-button"
            type="submit"
            disabled={uploading || !file}
          >

            {uploading
              ? 'Importing...'
              : 'Import dataset'}

          </button>


          {uploading && (

            <p className="muted" role="status">

              Validating and saving your business data.

            </p>

          )}


          {error && (

            <div className="form-error" role="alert">

              {error}

            </div>

          )}

        </form>

      </section>


      <section className="panel">

        <div className="table-heading">

          <div className="panel-heading">

            <h2>Dataset library</h2>

            <p>
              {filtered.length} of
              {' '}{datasets.length} datasets
            </p>

          </div>

          <input
            className="search"
            type="search"
            aria-label="Search datasets"
            placeholder="Search datasets..."
            value={search}
            onChange={event =>
              setSearch(event.target.value)
            }
          />

        </div>


        {filtered.map(dataset => (

          <div
            className="dataset-row"
            key={dataset.dataset_id}
          >

            <div className="file-info">

              <strong>
                {dataset.dataset_name}
              </strong>

              <small className="muted">

                Imported{' '}
                {dateLabel(dataset.created_at)}

              </small>

            </div>

            <button
              className="secondary-button"
              disabled={uploading}
              onClick={() =>
                onSelect(dataset.dataset_id)
              }
            >

              View report

            </button>

          </div>

        ))}


        {loading && (

          <p role="status">
            Loading datasets...
          </p>

        )}


        {!loading &&
          !listFailed &&
          !filtered.length && (

          <div className="library-empty">

            <strong>

              {datasets.length
                ? 'No matching datasets'
                : 'No datasets yet'}

            </strong>

            <p className="muted">

              {datasets.length
                ? 'Try a different search.'
                : 'Import your first dataset to get started.'}

            </p>

          </div>

        )}

      </section>

    </div>

  )
}
