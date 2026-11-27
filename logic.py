import requests
from config import API_KEY

def generate_image(prompt):
    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }
    params = {
        "width": 1024,
        "height": 1024,
        "model": "flux"
    }
    base_url = "https://gen.pollinations.ai/"
    url = f"https://gen.pollinations.ai/image/{prompt}"
    response = requests.get(url, params=params, headers=headers)
    if response.status_code == 200:
        with open("M6L1/anime_girl_dattebayo.png", "wb") as f:
            f.write(response.content)
        return "УФПЕФНО САХРАНИНО"
    else:
        return "ашибка лол"
    

if __name__ == "__main__":
    text = generate_image("Beautiful anime cute style, girl, long hair, blue eyes, wearing a school uniform, sitting in a classroom, soft lighting, detailed background")
    print(text)