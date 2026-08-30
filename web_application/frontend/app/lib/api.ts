import type { AnalyzeResponse, EvaluateResponse, Point } from "@/app/lib/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

async function parseError(response: Response): Promise<string> {
  try {
    const data = await response.json();
    if (typeof data?.detail === "string") return data.detail;
    return JSON.stringify(data);
  } catch {
    return `Request failed with status ${response.status}`;
  }
}

export async function analyzeImage(image: File, referencePoints: Point[]): Promise<AnalyzeResponse> {
  const formData = new FormData();
  formData.append("image", image);
  formData.append("reference_points_json", JSON.stringify(referencePoints));

  const response = await fetch(`${API_BASE_URL}/analyze`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  const data = (await response.json()) as AnalyzeResponse;
  if (data.processed_image_url?.startsWith("/")) {
    data.processed_image_url = `${API_BASE_URL}${data.processed_image_url}`;
  }
  return data;
}

export async function evaluateImage(image: File, labelFile: File): Promise<EvaluateResponse> {
  const formData = new FormData();
  formData.append("image", image);
  formData.append("label_file", labelFile);

  const response = await fetch(`${API_BASE_URL}/evaluate`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  const data = (await response.json()) as EvaluateResponse;
  if (data.processed_image_url?.startsWith("/")) {
    data.processed_image_url = `${API_BASE_URL}${data.processed_image_url}`;
  }
  return data;
}

export { API_BASE_URL };
