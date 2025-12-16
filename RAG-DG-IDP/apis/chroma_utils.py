from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, UnstructuredHTMLLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from typing import List
from langchain_core.documents import Document
import os

from dotenv import load_dotenv

load_dotenv()

# Initialize text splitter and embedding function
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, length_function=len)
embedding_function = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Initialize Chroma vector store
vectorstore = Chroma(persist_directory="./chroma_db", embedding_function=embedding_function)

def load_and_split_document(file_path: str) -> List[Document]:
    if file_path.endswith('.pdf'):
        loader = PyPDFLoader(file_path)
    elif file_path.endswith('.docx'):
        loader = Docx2txtLoader(file_path)
    elif file_path.endswith('.html'):
        loader = UnstructuredHTMLLoader(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_path}")

    documents = loader.load()
    return text_splitter.split_documents(documents)

def index_document_to_chroma(file_path: str, file_id: int) -> bool:
    try:
        splits = load_and_split_document(file_path)

        # Add metadata to each split
        for split in splits:
            split.metadata['file_id'] = file_id

        vectorstore.add_documents(splits)
        return True
    except Exception as e:
        print(f"Error indexing document: {e}")
        return False

#New function added here
def split_and_load_urlContents(url_contents, contentID):
    url_splits=text_splitter.split_documents(doc for doc in url_contents)
    for split in url_splits:
        split.metadata['web_content_id'] = contentID
    print(len(url_splits),"documents with contentID ",contentID," were added to the vectorstore")
    vectorstore.add_documents(url_splits)

def delete_urlContent_from_chroma(contentID: int):
    try:
        #docs_without_ids = vectorstore._collection.get(where={"id": {"$exists": False}})
        #print(docs_without_ids)

        #all_docs = vectorstore._collection.get()

        # Filter documents where ID is missing or empty
        #missing_id_docs = [doc for doc in all_docs['documents'] if not doc]
        #print(missing_id_docs)

        docs = vectorstore.get(where={"web_content_id": contentID})
        print(f"Found {len(docs['ids'])} document chunks for web_content_id {contentID}")
        #vectorstore.delete(ids=None)
        vectorstore._collection.delete(where={"web_content_id": contentID})
        print(f"Deleted all documents with web_content_id {contentID}")
        return True
    except Exception as e:
        print(f"Error deleting content with web_content_id {contentID} from Chroma: {str(e)}")
        return False

def delete_document_from_chroma(file_id: int) -> bool:
    """
    Deletes all document chunks associated with a given file_id from ChromaDB.
    """
    try:
        # Check how many documents match the file_id before deletion
        docs_to_delete = vectorstore.get(where={"file_id": file_id})
        num_docs_found = len(docs_to_delete.get('ids', []))
        
        if num_docs_found == 0:
            print(f"No document chunks found with file_id {file_id}. Nothing to delete.")
            return True # Or False, depending on desired behavior for non-existent IDs

        print(f"Found {num_docs_found} document chunks for file_id {file_id}. Attempting deletion.")
        
        # Perform the deletion
        vectorstore._collection.delete(where={"file_id": file_id})
        
        # Optionally, verify deletion (though ChromaDB's delete is usually synchronous)
            
        print(f"Successfully initiated deletion for document chunks with file_id {file_id}.")
        return True
    except Exception as e:
        print(f"Error deleting document with file_id {file_id} from Chroma: {str(e)}")
        return False
