import sys
import tempfile
import unittest
from datetime import timedelta

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ModuleNotFoundError as exc:
    if exc.name != "mcp":
        raise
    raise unittest.SkipTest("Install requirements-agent.txt to exercise MCP")

from test_agent_api import SPEC, ROOT


class StdioTests(unittest.IsolatedAsyncioTestCase):
    async def test_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            params = StdioServerParameters(command=sys.executable, cwd=tmp,
                args=[str(ROOT/"lab_mcp.py"), "--workspace", tmp, "--evidence-dir", tmp])
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer, read_timeout_seconds=timedelta(seconds=30)) as session:
                    await session.initialize()
                    names = {tool.name for tool in (await session.list_tools()).tools}
                    self.assertIn("simulate", names)
                    self.assertNotIn("browse_questions", names)

                    async def call(tool, **args):
                        response = await session.call_tool(tool, args)
                        self.assertFalse(response.isError, response.content)
                        return response.structuredContent

                    catalog = await call("catalog")
                    self.assertIn("water", catalog["labs"])
                    run = await call("simulate", **SPEC)
                    p = run["project"]
                    await call("save_project", name="water.qwxrk", project=p)
                    loaded = await call("load_project", name="water.qwxrk")
                    self.assertEqual(run["sha256"], loaded["sha256"])
                    self.assertEqual((await call("review_saved", name="water.qwxrk"))["replay"], "match")
                    history = await call("evidence_history", project=p)
                    self.assertEqual(history["counts"], {"computed":1, "match":1})
                    self.assertNotIn("annotate", names)
                    check = await call("challenge", project=p, change={"setting":10})
                    self.assertEqual(check["project"]["revision"], 2)
                    p["expected"]["hits"] = -1
                    self.assertEqual((await call("review", project=p))["replay"], "mismatch")
                    rejected = await session.call_tool("load_project", {"name":"../outside.qwxrk"})
                    self.assertTrue(rejected.isError)
