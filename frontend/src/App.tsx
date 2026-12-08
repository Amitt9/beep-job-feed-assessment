import { useEffect, useState, type FormEvent } from 'react'
import { fetchJobs, type Job } from './api'
import './App.css'

interface SearchFilters {
  city: string
  query: string
  fresherOnly: boolean
}

const initialFilters: SearchFilters = {
  city: '',
  query: '',
  fresherOnly: true,
}

function JobCard({ job }: { job: Job }) {
  const postedDate = new Date(`${job.posted_on}T00:00:00`).toLocaleDateString(
    undefined,
    { year: 'numeric', month: 'short', day: 'numeric' },
  )

  return (
    <article className="job-card">
      <div className="job-details">
        <h3>{job.title}</h3>
        <p className="company">{job.company}</p>
        <dl className="job-meta">
          <div>
            <dt>Location</dt>
            <dd>{job.city}</dd>
          </div>
          <div>
            <dt>Experience</dt>
            <dd>{job.experience}</dd>
          </div>
          <div>
            <dt>Posted</dt>
            <dd>{postedDate}</dd>
          </div>
        </dl>
      </div>
      <a className="apply-link" href={job.url} target="_blank" rel="noopener noreferrer">
        Apply
        <span aria-hidden="true"> ↗</span>
      </a>
    </article>
  )
}

function App() {
  const [filters, setFilters] = useState(initialFilters)
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  async function loadJobs(searchFilters: SearchFilters, initialLoad = false) {
    if (!initialLoad) {
      setLoading(true)
      setError(null)
    }

    try {
      setJobs(await fetchJobs(searchFilters))
    } catch {
      setJobs([])
      setError("We couldn't load jobs. Check that the backend is running and try again.")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void fetchJobs(initialFilters)
      .then(setJobs)
      .catch(() =>
        setError("We couldn't load jobs. Check that the backend is running and try again."),
      )
      .finally(() => setLoading(false))
  }, [])

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void loadJobs(filters)
  }

  function handleClear() {
    setFilters(initialFilters)
    void loadJobs(initialFilters)
  }

  return (
    <main className="page-shell">
      <header className="page-header">
        <p className="eyebrow">JOB FEED</p>
        <h1>Find Your Next Opportunity</h1>
        <p className="subtitle">Explore jobs that match your skills.</p>
      </header>

      <section className="search-panel" aria-label="Search jobs">
        <form onSubmit={handleSubmit}>
          <div className="search-fields">
            <label>
              Job title
              <input
                type="search"
                placeholder="Search job titles..."
                value={filters.query}
                onChange={(event) =>
                  setFilters({ ...filters, query: event.target.value })
                }
              />
            </label>
            <label>
              City
              <input
                type="text"
                placeholder="Enter city..."
                value={filters.city}
                onChange={(event) =>
                  setFilters({ ...filters, city: event.target.value })
                }
              />
            </label>
          </div>
          <div className="search-actions">
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={filters.fresherOnly}
                onChange={(event) =>
                  setFilters({ ...filters, fresherOnly: event.target.checked })
                }
              />
              <span>Fresher jobs only</span>
            </label>
            <div className="button-group">
              <button className="clear-button" type="button" onClick={handleClear}>
                Clear
              </button>
              <button className="search-button" type="submit" disabled={loading}>
                Search jobs
              </button>
            </div>
          </div>
        </form>
      </section>

      <section className="results-section" aria-live="polite">
        <div className="results-heading">
          <h2>Available jobs</h2>
          {!loading && !error && (
            <span className="result-count">
              {jobs.length} {jobs.length === 1 ? 'position' : 'positions'}
            </span>
          )}
        </div>

        {loading && <p className="message">Loading jobs...</p>}
        {!loading && error && <p className="message error-message">{error}</p>}
        {!loading && !error && jobs.length === 0 && (
          <p className="message">No jobs match your search. Try different filters.</p>
        )}
        {!loading && !error && jobs.length > 0 && (
          <div className="job-list">
            {jobs.map((job) => (
              <JobCard key={job.id} job={job} />
            ))}
          </div>
        )}
      </section>
    </main>
  )
}

export default App
