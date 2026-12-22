
from fastapi import FastAPI
from api.approval import router as approval_router
from api.mapping import router as mapping_router

app = FastAPI(
    title="ProcureWise AI Agent",
    description="Common AI Data Mapping Agent for all ProcureWise modules",
    version="1.0.0"
)

app.include_router(approval_router)
app.include_router(mapping_router)

@app.get("/")
def root():
    return {
        "message": "ProcureWise AI Agent is running",
        "service": "Common AI Mapping Agent",
        "status": "active"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "procurewise-ai-agent"
    }
