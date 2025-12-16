import streamlit as st
from api_utils import get_api_response, generate_image_response

def display_chat_interface():
    # Display chat history
    prompt=None
    upload_button=False
    ask=False
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    with st.container():
        print("Entered Container")
        col1,col2=st.columns([10,1])
        with col1:
            print("Entered col1")
            prompt = st.chat_input("Query:", key="main_chat_input")
        with col2:
            print("Entered col2")
            print(prompt)
            if prompt is None or "":
                upload_button = st.button("📷", key="upload_img_btn",disabled=False)
            else:
                st.button("📷", key="upload_img_btn",disabled=True)
      
    # Handle new user input
    if prompt is not None and prompt != "":
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.spinner("Generating response..."):
            response = get_api_response(prompt, st.session_state.session_id, st.session_state.model)
            
            if response:
                st.session_state.session_id = response.get('session_id')
                st.session_state.messages.append({"role": "assistant", "content": response['answer']})
                print("Response produced")
                with st.chat_message("assistant"):
                    st.markdown(response['answer'])

                with st.expander("Details"):
                    st.subheader("Generated Answer")
                    st.code(response['answer'])
                    st.subheader("Context")
                    st.code(response['context'])
                    st.subheader("Model Used")
                    st.code(response['model'])
                    st.subheader("Session ID")
                    st.code(response['session_id'])
            else:
                st.error("Failed to get a response from the API. Please try again.")

    
    if upload_button:
            print("button before upload:",upload_button)
            popover_uploaded_files = st.file_uploader(
                    "Upload Images",
                    type=["png", "jpg", "jpeg"],
                    accept_multiple_files=True,
                )
            print(type(popover_uploaded_files))
            print("button after upload:",upload_button)
            with st.popover("Uploaded image"):
                st.image(popover_uploaded_files, width=250)
                popover_image_query = st.text_input("Query for image(s) (optional):")
                ask=st.button("Ask")
                if ask:
                    with st.spinner("Analysing image..."):
                        print("analysing image...")
                        response= generate_image_response(popover_uploaded_files,popover_image_query,st.session_state.session_id,st.session_state.model)
                    
                    if response:
                        st.session_state.session_id = response.get('session_id')
                        st.session_state.messages.append({"role": "assistant", "content": response['answer']})

                        with st.chat_message("assistant"):
                            st.markdown(response['answer'])

                        with st.expander("Details"):
                            st.subheader("Generated Answer")
                            st.code(response['answer'])
                            st.subheader("Context")
                            st.code(response['context'])
                            st.subheader("Model Used")
                            st.code(response['model'])
                            st.subheader("Session ID")
                            st.code(response['session_id'])
                    else:
                        st.error("Failed to get a response from the API. Please try again.")    
                    

'''
import streamlit as st
from api_utils import get_api_response

def display_chat_interface():
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle new user input
    if prompt := st.chat_input("Query:"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get API response
        with st.spinner("Generating response..."):
            response = get_api_response(prompt, st.session_state.session_id, st.session_state.model)

            if response:
                st.session_state.session_id = response.get('session_id')
                st.session_state.messages.append({"role": "assistant", "content": response['answer']})

                with st.chat_message("assistant"):
                    st.markdown(response['answer'])

                with st.expander("Details"):
                    st.subheader("Generated Answer")
                    st.code(response['answer'])
                    st.subheader("Context")
                    st.code(response['context'])
                    st.subheader("Model Used")
                    st.code(response['model'])
                    st.subheader("Session ID")
                    st.code(response['session_id'])
            else:
                st.error("Failed to get a response from the API. Please try again.")
'''