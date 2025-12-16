from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from pydantic import HttpUrl
from typing import List
class ModelName(str, Enum):
    #GPT4_O = "gpt-4o"
    #GPT4_O_MINI = "gpt-4o-mini"
    #HF_BIGSCIENCE = "bigscience/bloom-560m"
    #MISTRAL_INSTRUCT = "mistralai/Mistral-7B-Instruct-v0.3"
    #FASTCHAT = "lmsys/fastchat-t5-3b-v1.0"
    #MICROSOFT = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    GEMINI1="gemini-1.5-flash"
    GEMINI2="gemini-2.0-flash"
    GEMINI2L="gemini-2.0-flash-lite"
    GEMINI25="gemini-2.5-flash"
    GEMINI25L="gemini-2.5-flash-lite"


class QueryInput(BaseModel):
    question: str
    session_id: str = Field(default=None)
    model: ModelName = Field(default=ModelName.GEMINI2)

class QueryResponse(BaseModel):
    answer: str
    session_id: str
    model: ModelName
    context: str

class DocumentInfo(BaseModel):
    id: int
    filename: str
    upload_timestamp: datetime

class DeleteFileRequest(BaseModel):
    file_id: int

#class SourceURL(BaseModel):
#    link: HttpUrl

class WebScrapeResponse(BaseModel):
    #documents: List[dict] = Field(..., description="List of scraped documents.")
    message: str

class WebScrapeRequest(BaseModel):
    #link: HttpUrl = Field(..., description="The URL to scrape.")
    link: str

class DeleteURLcontentRequest(BaseModel):
    contentID: int

class DeleteURLcontentResponse(BaseModel):
    message: str 
    error: str

class ImageDescriptionResponse(BaseModel):
    """
    Response model for the image description endpoint.
    """
    description: str = Field(..., description="The generated description of the image.")  