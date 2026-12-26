/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    return [
      { source: "/api/:path*", destination: `${process.env.API_PROXY_TARGET || "http://localhost:8000"}/api/:path*` },
      { source: "/media/:path*", destination: `${process.env.API_PROXY_TARGET || "http://localhost:8000"}/media/:path*` },
    ];
  },
};
export default nextConfig;
