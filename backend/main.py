from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types
import os
import base64
from dotenv import load_dotenv
import logging
import uuid
from datetime import datetime
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize client
PROJECT_ID = os.environ.get("PROJECT_ID")
LOCATION = os.environ.get("LOCATION", "us-central1")

try:
    if os.environ.get("GOOGLE_API_KEY"):
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"), vertexai=False)
        logger.info("Initialized GenAI Client with API Key")
    elif PROJECT_ID:
        client = genai.Client(vertexai=True, project=PROJECT_ID, location=LOCATION)
        logger.info(f"Initialized GenAI Client with Vertex AI (Project: {PROJECT_ID})")
    else:
        client = genai.Client(vertexai=False)
        logger.info("Initialized GenAI Client (Attempting default credentials)")
except Exception as e:
    logger.error(f"Client initialization failed: {e}")
    print(f"Warning: Client initialization failed: {e}")
    client = None

class GenerationResponse(BaseModel):
    text: str | None = None
    image_base64: str | None = None  # Backward compatibility: first image
    images: list[str] | None = None  # All images as base64
    thought_log: list[str] | None = None
    usage_metadata: dict | None = None
    saved_image_path: str | None = None  # Backward compatibility: first path
    saved_image_paths: list[str] | None = None  # All saved paths

# Helper function with retry logic
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def call_genai_with_retry(model_id, contents, config):
    if not client:
        raise Exception("GenAI client not initialized")
    return client.models.generate_content(
        model=model_id,
        contents=contents,
        config=config
    )

def upload_to_gemini(file_content, mime_type):
    with open("temp_upload_file", "wb") as f:
        f.write(file_content)
    
    try:
        if not client:
             raise Exception("GenAI client not initialized")
        
        uploaded_file = client.files.upload(path="temp_upload_file", config=types.UploadFileConfig(mime_type=mime_type))
        logger.info(f"Uploaded file to GenAI: {uploaded_file.name}")
        return uploaded_file
    finally:
        if os.path.exists("temp_upload_file"):
            os.remove("temp_upload_file")

# Initialize OpenAI Client
try:
    from openai import OpenAI
    
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    
    # Mask keys for logging
    masked_key = f"{api_key[:8]}...{api_key[-4:]}" if api_key else "None"
    logger.info(f"OpenAI Config Check - Key: {masked_key}, URL: {base_url}")

    if api_key and base_url:
        openai_client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        logger.info(f"Initialized OpenAI Client (Base URL: {base_url})")
    else:
        openai_client = None
        logger.info("OpenAI Client not initialized (Missing keys)")
except ImportError:
    openai_client = None
    logger.warning("openai package not found")

