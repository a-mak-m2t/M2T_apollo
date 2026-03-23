import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": "/src",
    },
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          // 将Three.js相关库分离到单独的chunk
          three: ["three"],
          "three-drei": ["@react-three/drei"],
          "three-fiber": ["@react-three/fiber"],
          "three-postprocessing": ["@react-three/postprocessing"],
          // 将React相关库分离
          react: ["react", "react-dom"],
          // 将其他工具库分离
          utils: ["zustand", "leva", "stats.js"],
        },
      },
    },
    // 增加chunk大小警告限制
    chunkSizeWarningLimit: 1000,
    // 启用代码压缩
    minify: "terser",
  },
  // 优化依赖预构建
  optimizeDeps: {
    include: [
      "three",
      "@react-three/fiber",
      "@react-three/drei",
      "@react-three/postprocessing",
      "react",
      "react-dom",
      "zustand",
      "leva",
    ],
  },
});
