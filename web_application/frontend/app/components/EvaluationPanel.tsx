import type { EvaluateResponse } from "@/app/lib/types";

function formatMetric(value: unknown): string {
  if (typeof value === "number") return value.toFixed(4);
  return String(value);
}

export default function EvaluationPanel({ result }: { result: EvaluateResponse | null }) {
  if (!result) {
    return <div className="muted">Evaluation mode compares model predictions against a notebook-style YOLO label file.</div>;
  }

  return (
    <div className="stack">
      <div className="kpis">
        <div className="kpi">
          <div className="label">Predictions</div>
          <div className="value">{result.predictions.length}</div>
        </div>
        <div className="kpi">
          <div className="label">Ground truth polygons</div>
          <div className="value">{result.ground_truth.length}</div>
        </div>
        <div className="kpi">
          <div className="label">Matches</div>
          <div className="value">{result.matches.length}</div>
        </div>
        <div className="kpi">
          <div className="label">Unmatched predictions</div>
          <div className="value">{result.unmatched_predictions.length}</div>
        </div>
      </div>

      <div className="list">
        {result.matches.map((match, index) => (
          <div className="listItem" key={`match-${index}`}>
            <div><strong>GT #{match.gt_index + 1}</strong> ↔ <strong>Pred #{match.pred_index + 1}</strong></div>
            <div className="small muted">IoU: {match.iou.toFixed(4)} | Dice: {match.dice.toFixed(4)}</div>
            <div className="small muted">GT: {match.gt_area_cm2.toFixed(2)} cm² | Pred: {match.pred_area_cm2.toFixed(2)} cm² | Error: {match.error_pct.toFixed(2)}%</div>
          </div>
        ))}
      </div>

      <div className="listItem">
        <div><strong>Aggregate metrics</strong></div>
        <div className="stack" style={{ marginTop: 10 }}>
          {Object.entries(result.aggregate).map(([key, value]) => (
            <div key={key} className="small muted">{key}: {formatMetric(value)}</div>
          ))}
        </div>
      </div>
    </div>
  );
}
