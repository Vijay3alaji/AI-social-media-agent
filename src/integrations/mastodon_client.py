from mastodon import Mastodon
import os

class MastodonClient:
    def __init__(self):
        self.client = None
        try:
            base_url = os.getenv("MASTODON_INSTANCE")
            token = os.getenv("MASTODON_ACCESS_TOKEN")
            if base_url and token:
                self.client = Mastodon(
                    access_token=token,
                    api_base_url=base_url
                )
        except Exception as e:
            print(f"Mastodon init failed: {e}")

    def post_status(self, content: str, scheduled_at=None):
        if not self.client:
            print("⚠️ Mocking Post (No Mastodon Creds)")
            return {"id": "mock_id_123", "url": "http://mock.url"}
        
        try:
            return self.client.status_post(content, scheduled_at=scheduled_at)
        except Exception as e:
            print(f"Error posting: {e}")
            return {"error": str(e)}