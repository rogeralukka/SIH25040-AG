import json
import logging
from typing import Any, Dict, List, Optional
from app.database import db
from app.models.schemas import SpatialFilter
from app.services.float_service import float_service
from app.services.profile_service import profile_service

logger = logging.getLogger(__name__)

MCP_TOOL_DEFINITIONS = [
    {
        "name": "search_argo_floats",
        "description": "Find ARGO profiling floats filtered by ocean basin, geographical bounding box (min_lat, max_lat, min_lon, max_lon), BGC sensor presence, or date range.",
        "parameters": {
            "type": "object",
            "properties": {
                "basin": {"type": "string", "description": "Ocean basin name (e.g. 'Arabian Sea', 'Bay of Bengal', 'Equatorial Pacific', 'Southern Ocean', 'North Pacific', 'North Atlantic')"},
                "has_bgc": {"type": "boolean", "description": "Filter for biogeochemical floats with DOXY, CHLA, NITRATE, BBP700, pH"},
                "min_lat": {"type": "number", "description": "Minimum latitude in decimal degrees (-90 to 90)"},
                "max_lat": {"type": "number", "description": "Maximum latitude in decimal degrees (-90 to 90)"},
                "min_lon": {"type": "number", "description": "Minimum longitude in decimal degrees (-180 to 180)"},
                "max_lon": {"type": "number", "description": "Maximum longitude in decimal degrees (-180 to 180)"},
                "min_date": {"type": "string", "description": "Start date in ISO format (e.g. '2023-01-01')"},
                "max_date": {"type": "string", "description": "End date in ISO format (e.g. '2023-12-31')"},
                "limit": {"type": "integer", "description": "Max number of floats to return (default: 10)"}
            }
        }
    },
    {
        "name": "get_argo_profile",
        "description": "Retrieve calibrated vertical CTD / BGC depth profile measurements (pressure, depth, temperature, salinity, DOXY, CHLA, etc.) for a specific float and cycle.",
        "parameters": {
            "type": "object",
            "properties": {
                "wmo_id": {"type": "string", "description": "WMO identifier of the float (e.g., '2902182', '6903093', '5906530')"},
                "cycle_number": {"type": "integer", "description": "Profile cycle number (leave empty for latest cycle)"}
            },
            "required": ["wmo_id"]
        }
    },
    {
        "name": "compare_argo_profiles",
        "description": "Compare oceanographic parameters (temperature, salinity, doxy, chla, nitrate, bbp700, ph) across multiple ARGO floats or cycles.",
        "parameters": {
            "type": "object",
            "properties": {
                "wmo_ids": {"type": "array", "items": {"type": "string"}, "description": "List of float WMO IDs to compare"},
                "parameter": {"type": "string", "enum": ["temperature", "salinity", "doxy", "chla", "nitrate", "bbp700", "ph"], "description": "Oceanographic variable to compare"}
            },
            "required": ["wmo_ids", "parameter"]
        }
    },
    {
        "name": "find_nearest_floats",
        "description": "Find active ARGO floats geographically closest to a specific latitude/longitude location using Great-Circle distance.",
        "parameters": {
            "type": "object",
            "properties": {
                "latitude": {"type": "number", "description": "Target latitude in decimal degrees (-90 to 90)"},
                "longitude": {"type": "number", "description": "Target longitude in decimal degrees (-180 to 180)"},
                "limit": {"type": "integer", "description": "Number of nearest floats to return (default: 3)"}
            },
            "required": ["latitude", "longitude"]
        }
    },
    {
        "name": "query_depth_time_series",
        "description": "Retrieve 2D Hovmöller depth-time series showing temporal progression of thermal/haline/biochemical layers across observation cycles for a float.",
        "parameters": {
            "type": "object",
            "properties": {
                "wmo_id": {"type": "string", "description": "WMO identifier of the float"},
                "parameter": {"type": "string", "enum": ["temperature", "salinity", "doxy", "chla", "nitrate"], "description": "Variable name (default: temperature)"}
            },
            "required": ["wmo_id", "parameter"]
        }
    },
    {
        "name": "get_regional_anomalies",
        "description": "Get regional seasonal and climatological anomalies for a specified ocean basin and parameter.",
        "parameters": {
            "type": "object",
            "properties": {
                "basin": {"type": "string", "description": "Ocean basin name (e.g. 'Arabian Sea', 'Bay of Bengal', 'Equatorial Pacific')"},
                "parameter": {"type": "string", "description": "Variable name (default: temperature)"},
                "time_range": {"type": "string", "description": "Optional time range (e.g. '2023', 'last 6 months')"}
            },
            "required": ["basin"]
        }
    }
]


