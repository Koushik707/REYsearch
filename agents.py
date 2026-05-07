from langchain.agents import create_agent
from langchain.chat_models.base import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv
from tools import web_search, scrape_url

# Loading the Env variables
load_dotenv()
# Setting the API Key as env variable
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY") or ""

llm = init_chat_model(
    "gpt-5-mini",
    model_provider="openai"
)

# 1st Agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )

# 2nd Agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )

# Writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write, clear, structured and insightful reports."),
    ("human", """
     Write a detailed research report on the topic below and nothing else.
     After writing the report don't ask for any further information or fine tuning request.
     
     Topic: {topic}
     
     Researcg Gathered:
     {research}
     
     Structure the report as:
     - Introduction
     - Key Findings (minimum 3 well-explained points)
     - Conclusion
     - Sources (list all URLs found in the research)
     
     Be detailed, factual and professional.
     """)
])

writer_chain = writer_prompt | llm | StrOutputParser()

# Critic chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """
     Review the research report below and evaluate it strictly. 
     After providing the critic don't ask for any other information or fine tuing request.
     
     Report:
     {report}
     
     Respond in this exact format and nothing else:
     
     Score: X/10
     
     Strengths:
     - ...
     - ...
     
     Areas to Improve:
     - ...
     - ...
     
     One line verdict:
     ...
     """)
])

critic_chain = critic_prompt | llm | StrOutputParser()

