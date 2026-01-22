"""
Content Generation Agent using Local Ollama LLM
No API keys required - runs 100% locally!
"""

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from datetime import datetime
import os


class ContentGeneratorAgent:
    """
    Generates social media content using local LLM via Ollama
    
    Supports: Llama 3, Mistral, Mixtral, Phi, etc.
    """
    
    def __init__(self, model: str = "llama3.2", temperature: float = 0.7):
        """
        Initialize the content generator
        
        Args:
            model: Ollama model name (llama3.2, mistral, mixtral, etc.)
            temperature: Creativity level (0.0-1.0)
        """
        ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        
        self.llm = ChatOllama(
            model=model,
            temperature=temperature,
            base_url=ollama_host
        )
        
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
        
        Args:
            topic: Content topic
            platform: "mastodon" or "matrix"
            
        Returns:
            Generated content string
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
        
        Args:
            topic: Content topic
            platform: Target platform
            count: Number of variants to generate
            
        Returns:
            List of content variants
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
    
    async def revise_content(
        self, 
        original_content: str, 
        feedback: str, 
        platform: str
    ) -> str:
        """
        Revise content based on feedback
        
        Args:
            original_content: Original post content
            feedback: Feedback for revision
            platform: Target platform
            
        Returns:
            Revised content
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
    
    def __init__(self, model: str = "llama3.2"):
        ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        
        self.llm = ChatOllama(
            model=model,
            temperature=0.3,  # Lower temp for consistent reviews
            base_url=ollama_host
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
        
        Returns:
            {
                "score": float,
                "feedback": str,
                "recommendation": str
            }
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
                score = float(score_str)
            elif line.startswith("FEEDBACK:"):
                feedback = line.split(":", 1)[1].strip()
            elif line.startswith("RECOMMENDATION:"):
                recommendation = line.split(":")[1].strip().lower()
        
        return {
            "score": score,
            "feedback": feedback,
            "recommendation": recommendation
        }