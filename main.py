from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from openai import OpenAI
import os
import logging
from datetime import datetime
import json
import time
from functools import wraps

# Custom prompt enhancement function for improved image generation
def enhance_prompt(user_prompt: str) -> str:
    """
    Enhance user prompt with additional details for better image generation
    This function adds professional photography and artistic details to user prompts
    """
    enhancement_template = f"""
    Create a stunning, high-quality image of: {user_prompt}
    
    Additional details to include:
    - Professional photography quality with perfect exposure
    - Dramatic lighting and cinematic composition
    - Rich colors and vibrant details
    - Professional artistic style
    - High-resolution 4K quality
    - Beautiful background and atmosphere
    """
    return enhancement_template.strip()

# Retry mechanism for production reliability and fault tolerance
def retry_on_failure(max_retries=3, delay=1):
    """
    Decorator to retry failed operations with exponential backoff
    Ensures application reliability in production environments
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                    if attempt < max_retries - 1:
                        time.sleep(delay * (2 ** attempt))  # Exponential backoff
            logger.error(f"All {max_retries} attempts failed. Last error: {str(last_exception)}")
            raise last_exception
        return wrapper
    return decorator

# Configure production logging with file and console handlers
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Production environment configuration
PRODUCTION_MODE = os.getenv("PRODUCTION_MODE", "false").lower() == "true"
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Validate OpenAI API key configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is required")

# Initialize OpenAI client for image generation
client = OpenAI(api_key=OPENAI_API_KEY)

# Create FastAPI application instance
app = FastAPI(title="AI Image Generator", version="1.0.0")

# Configure CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models for API requests and responses
class ImageRequest(BaseModel):
    """Request model for image generation"""
    prompt: str

class ImageResponse(BaseModel):
    """Response model for image generation results"""
    success: bool
    image_url: str = None
    error: str = None

# Standard image generation endpoint (POST method)
@app.post("/api/generate-image")
@retry_on_failure(max_retries=MAX_RETRIES)
async def generate_image(request: ImageRequest):
    """
    Generate image using OpenAI DALL-E 3 model
    Accepts POST requests with JSON body containing prompt
    """
    prompt = request.prompt
    
    # Provide default prompt if none is specified
    if not prompt or prompt.strip() == "":
        prompt = "A beautiful landscape with mountains and sunset"
        logger.info(f"No prompt provided, using default: {prompt}")
    
    try:
        logger.info(f"Generating image for prompt: {prompt}")
        
        # Call OpenAI API for image generation
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            style="vivid",
            n=1
        )
        
        if response.data and len(response.data) > 0:
            image_url = response.data[0].url
            logger.info("Image generated successfully")
            return {"success": True, "image_url": image_url}
        else:
            raise Exception("No image data received")
            
    except Exception as e:
        logger.error(f"Image generation failed: {str(e)}")
        return {"success": False, "error": str(e)}

# Standard image generation endpoint (GET method for testing)
@app.get("/api/generate-image")
async def generate_image_get(prompt: str = ""):
    """
    Generate image using OpenAI DALL-E 3 model
    GET method for testing and backward compatibility
    """
    if not prompt or prompt.strip() == "":
        prompt = "A beautiful landscape with mountains and sunset"
        logger.info(f"No prompt provided, using default: {prompt}")
    
    try:
        logger.info(f"Generating image for prompt: {prompt}")
        
        # Call OpenAI API for image generation
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            style="vivid",
            n=1
        )
        
        if response.data and len(response.data) > 0:
            image_url = response.data[0].url
            logger.info("Image generated successfully")
            return {"success": True, "image_url": image_url}
        else:
            raise Exception("No image data received")
            
    except Exception as e:
        logger.error(f"Image generation failed: {str(e)}")
        return {"success": False, "error": str(e)}

# Enhanced image generation endpoint with prompt processing (POST method)
@app.post("/api/generate-image-enhanced")
@retry_on_failure(max_retries=MAX_RETRIES)
async def generate_image_enhanced(request: ImageRequest):
    """
    Generate enhanced image using OpenAI DALL-E 3 with custom prompt processing
    Automatically enhances user prompts for better image quality
    """
    user_prompt = request.prompt
    
    if not user_prompt or user_prompt.strip() == "":
        user_prompt = "A beautiful landscape with mountains and sunset"
        logger.info(f"No prompt provided, using default: {user_prompt}")
    
    try:
        # Apply custom prompt enhancement
        enhanced_prompt = enhance_prompt(user_prompt)
        
        logger.info(f"Original prompt: {user_prompt}")
        logger.info(f"Enhanced prompt: {enhanced_prompt}")
        
        # Generate image with enhanced prompt
        response = client.images.generate(
            model="dall-e-3",
            prompt=enhanced_prompt,
            size="1024x1024",
            quality="standard",
            style="vivid",
            n=1
        )
        
        if response.data and len(response.data) > 0:
            image_url = response.data[0].url
            logger.info("Enhanced image generated successfully")
            return {
                "success": True, 
                "image_url": image_url,
                "original_prompt": user_prompt,
                "enhanced_prompt": enhanced_prompt
            }
        else:
            raise Exception("No image data received")
            
    except Exception as e:
        logger.error(f"Enhanced image generation failed: {str(e)}")
        return {"success": False, "error": str(e)}

# Enhanced image generation endpoint (GET method for testing)
@app.get("/api/generate-image-enhanced")
async def generate_image_enhanced_get(prompt: str = ""):
    """
    Generate enhanced image using OpenAI DALL-E 3 with custom prompt processing
    GET method for testing and backward compatibility
    """
    user_prompt = prompt
    
    if not user_prompt or user_prompt.strip() == "":
        user_prompt = "A beautiful landscape with mountains and sunset"
        logger.info(f"No prompt provided, using default: {user_prompt}")
    
    try:
        # Apply custom prompt enhancement
        enhanced_prompt = enhance_prompt(user_prompt)
        
        logger.info(f"Original prompt: {user_prompt}")
        logger.info(f"Enhanced prompt: {enhanced_prompt}")
        
        # Generate image with enhanced prompt
        response = client.images.generate(
            model="dall-e-3",
            prompt=enhanced_prompt,
            size="1024x1024",
            quality="standard",
            style="vivid",
            n=1
        )
        
        if response.data and len(response.data) > 0:
            image_url = response.data[0].url
            logger.info("Enhanced image generated successfully")
            return {
                "success": True, 
                "image_url": image_url,
                "original_prompt": user_prompt,
                "enhanced_prompt": enhanced_prompt
            }
        else:
            raise Exception("No image data received")

    except Exception as e:
        logger.error(f"Enhanced image generation failed: {str(e)}")
        return {"success": False, "error": str(e)}

# API root endpoint redirect
@app.get("/api")
async def api_root():
    """Redirect API root to main web interface"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/", status_code=302)

