import streamlit as st
from api_utils import get_api_response, generate_image_response
from PIL import Image
import base64
import io

st.set_page_config(layout="wide")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = ""

if "model" not in st.session_state:
    st.session_state.model = "gemini-2.0-flash"


def display_chat_interface():
    # Custom styling to fix input at bottom and scroll messages
    st.markdown("""
    <style>
    .chat-container {
        display: flex;
        flex-direction: column;
        height: auto; #90vh;
    }
    .message-area {
        flex: 1;
        overflow-y: auto;
        padding-bottom: 1rem;
    }
    .input-area {
        position: sticky;
        bottom: 0;
        background-color: white;
        padding-top: 0.5rem;
        border-top: 1px solid #ddd;
    }
    </style>
    """, unsafe_allow_html=True)

    with st.container():
        #st.markdown('<div class="chat-container">', unsafe_allow_html=True)

        # Scrollable message area
        st.markdown('<div class="message-area">', unsafe_allow_html=True)
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message.get("images"):
                    for img in message["images"]:
                        st.image(img, width=250)
        st.markdown('</div>', unsafe_allow_html=True)

        # Input area with image upload
        st.markdown('<div class="input-area">', unsafe_allow_html=True)
        upload_button = False
        col1, col2 = st.columns([10, 1])
        with col1:
            prompt = st.chat_input("Query:", key="main_chat_input")
        with col2:
            # Show camera button if no text input is currently being processed in this script run
            if prompt is None:
                upload_button = st.button("📷", key="upload_img_btn")
            else:
                upload_button = False # Ensure it's defined

        # Handle image uploads
        if upload_button:
            with st.popover("Upload Image(s)"):
                popover_uploaded_files = st.file_uploader(
                    "Upload Images",
                    type=["png", "jpg", "jpeg"],
                    accept_multiple_files=True, # Allows multiple, but we'll process one for now
                    key="popover_file_uploader"
                )
                popover_image_query = st.text_input("Query for image(s) (optional):", key="popover_image_query")
                st.image(popover_uploaded_files, width=250)
                if st.button("Submit Image Query", key="popover_submit_btn"):
                    if popover_uploaded_files:
                        # Process the first uploaded image.
                        # Backend and agent currently handle one image.
                        first_file_to_process = popover_uploaded_files[0]
                        
                        # Read bytes for storing in messages and displaying
                        # Be cautious with multiple .read() or .getvalue() on the same UploadedFile stream object.
                        # For display, st.image can often handle the UploadedFile object directly.
                        # For storing, get bytes once.
                        try:
                            # Create a list of bytes for all uploaded images for the message
                            current_batch_image_bytes = [f.getvalue() for f in popover_uploaded_files]
                        except Exception as e:
                            st.error(f"Error reading image file(s): {e}")
                            st.stop()

                        st.session_state.messages.append({
                            "role": "user",
                            "content": popover_image_query if popover_image_query else "Uploaded image(s).",
                            "images": current_batch_image_bytes
                        })
                        with st.chat_message("user"):
                            if popover_image_query:
                                st.markdown(popover_image_query)
                            for img_byte_val in current_batch_image_bytes:
                                st.image(img_byte_val, width=250)
                        
                        with st.spinner("Analyzing image..."):
                            response = generate_image_response(
                                first_file_to_process, # Pass the UploadedFile object
                                popover_image_query,
                                st.session_state.session_id,
                                st.session_state.model # This is the text model, vision model is fixed on backend
                            )
                        
                        if response and response.get('description'):
                            assistant_content = response['description']
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": assistant_content
                            })
                            with st.chat_message("assistant"):
                                st.markdown(assistant_content)
                            
                            with st.expander("Details"):
                                st.subheader("Image Description")
                                st.code(assistant_content)
                                st.subheader("Vision Model") # Placeholder
                                st.code("Gemini Vision Model (Backend)") # More accurate
                            st.rerun()
                        else:
                            st.error("Failed to get a description for the image. API response might be malformed or empty.")
                    else:
                        st.warning("Please upload at least one image.")

        # If prompt is submitted
        if prompt:
            st.session_state.messages.append({
                "role": "user",
                "content": prompt
                # Images are handled by the popover flow
            })
            with st.chat_message("user"):
                st.markdown(prompt)

            # Get API response
            with st.spinner("Generating response..."):
                response = get_api_response(prompt, st.session_state.session_id, st.session_state.model)
            
            if response and response.get('answer'):
                st.session_state.session_id = response.get('session_id')
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response['answer']
                })
                with st.chat_message("assistant"):
                    st.markdown(response['answer'])
                with st.expander("Details"):
                    st.subheader("Generated Answer")
                    st.code(response.get('answer', 'N/A'))
                    st.subheader("Context")
                    st.code(response.get('context', 'N/A'))
                    st.subheader("Model Used")
                    st.code(response.get('model', 'N/A'))
                    st.subheader("Session ID")
                    st.code(response.get('session_id', 'N/A'))
                st.rerun()
            else:
                st.error("Failed to get a response from the API. Please try again.")

        st.markdown('</div>', unsafe_allow_html=True)  # input-area
        st.markdown('</div>', unsafe_allow_html=True)  # chat-container
