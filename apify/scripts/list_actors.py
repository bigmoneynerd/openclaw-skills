#!/usr/bin/env python3
"""
List available Apify actors
"""

import sys
sys.path.insert(0, '/home/midas/.openclaw/workspace/skills/apify')

from client import ApifyClient
import argparse

def main():
    parser = argparse.ArgumentParser(description="List available Apify actors")
    parser.add_argument("--search", help="Search term to filter actors")
    parser.add_argument("--limit", type=int, default=20, help="Number of results (default: 20)")
    
    args = parser.parse_args()
    
    client = ApifyClient()
    actors = client.list_actors(search=args.search, limit=args.limit)
    
    print(f"Found {len(actors)} actors:\n")
    
    for actor in actors:
        name = actor.get('name', 'Unnamed')
        actor_id = actor['id']
        description = actor.get('description', 'No description')[:80]
        
        print(f"🕷️ {name}")
        print(f"   ID: {actor_id}")
        print(f"   {description}...")
        print()

if __name__ == "__main__":
    main()
