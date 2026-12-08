export interface Job {
  id: string
  title: string
  company: string
  city: string
  experience: string
  posted_on: string
  url: string
}

export interface JobSearchParams {
  city: string
  query: string
  fresherOnly: boolean
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export async function fetchJobs({
  city,
  query,
  fresherOnly,
}: JobSearchParams): Promise<Job[]> {
  const params = new URLSearchParams()
  const trimmedCity = city.trim()
  const trimmedQuery = query.trim()

  if (trimmedCity) params.set('city', trimmedCity)
  if (trimmedQuery) params.set('q', trimmedQuery)
  params.set('fresher_only', String(fresherOnly))

  const response = await fetch(`${API_BASE_URL}/jobs?${params.toString()}`)
  if (!response.ok) {
    throw new Error(`Job search failed with status ${response.status}`)
  }

  return (await response.json()) as Job[]
}
