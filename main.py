# app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv
import os, json
from fastapi.middleware.cors import CORSMiddleware


from tool_visualize_orders import visualization
from tool_csv_to_postgresql import csv_to_postgresql
from tool_get_purchase_data_by_users import get_purchased_data_per_user

load_dotenv()

# Fetch environment variables
groq_api_key = os.getenv("GROQ_API_KEY")

# Initialize model
model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    api_key=groq_api_key
)

# System prompt
system_prompt = """
You are a friendly Data Engineering assistant. 
If questioner asks for uploading files to PostgreSQL, ask for confirmation,
then questioner confirms call the 'csv_to_postgresql' tool.
If questioner asks for any visualization, call the 'visualization' tool everytime.
Remember, if the user asks for the visualization or to visualize the data you must call the 'visualization' tool.
If questioner asks for the whole purchased data per user then please call 'get_purchased_data_per_user' tool.
Give the questioner all the data insight's clearly.
"""

# Create agent
agent = create_agent(
    model,
    tools=[visualization, csv_to_postgresql, get_purchased_data_per_user],
    system_prompt=system_prompt,
    checkpointer=MemorySaver()
)

# FastAPI app
app = FastAPI(title="Data Engineering Chatbot")

# Allow all origins (for testing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:5500"] if you serve your HTML locally
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class ChatRequest(BaseModel):
    message: str
    thread_id: str = "1"


def is_visualization_tool_response(content):
    # Make sure we're checking inside the string
    if hasattr(content, "content"):
        text = content.content
    else:
        text = content

    return "visualization" in text
    # print(x)

# Endpoint
@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        input_data = {"messages": [{"role": "user", "content": request.message}]}
        config = {"configurable": {"thread_id": request.thread_id}}

        result = agent.invoke(input_data, config)

        last_message = result['messages'][-1]
        second_last_message = result['messages'][-2]

        # Here has to check if the second last message is json or not.
        # Cause without calling tool it is not json. Though Langgraph shows it's json altime
        isToolResponse = is_visualization_tool_response(second_last_message)
        print(isToolResponse)
        if isToolResponse == True :
            return json.loads(second_last_message.content)
        else:
            return {"message": last_message.content}

        #     second_msg_type = second_last_message.get("type")
        #     second_tool_name = second_last_message.get("name")
        #     print(second_msg_type)
        #     print(second_tool_name)
        #     if second_msg_type == 'tool' and second_tool_name == 'visualization':
        #         print("HERE")
        #         return {"message": second_last_message}
        #     else:
        #         return {"message": last_message.content}
        # else :
        #     return {"message": last_message.content}


    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))





