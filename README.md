# Beep Job Feed

A small job-search application with a FastAPI backend and a mobile-first React, TypeScript, and Vite frontend. The frontend searches the existing JSON job feed through the backend; filtering and sorting stay on the server.

## Requirements

- Python 3.10 or later
- Node.js 20.19+ or 22.12+

## Backend setup

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the API:

```powershell
python -m uvicorn jobfeed.api:app --reload
```

The API is available at `http://localhost:8000`; interactive documentation is at `http://localhost:8000/docs`.

## Frontend setup

In another terminal, from the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`). The development server's origin is allowed by the API's CORS configuration. To use a different backend URL, set `VITE_API_BASE_URL` before starting Vite; it defaults to `http://localhost:8000`.

## API

`GET /jobs` returns a JSON array of jobs, newest first. Supported query parameters:

| Parameter      | Optional | Description                                                                   |
| -------------- | -------- | ----------------------------------------------------------------------------- |
| `city`         | Yes      | Exact city match; the backend normalizes known aliases and casing.            |
| `q`            | Yes      | Case-insensitive substring search in job titles.                              |
| `fresher_only` | Yes      | Boolean; defaults to `true`, set to `false` to include all experience levels. |

Example:

```text
http://localhost:8000/jobs?city=Pune&q=analyst&fresher_only=true
```

The frontend loads fresher-friendly jobs on page open and sends searches only when the form is submitted.

## Tests

```powershell
python -m pytest -q
cd frontend
npm run build
```
