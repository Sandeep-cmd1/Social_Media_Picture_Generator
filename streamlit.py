import streamlit as st
import requests
import io
from PIL import Image
import base64
import os

# Configure page
st.set_page_config(
    page_title="Social Media Profile Picture Generator",
    page_icon="🖼️",
    layout="wide"
)

# API base URL
API_BASE_URL = "http://localhost:8000"

# Get API key from Streamlit secrets
try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except KeyError:
    st.error("❌ GEMINI_API_KEY not found in Streamlit secrets. Please add it to your .streamlit/secrets.toml file.")
    st.stop()

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
   
    .result-section {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 20px;
        background-color: #f9f9f9;
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<h1 class="main-header">🖼️ Social Media Profile Picture Generator</h1>', unsafe_allow_html=True)
st.markdown("Upload an image and select a platform to generate a professional profile picture!")

# Create two columns
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📤 Upload & Configure")
    
    # Image upload section
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Choose an image file",
        type=['png', 'jpg', 'jpeg', 'gif', 'webp'],
        help="Upload an image file (PNG, JPG, JPEG, GIF, or WEBP)"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Platform selection dropdown
    st.markdown("### 🎯 Select Platform")
    platform_options = {
        "LinkedIn": "linkedin",
        "Instagram": "instagram", 
        "X (Twitter)": "x"
    }
    
    selected_platform = st.selectbox(
        "Choose the platform style:",
        options=list(platform_options.keys()),
        help="Select the social media platform style for your profile picture"
    )
    
    # Generate button
    generate_button = st.button(
        "🚀 Generate Profile Picture",
        type="primary",
        use_container_width=True,
        disabled=uploaded_file is None
    )

with col2:
    st.markdown("### 🎨 Generated Image")
    
    # Display area for generated image
    result_container = st.container()
    
    with result_container:
        if uploaded_file is None:
            st.info("👆 Please upload an image and select a platform to generate your profile picture.")
        else:
            # Display uploaded image preview
            st.markdown("**Uploaded Image Preview:**")
            uploaded_image = Image.open(uploaded_file)
            st.image(uploaded_image, caption="Your uploaded image", use_container_width=True)

# Processing logic
if generate_button and uploaded_file is not None:
    with st.spinner("🔄 Processing your image..."):
        try:
            # Step 1: Upload image to FastAPI
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            upload_response = requests.post(f"{API_BASE_URL}/upload-image", files=files)
            
            if upload_response.status_code == 200:
                upload_data = upload_response.json()
                st.success(f"✅ {upload_data['message']}")
                
                # Step 2: Generate image with selected platform
                platform_value = platform_options[selected_platform]
                generate_payload = {
                    "prompt": platform_value,
                    "api_key": GEMINI_API_KEY
                }
                
                generate_response = requests.post(
                    f"{API_BASE_URL}/generate-image",
                    json=generate_payload
                )
                
                if generate_response.status_code == 200:
                    generate_data = generate_response.json()
                    st.success(f"🎉 {generate_data['message']}")
                    
                    # Display the generated image
                    with col2:
                        st.markdown("**Generated Profile Picture:**")
                        
                        # Try to load and display the generated image
                        try:
                            if os.path.exists(generate_data['local_path']):
                                generated_image = Image.open(generate_data['local_path'])
                                st.image(
                                    generated_image, 
                                    caption=f"Generated {selected_platform} profile picture",
                                    use_container_width=True
                                )
                                
                                # Download button
                                with open(generate_data['local_path'], "rb") as file:
                                    st.download_button(
                                        label="📥 Download Generated Image",
                                        data=file.read(),
                                        file_name=f"{selected_platform.lower()}_profile_{uploaded_file.name}",
                                        mime="image/png"
                                    )
                            else:
                                st.error("❌ Generated image file not found locally.")
                        except Exception as e:
                            st.error(f"❌ Error loading generated image: {str(e)}")
                            
                else:
                    error_data = generate_response.json()
                    st.error(f"❌ Generation failed: {error_data.get('detail', 'Unknown error')}")
                    
            else:
                error_data = upload_response.json()
                st.error(f"❌ Upload failed: {error_data.get('detail', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to the API server. Please make sure the FastAPI server is running on http://localhost:8000")
        except Exception as e:
            st.error(f"❌ An unexpected error occurred: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    "**Instructions:**\n"
    "1. Upload an image using the file uploader\n"
    "2. Select your desired platform style (LinkedIn, Instagram, or X)\n"
    "3. Click 'Generate Profile Picture' to create your customized image\n"
    "4. Download the generated image when ready"
)

# Add some spacing
st.markdown("<br><br>", unsafe_allow_html=True)
