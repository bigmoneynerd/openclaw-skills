#!/usr/bin/env python3
"""
Run an Apify actor with input and optional wait
"""

import sys
import json
sys.path.insert(0, '/home/midas/.openclaw/workspace/skills/apify')

from client import ApifyClient
import argparse

def main():
    parser = argparse.ArgumentParser(description="Run an Apify actor")
    parser.add_argument("--actor", required=True, help="Actor ID (e.g., apify/google-maps-scraper)")
    parser.add_argument("--input", default="{}", help="JSON input string")
    parser.add_argument("--wait", action="store_true", help="Wait for completion and return results")
    parser.add_argument("--memory", type=int, default=4096, help="Memory in MB (default: 4096)")
    parser.add_argument("--timeout", type=int, default=600, help="Timeout in seconds (default: 600)")
    parser.add_argument("--output", help="Save results to file")
    
    args = parser.parse_args()
    
    try:
        input_data = json.loads(args.input)
    except json.JSONDecodeError as e:
        print(f"Error parsing input JSON: {e}")
        sys.exit(1)
    
    client = ApifyClient()
    
    if args.wait:
        print(f"Running {args.actor}...")
        results = client.run_and_wait(
            args.actor, 
            input_data, 
            memory_mbytes=args.memory,
            timeout=args.timeout
        )
        
        output = json.dumps(results, indent=2)
        
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output)
            print(f"Results saved to {args.output}")
        else:
            print(output)
    else:
        run = client.run_actor(args.actor, input_data, memory_mbytes=args.memory)
        print(f"Run started: {run['id']}")
        print(f"Status: {run['status']}")
        print(f"Monitor at: https://console.apify.com/actors/runs/{run['id']}")
        print(f"\nTo get results later:")
        print(f"  python3 {__file__} --run-id {run['id']} --wait")

if __name__ == "__main__":
    main()
