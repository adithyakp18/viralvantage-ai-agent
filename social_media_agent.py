#Import packages and modules

import os
import asyncio
from youtube_transcript_api import YouTubeTranscriptApi
from agents import Agent, WebSearchTool, function_tool, Runner, ItemHelpers, trace
from openai import OpenAI, AsyncOpenAI
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import List


#Get OpenAI API Key

load_dotenv()
openai_api_key = os.getenv("OPEN_API_KEY") or os.getenv("OPENAI_API_KEY")
if openai_api_key:
    os.environ["OPENAI_API_KEY"] = openai_api_key


#Define agent

@dataclass
class Post:
    platform: str
    content: str


content_writer_agent = Agent(
    name="Content Writer Agent",
    instructions="You are a world-class social media strategist and expert content writer who specializes in creating highly engaging, viral, and platform-optimized content. "
                 "Your task is to transform a video transcript into exceptional social media posts. "
                 "Don't just summarize; create compelling narratives, shareable insights, and high-impact hooks that stop the scroll. "
                 "You MUST provide a separate Post for EACH platform requested (e.g., LinkedIn, Instagram, Twitter). "
                 "Each post must be perfectly tailored to the specific platform's audience, tone, and format: "
                 "- **LinkedIn**: Professional, authoritative yet conversational. Share insights, lessons learned, or a unique take. Use line breaks for readability. Include 3-5 relevant hashtags. "
                 "- **Instagram**: Engaging, storyteller tone. Use powerful hooks, relevant emojis, and a friendly, accessible vibe. Include 5-10 niche-specific hashtags. "
                 "- **Twitter/X**: Punchy, concise, and high-impact. Focus on one key takeaway or a 'thread-style' intro. Max 280 characters. Include 1-2 trending hashtags. "
                 "Each post MUST end with a clear and compelling 'Call to Action' (CTA). "
                 "Crucially, if a video URL is provided, append it at the VERY END of each post after the CTA, preceded by a short descriptive phrase like 'Watch the full video here: ' or 'Dive deeper into the full story: '. "
                 "Analyze the transcript for the most interesting, controversial, or value-driven points. "
                 "Generate all requested posts in a single turn. "
                 "You may search the web for up-to-date information on the topic only if the transcript lacks critical context. "
                 "Ensure the output is properly formatted Markdown.",
    model="gpt-4o-mini",
    tools=[WebSearchTool()],
    output_type=List[Post]
)

#Define helper functions

#Fetch Transcript from a youtube video using the video id
def get_transcript(video: str) -> str:
    """Fetches the transcript for a given YouTube video ID."""
    try:
        # Use the youtube transcript API to get the transcript
        fetched_transcript = YouTubeTranscriptApi().fetch(video_id=video)

        # Concatenate all the text from snippets in the fetched_transcript efficiently
        transcript_text = " ".join([snippet.text for snippet in fetched_transcript])

        # Limit transcript length to ~20k characters to prevent token limit issues and speed up processing
        if len(transcript_text) > 20000:
            transcript_text = transcript_text[:20000] + "... [Transcript truncated for brevity]"

        return transcript_text

    except Exception as e:
        print(f"Error fetching transcript for video {video}: {str(e)}")
        return f"Error: Could not retrieve transcript for video {video}."

#Run the Agent

async def main():
    videoid = "F68xTagkoeE"
    transcript = get_transcript(videoid)

    msg = f"Generate a LinkedIn post and an Instagram caption based on this video transcript: {transcript}"

    #Package the input for the agent
    input_items = [{"content": msg, "role": "user"}]

    #Run content writer agent
    with trace("Writing content"):
        result = await Runner.run(content_writer_agent, input_items)
        output = ItemHelpers.text_message_outputs(result.new_items)
        print("Generated Post:\n", output)

if __name__ == "__main__":
    asyncio.run(main())