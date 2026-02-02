# backend/cache/semantic_cache.py

import json
from typing import Dict, Any, Optional
import redis.asyncio as redis # Requires redis library

class SemanticCache:
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0, ttl_seconds: int = 3600):
        self.host = host
        self.port = port
        self.db = db
        self.ttl_seconds = ttl_seconds
        self.redis_client = redis.Redis(host=host, port=port, db=db) # Initialize Redis client
        print(f"[SemanticCache] Initialized Redis cache at {host}:{port}/{db} with TTL: {ttl_seconds}s")

    async def get(self, query: str) -> Optional[Dict[str, Any]]:
        """Retrieves a cached response for the given query."""
        print(f"[SemanticCache] Attempting to retrieve from cache for query: '{query}'")
        cached_data = await self.redis_client.get(query)
        if cached_data:
            print("[SemanticCache] Cache hit.")
            return json.loads(cached_data) 
        print("[SemanticCache] Cache miss.")
        return None

    async def set(self, query: str, response: Dict[str, Any]):
        """Stores a query response in the cache."""
        print(f"[SemanticCache] Storing response in cache for query: '{query}'")
        await self.redis_client.setex(query, self.ttl_seconds, json.dumps(response))

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        cache = SemanticCache(ttl_seconds=10) # Items expire in 10 seconds

        query1 = "What is the meaning of life?"
        response1 = {"answer": "42", "sources": []}

        # Test cache miss and set
        cached_response = await cache.get(query1)
        print(f"First get for '{query1}': {cached_response}")
        await cache.set(query1, response1)

        # Test cache hit
        cached_response = await cache.get(query1)
        print(f"Second get for '{query1}': {cached_response}")
        
        # Test cache expiration
        print("Waiting for 15 seconds to check cache expiration...")
        await asyncio.sleep(15)
        expired_response = await cache.get(query1)
        print(f"After 15s, get for '{query1}': {expired_response} (Should be None)")

        await cache.redis_client.close() # Close Redis connection

    asyncio.run(main())
