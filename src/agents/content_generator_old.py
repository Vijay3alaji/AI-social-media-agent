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
    def __init__(self, model="llama3.2"):
        self.llm = ChatOllama(model=model)

    async def generate_content(self, topic: str, platform: str) -> str:
        """Generate a single post based on topic and platform"""
        
        # We adjust the prompt based on the platform's limits
        if platform == "mastodon":
            constraints = "CRITICAL: The post MUST be under 480 characters. Use hashtags sparingly."
        else:
            constraints = "The post should be engaging and informative."

        prompt = ChatPromptTemplate.from_messages([
            ("system", 
             f"You are a professional social media manager for a tech audience. "
             f"Write a post for {platform}. {constraints} "
             "Do not include preambles like 'Here is the post'. Just output the post content directly."
            ),
            ("user", "Topic: {topic}")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        
        # Invoke the chain
        result = await chain.ainvoke({"topic": topic})
        
        # DOUBLE CHECK: Hard truncate if the AI misbehaves
        if platform == "mastodon" and len(result) > 500:
            return result[:497] + "..."
            
        return result

    async def generate_variants(self, topic: str, platform: str, count: int = 2) -> list[str]:
        """Generate multiple variations for A/B testing"""
        
        variants = []
        for i in range(count):
            prompt = ChatPromptTemplate.from_messages([
                ("system", f"Generate variation #{i+1} of a social media post about this topic. Platform: {platform}. Keep it under 480 characters."),
                ("user", topic)
            ])
            chain = prompt | self.llm | StrOutputParser()
            result = await chain.ainvoke({"topic": topic})
            variants.append(result)
            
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