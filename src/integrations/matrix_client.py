"""
Matrix Integration - Open Source Slack Alternative
Decentralized, end-to-end encrypted messaging!
"""

from nio import AsyncClient, LoginResponse, RoomSendResponse
import os
from typing import Optional
import asyncio


class MatrixClient:
    """
    Client for posting to Matrix rooms (channels)
    
    Matrix is a decentralized, open-source communication protocol.
    Perfect for team notifications and approvals!
    """
    
    def __init__(
        self,
        homeserver: Optional[str] = None,
        user_id: Optional[str] = None,
        access_token: Optional[str] = None
    ):
        """
        Initialize Matrix client
        
        Args:
            homeserver: Matrix homeserver URL
            user_id: Full user ID (e.g., @user:matrix.org)
            access_token: Access token
        """
        self.homeserver = homeserver or os.getenv(
            "MATRIX_HOMESERVER",
            "http://localhost:8008"
        )
        self.user_id = user_id or os.getenv("MATRIX_USER_ID")
        self.access_token = access_token or os.getenv("MATRIX_ACCESS_TOKEN")
        
        self.client = AsyncClient(self.homeserver, self.user_id)
        
        if self.access_token:
            self.client.access_token = self.access_token
    
    @classmethod
    async def login(
        cls,
        homeserver: str,
        username: str,
        password: str
    ) -> dict:
        """
        Login and get access token
        
        Returns user_id and access_token to save
        """
        client = AsyncClient(homeserver)
        
        response = await client.login(password)
        
        if isinstance(response, LoginResponse):
            result = {
                "user_id": response.user_id,
                "access_token": response.access_token,
                "device_id": response.device_id
            }
            
            await client.close()
            return result
        else:
            await client.close()
            raise Exception(f"Login failed: {response}")
    
    async def send_message(
        self,
        room_id: str,
        content: str,
        formatted: bool = True
    ) -> dict:
        """
        Send a message to a Matrix room
        
        Args:
            room_id: Room ID (e.g., !abc123:matrix.org)
            content: Message content (supports markdown)
            formatted: Whether to format as HTML
            
        Returns:
            Message event details
        """
        if formatted:
            # Convert markdown to HTML (basic)
            html_content = self._markdown_to_html(content)
            
            message_content = {
                "msgtype": "m.text",
                "body": content,
                "format": "org.matrix.custom.html",
                "formatted_body": html_content
            }
        else:
            message_content = {
                "msgtype": "m.text",
                "body": content
            }
        
        response = await self.client.room_send(
            room_id=room_id,
            message_type="m.room.message",
            content=message_content
        )
        
        if isinstance(response, RoomSendResponse):
            return {
                "event_id": response.event_id,
                "success": True
            }
        else:
            return {
                "error": str(response),
                "success": False
            }
    
    async def send_approval_request(
        self,
        room_id: str,
        post_content: str,
        review_feedback: str,
        thread_id: str
    ) -> dict:
        """
        Send approval request with interactive buttons
        Uses Matrix's reaction system for approval
        """
        message = f"""**📝 New Post Ready for Review**

**Content:**
```
{post_content}
```

**AI Review:**
{review_feedback}

**Actions:**
React with:
✅ - Approve
📝 - Request Revision
❌ - Reject

Thread ID: `{thread_id}`
"""
        
        response = await self.send_message(room_id, message)
        
        # Add reaction options
        if response["success"]:
            event_id = response["event_id"]
            
            # Add helpful reactions
            for emoji in ["✅", "📝", "❌"]:
                await self.client.room_send(
                    room_id=room_id,
                    message_type="m.reaction",
                    content={
                        "m.relates_to": {
                            "rel_type": "m.annotation",
                            "event_id": event_id,
                            "key": emoji
                        }
                    }
                )
        
        return response
    
    async def get_room_messages(
        self,
        room_id: str,
        limit: int = 10
    ) -> list[dict]:
        """Get recent messages from a room"""
        response = await self.client.room_messages(
            room_id=room_id,
            start="",
            limit=limit
        )
        
        messages = []
        for event in response.chunk:
            if hasattr(event, 'body'):
                messages.append({
                    "sender": event.sender,
                    "body": event.body,
                    "timestamp": event.server_timestamp
                })
        
        return messages
    
    async def create_room(
        self,
        name: str,
        topic: Optional[str] = None,
        invite: Optional[list[str]] = None
    ) -> str:
        """
        Create a new Matrix room
        
        Returns room_id
        """
        response = await self.client.room_create(
            name=name,
            topic=topic,
            invite=invite or []
        )
        
        return response.room_id
    
    async def close(self):
        """Close the client connection"""
        await self.client.close()
    
    def _markdown_to_html(self, markdown: str) -> str:
        """Basic markdown to HTML conversion"""
        html = markdown
        
        # Bold
        import re
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        
        # Italic
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
        
        # Code blocks
        html = re.sub(r'```(.+?)```', r'<pre><code>\1</code></pre>', html, flags=re.DOTALL)
        
        # Inline code
        html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)
        
        # Line breaks
        html = html.replace('\n', '<br/>')
        
        return html


# Setup helper
async def setup_matrix_instance():
    """
    Interactive setup for Matrix
    """
    print("🔷 Matrix Setup")
    print("===============")
    
    homeserver = input("Matrix homeserver URL (e.g., https://matrix.org): ")
    username = input("Username: ")
    password = input("Password: ")
    
    print("\n🔐 Logging in...")
    
    creds = await MatrixClient.login(homeserver, username, password)
    
    print(f"\n✅ Login successful!")
    print(f"User ID: {creds['user_id']}")
    print(f"Access Token: {creds['access_token']}")
    
    print("\n📝 Save these to your .env file:")
    print(f"MATRIX_HOMESERVER={homeserver}")
    print(f"MATRIX_USER_ID={creds['user_id']}")
    print(f"MATRIX_ACCESS_TOKEN={creds['access_token']}")
    
    return creds