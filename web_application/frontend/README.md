# Pothole Homography Frontend

A Next.js frontend for uploading images, selecting reference points, and visualising real world pothole measurements.

## Overview

This frontend connects to a FastAPI backend to provide an interactive interface for pothole detection and measurement.

The application workflow consists of the following steps:

1. Upload a road image
2. Select four reference points (e.g. A4 corners)
3. Receive processed results
4. Display detected potholes and computed area measurements
5. Visualise results and store previous reports

## Setup

1. Install dependencies:

```bash
npm install
```

2. Copy the environment file:

```bash
cp .env.local.example .env.local
```

3. Make sure your FastAPI backend is running at:

```text
http://127.0.0.1:8000
```

If it runs elsewhere, edit `.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

4. Start the frontend:

```bash
npm run dev
```

Then open:

```text
http://localhost:3000
```
