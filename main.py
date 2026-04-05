from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os, json
from dotenv import load_dotenv
from openai import OpenAI
from tools import get_weather, dictionary_lookup, plan_day

load_dotenv()

app = FastAPI(title="Azure LLM Tool Calling API")

# --- Azure OpenAI Client ---
client = OpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    base_url=os.getenv("AZURE_OPENAI_BASE_URL")
)
DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT")  # must exist

# --- Request model ---
class QueryRequest(BaseModel):
    query: str

# --- Tools ---
tools = [
    {
        "type": "function",
        "name": "get_weather",
        "description": "Get current weather for a city",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}
    },
    {
        "type": "function",
        "name": "dictionary_lookup",
        "description": "Get definition, synonym, or antonym of a word",
        "parameters": {
            "type": "object",
            "properties": {
                "word": {"type": "string"},
                "type": {"type": "string", "enum": ["definition","synonym","antonym"]}
            },
            "required": ["word"]
        }
    },
    {
        "type": "function",
        "name": "plan_day",
        "description": "Suggest what to do next or plan your day",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string"},
                "mood": {"type": "string"},
                "time": {"type": "string"}
            },
            "required": ["city","time"]
        }
    }
]

# --- API endpoint ---
@app.post("/query")
async def query_tools(request: QueryRequest):
    try:
        response = client.responses.create(
            model=DEPLOYMENT_NAME,
            tools=tools,
            input=request.query
        )

        # Responses API returns output as a list of items
        tool_results = []
        text_output = None

        for item in response.output:
            if item.type == "function_call":
                tool_name = item.name
                arguments = json.loads(item.arguments)

                if tool_name == "get_weather":
                    result = get_weather(**arguments)
                elif tool_name == "dictionary_lookup":
                    if "type" in arguments:
                        arguments["type_"] = arguments.pop("type")
                        result = dictionary_lookup(**arguments)
                elif tool_name == "plan_day":
                    result = plan_day(**arguments)
                else:
                    result = f"Unknown tool: {tool_name}"

                tool_results.append({
                    "tool_called": tool_name,
                    "arguments": arguments,
                    "result": result
                })

            elif item.type == "message":
                # Extract text from message content
                for content in item.content:
                    if content.type == "output_text":
                        text_output = content.text

        if tool_results:
            return {"tool_calls_executed": tool_results}

        return {"response_text": text_output or response.output_text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))