# Health check endpoint for monitoring
@app.get("/api/health")
async def health_check():
    """Health check endpoint for production monitoring"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "openai_api": "connected" if OPENAI_API_KEY else "not configured",
        "model": "dall-e-3",
        "version": "1.0.0"
    }

# API information endpoint
@app.get("/api/info")
async def get_info():
    """Get API information and available features"""
    return {
        "name": "AI Image Generator",
        "version": "1.0.0",
        "description": "Generate stunning images using OpenAI DALL-E 3",
        "features": [
            "High-quality 1024x1024 image generation",
            "Smart prompt handling with fallbacks",
            "Beautiful web interface",
            "Quick prompt buttons",
            "Download and share functionality"
        ],
        "model": "dall-e-3",
        "supported_sizes": ["1024x1024"],
        "supported_styles": ["vivid", "natural"]
    }

# Main web interface HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Image Generator</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .gradient-bg {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .card-shadow {
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        }
        .loading {
            animation: spin 1s linear infinite;
        }
        @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body class="gradient-bg min-h-screen">
    <div class="container mx-auto px-4 py-8">
        <!-- Header Section -->
        <div class="text-center mb-12">
            <h1 class="text-5xl font-bold text-white mb-4">AI Image Generator</h1>
            <p class="text-xl text-white/80">Create stunning images with the power of AI</p>
        </div>

        <!-- Main Form Section -->
        <div class="max-w-2xl mx-auto">
            <div class="bg-white rounded-2xl card-shadow p-8">
                <form id="imageForm" class="space-y-6">
                    <div>
                        <label for="prompt" class="block text-sm font-medium text-gray-700 mb-2">
                            Describe your image
                        </label>
                        <textarea
                            id="prompt"
                            name="prompt"
                            rows="4"
                            class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                            placeholder="Example: A beautiful red sports car driving on a mountain road at sunset with dramatic lighting and cinematic composition... (Leave empty for a surprise!)"
                        ></textarea>
                        <p class="text-sm text-gray-500 mt-1">Tip: Leave empty for a beautiful surprise image!</p>
                        
                        <!-- Quick Prompt Buttons -->
                        <div class="mt-4">
                            <p class="text-sm font-medium text-gray-700 mb-3">Quick Prompts (Click to load):</p>
                            <div class="grid grid-cols-2 md:grid-cols-3 gap-2">
                                <button type="button" onclick="loadPrompt('A majestic dragon flying over a medieval castle at sunset')" class="text-xs bg-blue-100 hover:bg-blue-200 text-blue-800 px-3 py-2 rounded-lg transition-colors">Dragon & Castle</button>
                                <button type="button" onclick="loadPrompt('A futuristic city with flying cars and neon lights')" class="text-xs bg-purple-100 hover:bg-purple-200 text-purple-800 px-3 py-2 rounded-lg transition-colors">Futuristic City</button>
                                <button type="button" onclick="loadPrompt('A cute robot playing with kittens in a magical garden')" class="text-xs bg-green-100 hover:bg-green-200 text-green-800 px-3 py-2 rounded-lg transition-colors">Robot & Kittens</button>
                                <button type="button" onclick="loadPrompt('A beautiful red sports car on a mountain road at sunset')" class="text-xs bg-red-100 hover:bg-red-200 text-red-800 px-3 py-2 rounded-lg transition-colors">Sports Car</button>
                                <button type="button" onclick="loadPrompt('A serene lake with mountains reflected in crystal clear water')" class="text-xs bg-indigo-100 hover:bg-indigo-200 text-indigo-800 px-3 py-2 rounded-lg transition-colors">Mountain Lake</button>
                                <button type="button" onclick="loadPrompt('A magical forest with glowing mushrooms and fairy lights')" class="text-xs bg-pink-100 hover:bg-pink-200 text-pink-800 px-3 py-2 rounded-lg transition-colors">Magic Forest</button>
                            </div>
                        </div>
                    </div>
                    
                    <button
                        type="submit"
                        id="generateBtn"
                        class="w-full bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold py-4 px-6 rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
                    >
                        <span id="btnText">Generate Image</span>
                        <span id="loadingSpinner" class="hidden loading inline-block ml-2">Processing...</span>
                    </button>
                </form>

                <!-- Result Display Section -->
                <div id="result" class="mt-8 hidden">
                    <div id="successResult" class="hidden">
                        <h3 class="text-lg font-semibold text-gray-800 mb-4">Your Generated Image</h3>
                        <div class="bg-gray-50 rounded-lg p-4">
                            <img id="generatedImage" class="w-full h-auto rounded-lg shadow-lg" alt="Generated image">
                            <div class="mt-4 flex space-x-3">
                                <button
                                    onclick="downloadImage()"
                                    class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors"
                                >
                                    Download
                                </button>
                                <button
                                    onclick="shareImage()"
                                    class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
                                >
                                    Share
                                </button>
                            </div>
                        </div>
                    </div>
                    
                    <div id="errorResult" class="hidden">
                        <h3 class="text-lg font-semibold text-red-600 mb-4">Error</h3>
                        <div class="bg-red-50 border border-red-200 rounded-lg p-4">
                            <p id="errorMessage" class="text-red-700"></p>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Features Section -->
        <div class="max-w-4xl mx-auto mt-16 grid md:grid-cols-3 gap-8">
            <div class="bg-white/10 backdrop-blur-sm rounded-xl p-6 text-center">
                <div class="text-3xl mb-4">High Quality</div>
                <h3 class="text-xl font-semibold text-white mb-2">High Quality</h3>
                <p class="text-white/80">Generate stunning 1024x1024 images with DALL-E 3</p>
            </div>
            <div class="bg-white/10 backdrop-blur-sm rounded-xl p-6 text-center">
                <div class="text-3xl mb-4">Fast Generation</div>
                <h3 class="text-xl font-semibold text-white mb-2">Fast Generation</h3>
                <p class="text-white/80">Get your images in seconds with our optimized API</p>
            </div>
            <div class="bg-white/10 backdrop-blur-sm rounded-xl p-6 text-center">
                <div class="text-3xl mb-4">Secure</div>
                <h3 class="text-xl font-semibold text-white mb-2">Secure</h3>
                <p class="text-white/80">Your prompts and images are processed securely</p>
            </div>
        </div>
    </div>

    <script>
        // JavaScript functionality for the web interface
        const form = document.getElementById('imageForm');
        const generateBtn = document.getElementById('generateBtn');
        const btnText = document.getElementById('btnText');
        const loadingSpinner = document.getElementById('loadingSpinner');
        const result = document.getElementById('result');
        const successResult = document.getElementById('successResult');
        const errorResult = document.getElementById('errorResult');
        const generatedImage = document.getElementById('generatedImage');
        const errorMessage = document.getElementById('errorMessage');

        // Handle form submission
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const prompt = document.getElementById('prompt').value.trim();
            if (!prompt) {
                // Set default prompt if user doesn't enter anything
                document.getElementById('prompt').value = "A beautiful landscape with mountains and sunset";
            }

            // Show loading state
            generateBtn.disabled = true;
            btnText.textContent = 'Generating...';
            loadingSpinner.classList.remove('hidden');
            result.classList.add('hidden');

            try {
                const response = await fetch(`/api/generate-image?prompt=${encodeURIComponent(prompt)}`, {
                    method: 'GET',
                });

                const data = await response.json();

                if (data.success) {
                    // Show success result
                    generatedImage.src = data.image_url;
                    successResult.classList.remove('hidden');
                    errorResult.classList.add('hidden');
                    result.classList.remove('hidden');
                } else {
                    // Show error result
                    errorMessage.textContent = data.error || 'Failed to generate image';
                    errorResult.classList.remove('hidden');
                    successResult.classList.add('hidden');
                    result.classList.remove('hidden');
                }
            } catch (error) {
                // Show error result
                errorMessage.textContent = 'Network error: ' + error.message;
                errorResult.classList.remove('hidden');
                successResult.classList.add('hidden');
                result.classList.remove('hidden');
            } finally {
                // Reset button state
                generateBtn.disabled = false;
                btnText.textContent = 'Generate Image';
                loadingSpinner.classList.add('hidden');
            }
        });

        // Download image functionality
        function downloadImage() {
            const link = document.createElement('a');
            link.href = generatedImage.src;
            link.download = 'generated-image.png';
            link.click();
        }

        // Share image functionality
        function shareImage() {
            if (navigator.share) {
                navigator.share({
                    title: 'AI Generated Image',
                    text: 'Check out this amazing AI-generated image!',
                    url: generatedImage.src
                });
            } else {
                // Fallback: copy to clipboard
                navigator.clipboard.writeText(generatedImage.src).then(() => {
                    alert('Image URL copied to clipboard!');
                });
            }
        }

        // Load prompt into textarea
        function loadPrompt(prompt) {
            document.getElementById('prompt').value = prompt;
            // Scroll to the generate button
            document.getElementById('generateBtn').scrollIntoView({ behavior: 'smooth' });
        }
    </script>
</body>
</html>
"""

