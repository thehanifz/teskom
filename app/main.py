from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from app.routes import form, generate

app = FastAPI(
    title="Testcomm Doc Generator",
    version="1.0.0"
    # tidak perlu root_path
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(form.router)
app.include_router(generate.router, prefix="/api")

@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal error: {str(exc)}"}
)