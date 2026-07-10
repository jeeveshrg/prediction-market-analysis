import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Read-only research dashboard: no rewrites, no headers magic, no experiments.
  reactStrictMode: true,
};

export default nextConfig;
