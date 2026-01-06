import httpx
import json
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

async def generate_image(prompt):
    url = "https://stablediffusionapi.com/api/v4/dreambooth"
    payload = json.dumps({
        "key": os.getenv("STABLEDIFFUSION_API_KEY"),
        "model_id": "meinapastelv6",
        "prompt": prompt,
        "negative_prompt": "bad anatomy, bad hands, three hands, three legs, bad arms, missing legs, missing arms, poorly drawn face, bad face, fused face, cloned face, worst face, three crus, extra crus, fused crus, worst feet, three feet, fused feet, fused thigh, three thigh, fused thigh, extra thigh, worst thigh, missing fingers, extra fingers, ugly fingers, long fingers, horn, extra eyes, huge eyes, 2girl, amputation, disconnected limbs, cartoon, cg, 3d, unreal, animate",
        "width": "512",
        "height": "512",
        "samples": "1",
        "num_inference_steps": "30",
        "safety_checker": "no",
        "enhance_prompt": "yes",
        "seed": None,
        "guidance_scale": 7.5,
        "multi_lingual": "no",
        "panorama": "no",
        "self_attention": "no",
        "upscale": "no",
        "embeddings": "embeddings_model_id",
        "lora": "lora_model_id",
        "webhook": None,
        "track_id": None
    })
    headers = {'Content-Type': 'application/json'}
    async with httpx.AsyncClient(timeout=60.0) as client:  # 60초 시간 초과 설정
        response = await client.post(url, headers=headers, data=payload)

        if response.status_code == 200:
            response_json = response.json()
            output_links = response_json.get('output', [])
            if output_links:
                return output_links[0]  # 첫 번째 이미지 URL 반환
            else:
                return "No image generated"
        else:
            return "Image generation failed"