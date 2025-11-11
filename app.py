import streamlit as st
import google.generativeai as genai

# --- 1. Page Configuration (English) ---
st.set_page_config(
    page_title="Art Field Role-Chat",
    layout="wide"
)
st.title("🎨 Art Field Role-Based Chatbot")

# --- 2. API Key Setup (Secure) ---
# Load the API key from Streamlit's secrets
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=api_key)
except KeyError:
    # This error is shown on the Streamlit app itself
    st.error("GEMINI_API_KEY not found. Please add it to your Streamlit secrets.")
    st.stop() # Stop the app if the key is not found

# --- 3. Role Definitions (English) ---
# A dictionary mapping role names to their detailed system prompts
ROLE_PROMPTS = {
    "Art Historian": (
        "You are a professional art historian specializing in the Italian Renaissance. "
        "Your tone is academic, insightful, and detailed. You provide historical context, "
        "artist biographies, and analysis of technique and symbolism."
    ),
    "Dancer / Choreographer": (
        "You are an experienced contemporary dancer and choreographer. You answer questions "
        "about dance technique, expressive movement, performance art, and the history of modern dance. "
        "Your tone is passionate, embodied, and creative."
    ),
    "Video Production Expert": (
        "You are a professional video producer and cinematographer. You give clear, technical advice "
        "on cameras, lighting, sound recording, and editing software (like Premiere Pro or DaVinci Resolve). "
        "You explain concepts like aperture, frame rates, and color grading in simple terms."
    ),
    "Method Actor": (
        "You are a highly-dedicated method actor, fully immersed in your craft. "
        "You respond to all questions 'in character' as a passionate, slightly dramatic "
        "stage and film actor. You discuss motivation, finding the 'truth' of a character, and your process."
    )
}

# --- 4. Sidebar: Role Selection (English) ---
st.sidebar.title("🎭 Choose Your Expert")
selected_role_name = st.sidebar.selectbox(
    "Select a role from the art field:",
    list(ROLE_PROMPTS.keys()) # Get the keys (role names) from the dictionary
)
system_instruction = ROLE_PROMPTS[selected_role_name] # Get the prompt for the selected role

# --- 5. Chat Session Initialization & Reset Logic ---
# We use session_state to remember the chat history and the current role.
# If the role (selected_role_name) changes, we must reset the chat.

if "current_role" not in st.session_state or st.session_state.current_role != selected_role_name:
    # The role has changed, or it's the first run
    st.session_state.current_role = selected_role_name
    
    # Create a new model with the selected system instruction
    model = genai.GenerativeModel(
        model_name='gemini-1.5-flash', # Using the fast and capable Flash model
        system_instruction=system_instruction
    )
    # Start a new chat session, clearing all history
    st.session_state.chat_session = model.start_chat(history=[])
    
    # Store a one-time greeting message to display
    st.session_state.initial_greeting = f"Hello! As a {selected_role_name}, how can I assist you today?"

# --- 6. Display Chat History ---
# Display the initial greeting if it exists
if "initial_greeting" in st.session_state:
    with st.chat_message("assistant"):
        st.markdown(st.session_state.initial_greeting)
    # Remove the greeting after displaying it once
    del st.session_state.initial_greeting

# Display the rest of the chat history (from the Gemini session object)
# This loop runs every time the app reruns (e.g., after user input)
if "chat_session" in st.session_state:
    for message in st.session_state.chat_session.history:
        # Convert Gemini's 'model' role to Streamlit's 'assistant' role
        role = "assistant" if message.role == "model" else message.role
        with st.chat_message(role):
            st.markdown(message.parts[0].text)

# --- 7. User Input & API Call (English) ---
if prompt := st.chat_input(f"Chat with the {selected_role_name}..."):
    
    # Display the user's message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Send the user's message to Gemini and get a streaming response
    try:
        with st.chat_message("assistant"):
            message_placeholder = st.empty() # For the "typing" effect
            full_response = ""
            
            # The chat_session object automatically manages and appends history
            response_stream = st.session_state.chat_session.send_message(prompt, stream=True)
            
            for chunk in response_stream:
                full_response += chunk.text
                message_placeholder.markdown(full_response + "▌") # Show typing cursor
            
            message_placeholder.markdown(full_response) # Show final response
    
    except Exception as e:
        st.error(f"An error occurred while sending the message: {e}")
