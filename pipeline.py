from rag_pipeline import run_rag_pipeline
from research_pipeline import run_research_pipeline

def run_pipeline(topic: str) -> dict:
    result_state = run_rag_pipeline(topic)
    
    if(len(result_state['result']) == 0):
        result_state = run_research_pipeline(topic)
        
    return result_state