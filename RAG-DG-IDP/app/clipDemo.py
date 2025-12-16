import streamlit as st

# Initialize session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Chat input for text
prompt = st.chat_input("Query:")

# File uploader for images and audio
uploaded_file = st.file_uploader("Upload an image or audio file", type=["png", "jpg", "jpeg", "mp3", "wav"])

if prompt or uploaded_file:
    # Store user query in session state
    user_message = {"role": "user", "content": prompt, "file": None}

    with st.chat_message("user"):
        if prompt:
            st.markdown(prompt)

        if uploaded_file:
            file_type = uploaded_file.type.split('/')[0]  # 'image' or 'audio'

            if file_type == "image":
                st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
                user_message["file"] = uploaded_file

            elif file_type == "audio":
                st.audio(uploaded_file, format=uploaded_file.type)
                user_message["file"] = uploaded_file

    st.session_state.messages.append(user_message)
