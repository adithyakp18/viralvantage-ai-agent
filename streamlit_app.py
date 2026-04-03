import streamlit as st
import asyncio
import json
from social_media_agent import content_writer_agent, get_transcript, Runner, ItemHelpers, Post

# Set up page config
st.set_page_config(page_title="ViralVantage | YouTube AI Agent", page_icon="🧬", layout="wide")

# Custom CSS for modern dark/trending look
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #0E1117;
        color: #E0E0E0;
    }
    
    /* Main header styling */
    .main-header {
        text-align: center;
        padding: 4rem 2rem;
        background: radial-gradient(circle at top right, #1e1e2f, #0e1117);
        color: white;
        border-radius: 24px;
        margin-bottom: 3rem;
        box-shadow: 0 20px 40px rgba(0,0,0,0.4);
        border: 1px solid rgba(255,255,255,0.05);
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: "";
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: conic-gradient(from 0deg at 50% 50%, #6e45e2 0%, #88d3ce 25%, #6e45e2 50%, #88d3ce 75%, #6e45e2 100%);
        opacity: 0.05;
        animation: rotate 20s linear infinite;
        z-index: 0;
    }

    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .main-header h1 {
        font-size: 4rem !important;
        font-weight: 800 !important;
        margin-bottom: 1rem !important;
        letter-spacing: -2px;
        background: linear-gradient(to right, #ffffff, #a5a5a5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        position: relative;
        z-index: 1;
    }

    .main-header p {
        position: relative;
        z-index: 1;
        font-weight: 500;
        letter-spacing: 0.5px;
    }

    /* Section headers */
    h1, h2, h3 {
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }
    
    /* Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 16px;
        height: 4em;
        background: linear-gradient(135deg, #6e45e2 0%, #4b6cb7 100%);
        color: white;
        font-weight: 700;
        font-size: 1.1rem;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        border: none;
        box-shadow: 0 10px 20px rgba(110, 69, 226, 0.2);
        text-transform: none;
        letter-spacing: 0.5px;
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #7e55f2 0%, #5b7cc7 100%);
        box-shadow: 0 15px 30px rgba(110, 69, 226, 0.4);
        transform: translateY(-4px);
        color: white !important;
    }

    /* Download button specific */
    .stDownloadButton>button {
        background: rgba(255, 255, 255, 0.03) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px);
        height: 3em !important;
        font-size: 0.9rem !important;
    }
    
    .stDownloadButton>button:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.2) !important;
    }

    /* Inputs */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: rgba(255, 255, 255, 0.03) !important;
        border-radius: 16px !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        padding: 16px !important;
        color: white !important;
    }
    
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border-color: #6e45e2 !important;
        background-color: rgba(255, 255, 255, 0.05) !important;
    }

    /* Card-like containers (Glassmorphism) */
    .post-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px);
        padding: 30px;
        border-radius: 24px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        margin-bottom: 30px;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    
    .post-card:hover {
        transform: translateY(-8px);
        border-color: rgba(110, 69, 226, 0.3);
        background: rgba(255, 255, 255, 0.05);
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #0B0E14;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Metrics/Badges */
    .platform-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 16px;
        border-radius: 100px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 15px;
        letter-spacing: 0.3px;
    }
    
    .badge-linkedin { background: rgba(0, 119, 181, 0.15); color: #0077b5; border: 1px solid rgba(0, 119, 181, 0.2); }
    .badge-instagram { background: rgba(225, 48, 108, 0.15); color: #e1306c; border: 1px solid rgba(225, 48, 108, 0.2); }
    .badge-twitter { background: rgba(29, 161, 242, 0.15); color: #1da1f2; border: 1px solid rgba(29, 161, 242, 0.2); }
    .badge-facebook { background: rgba(24, 119, 242, 0.15); color: #1877f2; border: 1px solid rgba(24, 119, 242, 0.2); }
    
    /* Info box */
    .info-section {
        background: linear-gradient(135deg, rgba(110, 69, 226, 0.05) 0%, rgba(75, 108, 183, 0.05) 100%);
        border: 1px solid rgba(110, 69, 226, 0.1);
        border-radius: 20px;
        padding: 20px;
        margin-top: 2rem;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
    }
    ::-webkit-scrollbar-track {
        background: #0E1117;
    }
    ::-webkit-scrollbar-thumb {
        background: #333;
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #444;
    }
    </style>
    """, unsafe_allow_html=True)

# Custom Header
st.markdown("""
    <div class="main-header">
        <h1>🧬 ViralVantage AI</h1>
        <p style='font-size: 1.4rem; opacity: 0.8;'>Transmute long-form video into high-octane social assets.</p>
    </div>
    <div style="display: flex; gap: 15px; margin-bottom: 3rem; justify-content: center; flex-wrap: wrap;">
        <span style="background: rgba(110, 69, 226, 0.1); color: #a29bfe; padding: 8px 20px; border-radius: 30px; font-size: 0.9rem; font-weight: 600; border: 1px solid rgba(110, 69, 226, 0.2);">🔮 Neural Engine</span>
        <span style="background: rgba(136, 211, 206, 0.1); color: #81ecec; padding: 8px 20px; border-radius: 30px; font-size: 0.9rem; font-weight: 600; border: 1px solid rgba(136, 211, 206, 0.2);">⚡ Instant Synthesis</span>
        <span style="background: rgba(255, 255, 255, 0.05); color: #ffffff; padding: 8px 20px; border-radius: 30px; font-size: 0.9rem; font-weight: 600; border: 1px solid rgba(255, 255, 255, 0.1);">🌐 Omni-Channel</span>
    </div>
    """, unsafe_allow_html=True)

# Main layout using Sidebar for configuration
with st.sidebar:
    st.image("https://img.icons8.com/clouds/200/000000/mind-map.png", width=120)
    
    st.markdown("### 🛠️ Configuration")
    
    with st.container():
        st.write("📍 **Source Intelligence**")
        video_id = st.text_input("YouTube Video ID", placeholder="Paste ID (e.g. F68xTagkoeE)")
        
    st.divider()
    
    with st.container():
        st.write("🎯 **Target Ecosystem**")
        platforms = st.multiselect(
            "Select Platforms",
            ["LinkedIn", "Instagram", "Twitter/X", "Facebook"],
            default=["LinkedIn", "Instagram"]
        )
    
    st.divider()

    with st.container():
        st.write("🎨 **Creative Direction**")
        query_override = st.text_area("Refinement Instructions", 
                             placeholder="e.g. Highlight technical insights, use witty tone...",
                             height=150)
    
    st.markdown("---")
    generate_btn = st.button("Synthesize Content ⚡", type="primary", use_container_width=True)
    
    st.markdown("""
        <div class="info-section">
            <h4 style='margin-top:0;'>💡 Pro Tip</h4>
            <p style='font-size: 0.85rem; opacity: 0.8;'>For best results, use videos with clear spoken content. Our AI analyzes the transcript to extract key narratives.</p>
        </div>
    """, unsafe_allow_html=True)

async def run_agent(vid_id, selected_platforms, custom_query):
    # Fetch transcript
    with st.spinner("Fetching transcript..."):
        transcript = get_transcript(vid_id)
        if transcript.startswith("Error:"):
            st.error(transcript)
            return None

    # Prepare message
    platforms_str = ", ".join(selected_platforms)
    video_url = f"https://www.youtube.com/watch?v={vid_id}"
    msg = (f"You are writing social media posts for: {platforms_str}. "
           f"Based on the following video transcript: {transcript}. "
           f"The video URL is: {video_url}. "
           "Focus on creating high-engagement hooks and delivering deep value based on the transcript content. "
           "Make sure to include the video link at the end of each post.")
    if custom_query:
        msg += f"\n\nAdditional Tone/Instructions: {custom_query}"
        
    input_items = [{"content": msg, "role": "user"}]

    # Run agent
    with st.spinner(f"🚀 AI Agent is crafting your {platforms_str} posts..."):
        try:
            result = await Runner.run(content_writer_agent, input_items)
            
            # The openai-agents library should ideally return parsed objects in result.output
            if hasattr(result, 'output') and result.output:
                return result.output
            
            # If result.output is not available or empty, we fallback to parsing the raw text output
            output_text = ItemHelpers.text_message_outputs(result.new_items)
            
            try:
                # Try to parse the output_text if it looks like JSON (common for openai-agents with output_type)
                if output_text.strip().startswith('{') or output_text.strip().startswith('['):
                    parsed = json.loads(output_text)
                    # If it's a dict with a "response" key, extract it
                    if isinstance(parsed, dict) and "response" in parsed:
                        posts_data = parsed["response"]
                    elif isinstance(parsed, list):
                        posts_data = parsed
                    else:
                        return output_text
                    
                    # Convert to Post objects for consistency
                    return [Post(platform=p.get('platform', 'Unknown'), content=p.get('content', '')) for p in posts_data]
            except Exception:
                # If parsing fails, just return the raw text
                pass
                
            return output_text
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            return None

# Main content area
# Initialize session state for output
if 'output' not in st.session_state:
    st.session_state.output = None
if 'full_content' not in st.session_state:
    st.session_state.full_content = ""
if 'current_vid' not in st.session_state:
    st.session_state.current_vid = ""

col_main = st.container()

with col_main:
    st.markdown("### 💠 Processed Artifacts")
    
    if generate_btn:
        if not video_id:
            st.warning("Please enter a YouTube Video ID.")
        elif not platforms:
            st.warning("Please select at least one platform.")
        else:
            # Clear previous results before starting
            st.session_state.output = None
            st.session_state.full_content = ""
            st.session_state.current_vid = video_id
            
            output = asyncio.run(run_agent(video_id, platforms, query_override))
            
            if output:
                st.session_state.output = output
                
                # Full content for "Download All"
                full_content = ""
                
                if isinstance(output, list):
                    for idx, post in enumerate(output):
                        platform = ""
                        content = ""
                        
                        if hasattr(post, 'platform') and hasattr(post, 'content'):
                            platform = post.platform
                            content = post.content
                        elif isinstance(post, dict):
                            platform = post.get('platform', 'Unknown')
                            content = post.get('content', '')
                        else:
                            platform = f"Post {idx+1}"
                            content = str(post)

                        full_content += f"--- {platform} ---\n\n{content}\n\n"
                else:
                    full_content = str(output)
                
                st.session_state.full_content = full_content
                st.success("🧬 Synthesis Complete!")
            else:
                st.info("Awaiting command...")
    
    # Display results from session state
    if st.session_state.output:
        output = st.session_state.output
        
        # We removed the video preview as requested

        if isinstance(output, list):
            for idx, post in enumerate(output):
                platform = ""
                content = ""
                
                if hasattr(post, 'platform') and hasattr(post, 'content'):
                    platform = post.platform
                    content = post.content
                elif isinstance(post, dict):
                    platform = post.get('platform', 'Unknown')
                    content = post.get('content', '')
                else:
                    platform = f"Post {idx+1}"
                    content = str(post)

                icon = "📱"
                if "linkedin" in platform.lower(): 
                    icon = "💼"
                    badge_class = "badge-linkedin"
                elif "instagram" in platform.lower(): 
                    icon = "📸"
                    badge_class = "badge-instagram"
                elif "twitter" in platform.lower() or "x" in platform.lower(): 
                    icon = "🐦"
                    badge_class = "badge-twitter"
                elif "facebook" in platform.lower(): 
                    icon = "📘"
                    badge_class = "badge-facebook"
                else:
                    icon = "📝"
                    badge_class = "badge-linkedin" # fallback

                with st.container():
                    st.markdown(f"""
                        <div class="post-card">
                            <span class="platform-badge {badge_class}">{icon} {platform}</span>
                            <div style="white-space: pre-wrap; margin-top: 15px; line-height: 1.6;">{content}</div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    st.download_button(
                        label=f"Download {platform}",
                        data=content,
                        file_name=f"{platform.lower()}_post.txt",
                        mime="text/plain",
                        key=f"dl_{platform}_{idx}"
                    )
                st.divider()
        else:
            st.info("The agent didn't return a structured list. Here is the raw output:")
            st.write(output)

        st.download_button(
            label="📥 Download All Content (Bundle)",
            data=st.session_state.full_content,
            file_name="social_media_content_bundle.txt",
            mime="text/plain",
            key="dl_all",
            use_container_width=True
        )
    elif not generate_btn:
        st.info("👈 Enter details in the sidebar and click 'Generate Content' to start the magic.")

st.markdown("---")
st.caption("Developed by JetBrains Junie | Powered by OpenAI & YouTube API")
