import gradio as gr
from google import genai
import os
import time
from dotenv import load_dotenv
load_dotenv()


# --- CONFIGURATION ---
DEFAULT_MODEL = os.getenv("MODEL_NAME", os.getenv("GENAI_MODEL", "gemini-3-flash-preview"))
# Support multiple env var names; prefer AI_API_KEY
API_KEY = os.getenv("AI_API_KEY")
PORT = int(os.getenv("PORT", "8080"))
HOST = os.getenv("HOST", "0.0.0.0")

if not API_KEY:
    print("WARNING: AI_API_KEY not found. Please set it.")

# Initialize the NEW Google GenAI Client (v1 SDK)
client = genai.Client(api_key=API_KEY)

# --- SYSTEM PROMPTS ---
SYSTEM_INSTRUCTION = """
You are an empathetic AI Interviewer. 
Your goal is to ask the user questions to get to know them.
You will receive inputs that might be Text, Audio, or Video.

For every interaction, output your response in this specific format:

**EMOTIONAL ANALYSIS:** 
(Provide a 2-sentence analysis of the user's emotional state.)

**NEXT QUESTION:**
(Acknowledge their answer briefly and ask a relevant follow-up question.)
"""

def process_interaction(history, text_input, audio_input, video_input):
    """
    Handles the logic.
    Returns history as a LIST OF DICTIONARIES to satisfy your specific Gradio version.
    """
    
    # Initialize content parts for Gemini
    user_content_parts = [SYSTEM_INSTRUCTION]
    user_display_message = "" # What we show in the user's chat bubble
    has_input = False

    # --- HANDLE VIDEO ---
    if video_input is not None:
        has_input = True
        print(f"Uploading video: {video_input}")
        
        # Upload using the new SDK
        video_file = client.files.upload(file=video_input)
        
        # Wait for processing
        while video_file.state.name == "PROCESSING":
            time.sleep(1)
            video_file = client.files.get(name=video_file.name)
            
        user_content_parts.append(video_file)
        user_content_parts.append("Analyze this video response and answer the user.")
        user_display_message = "📹 [Video Response Submitted]"

    # --- HANDLE AUDIO ---
    elif audio_input is not None:
        has_input = True
        print(f"Uploading audio: {audio_input}")
        audio_file = client.files.upload(file=audio_input)
        
        user_content_parts.append(audio_file)
        user_content_parts.append("Analyze this audio response and answer the user.")
        user_display_message = "🎙️ [Audio Response Submitted]"

    # --- HANDLE TEXT ---
    elif text_input and text_input.strip() != "":
        has_input = True
        user_content_parts.append(f"User Text Response: {text_input}")
        user_display_message = text_input
    
    if not has_input:
        # Return existing state if no input
        return history, "", "Please provide a response via Video, Audio, or Text."

    # --- ADD CONTEXT FROM HISTORY ---
    # History is a list of dicts: [{'role': 'user', 'content': '...'}, ...]
    if len(history) > 0:
        # Get the content of the last message (which should be from the assistant)
        last_msg = history[-1]
        if last_msg.get('role') == 'assistant':
            last_bot_msg = last_msg.get('content')
            user_content_parts.append(f"Context - The AI previously asked: {last_bot_msg}")

    # --- CALL GEMINI (New SDK) ---
    analysis_text = "Analysis pending..."
    bot_reply = "I'm thinking..."

    try:
        response = client.models.generate_content(
            model=DEFAULT_MODEL,
            contents=user_content_parts
        )
        full_response = response.text
        
        # Parse the response
        parts = full_response.split("**NEXT QUESTION:**")
        
        if len(parts) > 1:
            analysis_text = parts[0].replace("**EMOTIONAL ANALYSIS:**", "").strip()
            bot_reply = parts[1].strip()
        else:
            analysis_text = "Could not parse specific analysis format."
            bot_reply = full_response

    except Exception as e:
        err = str(e)
        if "RESOURCE_EXHAUSTED" in err or "429" in err:
            bot_reply = "I’m temporarily rate-limited. Please try again shortly."
            analysis_text = "Quota/rate limit reached. Consider waiting, enabling billing, or switching projects."
        else:
            bot_reply = "I'm having trouble connecting to the AI right now."
            analysis_text = f"Error: {err}"

    # --- UPDATE CHAT HISTORY ---
    # APPEND DICTIONARIES (Format: {"role": "user", "content": "..."})
    history.append({"role": "user", "content": user_display_message})
    history.append({"role": "assistant", "content": bot_reply})
    
    return history, "", analysis_text

# --- BUILD THE UI ---
with gr.Blocks(title="AI Multimodal Interviewer") as demo:
    
    gr.Markdown("# 🤖 AI Multimodal Interviewer")
    gr.Markdown("I will ask you questions. You can reply by **typing**, **speaking**, or **recording video**.")

    with gr.Row():
        # LEFT COLUMN: Chat Interface
        with gr.Column(scale=2):
            # FIXED: Removed 'type' argument entirely. 
            # We will handle the format manually in the function.
            chatbot = gr.Chatbot(label="Interview Conversation", height=500)
            
            with gr.Tabs():
                with gr.TabItem("💬 Text Chat"):
                    txt_input = gr.Textbox(placeholder="Type your answer here...", label="Text Response")
                
                with gr.TabItem("🎙️ Audio Response"):
                    aud_input = gr.Audio(sources=["microphone"], type="filepath", label="Record Audio")
                
                with gr.TabItem("📹 Video Response"):
                    vid_input = gr.Video(sources=["webcam"], format="mp4", label="Record Video")

            submit_btn = gr.Button("Submit Response", variant="primary")

        # RIGHT COLUMN: Emotional Analytics
        with gr.Column(scale=1):
            gr.Markdown("### 🧠 Live Emotional Analysis")
            analysis_box = gr.Markdown(
                "*Analysis will appear here after you respond...*",
                elem_classes="analysis-box"
            )

    # INITIALIZATION
    def init_chat():
        # Return list of DICTIONARIES for the greeting
        return [{"role": "assistant", "content": "Hello! I'm your AI interviewer. To get started, please introduce yourself and tell me how you are feeling today?"}]

    demo.load(init_chat, outputs=chatbot)

    # EVENT LISTENER
    submit_btn.click(
        fn=process_interaction,
        inputs=[chatbot, txt_input, aud_input, vid_input],
        outputs=[chatbot, txt_input, analysis_box]
    ).then(
        # Clear inputs after sending
        lambda: (None, None),
        outputs=[aud_input, vid_input]
    )

if __name__ == "__main__":
    # Bind to 0.0.0.0 for container compatibility (override with HOST env if needed)
    demo.launch(server_name=HOST, server_port=PORT, share=False)