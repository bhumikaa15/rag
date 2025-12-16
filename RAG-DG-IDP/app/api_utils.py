import requests
import streamlit as st
from pydantic import HttpUrl

def get_api_response(question, session_id, model):
    headers = {'accept': 'application/json', 'Content-Type': 'application/json'}
    data = {"question": question, "model": model}
    if session_id:
        data["session_id"] = session_id

    try:
        response = requests.post("http://localhost:8000/chat", headers=headers, json=data)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API request failed with status code {response.status_code}: {response.text}")
            return None
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        return None

def upload_document(file):
    try:
        files = {"file": (file.name, file, file.type)}
        response = requests.post("http://localhost:8000/upload-doc", files=files)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to upload file. Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"An error occurred while uploading the file: {str(e)}")
        return None

def list_documents():
    try:
        response = requests.get("http://localhost:8000/list-docs")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to fetch document list. Error: {response.status_code} - {response.text}")
            return []
    except Exception as e:
        st.error(f"An error occurred while fetching the document list: {str(e)}")
        return []

def delete_document(file_id):
    headers = {'accept': 'application/json', 'Content-Type': 'application/json'}
    data = {"file_id": file_id}

    try:
        response = requests.post("http://localhost:8000/delete-doc", headers=headers, json=data)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to delete document. Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"An error occurred while deleting the document: {str(e)}")
        return None

'''def upload_url(url):
    headers = {'accept': 'application/json', 'Content-Type': 'application/json'}
    try:
        response = requests.post("http://localhost:8000/upload-link",headers=headers,)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to reach the provided URL. Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"An error occured:{str(e)}")
        return False'''

def upload_url(url):
    headers = {'accept': 'application/json', 'Content-Type': 'application/json'}
    payload = {"link": url.strip()}  # Send URL in JSON format
    print(type(url))
    try:
        response = requests.post("http://localhost:8000/upload-link", headers=headers, json=payload)

        if response.status_code == 200:
            return response.json()  # Return JSON response
        else:
            st.error(f"Failed to reach the API. Error: {response.status_code} - {response.text}")
            return {"error": response.text, "status": response.status_code}
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        return {"error": str(e), "status": "exception"}

def clear_url_contents(contentID):
    headers = {'accept': 'application/json', 'Content-Type': 'application/json'}
    data = {"contentID": contentID}
    try:
        response = requests.post("http://localhost:8000/delete-url_contents", headers=headers, json=data)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to clear contents. Error: {response.status_code} - {response.text}")
            return response.json()
    except Exception as e:
        st.error(f"An error occurred while clearing the contents: {str(e)}")
        return {"error": str(e), "status": "exception"}
    
def generate_image_response(img, img_query, session_id, model):
    headers = {'accept': 'application/json'} # Keep 'accept' header
    
    # Data payload for form fields
    data_payload = {
        "img_query": img_query if img_query else "", # Ensure it's at least an empty string
        "session_id": session_id if session_id else "",
        "model": model.value if hasattr(model, 'value') else model # Handle if model is enum or str
    }
    
    # Files payload for the image file
    # Ensure img.name, img.getvalue(), img.type are accessible and correct
    files_payload = {
        "file": (img.name, img.getvalue(), img.type) 
    }

    try:
        response = requests.post(
            "http://localhost:8000/describe-image/",
            headers=headers,
            data=data_payload,    # Form fields
            files=files_payload   # File part
        )
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API request failed with status code {response.status_code}: {response.text}")
            return None
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        return None