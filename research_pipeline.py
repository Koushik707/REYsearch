from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain
from langchain_core.messages import HumanMessage


def run_research_pipeline(topic: str) -> dict:
    
    state = {}
    
    print("Searching the web for the information\n")
    # Search agent
    print("\n" + "="*50 )
    print("Step 1 - search agent is working...")
    print("="*50)
    
    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [HumanMessage(content=f"Find recent, reliable and detailed information about: {topic}")]
    })
    state["search_results"] = search_result['messages'][-1].content
    
    print(f"\n Search Result: {state['search_results']}")
    
    # Reader agent
    print("\n" + "="*50 )
    print("Step 2 - reader agent is scraping top resources...")
    print("="*50)
    
    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [HumanMessage(content=f"Based on the following search results about '{topic}'"
                                  f"scrape the URLs for deeper content.\n\n"
                                  f"Search Results:\n{state['search_results']}.\n"
                                  f"If you are unable to scrape any of the URL(s) don't say you can't scrape them."
                                  f"Provide answer from your knowledgebase.")]
    })
    state["scraped_content"] = reader_result['messages'][-1].content
    
    print(f"\nScraped Content: {state['scraped_content']}")
    
    
    # Writer chain
    print("\n" + "="*50 )
    print("Step 3 - Writer is drafting the report...")
    print("="*50)

    research_combined = (
        f"SEARCH RESULTS : \n {state['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
    )
    
    state["report"] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    })

    print("\n Final Report\n",state['report'])

    #critic report 

    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report ")
    print("="*50)

    state["feedback"] = critic_chain.invoke({
        "report":state['report']
    })

    print("\n critic report \n", state['feedback'])

    return state