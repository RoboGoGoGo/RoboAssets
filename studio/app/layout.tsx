import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource/dm-sans/latin-400.css";
import "@fontsource/dm-sans/latin-500.css";
import "@fontsource/dm-sans/latin-600.css";
import "@fontsource/dm-sans/latin-700.css";
import "@fontsource/dm-sans/latin-800.css";
import "@fontsource/ibm-plex-mono/latin-400.css";
import "./globals.css";
import "./library.css";
import "./laboratory.css";
import "./detail.css";
import "./varieties.css";
import "./compare.css";

export const metadata: Metadata = {
  title: "RoboAssets Studio",
  description:
    "Browse, configure and download 3D models, sets and furnished environments for robotics.",
};
export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
