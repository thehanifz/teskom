module.exports = {
  apps: [
    {
      name: "teskom-generate",
      script: "venv/bin/gunicorn",
      args: [
        "-w", "2",
        "-k", "uvicorn.workers.UvicornWorker",
        "app.main:app",
        "--bind", "0.0.0.0:8010",
        "--timeout", "120",
        "--access-logfile", "-",
        "--error-logfile", "-"
      ],
      interpreter: "none",
      cwd: process.cwd(),
      watch: false,
      autorestart: true,
      max_memory_restart: "300M",
      env: {
        APP_ENV: "production"
      },
      env_development: {
        APP_ENV: "development"
      }
    }
  ]
}
