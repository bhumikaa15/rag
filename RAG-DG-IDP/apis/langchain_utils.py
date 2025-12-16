import json
import os
from typing import List

from langchain_huggingface import HuggingFacePipeline
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
#from langchain.chains import create_history_aware_retriever, create_retrieval_chain
#from langchain.chains.combine_documents import create_stuff_documents_chain

from langchain_classic.chains.combine_documents import create_stuff_documents_chain  
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_classic.chains.history_aware_retriever import create_history_aware_retriever

from langchain_core.documents import Document
from chroma_utils import vectorstore
from huggingface_hub import InferenceClient
from langchain_google_genai import ChatGoogleGenerativeAI

from prompts_gallery import image_description_agent_prompt

os.environ['GOOGLE_API_KEY']="AIzaSyBvJ2tIpc_D3LlEkfiRpAjYqh-QMhx8IpQ"


repo_id = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

llm_client = InferenceClient(

    model=repo_id,
    timeout=120,

)

# Initialize retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# Output parser
output_parser = StrOutputParser()

# System prompts
contextualize_q_system_prompt = (
    "Given a chat history and the latest user question "
    "which might reference context in the chat history, "
    "formulate a standalone question which can be understood "
    "without the chat history. Do NOT answer the question, "
    "just reformulate it if needed and otherwise return it as is."
)

contextualize_q_prompt = ChatPromptTemplate.from_messages([
    ("system", contextualize_q_system_prompt),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
])

qa_prompt = ChatPromptTemplate.from_messages([
    ("system", image_description_agent_prompt ),
    ("system", "Context: {context}"),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}")
])

def get_rag_chain(model):
    # Load the Hugging Face model with the pipeline
    #hf_model = pipeline("text-generation", model=model)
    
    # Create Hugging Face Pipeline for Langchain
    #llm = HuggingFacePipeline(pipeline=hf_model)

    llm=ChatGoogleGenerativeAI(model=model,
                               temperature=0.4,
                               max_retries=5)
    
    # Create retriever and QA chains
    history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_prompt)
    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)

    # Create the RAG chain
    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)
    
    return rag_chain


def call_llm(inference_client: InferenceClient, prompt: str):

    response = inference_client.post(

        json={

            "inputs": prompt,

            "parameters": {"max_new_tokens": 200},

            "task": "text-generation",

        },

    )

    return json.loads(response.decode())[0]["generated_text"]