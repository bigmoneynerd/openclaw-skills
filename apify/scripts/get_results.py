#!/usr/bin/env python3
"""
Get results from an Apify run
"""

import sys
sys.path.insert(0, '/home/midas/.openclaw/workspace/skills/apify')

from client import ApifyClient
import argparse
import json

def main():
    parser = argparse.ArgumentParser(description="Get results from an Apify run")
    parser.add_argument("--run-id", required=True, help="Run ID")
    parser.add_argument("--wait", action="store_true", help="Wait for run to complete first")
    parser.add_argument("--limit", type=int, default=1000, help="Max results to fetch")
    parser.add_argument("--output", help="Save to file")
    parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format")
    
    args = parser.parse_args()
    
    client = ApifyClient()
    
    if args.wait:
        print(f"Waiting for run {args.run_id} to complete...")
        status = client.wait_for_run(args.run_id)
        
        if status['status'] != 'SUCCEEDED':
            print(f"Run failed with status: {status['status']}")
            sys.exit(1)
    
    print(f"Fetching results for run {args.run_id}...")
    results = client.get_run_results(args.run_id, limit=args.limit)
    
    print(f"Got {len(results)} results")
    
    if args.format == 'csv':
        if not results:
            print("No results to export")
            return
        
        import csv
        import io
        
        # Get all possible fields
        fields = set()
        for item in results:
            fields.update(item.keys())
        fields = sorted(fields)
        
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
        
        content = output.getvalue()
    else:
        content = json.dumps(results, indent=2)
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(content)
        print(f"Saved to {args.output}")
    else:
        print(content)

if __name__ == "__main__":
    main()
