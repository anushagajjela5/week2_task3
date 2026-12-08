
import os
import streamlit as st
from google import genai

st.set_page_config(
    page_title="AI Content Generator",
    page_icon="✍️",
    layout="centered"
)

st.title("✍️ AI Content Generator")
st.write("Generate blogs and social media captions using Google Gemini.")

# API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    api_key = st.sidebar.text_input(
        "Enter Gemini API Key",
        type="password"
    )

if not api_key:
    st.info("Please enter your Gemini API key in the sidebar.")
    st.stop()

client = genai.Client(api_key=api_key)

# User inputs
st.subheader("Content Settings")

topic = st.text_input(
    "Enter your topic",
    placeholder="Example: Benefits of Artificial Intelligence"
)

content_type = st.selectbox(
    "Select content type",
    ["Blog Post", "Social Media Caption"]
)

tone = st.selectbox(
    "Choose writing tone",
    ["Professional", "Friendly", "Informative",
     "Creative", "Funny", "Persuasive"]
)

if content_type == "Blog Post":
    length = st.selectbox(
        "Choose blog length",
        ["Short (200 words)", "Medium (500 words)",
         "Long (800 words)"]
    )
else:
    length = st.selectbox(
        "Choose caption length",
        ["Short", "Medium", "Long"]
    )

extra_instructions = st.text_area(
    "Additional instructions (optional)",
    placeholder="Example: Use simple English and include examples."
)

def generate_content(prompt):
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt
    )
    return response.text

def build_prompt():
    return f"""
    You are a professional AI content writer.

    Create a {content_type} about: {topic}

    Writing tone: {tone}
    Desired length: {length}

    Additional instructions:
    {extra_instructions}

    Requirements:
    - Write clear and meaningful content.
    - Use proper headings where appropriate.
    - Avoid unnecessary repetition.
    - Make the content engaging and readable.
    """

# Generate
if st.button("✨ Generate Content", use_container_width=True):
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        try:
            with st.spinner("Generating your content..."):
                prompt = build_prompt()
                result = generate_content(prompt)
                st.session_state["generated_content"] = result
                st.session_state["original_prompt"] = prompt
        except Exception as e:
            st.error(f"Could not generate content: {e}")

# Display generated content
if "generated_content" in st.session_state:

    st.divider()
    st.subheader("📝 Generated Content")

    edited_content = st.text_area(
        "You can edit your content below:",
        value=st.session_state["generated_content"],
        height=350,
        key="content_editor"
    )

    word_count = len(edited_content.split())
    character_count = len(edited_content)

    col1, col2 = st.columns(2)
    col1.metric("Word Count", word_count)
    col2.metric("Character Count", character_count)

    st.download_button(
        "⬇️ Download Content",
        data=edited_content,
        file_name="generated_content.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.divider()
    st.subheader("🔄 Improve Your Content")

    if st.button("Regenerate Content"):
        try:
            with st.spinner("Generating a new version..."):
                result = generate_content(
                    st.session_state["original_prompt"]
                )
                st.session_state["generated_content"] = result
                st.rerun()
        except Exception as e:
            st.error(f"Regeneration failed: {e}")

    refinement = st.text_input(
        "How would you like to improve it?",
        placeholder="Example: Make it shorter and more engaging."
    )

    if st.button("Improve Content"):
        if not refinement.strip():
            st.warning("Enter an improvement instruction.")
        else:
            try:
                with st.spinner("Improving your content..."):
                    prompt = f"""
                    Improve the following content based on these instructions:

                    Instructions: {refinement}

                    Existing content:
                    {edited_content}

                    Return only the improved content.
                    """
                    result = generate_content(prompt)
                    st.session_state["generated_content"] = result
                    st.rerun()
            except Exception as e:
                st.error(f"Improvement failed: {e}")

st.divider()
st.caption("AI Content Generator | Powered by Google Gemini")