@app.post("/generate", response_model=GenerationResponse)
async def generate_content(
    prompt: str = Form(...),
    files: list[UploadFile] = File(None),
    system_instruction: str | None = Form(None),
    provider: str = Form("gemini"), # gemini or openai
    model_id: str = Form("gemini-3-pro-image-preview"),
    image_size: str = Form("4K"),
    aspect_ratio: str = Form("16:9"),
    safety_filter: str = Form("block_some"), # block_none, block_few, block_some, block_most
    person_generation: str | None = Form(None),
    use_search_grounding: bool = Form(False),
    include_thoughts: bool = Form(True),
    number_of_images: int = Form(1)
):
    request_id = str(uuid.uuid4())
    logger.info(f"[{request_id}] Received generation request. Provider: {provider} Prompt: {prompt[:50]}...")

    response_text = ""
    thought_log = []
    response_images = []
    saved_image_paths = []
    usage = {}

    try:
        if provider == "openai":
            if not openai_client:
                 # Debug info for user
                 api_key = os.environ.get("OPENAI_API_KEY")
                 base_url = os.environ.get("OPENAI_BASE_URL")
                 masked_key = f"{api_key[:8]}...{api_key[-4:]}" if api_key else "None"
                 detail_msg = f"OpenAI client not initialized. Key: {masked_key}, URL: {base_url}, Model: {model_id}"
                 logger.error(f"[{request_id}] {detail_msg}")
                 raise HTTPException(status_code=500, detail=detail_msg)
            
            # OpenAI Image Generation
            openai_size = "1024x1024"
            if "1792" in image_size or "16:9" in aspect_ratio:
                 openai_size = "1792x1024"
            elif "9:16" in aspect_ratio:
                 openai_size = "1024x1792"
            
            logger.info(f"[{request_id}] Calling OpenAI Provider: {model_id} Size: {openai_size}")
            
            full_prompt = f"{system_instruction} {prompt}" if system_instruction else prompt

            # Handle n (number of images) with hardcap
            n_images = number_of_images if number_of_images <= 4 else 4
            if n_images < 1: n_images = 1

            response = openai_client.images.generate(
                model=model_id, 
                prompt=full_prompt.strip(),
                n=n_images,
                size=openai_size,
                response_format="b64_json" 
            )
            
            if response.data:
                for i, item in enumerate(response.data):
                    if item.b64_json:
                        image_b64 = item.b64_json
                        response_images.append(image_b64)
                        
                        os.makedirs("generated_images", exist_ok=True)
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"generated_images/{timestamp}_{request_id[:8]}_openai_{i}.png"
                        with open(filename, "wb") as f:
                            f.write(base64.b64decode(image_b64))
                        saved_image_paths.append(os.path.abspath(filename))
                        logger.info(f"[{request_id}] OpenAI Image {i} saved")
            
        else:
            # Default: Google GenAI (Gemini)
            if not client:
                logger.error(f"[{request_id}] GenAI client not initialized")
                raise HTTPException(status_code=500, detail="GenAI client not initialized.")

            contents = [prompt]
            
            # Updated: Handle List of Files
            if files:
                valid_files = [f for f in files if f.filename] # Filter empty inputs
                if valid_files:
                    logger.info(f"[{request_id}] Processing {len(valid_files)} uploaded files")
                    for file in valid_files:
                        file_content = await file.read()
                        try:
                            uploaded_file = upload_to_gemini(file_content, file.content_type)
                            contents.append(uploaded_file)
                        except Exception as e:
                            logger.error(f"[{request_id}] File upload failed for {file.filename}: {e}")

            # Safety Settings Mapping
            safety_threshold = types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE 
            if safety_filter == "block_none": safety_threshold = types.HarmBlockThreshold.BLOCK_NONE
            elif safety_filter == "block_few": safety_threshold = types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE
            elif safety_filter == "block_most": safety_threshold = types.HarmBlockThreshold.BLOCK_ONLY_HIGH
            
            safety_config = [
                types.SafetySetting(category=cat, threshold=safety_threshold)
                for cat in [
                    types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    types.HarmCategory.HARM_CATEGORY_HARASSMENT,
                    types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT
                ]
            ]

            # Google Search Grounding Tool
            tools_config = []
            if use_search_grounding and "gemini-3" in model_id:
                try:
                    tools_config = [types.Tool(google_search=types.GoogleSearch())]
                    logger.info(f"[{request_id}] Enabled Google Search Grounding")
                except Exception as e:
                    logger.warning(f"[{request_id}] Search grounding config warning: {e}")

            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_modalities=['TEXT', 'IMAGE'],
                safety_settings=safety_config,
                tools=tools_config if tools_config else None,
                candidate_count=1, # Explicitly 1 per call usually better for images with thoughts
                image_config=types.ImageConfig(
                     aspect_ratio=aspect_ratio,
                     image_size=image_size,
                )
            )
            
            logger.info(f"[{request_id}] Calling GenAI model: {model_id}")
            
            target_count = number_of_images if number_of_images <= 4 else 4
            if target_count < 1: target_count = 1
            
            # Loop for multiple images if requested (since Gemini SDK/Model limits candidates often)
            for attempt in range(target_count):
                if attempt > 0: logger.info(f"[{request_id}] Generating image {attempt+1}/{target_count}...")
                
                try:
                    response = call_genai_with_retry(model_id, contents, config)
                    
                    if response.candidates:
                        for i, candidate in enumerate(response.candidates):
                            if candidate.content and candidate.content.parts:
                                for j, part in enumerate(candidate.content.parts):
                                    is_thought = getattr(part, "thought", False)
                                    if part.text:
                                        if is_thought:
                                            if include_thoughts: thought_log.append(part.text)
                                        else:
                                            # Avoid duplicating text if we loop, but usually text is only in 1st result
                                            # Or append with separator? For now append.
                                            response_text += part.text + "\n"
                                    elif part.inline_data:
                                        image_b64 = base64.b64encode(part.inline_data.data).decode('utf-8')
                                        response_images.append(image_b64)
                                        
                                        os.makedirs("generated_images", exist_ok=True)
                                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                        idx = len(response_images)
                                        filename = f"generated_images/{timestamp}_{request_id[:8]}_{idx}.png"
                                        with open(filename, "wb") as f:
                                            f.write(part.inline_data.data)
                                        saved_image_paths.append(os.path.abspath(filename))
                                        
                    if response.usage_metadata:
                         usage["total_token_count"] = usage.get("total_token_count", 0) + response.usage_metadata.total_token_count

                except Exception as loop_e:
                     logger.error(f"[{request_id}] Error in loop {attempt}: {loop_e}")

        return GenerationResponse(
            text=response_text.strip(),
            thought_log=thought_log if thought_log else None,
            image_base64=response_images[0] if response_images else None,
            images=response_images if response_images else None,
            usage_metadata=usage,
            saved_image_path=saved_image_paths[0] if saved_image_paths else None,
            saved_image_paths=saved_image_paths if saved_image_paths else None
        )

    except Exception as e:
        logger.error(f"[{request_id}] Error generating content: {e}")
        # print(f"Error generating content: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class OpenAIImageRequest(BaseModel):
    prompt: str
    model: str | None = "dall-e-3"
    n: int | None = 1
    quality: str | None = "standard"
    response_format: str | None = "url" 
    size: str | None = "1024x1024"
    style: str | None = "vivid"
    user: str | None = None

