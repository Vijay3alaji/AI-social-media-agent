"""
Mastodon Integration - Open Source Twitter Alternative
100% self-hostable, no corporate control!
"""

from mastodon import Mastodon, MastodonError
import os
from typing import Optional
from datetime import datetime


class MastodonClient:
    """
    Client for posting to Mastodon instances
    
    Mastodon is a federated, open-source social network.
    You can self-host or use public instances.
    """
    
    def __init__(
        self,
        instance_url: Optional[str] = None,
        access_token: Optional[str] = None
    ):
        """
        Initialize Mastodon client
        
        Args:
            instance_url: Mastodon instance (e.g., https://mastodon.social)
            access_token: User access token
        """
        self.instance_url = instance_url or os.getenv(
            "MASTODON_INSTANCE", 
            "http://localhost:3000"
        )
        self.access_token = access_token or os.getenv("MASTODON_ACCESS_TOKEN")
        
        if self.access_token:
            self.client = Mastodon(
                access_token=self.access_token,
                api_base_url=self.instance_url
            )
        else:
            self.client = None
    
    @classmethod
    def create_app(cls, instance_url: str, app_name: str = "AI Social Agent"):
        """
        Register a new application with Mastodon instance
        
        This is a one-time setup step.
        Returns client_id and client_secret to save.
        """
        client_id, client_secret = Mastodon.create_app(
            app_name,
            api_base_url=instance_url,
            scopes=['read', 'write'],
        )
        
        return {
            "client_id": client_id,
            "client_secret": client_secret
        }
    
    @classmethod
    def login(
        cls, 
        instance_url: str,
        client_id: str,
        client_secret: str,
        username: str,
        password: str
    ):
        """
        Login and get access token
        
        Returns access token to save for future use
        """
        mastodon = Mastodon(
            client_id=client_id,
            client_secret=client_secret,
            api_base_url=instance_url
        )
        
        access_token = mastodon.log_in(
            username,
            password,
            scopes=['read', 'write']
        )
        
        return access_token
    
    async def post_status(
        self,
        content: str,
        visibility: str = "public",
        scheduled_at: Optional[datetime] = None
    ) -> dict:
        """
        Post a status (toot) to Mastodon
        
        Args:
            content: Status content (500 chars max)
            visibility: "public", "unlisted", "private", "direct"
            scheduled_at: Optional scheduled time
            
        Returns:
            Posted status object with id
        """
        if not self.client:
            raise ValueError("Not authenticated. Please login first.")
        
        try:
            if scheduled_at:
                # Schedule for later
                status = self.client.status_post(
                    content,
                    visibility=visibility,
                    scheduled_at=scheduled_at
                )
            else:
                # Post immediately
                status = self.client.status_post(
                    content,
                    visibility=visibility
                )
            
            return {
                "id": status["id"],
                "url": status["url"],
                "created_at": status["created_at"].isoformat(),
                "content": status["content"]
            }
        
        except MastodonError as e:
            return {
                "error": str(e),
                "success": False
            }
    
    async def get_timeline(self, limit: int = 20) -> list[dict]:
        """Get home timeline"""
        if not self.client:
            raise ValueError("Not authenticated")
        
        timeline = self.client.timeline_home(limit=limit)
        
        return [
            {
                "id": status["id"],
                "content": status["content"],
                "created_at": status["created_at"].isoformat(),
                "account": status["account"]["username"]
            }
            for status in timeline
        ]
    
    async def delete_status(self, status_id: str) -> bool:
        """Delete a status"""
        if not self.client:
            raise ValueError("Not authenticated")
        
        try:
            self.client.status_delete(status_id)
            return True
        except MastodonError:
            return False


# Quick setup helper
async def setup_mastodon_instance():
    """
    Interactive setup for Mastodon
    Run this once to configure your instance
    """
    print("🦣 Mastodon Setup")
    print("================")
    
    instance_url = input("Mastodon instance URL (e.g., https://mastodon.social): ")
    
    print("\n1. Creating app registration...")
    creds = MastodonClient.create_app(instance_url)
    
    print(f"✅ App created!")
    print(f"Client ID: {creds['client_id']}")
    print(f"Client Secret: {creds['client_secret']}")
    
    print("\n2. Logging in...")
    username = input("Username/Email: ")
    password = input("Password: ")
    
    access_token = MastodonClient.login(
        instance_url,
        creds['client_id'],
        creds['client_secret'],
        username,
        password
    )
    
    print(f"\n✅ Login successful!")
    print(f"Access Token: {access_token}")
    
    print("\n📝 Save these to your .env file:")
    print(f"MASTODON_INSTANCE={instance_url}")
    print(f"MASTODON_ACCESS_TOKEN={access_token}")
    
    return {
        "instance_url": instance_url,
        "access_token": access_token
    }