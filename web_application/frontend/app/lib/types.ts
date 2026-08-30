export type Point = {
  x: number;
  y: number;
};

export type PolygonData = {
  points_px: Point[];
  points_cm?: Point[] | null;
  area_cm2?: number | null;
  confidence?: number | null;
};

export type AnalyzeResponse = {
  mode: "analyze";
  image_width: number;
  image_height: number;
  reference_polygon_px: Point[];
  potholes: PolygonData[];
  processed_image_url?: string | null;
  report: {
    pothole_count?: number;
    total_area_cm2?: number;
    largest_area_cm2?: number;
    summary?: string;
    [key: string]: unknown;
  };
};

export type EvaluateMatch = {
  gt_index: number;
  pred_index: number;
  iou: number;
  dice: number;
  gt_area_cm2: number;
  pred_area_cm2: number;
  error_pct: number;
};

export type EvaluateResponse = {
  mode: "evaluate";
  image_width: number;
  image_height: number;
  reference_polygon_px: Point[];
  predictions: PolygonData[];
  ground_truth: PolygonData[];
  matches: EvaluateMatch[];
  unmatched_gt: number[];
  unmatched_predictions: number[];
  aggregate: Record<string, unknown>;
  processed_image_url?: string | null;
};
