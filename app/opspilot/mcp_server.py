"""Optional MCP server so AI assistants (e.g. Claude Desktop) can use OpsPilot's tools directly.

Run:  python -m opspilot.mcp_server
"""
from mcp.server.fastmcp import FastMCP

from .agent import IncidentAgent
from .k8s_tools import describe_pod, get_pod_logs, list_recent_events

mcp = FastMCP("opspilot")
_agent = IncidentAgent()

mcp.tool()(get_pod_logs)
mcp.tool()(describe_pod)
mcp.tool()(list_recent_events)


@mcp.tool()
def diagnose_alert(alertname: str, namespace: str = "default", pod: str = "", description: str = "") -> dict:
    """Run the full OpsPilot diagnosis for an alert."""
    return _agent.diagnose({"alertname": alertname, "namespace": namespace, "pod": pod, "description": description})


if __name__ == "__main__":
    mcp.run()
