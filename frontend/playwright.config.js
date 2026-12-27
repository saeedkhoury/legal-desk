export default {
  testDir: "./tests",
  retries: 0,
  timeout: 15000,
  use: {
    baseURL: "http://127.0.0.1:4173",
    viewport: { width: 1280, height: 720 },
    ...(!process.env.CI && process.platform === "darwin"
      ? { channel: "chrome" }
      : {}),
  },
  webServer: {
    command: "npm run preview -- --host 127.0.0.1 --strictPort",
    url: "http://127.0.0.1:4173",
  },
};