class OpenAIImageObject(BaseModel):
    b64_json: str | None = None
    url: str | None = None
    revised_prompt: str | None = None

class OpenAIImageResponse(BaseModel):
    created: int
    data: list[OpenAIImageObject]

@app.post("/v1/images/generations", response_model=OpenAIImageResponse)
async def openai_image_generation(request: OpenAIImageRequest):
    request_id = str(uuid.uuid4())
    logger.info(f"[{request_id}] Received OpenAI format generation request. Prompt: {request.prompt[:50]}...")
    
    if not client:
        raise HTTPException(status_code=500, detail="GenAI client not initialized")

    image_size = "2K"
    aspect_ratio = "1:1"
    
    if request.size:
        if "1792x1024" in request.size:
            aspect_ratio = "16:9"
        elif "1024x1792" in request.size:
             aspect_ratio = "9:16"
        elif "1024x1024" in request.size:
             aspect_ratio = "1:1"
    
    model_id = "gemini-3-pro-image-preview"

    config = types.GenerateContentConfig(
        response_modalities=['TEXT', 'IMAGE'],
        image_config=types.ImageConfig(
             aspect_ratio=aspect_ratio,
             image_size=image_size,
        )
    )

    try:
        contents = [request.prompt]
        logger.info(f"[{request_id}] Calling GenAI model via OpenAI endpoint: {model_id}")
        response = client.models.generate_content(
            model=model_id,
            contents=contents,
            config=config
        )

        data_objects = []
        if response.candidates:
             for candidate in response.candidates:
                 if candidate.content and candidate.content.parts:
                     for part in candidate.content.parts:
                         if part.inline_data:
                             b64_data = base64.b64encode(part.inline_data.data).decode('utf-8')
                             
                             os.makedirs("generated_images", exist_ok=True)
                             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                             index = len(data_objects)
                             filename = f"generated_images/{timestamp}_{request_id[:8]}_openai_{index}.png"
                             with open(filename, "wb") as f:
                                 f.write(part.inline_data.data)
                             
                             img_obj = OpenAIImageObject()
                             if request.response_format == "b64_json":
                                 img_obj.b64_json = b64_data
                             else:
                                 img_obj.url = f"data:image/png;base64,{b64_data}"
                                 
                             img_obj.revised_prompt = request.prompt
                             data_objects.append(img_obj)

        if not data_objects:
             raise HTTPException(status_code=500, detail="No images generated")

        return OpenAIImageResponse(
            created=int(datetime.now().timestamp()),
            data=data_objects
        )

    except Exception as e:
        logger.error(f"[{request_id}] OpenAI endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
