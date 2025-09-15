from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import base64
import uuid
import os

app = FastAPI(title="Google Gemini API Image Editor", 
description="A simple API that uses Google's Gemini API to modify images based on text prompts.",
version="1.0.0")

@app.get("/",tags=["Root"])
def root():
    return {"message": "This is just hoem route to test server"}

#-> Model for input prompt
class Image_Prompt_Request(BaseModel):
    prompt: str
    api_key: str

#-> Model for upload image response
class Upload_Image_Response(BaseModel):
    message: str
    filename: str
    image_created: bool

file_path = None

@app.post("/upload-image", tags=["Image Generation"])
async def upload_image(file:UploadFile=File(...)):
    global file_path
    try:
        # Check if file is provided
        if not file:
            raise HTTPException(
                status_code=400,
                detail="No file provided. Please upload an image file."
            )
        
        # Check if file has a filename
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="File has no filename. Please provide a valid image file."
            )
        
        # Check file size (limit to 10MB)
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(
                status_code=413,
                detail="File too large. Please upload an image smaller than 10MB."
            )
        
        # Check file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Please upload one of: {', '.join(allowed_types)}"
            )
        
        # Reset file pointer after reading
        await file.seek(0)
        
        #Image stored here
        upload_dir = Path("uploads") #Path creates folder x in current directory (this is way to provide directory path)
        upload_dir.mkdir(exist_ok=True) #This will create directory for use
        file_path = upload_dir / file.filename #file saving place and style(./uploads/filename.png)
        file_path = str(file_path)
        
        with open(file_path, "wb") as f:
            f.write(content)
            
        return Upload_Image_Response(
            message=f"Image processed! Created {file.filename}",
            filename=file.filename,
            image_created=True
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing the Image: {str(e)}"
        )

class Image_Response(BaseModel):
    prompt:str
    image_url: str
    local_path: str
    message: str

Linkedin_Prompt = """
You are a professional LinkedIn profile picture generator. Your task is to modify the given image and create a LinkedIn profile picture with following characteristics:
A high-resolution professional portrait of a confident, approachable person, mid-aged male leader with formal business attire and glasses with a soft smile. The background 
is neutral and softly blurred Corporate office background with city skyline to highlight the face. The lighting is natural and flattering, ensuring the face is well-lit 
without harsh shadows. The image is from shoulders up, with focus on the eyes, portraying trust, expertise, and professionalism.
"""
Instagram_Prompt = """
You are a professional Instagram profile picture generator. Your task is to modify the given image and create an instagram profile picture with following characteristics:
A vibrant and stylish close-up portrait of a creative male with beard and earrings, wearing streetwear, with graffiti wall background. Smiling man with sunlit natural
background, soft pastel tones, with bright, soft lighting and a colorful background that complements but doesn’t distract from the face. The person is smiling or posing 
naturally. The composition should feel playful, artistic, and authentic, suitable for a creative lifestyle or personal brand.
"""
X_Prompt = """
You are a professional X profile picture generator. Your task is to modify the given image and create a X(twitter) profile picture with following characteristics:
A clear and high-contrast headshot of a person looking directly at the camera, with a simple and uncluttered background. The face is sharp and well-lit, with subtle 
expressions of confidence or friendliness. Minimalistic portrait with dark grey background. Person wearing a hoodie. The image is cropped to fit small profile 
sizes, ensuring easy recognition, and avoids unnecessary props or distractions
"""

def fetch_option(option: str):
    if option.strip().lower() == "linkedin":
        return Linkedin_Prompt
    elif option.strip().lower() == "instagram":
        return Instagram_Prompt
    elif option.strip().lower() == "x":
        return X_Prompt
    else:
        raise HTTPException(status_code=400, detail="Invalid option, Select right option")

@app.post("/generate-image",tags=["Image Generation"])
async def generate_image(request: Image_Prompt_Request):
    try:
        # Check if API key is provided
        api_key = request.api_key
        if not api_key:
            raise HTTPException(
                status_code=400,
                detail="API key is required. Please provide your GEMINI_API_KEY."
            )
        
        # Check if prompt is provided and not empty
        if not request.prompt or not request.prompt.strip():
            raise HTTPException(
                status_code=400,
                detail="Prompt is required and cannot be empty. Please provide a valid prompt (linkedin, instagram, or x)."
            )
        
        # Check if image has been uploaded
        if not file_path or not os.path.exists(file_path):
            raise HTTPException(
                status_code=400,
                detail="No image uploaded. Please upload an image first using /upload-image endpoint."
            )
        
        # Validate prompt option
        try:
            prompt_text = fetch_option(request.prompt)
        except HTTPException as e:
            raise e
        
        # Initialize Gemini client
        try:
            client = genai.Client(api_key=api_key)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to initialize Gemini client. Please check your API key. Error: {str(e)}"
            )
        
        # Generate image using Gemini API
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash-image-preview",
                contents=[prompt_text, file_path],
                config=types.GenerateContentConfig(response_modalities=["Image"]),
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to generate image with Gemini API. Error: {str(e)}"
            )
        
        # Check if response is valid
        if not response or not response.candidates:
            raise HTTPException(
                status_code=500,
                detail="No response received from Gemini API. Please try again."
            )
        
        # Create output directory if it doesn't exist
        output_dir = "generated_images"
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to create output directory. Error: {str(e)}"
            )
        
        # Generate unique filename
        unique_id = str(uuid.uuid4())[:8]
        filename = f"generated_image_{unique_id}.png"
        local_path = os.path.join(output_dir, filename)
        
        # Extract and save the generated image
        image_saved = False
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    try:
                        # Decode the base64 image data
                        image_data = base64.b64decode(part.inline_data.data)
                        image = Image.open(BytesIO(image_data))
                        image.save(local_path)
                        image_saved = True
                        break
                    except Exception as e:
                        raise HTTPException(
                            status_code=500,
                            detail=f"Failed to save generated image. Error: {str(e)}"
                        )
        
        if not image_saved:
            raise HTTPException(
                status_code=500,
                detail="No image data found in API response. Please try again with a different prompt or image."
            )
        
        return Image_Response(
            prompt=request.prompt,
            image_url=f"file://{os.path.abspath(local_path)}",
            local_path=local_path,
            message=f"Image generated and saved successfully as {filename}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error occurred: {str(e)}"
        )
    