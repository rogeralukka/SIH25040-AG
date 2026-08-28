from typing import Any, Dict
from fastapi import APIRouter
from pydantic import BaseModel
from app.services.mcp_service import mcp_service

router = APIRouter(prefix="/mcp", tags=["mcp"])


class ToolExecutionRequest(BaseModel):
    name: str
    arguments: Dict[str, Any] = {}


@router.get("/tools")
def list_tools():
    return {"tools": mcp_service.get_tool_definitions()}


@router.post("/execute")
def execute_tool(req: ToolExecutionRequest):
    return mcp_service.execute_tool(req.name, req.arguments)
