#!/usr/bin/env python3
"""
Scrape leads from Google Maps using Apify
Optimized for cleaning business lead generation
"""

import sys
sys.path.insert(0, '/home/midas/.openclaw/workspace/skills/apify')

from client import ApifyClient
import argparse
import json

def main():
    parser = argparse.ArgumentParser(description="Scrape business leads from Google Maps")
    parser.add_argument("--query", required=True, help="Search query (e.g., 'dental offices Atlanta GA')")
    parser.add_argument("--max", type=int, default=50, help="Max results (default: 50)")
    parser.add_argument("--output", default="leads.json", help="Output file (default: leads.json)")
    parser.add_argument("--type", choices=['dental', 'medical', 'office', 'all'], default='all',
                       help="Business type for filtering")
    
    args = parser.parse_args()
    
    client = ApifyClient()
    
    # Build search queries based on type
    if args.type == 'dental':
        search_strings = [args.query, args.query.replace('dental', 'dentist')]
    elif args.type == 'medical':
        search_strings = [args.query, args.query.replace('medical', 'doctor')]
    else:
        search_strings = [args.query]
    
    input_data = {
        "searchStrings": search_strings,
        "maxCrawledPlaces": args.max,
        "includeImages": False,
        "includeReviews": False,
        "includeOpeningHours": False
    }
    
    print(f"🔍 Searching Google Maps for: {args.query}")
    print(f"🎯 Max results: {args.max}")
    
    try:
        results = client.run_and_wait(
            "apify/google-maps-scraper",
            input_data,
            memory_mbytes=4096,
            timeout=900  # 15 minutes for larger scrapes
        )
        
        # Clean and format results for lead tracking
        leads = []
        for place in results:
            lead = {
                "businessName": place.get("title", ""),
                "address": place.get("address", ""),
                "phone": place.get("phone", ""),
                "email": "",  # Would need enrichment
                "website": place.get("website", ""),
                "type": args.type if args.type != 'all' else 'unknown',
                "estimatedValue": estimate_value(place),
                "notes": f"Rating: {place.get('totalScore', 'N/A')}, Reviews: {place.get('reviewsCount', 0)}",
                "source": "Google Maps via Apify",
                "rawData": place
            }
            leads.append(lead)
        
        # Save results
        output_data = {
            "query": args.query,
            "type": args.type,
            "totalFound": len(leads),
            "leads": leads
        }
        
        with open(args.output, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        print(f"\n✅ Scraped {len(leads)} leads")
        print(f"💾 Saved to: {args.output}")
        
        # Print summary
        print("\n📊 Summary:")
        with_phone = sum(1 for l in leads if l['phone'])
        with_website = sum(1 for l in leads if l['website'])
        print(f"   - With phone: {with_phone}")
        print(f"   - With website: {with_website}")
        
        # Show top 3
        print("\n🏆 Top 3 leads:")
        for i, lead in enumerate(leads[:3], 1):
            print(f"   {i}. {lead['businessName']} - {lead['phone'] or 'No phone'}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

def estimate_value(place: dict) -> int:
    """Estimate monthly cleaning value based on business signals"""
    score = 1000  # Base value
    
    # More reviews = bigger business
    reviews = place.get('reviewsCount', 0)
    if reviews > 100:
        score += 1000
    elif reviews > 50:
        score += 500
    
    # Rating confidence
    rating = place.get('totalScore', 0)
    if rating > 4.5:
        score += 300
    
    # Website presence suggests professionalism
    if place.get('website'):
        score += 500
    
    # Cap at reasonable range
    return min(score, 5000)

if __name__ == "__main__":
    main()
