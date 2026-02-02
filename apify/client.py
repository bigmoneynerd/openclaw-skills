#!/usr/bin/env python3
"""
Apify API Client for OpenClaw
Handles actor execution, monitoring, and result retrieval
"""

import requests
import os
import time
import json
from typing import Dict, List, Optional, Any

APIFY_BASE_URL = "https://api.apify.com/v2"

class ApifyClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("APIFY_API_KEY")
        if not self.api_key:
            raise ValueError("APIFY_API_KEY not set. Get it from https://console.apify.com/account/integrations")
        self.headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
    
    def run_actor(self, actor_id: str, input_data: Dict[str, Any], memory_mbytes: int = 4096) -> Dict:
        """Run an Apify actor and return the run info"""
        url = f"{APIFY_BASE_URL}/acts/{actor_id}/runs"
        
        payload = {
            "runInput": input_data,
            "options": {
                "build": "latest",
                "memoryMbytes": memory_mbytes
            }
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        
        return response.json()["data"]
    
    def get_run_status(self, run_id: str) -> Dict:
        """Get the status of a run"""
        url = f"{APIFY_BASE_URL}/actor-runs/{run_id}"
        
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        
        return response.json()["data"]
    
    def wait_for_run(self, run_id: str, timeout_seconds: int = 600, poll_interval: int = 5) -> Dict:
        """Wait for a run to complete"""
        start_time = time.time()
        
        while time.time() - start_time < timeout_seconds:
            status = self.get_run_status(run_id)
            
            if status["status"] in ["SUCCEEDED", "FAILED", "TIMED_OUT", "ABORTED"]:
                return status
            
            print(f"Run {run_id} status: {status['status']}... waiting {poll_interval}s")
            time.sleep(poll_interval)
        
        raise TimeoutError(f"Run {run_id} did not complete within {timeout_seconds} seconds")
    
    def get_run_results(self, run_id: str, limit: int = 1000) -> List[Dict]:
        """Get the results dataset from a completed run"""
        # First get the run to find the default dataset ID
        run = self.get_run_status(run_id)
        dataset_id = run.get("defaultDatasetId")
        
        if not dataset_id:
            raise ValueError(f"Run {run_id} has no dataset. Status: {run['status']}")
        
        url = f"{APIFY_BASE_URL}/datasets/{dataset_id}/items"
        
        params = {"limit": limit, "clean": "true"}
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        
        return response.json()
    
    def list_actors(self, search: Optional[str] = None, limit: int = 20) -> List[Dict]:
        """List available actors, optionally filtered by search term"""
        url = f"{APIFY_BASE_URL}/acts"
        
        params = {"limit": limit}
        if search:
            params["search"] = search
        
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        
        return response.json()["data"]["items"]
    
    def get_user_limits(self) -> Dict:
        """Get account limits and usage"""
        url = f"{APIFY_BASE_URL}/users/me/limits"
        
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        
        return response.json()["data"]
    
    def run_and_wait(self, actor_id: str, input_data: Dict[str, Any], 
                     memory_mbytes: int = 4096, timeout: int = 600) -> List[Dict]:
        """Run an actor and return results when complete"""
        print(f"Starting Apify actor: {actor_id}")
        
        # Start the run
        run = self.run_actor(actor_id, input_data, memory_mbytes)
        run_id = run["id"]
        
        print(f"Run started: {run_id}")
        print(f"Dashboard: https://console.apify.com/actors/runs/{run_id}")
        
        # Wait for completion
        final_status = self.wait_for_run(run_id, timeout)
        
        if final_status["status"] != "SUCCEEDED":
            raise RuntimeError(f"Run failed with status: {final_status['status']}")
        
        # Get results
        results = self.get_run_results(run_id)
        print(f"Retrieved {len(results)} items")
        
        return results


# CLI helpers
def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Apify CLI for OpenClaw")
    parser.add_argument("--actor", help="Actor ID to run")
    parser.add_argument("--input", help="JSON input for actor")
    parser.add_argument("--run-id", help="Run ID to check/get results")
    parser.add_argument("--wait", action="store_true", help="Wait for completion")
    parser.add_argument("--list-actors", action="store_true", help="List available actors")
    
    args = parser.parse_args()
    
    client = ApifyClient()
    
    if args.list_actors:
        actors = client.list_actors()
        print("Available actors:")
        for actor in actors:
            print(f"  - {actor['id']}: {actor.get('name', 'No name')}")
    
    elif args.run_id:
        if args.wait:
            status = client.wait_for_run(args.run_id)
            print(json.dumps(status, indent=2))
        else:
            results = client.get_run_results(args.run_id)
            print(json.dumps(results, indent=2))
    
    elif args.actor:
        input_data = json.loads(args.input) if args.input else {}
        
        if args.wait:
            results = client.run_and_wait(args.actor, input_data)
            print(json.dumps(results, indent=2))
        else:
            run = client.run_actor(args.actor, input_data)
            print(f"Run started: {run['id']}")
            print(f"Status: {run['status']}")


if __name__ == "__main__":
    main()
