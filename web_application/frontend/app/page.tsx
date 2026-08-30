"use client";

import { useMemo, useState } from "react";
import ImagePointSelector from "@/app/components/ImagePointSelector";
import ResultsPanel from "@/app/components/ResultsPanel";
import PreviousReports from "@/app/components/PreviousReports";
import { analyzeImage } from "@/app/lib/api";
import type { AnalyzeResponse, Point } from "@/app/lib/types";

type PreviousReportItem = {
  id: string;
  title: string;
  status: "Measured";
  date: string;
  imageUrl?: string | null;
  areaCm2?: number | null;
};

export default function HomePage() {
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [referencePoints, setReferencePoints] = useState<Point[]>([]);
  const [analyzeResult, setAnalyzeResult] = useState<AnalyzeResponse | null>(
    null,
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [previousReports, setPreviousReports] = useState<PreviousReportItem[]>(
    [],
  );

  const imagePreviewUrl = useMemo(
    () => (imageFile ? URL.createObjectURL(imageFile) : null),
    [imageFile],
  );

  async function handleAnalyzeSubmit() {
    if (!imageFile) {
      setError("Please choose an image first.");
      return;
    }

    if (referencePoints.length !== 4) {
      setError(
        "Please select exactly 4 reference points before running the analysis.",
      );
      return;
    }

    setError(null);
    setLoading(true);

    try {
      const result = await analyzeImage(imageFile, referencePoints);
      setAnalyzeResult(result);

      const firstArea =
        result.report?.largest_area_cm2 ??
        result.potholes?.[0]?.area_cm2 ??
        null;

      const reportDate = new Date().toLocaleDateString("en-CA");

      setPreviousReports((prev) => [
        {
          id:
            typeof crypto !== "undefined" && "randomUUID" in crypto
              ? crypto.randomUUID()
              : `${Date.now()}`,
          title: imageFile.name.replace(/\.[^/.]+$/, "") || "Pothole report",
          status: "Measured",
          date: reportDate,
          imageUrl: imagePreviewUrl,
          areaCm2: firstArea,
        },
        ...prev,
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <div className="container">
        <section className="hero">
          <h1>Report a pothole</h1>
          <p>
            Upload a road image, mark the reference object, and measure the
            pothole area.
          </p>
        </section>

        <div className="row" style={{ marginBottom: 18 }}>
          <span className="badge">Pothole measurement</span>
        </div>

        {error ? (
          <div className="alert error" style={{ marginBottom: 18 }}>
            {error}
          </div>
        ) : null}

        <div className="grid">
          <div className="stack">
            <div className="card stack">
              <h2>1. Upload image</h2>
              <input
                className="input"
                type="file"
                accept="image/*"
                onChange={(event) => {
                  const file = event.target.files?.[0] ?? null;
                  setImageFile(file);
                  setAnalyzeResult(null);
                  setReferencePoints([]);
                }}
              />

              <div className="help">
                Upload an image and manually mark the 4 corners of the reference
                object before running the measurement.
              </div>
            </div>

            <div className="card stack">
              <h2>2. Select reference object corners</h2>
              <ImagePointSelector
                imageUrl={imagePreviewUrl}
                points={referencePoints}
                onChange={setReferencePoints}
              />
              <div className="row">
                <button
                  className="button secondary"
                  onClick={() => setReferencePoints([])}
                  type="button"
                >
                  Reset points
                </button>
                <span className="badge">
                  Selected points: {referencePoints.length}/4
                </span>
              </div>
            </div>
          </div>

          <div className="stack">
            <div className="card stack">
              <h2>3. Run measurement</h2>
              <div className="help">
                The request is sent directly to FastAPI with the uploaded image
                and the 4 selected reference points.
              </div>
              <button
                className="button"
                disabled={loading}
                onClick={handleAnalyzeSubmit}
                type="button"
              >
                {loading ? "Running analysis..." : "Analyze image"}
              </button>
            </div>

            <div className="card stack">
              <h2>4. Results</h2>
              <ResultsPanel result={analyzeResult} />
            </div>

            <PreviousReports reports={previousReports} />

            {analyzeResult?.processed_image_url || imagePreviewUrl ? (
              <div className="card stack">
                <h2>5. Visual output</h2>
                <div className="imageGrid">
                  {imagePreviewUrl ? (
                    <div className="imagePanel">
                      <div className="small muted" style={{ marginBottom: 8 }}>
                        Uploaded image
                      </div>
                      <img src={imagePreviewUrl} alt="Uploaded image" />
                    </div>
                  ) : null}

                  {analyzeResult?.processed_image_url ? (
                    <div className="imagePanel">
                      <div className="small muted" style={{ marginBottom: 8 }}>
                        Processed output
                      </div>
                      <img
                        src={analyzeResult.processed_image_url}
                        alt="Processed output"
                      />
                    </div>
                  ) : null}
                </div>
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </main>
  );
}
