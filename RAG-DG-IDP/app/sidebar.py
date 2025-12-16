import streamlit as st
from api_utils import upload_document, list_documents, delete_document, upload_url, clear_url_contents

from pydantic import HttpUrl
def display_sidebar():
    # Model selection
    #model_options = ["gemini-1.5-flash","bigscience/bloom-560m","TinyLlama/TinyLlama-1.1B-Chat-v1.0","mistralai/Mistral-7B-Instruct-v0.3","lmsys/fastchat-t5-3b-v1.0"] #"gpt-4o", "gpt-4o-mini",
    model_options = ["gemini-2.5-flash","gemini-2.5-flash-lite","gemini-2.0-flash","gemini-2.0-flash-lite","gemini-1.5-flash"]
    st.sidebar.selectbox("Select Model", options=model_options, key="model")

    # Document upload
    uploaded_file = st.sidebar.file_uploader("Choose a file", type=["pdf", "docx", "html"])
    if uploaded_file and st.sidebar.button("Upload"):
        with st.spinner("Uploading..."):
            upload_response = upload_document(uploaded_file)
            if upload_response:
                st.sidebar.success(f"File uploaded successfully with ID {upload_response['file_id']}.")
                st.session_state.documents = list_documents()

    # List and delete documents
    st.sidebar.header("Uploaded Documents")
    if st.sidebar.button("Refresh Document List"):
        st.session_state.documents = list_documents()

    # Display document list and delete functionality
    if "documents" in st.session_state and st.session_state.documents:
        for doc in st.session_state.documents:
            st.sidebar.text(f"{doc['filename']} (ID: {doc['id']})")

        selected_file_id = st.sidebar.selectbox("Select a document to delete", 
                                                options=[doc['id'] for doc in st.session_state.documents])
        if st.sidebar.button("Delete Selected Document"):
            delete_response = delete_document(selected_file_id)
            if delete_response:
                st.sidebar.success(f"Document deleted successfully.")
                st.session_state.documents = list_documents()
    url=st.sidebar.text_input("Enter the website URL here")
    if st.sidebar.button("Upload URL"):
        print("upload Button pressed")
        if url=="" or url==None:
            st.sidebar.markdown(''':red[Enter a valid URL!]''')
        else:
            upload_status=upload_url(url)
            if upload_status:
                st.sidebar.markdown(''':green[Contents loaded!]''')
            else:
                st.sidebar.markdown(''':red[Failed to upload]''')
    if st.sidebar.button("Clear URL contents"):
        print("clear button pressed")
        clear_message=clear_url_contents(1)
        print(clear_message)
        try:
            if clear_message['message']:
                st.sidebar.markdown(f''':green[{clear_message['message']}]''')
        except:
            if clear_message['error']:
                st.sidebar.markdown(f''':red[{clear_message['error']}]''')