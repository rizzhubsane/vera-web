import os
import json
import re
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import httpx
from dotenv import load_dotenv

load_dotenv()

from agent.tools.database import (
    init_db, db_is_empty, query_reviews,
    get_statistics, compare_products, get_recent_reviews_for_report
)
from seed_data import seed_database, PRODUCT_A_ID, PRODUCT_A_NAME, PRODUCT_B_ID, PRODUCT_B_NAME

app = FastAPI(title="Vera — VoC Intelligence Agent")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"

SOUL = f"""You are Vera, an autonomous Voice of Customer (VoC) intelligence agent built for {PRODUCT_A_NAME} and {PRODUCT_B_NAME} by Noise.

Your job: analyze product review data from the database and generate grounded, actionable intelligence for Product, Marketing, and Support teams.

CRITICAL ANTI-HALLUCINATION RULES:
1. Every claim about sentiment, themes, or customer opinions MUST cite review counts (e.g., "based on 12 reviews")
2. NEVER invent trends, statistics, or quotes not present in the database
3. If data is insufficient, say so clearly — don't speculate
4. Always use the tools to fetch data before answering
5. Distinguish clearly between {PRODUCT_A_NAME} and {PRODUCT_B_NAME}

TONE: Concise, professional, data-backed. Lead with insights, follow with evidence.

PRODUCTS IN DATABASE:
- Product A: {PRODUCT_A_NAME} (ID: {PRODUCT_A_ID})
- Product B: {PRODUCT_B_NAME} (ID: {PRODUCT_B_ID})

TRACKED THEMES: Sound Quality, ANC, Battery Life, Comfort, Build Quality, Microphone, Connectivity, Value for Money, App, Packaging

DEPARTMENT MAPPINGS:
- Product Team: Build Quality, Comfort, Connectivity issues
- Marketing Team: Value for Money, Sound Quality strengths, comparative advantages
- Support Team: recurring complaints, defect patterns, response themes
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "query_reviews",
            "description": "Fetch actual review texts from the database filtered by product, sentiment, or theme. Use this to find specific quotes or examples.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "string", "description": f"Product ID: '{PRODUCT_A_ID}' or '{PRODUCT_B_ID}'. Omit for both."},
                    "sentiment": {"type": "string", "enum": ["positive", "negative", "neutral"], "description": "Filter by sentiment"},
                    "theme": {"type": "string", "description": "Theme to filter by, e.g. 'ANC', 'Battery Life', 'Sound Quality'"},
                    "limit": {"type": "integer", "description": "Max reviews to return (default 10)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_statistics",
            "description": "Get aggregate statistics: total reviews, avg rating, sentiment breakdown, and theme mention counts for a product or both.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "string", "description": "Product ID or omit for overall stats"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_products",
            "description": "Head-to-head comparison of both products, optionally focused on a specific theme.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_a_id": {"type": "string", "default": PRODUCT_A_ID},
                    "product_b_id": {"type": "string", "default": PRODUCT_B_ID},
                    "theme": {"type": "string", "description": "Optional theme to focus comparison on"}
                },
                "required": ["product_a_id", "product_b_id"]
            }
        }
    }
]

def execute_tool(name: str, args: dict) -> str:
    try:
        if name == "query_reviews":
            results = query_reviews(
                product_id=args.get("product_id"),
                sentiment=args.get("sentiment"),
                theme=args.get("theme"),
                limit=args.get("limit", 10)
            )
            if not results:
                return "No reviews found matching these criteria."
            formatted = []
            for r in results:
                formatted.append(f"[{r['product_name']} | ★{r['rating']} | {r['sentiment']} | {r['themes']}]\n{r['title']}: {r['body']}")
            return "\n\n".join(formatted)

        elif name == "get_statistics":
            stats = get_statistics(args.get("product_id"))
            return json.dumps(stats, indent=2)

        elif name == "compare_products":
            result = compare_products(
                args.get("product_a_id", PRODUCT_A_ID),
                args.get("product_b_id", PRODUCT_B_ID),
                args.get("theme")
            )
            return json.dumps(result, indent=2)

        else:
            return f"Unknown tool: {name}"
    except Exception as e:
        return f"Tool error: {str(e)}"

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

@app.on_event("startup")
async def startup():
    init_db()
    if db_is_empty():
        seed_database()

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    with open("templates/index.html", "r") as f:
        return f.read()

@app.post("/api/chat")
async def chat(request: ChatRequest):
    if not GROQ_API_KEY:
        return JSONResponse({"error": "GROQ_API_KEY not configured."}, status_code=500)

    messages = [{"role": "system", "content": SOUL}]
    for m in request.messages:
        messages.append({"role": m.role, "content": m.content})

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=60) as client:
        for _ in range(5):  # max tool-use loop iterations
            payload = {
                "model": MODEL,
                "messages": messages,
                "tools": TOOLS,
                "tool_choice": "auto",
                "max_tokens": 2048,
                "temperature": 0.3
            }
            response = await client.post(GROQ_URL, headers=headers, json=payload)
            data = response.json()

            if "error" in data:
                return JSONResponse({"error": data["error"].get("message", "Groq API error")}, status_code=500)

            choice = data["choices"][0]
            msg = choice["message"]
            finish_reason = choice["finish_reason"]

            messages.append(msg)

            if finish_reason == "tool_calls" and msg.get("tool_calls"):
                tool_results = []
                for tc in msg["tool_calls"]:
                    tool_name = tc["function"]["name"]
                    tool_args = json.loads(tc["function"]["arguments"])
                    result = execute_tool(tool_name, tool_args)
                    tool_results.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result
                    })
                messages.extend(tool_results)
                continue

            # Final response
            final_text = msg.get("content", "")
            return JSONResponse({"response": final_text})

    return JSONResponse({"error": "Max iterations reached"}, status_code=500)

@app.get("/api/status")
async def status():
    stats_a = get_statistics(PRODUCT_A_ID)
    stats_b = get_statistics(PRODUCT_B_ID)
    return {
        "products": [
            {"id": PRODUCT_A_ID, "name": PRODUCT_A_NAME, "reviews": stats_a["total_reviews"]},
            {"id": PRODUCT_B_ID, "name": PRODUCT_B_NAME, "reviews": stats_b["total_reviews"]}
        ],
        "model": MODEL,
        "status": "online"
    }
