"""
Content Generation Agent using Groq (Online, Free, Fast!)
No local setup needed - just an API key.
"""

import os
from datetime import datetime
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


class ContentGeneratorAgent:
    """
    Generates social media content using Groq Cloud API
    Super fast inference with Llama models!
    """
    
    def __init__(self, model: str = "llama-3.3-70b-versatile", temperature: float = 0.7):
        """
        Initialize the content generator
        """
        groq_api_key = os.getenv("GROQ_API_KEY")
        
        if not groq_api_key:
            raise ValueError(
                "GROQ_API_KEY not found in environment variables!\n"
                "Get your free key at: https://console.groq.com/keys\n"
                "Add to .env: GROQ_API_KEY=your_key_here"
            )
        
        self.llm = ChatGroq(
            model=model,
            temperature=temperature,
            api_key=groq_api_key,
            max_tokens=500
        )
        
        # Mastodon Prompt
        self.mastodon_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert social media content creator for Mastodon.

Mastodon Guidelines:
- Character limit: 500 characters
- Hashtags: Use 2-4 relevant hashtags
- Tone: Authentic, community-focused, thoughtful
- Format: Can include line breaks for readability
- Avoid: Corporate speak, excessive emojis, clickbait

Create engaging, valuable content that sparks conversation."""),
            ("user", """Topic: {topic}

Generate a compelling Mastodon post about this topic.
Make it informative and engaging.

Post:""")
        ])
        
        # Matrix Prompt
        self.matrix_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are creating content for Matrix (similar to Slack).

Matrix Guidelines:
- Professional but conversational
- Can be longer (no strict limit)
- Use markdown formatting
- Focus on team collaboration and insights
- Include actionable takeaways

Create valuable content for a professional community."""),
            ("user", """Topic: {topic}

Create a Matrix message about this topic for a professional channel.
Include key insights and discussion points.

Message:""")
        ])
    
    async def generate_content(self, topic: str, platform: str) -> str:
        """
        Generate content for specified platform
        """
        if platform == "mastodon":
            chain = self.mastodon_prompt | self.llm | StrOutputParser()
        else:
            chain = self.matrix_prompt | self.llm | StrOutputParser()
        
        content = await chain.ainvoke({"topic": topic})
        return content.strip()
    
    async def generate_variants(self, topic: str, platform: str, count: int = 3) -> list[str]:
        """
        Generate multiple content variations for A/B testing
        """
        variants = []
        
        for i in range(count):
            # Adjust temperature for variety
            original_temp = self.llm.temperature
            self.llm.temperature = 0.5 + (i * 0.2)  # 0.5, 0.7, 0.9
            
            content = await self.generate_content(topic, platform)
            variants.append(content)
            
            self.llm.temperature = original_temp
        
        return variants
    
    async def revise_content(self, original_content: str, feedback: str, platform: str) -> str:
        """
        Revise content based on feedback
        """
        revision_prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are revising a {platform} post based on feedback."),
            ("user", """Original post:
{original_content}

Feedback:
{feedback}

Please revise the post addressing the feedback while maintaining the core message.

Revised post:""")
        ])
        
        chain = revision_prompt | self.llm | StrOutputParser()
        
        revised = await chain.ainvoke({
            "original_content": original_content,
            "feedback": feedback
        })
        
        return revised.strip()


class ReviewerAgent:
    """
    Reviews content for quality, safety, and compliance
    """
    
    def __init__(self, model: str = "llama-3.1-70b-versatile"):
        groq_api_key = os.getenv("GROQ_API_KEY")
        
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY not found!")
        
        self.llm = ChatGroq(
            model=model,
            temperature=0.3,  # Lower temp for consistent reviews
            api_key=groq_api_key
        )
        
        self.review_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a content reviewer for social media posts.

Review criteria:
1. Clarity: Is the message clear? (0-3 points)
2. Engagement: Will it spark interest? (0-3 points)
3. Safety: No harmful/inappropriate content? (0-2 points)
4. Platform fit: Follows platform best practices? (0-2 points)

Provide:
- Total score out of 10
- Specific feedback for improvement
- Approval recommendation (approve/revise/reject)

Format your response as:
SCORE: X/10
FEEDBACK: [detailed feedback]
RECOMMENDATION: [approve/revise/reject]"""),
            ("user", """Platform: {platform}
Post content:
{content}

Review this post:""")
        ])
    
    async def review_content(self, content: str, platform: str) -> dict:
        """
        Review content and return score, feedback, and recommendation
        """
        chain = self.review_prompt | self.llm | StrOutputParser()
        
        review = await chain.ainvoke({
            "content": content,
            "platform": platform
        })
        
        # Parse the review
        score = 0.0
        feedback = ""
        recommendation = "revise"
        
        for line in review.split("\n"):
            if line.startswith("SCORE:"):
                score_str = line.split(":")[1].strip().split("/")[0]
                try:
                    score = float(score_str)
                except:
                    score = 7.0
            elif line.startswith("FEEDBACK:"):
                feedback = line.split(":", 1)[1].strip()
            elif line.startswith("RECOMMENDATION:"):
                recommendation = line.split(":")[1].strip().lower()
        
        return {
            "score": score,
            "feedback": feedback if feedback else "Content reviewed successfully",
            "recommendation": recommendation
        }