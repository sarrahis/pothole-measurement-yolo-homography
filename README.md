# Pothole Detection and Metric Measurement from Monocular Images Using YOLOv8 Instance Segmentation and Planar Homography

_A monocular pipeline that measures pothole area in centimeters from a single photo, combining YOLOv8 segmentation with planar homography._

Sara Hisham Haddad | BSc Artificial Intelligence and Computer Science, University of Birmingham

## Overview

Conventional pothole detection methods operate exclusively in pixel space, producing measurements that are distorted by camera perspective and therefore not physically meaningful. This project addresses that limitation with a monocular pipeline that estimates pothole area in real-world metric units from a single image, without requiring specialised hardware.

The system combines YOLOv8 instance segmentation with planar homography. Pothole boundaries are first extracted in pixel space, then geometrically corrected using a homography matrix derived from an A4 reference sheet (21 x 29.7 cm) placed in the scene. This transformation removes perspective distortion and enables accurate area computation in cm², producing estimates that remain consistent and physically interpretable regardless of camera angle.

The pipeline was evaluated on a custom dataset of 100 manually collected and annotated images, allowing direct assessment of both segmentation performance and metric measurement accuracy. A web application was developed alongside the core system to demonstrate end-to-end deployment, supporting image upload, interactive reference corner selection, and automated measurement output.

**Result:** Mean IoU of 0.65 on the evaluation dataset.

## Repository Structure

```
dataset/            Evaluation dataset: raw/ (100 collected images) and annotated/ (Roboflow annotations)
yolo/               Pothole detection: training notebooks, evaluation results, predictions, and final model weights
homography/         Core metric measurement pipeline: development notebooks and final results
web_application/    Full end-to-end interface (frontend + backend) for running the pipeline
documents/          Final technical report and presentation
```

## Tech Stack

Python, YOLOv8, OpenCV, Roboflow, FastAPI, Docker, Next.js

## Running the Project

The system consists of a FastAPI backend and a Next.js frontend, which run separately and communicate over a local API connection.

### Backend

1. Create a virtual environment:
   ```
   python -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Start the server:
   ```
   uvicorn app.main:app --reload
   ```
4. The API will be available at `http://127.0.0.1:8000`, with interactive Swagger docs at `http://127.0.0.1:8000/docs`.

The backend accepts an uploaded road image along with four reference points marking the corners of an A4 sheet in the scene. It runs YOLOv8 instance segmentation to detect potholes, computes a homography matrix from the reference points, filters invalid or overlapping detections, transforms the detected polygons from pixel space into metric space, and returns the computed area in cm² along with the processed image.

### Frontend

1. Install dependencies:
   ```
   npm install
   ```
2. Copy the environment file:
   ```
   cp .env.local.example .env.local
   ```
3. Ensure the backend is running at `http://127.0.0.1:8000`. If it runs elsewhere, update `.env.local`:
   ```
   NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
   ```
4. Start the frontend:
   ```
   npm run dev
   ```
5. Open `http://localhost:3000` in a browser.

The frontend allows a user to upload a road image, interactively select the four reference corners, and view the detected potholes with their computed area measurements, alongside a history of previous reports.

## Notes

See `documents/` for the full technical report and presentation.
