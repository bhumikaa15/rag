import os
import time
import uuid
import logging
import shutil
import io

from PIL import Image
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from huggingface_hub import InferenceClient
from fastapi.middleware.cors import CORSMiddleware

from pydantic_models import QueryInput, QueryResponse, DocumentInfo, DeleteFileRequest, WebScrapeRequest, WebScrapeResponse, DeleteURLcontentRequest, DeleteURLcontentResponse, ImageDescriptionResponse
from langchain_utils import get_rag_chain, call_llm
from db_utils import insert_application_logs, get_chat_history, get_all_documents, insert_document_record, delete_document_record
from chroma_utils import index_document_to_chroma, split_and_load_urlContents, delete_urlContent_from_chroma, delete_document_from_chroma
from langScrape import crawl_and_scrape
from image_description_agent import generate_image_description

prevlink=""
response_context=""
contentID=0

hf_api_key = os.getenv("HF_API_KEY")
os.environ["HF_AUTH_TOKEN"] = hf_api_key


# Set up logging
logging.basicConfig(filename='app.log', level=logging.INFO)

# Initialize FastAPI app
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)
LANGCHAIN_TRACING_V2= "true"
LANGCHAIN_ENDPOINT="https://api.smith.langchain.com"
LANGCHAIN_API_KEY=os.getenv("LANGCHAIN_API_KEY")
os.environ[LANGCHAIN_API_KEY]=LANGCHAIN_API_KEY
#LANGCHAIN_API_KEY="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"
LANGCHAIN_PROJECT="RAG_HuggingFace"

'''
repo_id = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

llm_client = InferenceClient(

    model=repo_id,

    timeout=120,

)
'''

@app.post("/chat", response_model=QueryResponse)
def chat(query_input: QueryInput):
    session_id = query_input.session_id or str(uuid.uuid4())
    logging.info(f"Session ID: {session_id}, User Query: {query_input.question}, Model: {query_input.model.value}")
    #ogging.info(f"Session ID: {session_id}, User Query: {query_input.question}, Model: {llm_client.model}")
    
    chat_history = get_chat_history(session_id)
    rag_chain = get_rag_chain(query_input.model.value)
    answer = rag_chain.invoke({
        "input": query_input.question,
        "chat_history": chat_history
    })
    response_context=str(answer['context'])
    #answer=call_llm(llm_client,query_input.question)
    #insert_application_logs(session_id, query_input.question, answer, llm_client.model)
    insert_application_logs(session_id, query_input.question, answer['answer'], query_input.model.value)
    logging.info(f"Session ID: {session_id}, AI Response: {answer['answer']}")
    return QueryResponse(answer=answer['answer'], session_id=session_id, model=query_input.model.value,context=response_context)
    #return QueryResponse(answer=answer, session_id=session_id, model=llm_client.model)

@app.post("/upload-doc")
def upload_and_index_document(file: UploadFile = File(...)):
    allowed_extensions = ['.pdf', '.docx', '.html']
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Allowed types are: {', '.join(allowed_extensions)}")

    temp_file_path = f"temp_{file.filename}"

    try:
        # Save the uploaded file to a temporary file
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_id = insert_document_record(file.filename)
        success = index_document_to_chroma(temp_file_path, file_id)

        if success:
            return {"message": f"File {file.filename} has been successfully uploaded and indexed.", "file_id": file_id}
        else:
            delete_document_record(file_id)
            raise HTTPException(status_code=500, detail=f"Failed to index {file.filename}.")
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.get("/list-docs", response_model=list[DocumentInfo])
def list_documents():
    return get_all_documents()


@app.post("/delete-doc")
def delete_document(request: DeleteFileRequest):
    chroma_delete_success = delete_document_from_chroma(request.file_id)

    if chroma_delete_success:
        db_delete_success = delete_document_record(request.file_id)
        if db_delete_success:
            return {"message": f"Successfully deleted document with file_id {request.file_id} from the system."}
        else:
            return {"error": f"Deleted from Chroma but failed to delete document with file_id {request.file_id} from the database."}
    else:
        return {"error": f"Failed to delete document with file_id {request.file_id} from Chroma."}

@app.post("/upload-link",response_model=WebScrapeResponse)
def upload_url(request: WebScrapeRequest):
    start_time=time.time()
    prevlink=""
    contentID=1
    print("Control reached the end point")
    if not request.link==prevlink:    
        prevlink=request.link
        delete_urlContent_from_chroma(contentID)
        #print(prevlink)
        url_contents=crawl_and_scrape(request.link)
        split_and_load_urlContents(url_contents,contentID)
        end_time=time.time()
        print(f"Time consumed: {end_time-start_time:.6f} seconds")
        return {"message":f"Content successfully loaded!"}
    else: 
        end_time=time.time()
        print(f"Time consumed: {end_time-start_time:.6f} seconds")
        return {"message":f"Content was already loaded!"}


@app.post("/delete-url_contents",response_model=DeleteURLcontentResponse)
def clear_url_contents(request:DeleteURLcontentRequest):
    deleteStatus=delete_urlContent_from_chroma(request.contentID)
    if deleteStatus==True:
        return {"message": "Contents cleared succesfully."}
    if deleteStatus==False:
        return {"error": "Failed to clear contents."}

@app.post("/describe-image/", response_model=ImageDescriptionResponse, tags=["Image Analysis"])
async def describe_image(
    file: UploadFile = File(..., description="The image file to be described."),
    img_query: str = Form(None), # Optional query from the user about the image
    session_id: str = Form(None), # Optional session_id
    model: str = Form(None)       # Optional model name (text model, vision model is usually fixed)
    ):
    """
    Receives an image, sends it to the Gemini Pro Vision model,
    and returns a textual description.
    """
    logging.info(f"Describe image request: query='{img_query}', session_id='{session_id}', model='{model}'")

    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail=f"File provided is not an image. Content type: {file.content_type}"
        )

    try:
        # --- Image Processing ---
        # Read the contents of the uploaded file into memory
        image_contents = await file.read()

        # Use the Python Imaging Library (PIL) to open the image from the bytes
        img = Image.open(io.BytesIO(image_contents))

        # Pass the PIL image and the user's query to the agent
        response = await generate_image_description(img, query=img_query)
        
        if not response.text:
            raise HTTPException(
                status_code=500,
                detail="The model did not generate a description. Please try again."
            )

        return ImageDescriptionResponse(description=response.text)

    except Exception as e:
        # Catch any other exceptions during processing
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing the image: {str(e)}"
        )