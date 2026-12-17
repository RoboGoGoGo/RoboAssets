import type { NextConfig } from "next";
import { PHASE_DEVELOPMENT_SERVER } from "next/constants";

export default function config(phase: string): NextConfig {
  return {
    output: phase === PHASE_DEVELOPMENT_SERVER ? undefined : "export",
    reactStrictMode: true,
    agentRules: false,
    trailingSlash: true,
    images: { unoptimized: true },
    devIndicators: false,
  };
}
