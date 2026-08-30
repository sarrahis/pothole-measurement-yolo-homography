import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Pothole Measurement App",
  description: "Local frontend for pothole segmentation, homography measurement, and report preview.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
