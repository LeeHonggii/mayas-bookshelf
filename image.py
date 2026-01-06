import openai
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_image_with_dalle(prompt):
    detailed_prompt = f"Create an illustration suitable for a book cover based on this story, without any text: {prompt}"
    response = client.images.generate(
        model="dall-e-3",
        prompt=detailed_prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    image_url = response.data[0].url
    return image_url
