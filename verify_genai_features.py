import requests
import os
from dotenv import load_dotenv

# Load env to get URL if needed, or assume localhost
load_dotenv()
API_URL = "http://localhost:8001/generate"

def test_generation():
    print("--- Testing GenAI Upgrade Logic ---")
    
    # Test Data
    prompt = "A futuristic city with flying cars"
    
    # 1. Simple Request
    print("\n1. Sending Simple Request (Gemini 3 Pro, 1 Image)...")
    try:
        response = requests.post(API_URL, data={
            "prompt": prompt,
            "provider": "gemini",
            "model_id": "gemini-3-pro-image-preview",
            "include_thoughts": True,
            "use_search_grounding": True
        })
        
        if response.status_code == 200:
            data = response.json()
            print("Success!")
            if data.get("thought_log"):
                print("Thought Log detected (Len):", len(data["thought_log"]))
                print("First thought snippet:", data["thought_log"][0][:100] + "...")
            else:
                print("No thought log returned (might be expected for simple prompts or if model decided no thoughts)")
            
            if data.get("images"):
                print(f"Generated {len(data['images'])} images.")
        else:
            print("Error:", response.status_code, response.text)
            
    except Exception as e:
        print("Request failed:", e)

    # 2. Advanced Request (Safety, Search, Count)
    print("\n2. Sending Advanced Request (Count=2, Safety=Block None)...")
    try:
        # Note: server handles loop for count
        response = requests.post(API_URL, data={
            "prompt": "Blue circle",
            "provider": "gemini",
            "number_of_images": 2,
            "safety_filter": "block_none"
        })
        
        if response.status_code == 200:
            data = response.json()
            print("Success!")
            if data.get("images"):
                print(f"Generated {len(data['images'])} images (Expected 2).")
        else:
            print("Error:", response.status_code, response.text)

    except Exception as e:
        print("Request failed:", e)

if __name__ == "__main__":
    test_generation()
