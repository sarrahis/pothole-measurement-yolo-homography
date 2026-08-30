"use client";

import { useEffect, useRef, useState } from "react";
import type { Point } from "@/app/lib/types";

type Props = {
  imageUrl: string | null;
  points: Point[];
  onChange: (points: Point[]) => void;
};

function drawPolygon(ctx: CanvasRenderingContext2D, points: Point[]) {
  if (!points.length) return;
  ctx.beginPath();
  ctx.moveTo(points[0].x, points[0].y);
  for (let i = 1; i < points.length; i += 1) {
    ctx.lineTo(points[i].x, points[i].y);
  }
  if (points.length === 4) {
    ctx.closePath();
    ctx.strokeStyle = "#3b82f6";
    ctx.lineWidth = 2;
    ctx.stroke();
  }

  points.forEach((point, index) => {
    ctx.beginPath();
    ctx.arc(point.x, point.y, 6, 0, Math.PI * 2);
    ctx.fillStyle = "#f97316";
    ctx.fill();
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = "#ffffff";
    ctx.font = "14px Arial";
    ctx.fillText(String(index + 1), point.x + 10, point.y - 10);
  });
}

export default function ImagePointSelector({ imageUrl, points, onChange }: Props) {
  const imageRef = useRef<HTMLImageElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [displaySize, setDisplaySize] = useState({ width: 0, height: 0 });

  useEffect(() => {
    const canvas = canvasRef.current;
    const image = imageRef.current;
    if (!canvas || !image || !displaySize.width || !displaySize.height) return;

    canvas.width = displaySize.width;
    canvas.height = displaySize.height;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const scaleX = canvas.width / image.naturalWidth;
    const scaleY = canvas.height / image.naturalHeight;
    const scaledPoints = points.map((point) => ({ x: point.x * scaleX, y: point.y * scaleY }));
    drawPolygon(ctx, scaledPoints);
  }, [points, displaySize]);

  function handleImageLoad() {
    if (!imageRef.current) return;
    const { clientWidth, clientHeight } = imageRef.current;
    setDisplaySize({ width: clientWidth, height: clientHeight });
  }

  function handleClick(event: React.MouseEvent<HTMLCanvasElement>) {
    const canvas = canvasRef.current;
    const image = imageRef.current;
    if (!canvas || !image) return;

    const rect = canvas.getBoundingClientRect();
    const clickX = event.clientX - rect.left;
    const clickY = event.clientY - rect.top;

    const scaleX = image.naturalWidth / canvas.width;
    const scaleY = image.naturalHeight / canvas.height;

    const nextPoint = {
      x: Number((clickX * scaleX).toFixed(2)),
      y: Number((clickY * scaleY).toFixed(2)),
    };

    if (points.length >= 4) {
      onChange([nextPoint]);
      return;
    }

    onChange([...points, nextPoint]);
  }

  return (
    <div className="viewerWrap">
      <div className="help">
        Click the four corners of the reference object in this order: <strong>top-left</strong>, <strong>top-right</strong>, <strong>bottom-right</strong>, <strong>bottom-left</strong>.
        Clicking again after 4 points starts a new selection.
      </div>

      <div className="canvasWrap">
        {imageUrl ? (
          <>
            <img ref={imageRef} src={imageUrl} alt="Upload preview" onLoad={handleImageLoad} />
            <canvas ref={canvasRef} className="canvasOverlay" onClick={handleClick} />
          </>
        ) : (
          <div style={{ padding: 24 }} className="muted">Upload an image to start selecting reference points.</div>
        )}
      </div>
    </div>
  );
}
