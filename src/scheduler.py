"""
Automated Scheduling Service
Runs content generation on schedule (cron-like)
"""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import asyncio
import os

from workflows.post_workflow import SocialMediaWorkflow


class ContentScheduler:
    """
    Automated content generation and posting scheduler
    
    Examples:
    - Generate daily morning posts
    - Weekly recap posts
    - Trending topic responses
    """
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.workflow = SocialMediaWorkflow()
        
        # Topic ideas for automated content
        self.topic_ideas = [
            "AI and machine learning trends",
            "Open source software highlights",
            "Tech productivity tips",
            "Software development best practices",
            "Privacy and security updates",
            "Web3 and decentralization",
            "Developer tools and workflows",
            "Remote work insights"
        ]
        
        self.current_topic_index = 0
    
    def start(self):
        """Start the scheduler"""
        
        # Daily morning post - 9 AM every weekday
        self.scheduler.add_job(
            func=self.generate_morning_post,
            trigger=CronTrigger(
                day_of_week='mon-fri',
                hour=9,
                minute=0
            ),
            id='morning_post',
            name='Daily Morning Post Generation'
        )
        
        # Weekly recap - Friday 4 PM
        self.scheduler.add_job(
            func=self.generate_weekly_recap,
            trigger=CronTrigger(
                day_of_week='fri',
                hour=16,
                minute=0
            ),
            id='weekly_recap',
            name='Weekly Recap Post'
        )
        
        # Trending topics check - Every 3 hours
        self.scheduler.add_job(
            func=self.check_trending_topics,
            trigger=CronTrigger(
                hour='*/3'
            ),
            id='trending_check',
            name='Trending Topics Check'
        )
        
        print("📅 Scheduler started with jobs:")
        for job in self.scheduler.get_jobs():
            print(f"  - {job.name} (ID: {job.id})")
        
        self.scheduler.start()
    
    async def generate_morning_post(self):
        """Generate automated morning post"""
        print(f"\n🌅 [{datetime.now()}] Generating morning post...")
        
        # Rotate through topics
        topic = self.topic_ideas[self.current_topic_index]
        self.current_topic_index = (self.current_topic_index + 1) % len(self.topic_ideas)
        
        try:
            result = await self.workflow.start_workflow(
                topic=topic,
                platform="mastodon"
            )
            
            print(f"✅ Morning post generated: {result['thread_id']}")
            print(f"   Topic: {topic}")
            print(f"   Status: Awaiting approval")
            
        except Exception as e:
            print(f"❌ Error generating morning post: {e}")
    
    async def generate_weekly_recap(self):
        """Generate weekly recap post"""
        print(f"\n📊 [{datetime.now()}] Generating weekly recap...")
        
        topic = "Weekly tech highlights and insights recap"
        
        try:
            result = await self.workflow.start_workflow(
                topic=topic,
                platform="both"  # Post to both platforms
            )
            
            print(f"✅ Weekly recap generated: {result['thread_id']}")
            
        except Exception as e:
            print(f"❌ Error generating recap: {e}")
    
    async def check_trending_topics(self):
        """
        Check for trending topics and generate content
        
        In production, this would:
        1. Query Mastodon trends API
        2. Check HackerNews/Reddit
        3. Monitor tech news feeds
        4. Generate timely responses
        """
        print(f"\n🔥 [{datetime.now()}] Checking trending topics...")
        
        # Placeholder - in production, fetch real trends
        # For now, we'll skip generation
        print("   No urgent trending topics detected")
    
    async def schedule_custom_post(
        self,
        topic: str,
        run_time: datetime,
        platform: str = "mastodon"
    ):
        """
        Schedule a one-time custom post
        
        Args:
            topic: Post topic
            run_time: When to generate
            platform: Target platform
        """
        job_id = f"custom_{datetime.now().timestamp()}"
        
        self.scheduler.add_job(
            func=self.workflow.start_workflow,
            trigger='date',
            run_date=run_time,
            args=[topic, platform],
            id=job_id,
            name=f'Custom: {topic[:30]}...'
        )
        
        print(f"📅 Scheduled custom post for {run_time}")
        return job_id
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        print("📅 Scheduler stopped")
    
    def list_jobs(self):
        """List all scheduled jobs"""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run": job.next_run_time.isoformat() if job.next_run_time else None
            })
        return jobs


async def main():
    """Run the scheduler as a standalone service"""
    print("🤖 AI Social Media Agent - Scheduler Service")
    print("=" * 60)
    
    scheduler = ContentScheduler()
    scheduler.start()
    
    print("\n✅ Scheduler is running!")
    print("Press Ctrl+C to stop\n")
    
    try:
        # Keep running
        while True:
            await asyncio.sleep(60)
            
            # Print status every minute
            jobs = scheduler.list_jobs()
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Active jobs: {len(jobs)}")
    
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down scheduler...")
        scheduler.stop()
        print("✅ Scheduler stopped gracefully")


if __name__ == "__main__":
    asyncio.run(main())