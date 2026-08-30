# Pothole Homography Backend

A FastAPI backend for pothole detection and real world area estimation from a single image using YOLOv8 instance segmentation and planar homography.

## Overview

This system processes a road image together with a reference object (e.g. an A4 sheet) to detect potholes and estimate their real world area.

The processing pipeline consists of the following steps:

1. Accept an uploaded image
2. Receive four reference points in image pixel coordinates
3. Run YOLOv8 instance segmentation to detect potholes
4. Compute a homography matrix using the reference object
5. Filter invalid or overlapping detections
6. Transform detected polygons from pixel space to metric space (cm)
7. Compute pothole area using the transformed polygon
8. Return results and save the processed image

The backend is designed to integrate with a frontend interface that allows users to upload images and select reference points interactively.

## Setup

1. Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the server:

```bash
uvicorn app.main:app --reload
```

4. Access the API:

API: `http://127.0.0.1:8000`
Swagger docs: `http://127.0.0.1:8000/docs`
