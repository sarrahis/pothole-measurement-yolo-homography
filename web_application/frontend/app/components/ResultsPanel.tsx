import type { AnalyzeResponse } from "@/app/lib/types";

export default function ResultsPanel({ result }: { result: AnalyzeResponse | null }) {
  if (!result) {
    return <div className="muted">No analysis yet. Upload an image, select 4 points, and run the analysis.</div>;
  }

  const potholeCount = result.report?.pothole_count ?? result.potholes.length;
  const totalArea = Number(result.report?.total_area_cm2 ?? 0);
  const largestArea = Number(result.report?.largest_area_cm2 ?? 0);

  return (
    <div className="stack">
      <div className="kpis">
        <div className="kpi">
          <div className="label">Detected potholes</div>
          <div className="value">{potholeCount}</div>
        </div>
        <div className="kpi">
          <div className="label">Total area</div>
          <div className="value">{totalArea.toFixed(2)} cm²</div>
        </div>
        <div className="kpi">
          <div className="label">Largest pothole</div>
          <div className="value">{largestArea.toFixed(2)} cm²</div>
        </div>
        <div className="kpi">
          <div className="label">Reference points</div>
          <div className="value">{result.reference_polygon_px.length}</div>
        </div>
      </div>

      <div className="list">
        {result.potholes.map((item, index) => (
          <div className="listItem" key={`pothole-${index}`}>
            <div><strong>Pothole #{index + 1}</strong></div>
            <div className="small muted">Area: {Number(item.area_cm2 ?? 0).toFixed(2)} cm²</div>
            {item.confidence != null ? (
              <div className="small muted">Confidence: {(item.confidence * 100).toFixed(1)}%</div>
            ) : null}
          </div>
        ))}
        {!result.potholes.length ? <div className="listItem">No potholes passed the filtering rules.</div> : null}
      </div>

      {typeof result.report?.summary === "string" ? <div className="alert success">{result.report.summary}</div> : null}
    </div>
  );
}
