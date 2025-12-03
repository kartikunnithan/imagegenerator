import streamlit as st
import re
from google import genai
from PIL import Image
from google import types
from io import BytesIO
from config import GEMINI_API_KEY
client=genai.Client(api_key=GEMINI_API_KEY)
def safe_prompt(p):
    banned=r"violence|weapons|drugs|hate speech|adult content"
    return not re.search(banned,p,re.IGNORECASE)
def generate_image(prompt):
    if not safe_prompt(prompt):
        return None,"⚠️ Prompt contains inappropriate content."
    try:
        for chunk in client.models.generate_content_stream(
            model="gemini-2.0-flash-preview-image-generation",
            content=[types.Content(role="user",parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(response_format=types.ResponseFormat(type=types.ResponseFormat.Type.IMAGE)),
        ):
            if chunk.content:
                for part in chunk.content[0].parts:
                    if part.image:
                        image_data=part.image.image_bytes
                        image=Image.open(BytesIO(image_data))
                        return image,None
        return None,"⚠️ Failed to generate image."
    except Exception as e:
        return None,f"⚠️ Error: {str(e)}"
st.title("Gemini Image Generation")
prompt=st.text_input("Enter your image description:")
if st.button("Generate"):
    img, error = generate_image(prompt)
    if img:
        st.image(img, caption="Generated image")
    else:
        st.warning(error)