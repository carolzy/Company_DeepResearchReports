#!/usr/bin/env python3
"""
Batch research script for multiple companies
"""

import subprocess
import time
import os
from pathlib import Path

# List of companies to research
companies = [
    ("Diffusion Studio", "https://diffusion.studio/"),
    ("VideoGen", "https://videogen.io/"),
    ("Argil", "https://www.argil.ai/"),
    ("Magic Hour", "https://magichour.ai"),
    ("Nitrode", "http://nitrode.com/"),
    ("DreamRP", "https://www.dreamrp.com/"),
    ("Stewdio", "https://www.stewdio.ai/"),
    ("Overlap", "https://www.overlap.ai/"),
    ("awen", "https://www.awen.ai/"),
    ("Focal", "https://focalml.com"),
    ("Remade", "https://www.remade.ai/"),
    ("emojis.com", "https://emojis.com/"),
    ("Dollyglot", "https://www.dollyglot.com/"),
    ("Mosaic", "https://usemosaic.ai/"),
    ("OpusClip", "https://www.opus.pro")
]

def run_research(company_name, company_url, script_dir, results_dir):
    """Run research for a single company"""
    print(f"\n🔍 Starting research for {company_name} ({company_url})")
    
    # Use URL as the search term since it's more specific
    search_term = company_url
    
    # Create safe filename
    safe_name = company_name.replace(" ", "_").replace("/", "_").replace(":", "_")
    output_file = str(results_dir / f"{safe_name}_research.md")
    
    try:
        # Run the research agent with auto mode using absolute path
        research_agent_path = script_dir / "research_agent.py"
        result = subprocess.run([
            "python3", str(research_agent_path), 
            search_term, 
            "--auto", 
            "--output", output_file
        ], 
        capture_output=True, 
        text=True, 
        timeout=300,  # 5 minute timeout per company
        cwd=str(script_dir)  # Run from the script directory
        )
        
        if result.returncode == 0:
            print(f"✅ {company_name} research completed successfully")
            print(f"   Report saved to: {output_file}")
            return True
        else:
            print(f"❌ {company_name} research failed")
            print(f"   Error: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏰ {company_name} research timed out (5 minutes)")
        return False
    except Exception as e:
        print(f"💥 {company_name} research crashed: {e}")
        return False

def main():
    """Run batch research on all companies"""
    print("🚀 Starting batch research on AI companies...")
    print(f"📋 Total companies to research: {len(companies)}")
    
    # Get script directory
    script_dir = Path(__file__).parent
    
    # Create results directory
    results_dir = script_dir / "research_results"
    results_dir.mkdir(exist_ok=True)
    
    successful = 0
    failed = 0
    
    for i, (company_name, company_url) in enumerate(companies, 1):
        print(f"\n{'='*60}")
        print(f"Progress: {i}/{len(companies)} - {company_name}")
        print(f"{'='*60}")
        
        if run_research(company_name, company_url, script_dir, results_dir):
            successful += 1
        else:
            failed += 1
        
        # Add delay between requests to be respectful to APIs
        if i < len(companies):
            print("⏳ Waiting 10 seconds before next research...")
            time.sleep(10)
    
    # Summary
    print(f"\n{'='*60}")
    print(f"🎉 BATCH RESEARCH COMPLETE!")
    print(f"{'='*60}")
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📁 Results saved in: {results_dir.absolute()}")
    
    if successful > 0:
        print(f"\n📋 Generated reports:")
        for file in results_dir.glob("*_research.md"):
            print(f"   - {file.name}")
        
        # Generate LinkedIn files
        print(f"\n🔍 Extracting LinkedIn profiles and recent posts...")
        try:
            import subprocess
            result = subprocess.run([
                "python3", "extract_linkedin_v2.py", str(results_dir)
            ], capture_output=True, text=True, cwd=script_dir)
            
            if result.returncode == 0:
                print(f"✅ Founder_LinkedIn.md generated successfully!")
                print(f"✅ Important_clues.md generated successfully!")
                print(f"📊 LinkedIn profiles and recent posts extracted for outreach")
            else:
                print(f"⚠️ Warning: Could not generate LinkedIn files")
                print(f"   Error: {result.stderr}")
        except Exception as e:
            print(f"⚠️ Warning: Could not generate LinkedIn files: {e}")

if __name__ == "__main__":
    main()