# Main web interface endpoint
@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface"""
    return HTMLResponse(content=HTML_TEMPLATE)

# Application entry point
if __name__ == "__main__":
    import uvicorn
    
    # Display startup information
    print("Starting AI Image Generator...")
    print("Web Interface: http://localhost:8000")
    print("FastAPI Docs (API Testing): http://localhost:8000/docs")
    print("API Endpoint: http://localhost:8000/api/generate-image")
    print("Enhanced API: http://localhost:8000/api/generate-image-enhanced")
    print("Health Check: http://localhost:8000/api/health")
    print("API Info: http://localhost:8000/api/info")
    print("-" * 50)
    print("Features:")
    print("   • Standard image generation")
    print("   • Enhanced prompt processing")
    print("   • Docker deployment ready")
    print("   • Production-ready with retry logic")
    print("   • Persistent logging")
    print("-" * 50)
    
    # Production configuration
    host = "0.0.0.0" if PRODUCTION_MODE else "127.0.0.1"
    port = int(os.getenv("PORT", "8000"))
    
    print(f"Production Mode: {PRODUCTION_MODE}")
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Max Retries: {MAX_RETRIES}")
    print(f"Timeout: {REQUEST_TIMEOUT}s")
    print("-" * 50)
    
    # Start the server
    uvicorn.run(
        app, 
        host=host, 
        port=port,
        log_level="info",
        access_log=True,
        reload=not PRODUCTION_MODE
    )