class MCPService:
    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        return MCP_TOOL_DEFINITIONS

    @staticmethod
    def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Safely executes an MCP tool with schema validation and returns structured data."""
        try:
            if tool_name == "search_argo_floats":
                min_lat = float(arguments.get("min_lat", -90.0))
                max_lat = float(arguments.get("max_lat", 90.0))
                min_lon = float(arguments.get("min_lon", -180.0))
                max_lon = float(arguments.get("max_lon", 180.0))
                limit = max(1, min(int(arguments.get("limit", 10)), 100))

                f_filter = SpatialFilter(
                    basin=arguments.get("basin"),
                    has_bgc=arguments.get("has_bgc"),
                    min_lat=min_lat,
                    max_lat=max_lat,
                    min_lon=min_lon,
                    max_lon=max_lon,
                    limit=limit
                )
                floats = float_service.get_floats(f_filter)
                return {
                    "count": len(floats),
                    "filters": {
                        "basin": arguments.get("basin"),
                        "has_bgc": arguments.get("has_bgc"),
                        "min_lat": min_lat,
                        "max_lat": max_lat,
                        "min_lon": min_lon,
                        "max_lon": max_lon,
                        "limit": limit
                    },
                    "floats": [f.model_dump() for f in floats]
                }

            elif tool_name == "get_argo_profile":
                wmo_id = str(arguments.get("wmo_id", "")).strip()
                if not wmo_id:
                    return {"error": "wmo_id is required", "found": False}

                cycle_number = arguments.get("cycle_number")
                if cycle_number is not None:
                    try:
                        cycle_number = int(cycle_number)
                    except (ValueError, TypeError):
                        return {"error": f"Invalid cycle_number: {cycle_number}", "found": False}

                prof = profile_service.get_profile(wmo_id, cycle_number)
                if not prof:
                    return {
                        "error": f"Profile not found for float {wmo_id}" + (f" (cycle {cycle_number})" if cycle_number else ""),
                        "wmo_id": wmo_id,
                        "found": False
                    }
                return {
                    "found": True,
                    "profile": prof.model_dump()
                }

            elif tool_name == "compare_argo_profiles":
                raw_wmos = arguments.get("wmo_ids", [])
                if not isinstance(raw_wmos, list) or not raw_wmos:
                    return {"error": "wmo_ids must be a non-empty list of string WMO IDs", "profiles": []}

                wmo_ids = [str(w).strip() for w in raw_wmos if str(w).strip()]
                param = str(arguments.get("parameter", "temperature")).lower()
                valid_params = ["temperature", "salinity", "doxy", "chla", "nitrate", "bbp700", "ph"]
                if param not in valid_params:
                    return {"error": f"Invalid parameter '{param}'. Must be one of {valid_params}", "profiles": []}

                comp = profile_service.compare_profiles(wmo_ids, parameter=param)
                res = comp.model_dump()
                res["found_count"] = len(res.get("profiles", []))
                return res

            elif tool_name == "find_nearest_floats":
                try:
                    lat = float(arguments.get("latitude"))
                    lon = float(arguments.get("longitude"))
                except (ValueError, TypeError):
                    return {"error": "latitude and longitude are required numeric values", "results": []}

                if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
                    return {"error": f"Coordinates out of bounds: lat={lat}, lon={lon}", "results": []}

                limit = max(1, min(int(arguments.get("limit", 3)), 50))
                nearest = float_service.get_nearest_floats(lat, lon, limit)
                return {
                    "target": {"latitude": lat, "longitude": lon},
                    "count": len(nearest),
                    "results": nearest
                }

            elif tool_name == "query_depth_time_series":
                wmo_id = str(arguments.get("wmo_id", "")).strip()
                if not wmo_id:
                    return {"error": "wmo_id is required", "series": []}

                param = str(arguments.get("parameter", "temperature")).lower()
                valid_params = ["temperature", "salinity", "doxy", "chla", "nitrate"]
                if param not in valid_params:
                    return {"error": f"Invalid parameter '{param}'. Must be one of {valid_params}", "series": []}

                # Check if float exists
                fl = float_service.get_float_detail(wmo_id)
                if not fl:
                    return {"error": f"Float WMO {wmo_id} not found", "wmo_id": wmo_id, "series": []}

                hov = profile_service.get_hovmoller_data(wmo_id, param)
                return hov.model_dump()

            elif tool_name == "get_regional_anomalies":
                basin = str(arguments.get("basin", "Arabian Sea")).strip()
                param = str(arguments.get("parameter", "temperature")).lower()
                time_range = arguments.get("time_range")
                res = profile_service.get_anomalies(basin, param)
                if time_range:
                    res["time_range"] = time_range
                return res

            else:
                return {"error": f"Unknown tool: {tool_name}"}

        except Exception as e:
            logger.error(f"Error executing MCP tool {tool_name}: {e}")
            return {"error": f"Tool execution failed: {str(e)}"}


mcp_service = MCPService()
