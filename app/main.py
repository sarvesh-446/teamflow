from fastapi import FastAPI

app = FastAPI(title="TeamFlow")

@app.get("/health")
async def health_check():
    return {"status": "ok"}