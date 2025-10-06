

import os
import json
import math
import time
import requests
from typing import Optional, Literal, List, TypedDict, Annotated
# Load API key from .env
from dotenv import load_dotenv
load_dotenv()

# --- LangChain / LangGraph core ---
from pydantic import BaseModel, Field
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    AIMessage,
    ToolMessage,
    AnyMessage,
)
from langchain_core.tools import tool

import os, json
from typing import List, Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, AnyMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

# from tools import get_current_weather
import google.generativeai as genai
import getpass
from langchain_google_genai import ChatGoogleGenerativeAI



# Input schema
class CurrentWeatherInput(BaseModel):
    """Input for current weather lookup."""
    city: str
    
# Output schema
class WeatherOutput(BaseModel):
    city: str
    temperature: float
    feels_like: float
    temperature_minimum: float
    temperature_maximum: float
    description: str
    humidity: int
    wind_speed: float

# Input from user
class UserQuery(BaseModel):
    query: str  



def fetch_weather(city: str) -> WeatherOutput:
    """Fetch current weather for a city using OpenWeather API."""
    # url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}"
    url = f"https://api.openweathermap.org/data/2.5/weather"
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
    params = {
    "q": city,
    "appid": OPENWEATHER_API_KEY,
    }
    
    response = requests.get(url, params=params, timeout=15)
    
    if response.status_code == 200:
        data = response.json()
        return WeatherOutput(
            city=data["name"],
            temperature=data["main"]["temp"],
            feels_like=data["main"]["feels_like"],
            temperature_minimum=data["main"]["temp_min"],
            temperature_maximum=data["main"]["temp_max"],
            description=data["weather"][0]["description"],
            humidity=data["main"]["humidity"],
            wind_speed=data["wind"]["speed"],
        )
    else:
        raise ValueError(f"City {city} not found")


@tool("weather_tool",args_schema=CurrentWeatherInput)
def weather_tool(city: str) -> dict:
    """Get the current weather for a city."""
    weather = fetch_weather(city)
    # return weather.dict()
    return weather.model_dump()




class AskWeather:

    def ask_weather(query: str) -> str:
        TOOLS = [weather_tool]

        # --- LLM ---
        # llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


        # Securely prompt for the API key

        API_KEY = os.getenv("GOOGLE_GEMINI_API_KEY")

        # Initialize the model
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, api_key=API_KEY)

        llm_with_tools = llm.bind_tools(TOOLS)
        SYSTEM_PROMPT = """You are a smart Weather Assistant.
        - INSTRUCTIONS:\n
        - Assist only with weather related tasks.\n.
        - Extract the location from the users prompt\n
        - Make sure you use the tools that you have provided to you.\n
        - Then call `weather_tool` with the city.\n
        - Once you have the weather information, respond with the details.
        - Use units (C/°F, km/h/mph) from the API response,if kalvin convert celcius.
        """
        # --- LangGraph state ---
        class AgentState(TypedDict):
            messages: Annotated[List[AnyMessage], add_messages]

        def call_model(state: AgentState):
            return {"messages": [llm_with_tools.invoke(state["messages"])]}

        def router(state: AgentState):
            last = state["messages"][-1]
            if isinstance(last, AIMessage) and last.tool_calls:
                return "tools"
            return END
        graph = StateGraph(AgentState)
        graph.add_node("agent", call_model)
        graph.add_node("tools", ToolNode(TOOLS))
        graph.add_edge("tools", "agent")
        graph.add_conditional_edges("agent", router, {"tools": "tools", END: END})
        graph.set_entry_point("agent")
        app = graph.compile()
        state = {"messages": [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=query)]}
        result = app.invoke(state)
        # response = result["messages"][-1].content

        # return JSONResponse(content={"response": response})

        return result["messages"][-1].content
    


