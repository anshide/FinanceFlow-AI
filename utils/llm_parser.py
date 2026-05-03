import os
import json
from google import genai
from PIL import Image
import numpy as np
import cv2

def extract_bill_data(image_np):
    # Retrieve API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"error": "API Key not found. Please check your .env file."}
        
    client = genai.Client(api_key=api_key)
    
    # Convert numpy array to PIL Image for Gemini
    if len(image_np.shape) == 2:
        # Grayscale
        img_pil = Image.fromarray(image_np).convert('RGB')
    else:
        # If it's BGR from OpenCV, convert to RGB
        img_rgb = cv2.cvtColor(image_np, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img_rgb)
            
    # System prompt
    prompt = """
    You are an expert accountant specializing in receipt and bill analysis.
    Analyze the provided image and extract the following information in strict JSON format:
    {
        "vendor_name": "Name of the store or vendor",
        "date": "Date of the transaction (e.g. DD/MM/YYYY)",
        "total_amount": "Total amount paid as a string (e.g. '120.50' or '1,200.00')",
        "category": "One of: Food, Travel, Electronics, Groceries, Utility, Other"
    }
    If a value is missing or unreadable, return null for that field. 
    Return ONLY valid JSON. Do not include markdown formatting like ```json.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, img_pil]
        )
        text = response.text.strip()
        
        # Clean up markdown if Gemini includes it despite the prompt
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
            
        data = json.loads(text.strip())
        return data
    except Exception as e:
        return {"error": str(e)}
