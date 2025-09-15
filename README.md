# 🖼️ Social Media Profile Picture Generator

A powerful AI-powered application that generates professional profile pictures for different social media platforms using Google's Gemini AI. The application consists of a FastAPI backend and a Streamlit frontend that work together to transform uploaded images into platform-specific profile pictures.

## ✨ Features

- **Multi-Platform Support**: Generate profile pictures optimized for LinkedIn, Instagram, and X (Twitter)
- **AI-Powered**: Uses Google Gemini AI for intelligent image transformation
- **User-Friendly Interface**: Clean, intuitive Streamlit frontend with drag-and-drop upload
- **Real-time Processing**: Live preview and instant generation
- **Download Support**: Easy download of generated images
- **Secure**: API keys managed through Streamlit secrets

## 🏗️ Architecture

- **Backend**: FastAPI server handling image processing and AI generation
- **Frontend**: Streamlit web application providing user interface
- **AI Service**: Google Gemini API for image transformation
- **Storage**: Local file system for temporary image storage

## 📋 Prerequisites

- Python 3.8 or higher
- Google Gemini API key
- Required Python packages (see requirements.txt)

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SM_Pic_Generator
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API key**
   - Create a `.streamlit/secrets.toml` file
   - Add your Gemini API key:
     ```toml
     GEMINI_API_KEY = "your_gemini_api_key_here"
     ```

## 🎯 Usage

### Starting the Application

1. **Start the FastAPI backend**
   ```bash
   uvicorn main_fastapi:app --reload
   ```
   The API will be available at `http://localhost:8000`

2. **Start the Streamlit frontend**
   ```bash
   streamlit run streamlit.py
   ```
   The web interface will be available at `http://localhost:8501`

### Using the Web Interface

1. **Upload Image**: Use the file uploader to select an image (PNG, JPG, JPEG, GIF, or WEBP)
2. **Select Platform**: Choose from LinkedIn, Instagram, or X (Twitter) styles
3. **Generate**: Click the "Generate Profile Picture" button
4. **Download**: Save your generated image using the download button

## 🔧 API Endpoints

### FastAPI Backend (`main_fastapi.py`)

- **GET `/`**: Root endpoint for testing server status
- **POST `/upload-image`**: Upload and validate image files
- **POST `/generate-image`**: Generate AI-powered profile pictures

#### Request/Response Models

```python
# Image Upload Request
class UploadFile:
    file: UploadFile

# Image Upload Response
class Upload_Image_Response:
    message: str
    filename: str
    image_created: bool

# Image Generation Request
class Image_Prompt_Request:
    prompt: str  # "linkedin", "instagram", or "x"
    api_key: str  # Gemini API key

# Image Generation Response
class Image_Response:
    prompt: str
    image_url: str
    local_path: str
    message: str
```

## 🎨 Platform Styles

### LinkedIn
- Professional business attire
- Corporate office background
- Soft, natural lighting
- Trust and expertise focus

### Instagram
- Creative, vibrant style
- Streetwear and artistic elements
- Colorful, playful backgrounds
- Authentic lifestyle branding

### X (Twitter)
- Minimalistic design
- High-contrast headshot
- Simple, uncluttered background
- Clean, recognizable format

## 📁 Project Structure

```
SM_Pic_Generator/
├── main_fastapi.py          # FastAPI backend server
├── streamlit.py             # Streamlit frontend application
├── requirements.txt         # Python dependencies
├── .streamlit/
│   └── secrets.toml        # API key configuration
├── uploads/                # Temporary uploaded images
├── generated_images/       # Generated profile pictures
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## 🔒 Security

- API keys are stored securely in Streamlit secrets
- File uploads are validated for type and size
- Generated images are stored locally and can be cleaned up
- No sensitive data is logged or exposed

## 🛠️ Configuration

### Environment Variables
The application uses Streamlit secrets instead of environment variables for better security and ease of use.

### File Limits
- Maximum upload size: 10MB
- Supported formats: PNG, JPG, JPEG, GIF, WEBP
- Generated images are saved as PNG files

## 🐛 Troubleshooting

### Common Issues

1. **API Connection Error**
   - Ensure FastAPI server is running on port 8000
   - Check if the API key is correctly set in secrets.toml

2. **Image Upload Issues**
   - Verify file format is supported
   - Check file size is under 10MB
   - Ensure file is not corrupted

3. **Generation Failures**
   - Verify Gemini API key is valid
   - Check API quota and billing
   - Ensure uploaded image is accessible

### Error Messages

- `GEMINI_API_KEY not found`: Add API key to `.streamlit/secrets.toml`
- `Cannot connect to API server`: Start FastAPI backend
- `File too large`: Reduce image file size
- `Invalid file type`: Use supported image formats

## 📦 Dependencies

- **FastAPI**: Web framework for the API
- **Streamlit**: Frontend web application
- **Pillow**: Image processing
- **google-genai**: Google Gemini AI integration
- **requests**: HTTP client for API calls
- **python-multipart**: File upload support
- **uvicorn**: ASGI server

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Google Gemini AI for image generation capabilities
- FastAPI and Streamlit communities for excellent frameworks
- Contributors and users for feedback and improvements

## 📞 Support

For issues, questions, or contributions, please:
- Open an issue on GitHub
- Check the troubleshooting section
- Review the API documentation at `http://localhost:8000/docs`

---

**Happy Profile Picture Generating! 🎉**
