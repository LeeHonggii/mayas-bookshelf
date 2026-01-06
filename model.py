from langchain.llms import CTransformers
from langchain.chains import LLMChain
from langchain import PromptTemplate
import openai
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

custom_prompt_template = """
You are an AI that generates stories. Create a story snippet based on the given query and return the story snippets.
Query: {query}

The response must be a helpful story snippet.
Helpful Story Snippet:
"""
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# OpenAI 클라이언트 설정

def chat_with_openai(prompt, model="gpt-3.5-turbo"):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a bilingual assistant fluent in English and Korean."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

def translate_to_english(text, model="gpt-3.5-turbo"):
    """한글 텍스트를 영어로 번역합니다."""
    prompt = f"Translate the following Korean text to English: {text}"
    translated_text = chat_with_openai(prompt, model=model)
    return translated_text

def translate_to_korean(text, model="gpt-3.5-turbo"):
    """영어 텍스트를 한글로 번역합니다."""
    prompt = f"Translate the following English text to Korean: {text}"
    response = chat_with_openai(prompt, model=model)
    to_remove = "Translate the following English text to Korean:"
    translated_text = response.replace(to_remove, "").strip()
    return translated_text

def set_custom_prompt():
    prompt = PromptTemplate(template=custom_prompt_template,
                            input_variables=['query'])
    return prompt

def load_model():
    llm = CTransformers(
        model = "./model/PlotBot-V2-13b_Q5_K_M.gguf",
        model_type="llama",
        max_new_tokens = 512,
        temperature = 0.2,
        repetition_penalty = 1.15
    )

    return llm

def chain_pipeline():
    llm = load_model()
    qa_prompt = set_custom_prompt()
    qa_chain = LLMChain(
        prompt=qa_prompt,
        llm=llm
    )
    return qa_chain

llmchain = chain_pipeline()

def bot(query):
    llm_response = llmchain.run({"query": query})
    return llm_response