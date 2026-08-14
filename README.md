# Pothole Detection and Metric Measurement from Monocular Images Using YOLOv8 Instance Segmentation and Planar Homography

*A monocular pipeline that measures pothole area in centimeters from a single photo, combining YOLOv8 segmentation with planar homography.*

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
homography/         Core metric measurement pipeline: development notebooks, final results, and detailed README
web_application/    Full end-to-end interface (frontend + backend) for running the pipeline
documents/          Final technical report and presentation
```

## Tech Stack

Python, YOLOv8, OpenCV, Roboflow, FastAPI, Docker

## Running the Project

*()*

## Notes

See `homography/README.md` for a detailed description of the homography-based measurement approach, and `documents/` for the full technical report.
