"""
Minimal test for Gemini Live API connection
"""

import os
import asyncio
from google import genai
from google.genai import types

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Check API key
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("❌ Error: GEMINI_API_KEY not found!")
    exit(1)

print(f"✅ API Key found: {api_key[:10]}...")

# Initialize client
client = genai.Client(api_key=api_key)

# Minimal configuration
CONFIG = types.LiveConnectConfig(
    response_modalities=["TEXT"],
    media_resolution="MEDIA_RESOLUTION_MEDIUM",
)

# Test different models
models_to_test = [
    "models/gemini-2.0-flash-exp",
    "models/gemini-2.0-flash",
    "models/gemini-1.5-flash",
    "models/gemini-1.5-pro",
]

async def test_connection(model_name):
    print(f"\n🔍 Testing model: {model_name}")
    try:
        async with client.aio.live.connect(model=model_name, config=CONFIG) as session:
            print(f"✅ Successfully connected to {model_name}")
            await session.send(input="Hello", end_of_turn=True)
            
            turn = session.receive()
            async for response in turn:
                if text := response.text:
                    print(f"🤖 Response: {text}")
                    break
                    
    except Exception as e:
        print(f"❌ Failed with {model_name}: {e}")

async def main():
    print("🚀 Testing Gemini Live API connections...")
    
    for model in models_to_test:
        await test_connection(model)
        await asyncio.sleep(1)  # Small delay between tests

if __name__ == "__main__":
    asyncio.run(main()) 