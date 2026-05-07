from langchain_community.document_loaders import DirectoryLoader, PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models.base import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from agents import writer_chain, critic_chain
import os
import re
from dotenv import load_dotenv
from rich import print

load_dotenv()

os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY") or ""


def clean_pdf_text(text: str) -> str:
    # Fix hyphenated line breaks: "inter-\nnational" -> "international"
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    # Convert single newlines to spaces (keep paragraph breaks)
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    # Normalize multiple spaces
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()

def is_noise_chunk(text: str) -> bool:
    t = text.strip()
    return len(t) < 40  # very short content tends to be junk

# Format the output documents for the prompt
def format_docs(docs):
    return "\n\n".join(doc[0].page_content for doc in docs)

pdf_loader = DirectoryLoader(
    "data/",
    glob="*.pdf",
    loader_cls=PyMuPDFLoader # type: ignore[arg-type]
)

pdfs = pdf_loader.load()

# Cleaning PDFs
for pdf in pdfs:
    pdf.page_content = clean_pdf_text(pdf.page_content)


splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    separators=["\n\n", "\n", ". ", " ", ""]
)

chunks = splitter.split_documents(pdfs)
# Getting rid of small irrelevant chunks
chunks = [c for c in chunks if not is_noise_chunk(c.page_content)]

# Creating embedding model
embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

# Create & persist Chroma DB
persist_dir = "./chroma_db"

# Collection Name
collection_name = "pdf_chunks"

# Creating the vectorstore for the 1st time
# vectorstore = Chroma.from_documents(
#     documents=chunks,
#     embedding=embedding_model,
#     persist_directory=persist_dir,
#     collection_name= collection_name
# )

# Loading the existing vectorstore next time onwards
vectorstore = Chroma(
    collection_name= collection_name,
    persist_directory= persist_dir,
    embedding_function=embedding_model
)

#vectorstore.similarity_search("What is the paper Attention is all you need?", k =5)

# Create a custom prompt

custom_prompt = ChatPromptTemplate.from_template(
    """
    Use the following context to answer the question.
    If you don't know the answer based on the context, just say you don't know and nothing else.
    Provide specific details from the context to support your answer.
    
    Context: {context}
    
    Question: {question}
    """
)

## Convert vector store to retriever, so that it can be included in the retrieval chain
# retriever = vectorstore.as_retriever(
#     search_kwargs={"k":10} ## Retrieve top 10 relevant chunks
# )

# Initializing the llm
llm = init_chat_model("openai:gpt-5-mini")

# Creating the RAG chain using LCEL
# rag_chain_lcel = (
#     {
#         "context": retriever | format_docs,
#         "question": RunnablePassthrough()
#     }
#     | custom_prompt
#     | llm
#     | StrOutputParser()
# )


def run_rag_pipeline(topic: str) -> dict:
    state = {}
    
    print("Checking internally for the information\n")
    # Invoking the rag_chain
    print("\n" + "="*50 )
    print("Step 1 - Information is being retrieved...")
    print("="*50+"\n")
    
    result = vectorstore.similarity_search_with_score(topic, k=10)
    
    if result[0][1] < 1.5:
        formatted_result = format_docs(result)
        state["result"] = formatted_result
            
        # Writing the report
        print("\n" + "="*50 )
        print("Step 2 - Writer is drafting the report...")
        print("="*50)
        
        state["report"] = writer_chain.invoke({
            "topic" : topic,
            "research" : state["result"]
        })
        
        print("\n Final Report\n",state['report'])
        
        # Critic the report
        print("\n"+" ="*50)
        print("step 3 - critic is reviewing the report ")
        print("="*50)
        
        state["feedback"] = critic_chain.invoke({
            "report":state['report']
        })
        
        print("\n critic report \n", state['feedback'])
        
        return state
    else:
        state["result"] = ""
        print("Couldn't find anything internally.\n")
        return state





