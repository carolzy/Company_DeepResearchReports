#!/usr/bin/env python3
"""
LinkedIn Profile and Recent Posts Extractor for Company Research Reports
Creates two files:
1. Founder_LinkedIn.md - Simple list of founder LinkedIn profiles
2. Important_clues.md - Most recent LinkedIn posts from founders/VP Engineering
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime

def extract_linkedin_from_report(report_path):
    """Extract LinkedIn profiles and recent posts from a single research report"""
    with open(report_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    company_name = Path(report_path).stem.replace('_research', '')
    
    # Extract company info
    company_info = {
        'company': company_name,
        'founder_profiles': [],
        'vp_engineering_profiles': [],
        'recent_posts': [],
        'company_linkedin': None
    }
    
    # Look for LinkedIn Profiles section
    linkedin_section_match = re.search(r'## LinkedIn Profiles.*?(?=##|$)', content, re.DOTALL)
    if linkedin_section_match:
        linkedin_section = linkedin_section_match.group(0)
        
        # Extract founder/CEO LinkedIn
        founder_matches = re.findall(r'\*\*(.*?(?:Founder|CEO).*?)\*\*.*?LinkedIn Profile: \[(.*?)\]\((.*?)\)', linkedin_section, re.DOTALL | re.IGNORECASE)
        for match in founder_matches:
            company_info['founder_profiles'].append({
                'name': match[0].strip(),
                'title': 'Founder/CEO',
                'linkedin': match[2].strip()
            })
        
        # Extract VP Engineering/CTO LinkedIn
        vp_matches = re.findall(r'\*\*(.*?(?:VP|Engineering|CTO).*?)\*\*.*?LinkedIn Profile: \[(.*?)\]\((.*?)\)', linkedin_section, re.DOTALL | re.IGNORECASE)
        for match in vp_matches:
            company_info['vp_engineering_profiles'].append({
                'name': match[0].strip(),
                'title': 'VP Engineering/CTO',
                'linkedin': match[2].strip()
            })
        
        # Extract company LinkedIn
        company_linkedin_match = re.search(r'Company Page: \[(.*?)\]\((.*?)\)', linkedin_section)
        if company_linkedin_match:
            company_info['company_linkedin'] = company_linkedin_match.group(2).strip()
    
    # Fallback: Look for LinkedIn URLs in Key People section
    if not company_info['founder_profiles'] and not company_info['vp_engineering_profiles']:
        key_people_match = re.search(r'## Key People.*?(?=##|$)', content, re.DOTALL)
        if key_people_match:
            key_people_section = key_people_match.group(0)
            
            # Extract all LinkedIn profiles from Key People
            linkedin_matches = re.findall(r'\*\*(.*?)\*\*.*?\[LinkedIn\]\((.*?)\)', key_people_section, re.DOTALL)
            for name, linkedin_url in linkedin_matches:
                name = name.strip()
                if any(title in name.lower() for title in ['ceo', 'founder', 'co-founder']):
                    company_info['founder_profiles'].append({
                        'name': name,
                        'title': 'CEO/Founder',
                        'linkedin': linkedin_url.strip()
                    })
                elif any(title in name.lower() for title in ['cto', 'vp', 'engineering', 'technical']):
                    company_info['vp_engineering_profiles'].append({
                        'name': name,
                        'title': 'CTO/VP Engineering',
                        'linkedin': linkedin_url.strip()
                    })
    
    # Extract recent LinkedIn posts (these are the "important clues")
    # Look for LinkedIn post URLs in the content
    post_patterns = [
        r'https://www\.linkedin\.com/posts/[^\s\)]+',
        r'https://linkedin\.com/posts/[^\s\)]+',
        r'https://www\.linkedin\.com/feed/update/[^\s\)]+',
        r'https://linkedin\.com/feed/update/[^\s\)]+',
    ]
    
    for pattern in post_patterns:
        post_urls = re.findall(pattern, content)
        for url in post_urls:
            # Try to find context around the post URL
            context_match = re.search(rf'([^.\n]*{re.escape(url)}[^.\n]*)', content)
            context = context_match.group(1).strip() if context_match else ""
            
            # Clean up the context
            context = re.sub(r'\[.*?\]\(.*?\)', '', context)  # Remove markdown links
            context = re.sub(r'\s+', ' ', context).strip()    # Clean whitespace
            
            company_info['recent_posts'].append({
                'url': url,
                'context': context[:200] + "..." if len(context) > 200 else context
            })
    
    return company_info

def create_founder_linkedin_file(all_companies, output_dir):
    """Create the Founder_LinkedIn.md file with simple founder profiles"""
    
    content = f"""# Founder LinkedIn Profiles

*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*

Simple list of founder/CEO LinkedIn profiles for outreach.

---

"""
    
    # Add summary
    total_founders = sum(len(c['founder_profiles']) for c in all_companies)
    content += f"## Summary\n\n- **Total Founder/CEO Profiles**: {total_founders}\n\n---\n\n"
    
    # Add founder profiles by company
    for company in sorted(all_companies, key=lambda x: x['company']):
        if company['founder_profiles']:
            content += f"### {company['company'].replace('_', ' ')}\n\n"
            
            for founder in company['founder_profiles']:
                content += f"**{founder['name']}** - {founder['title']}\n"
                content += f"- LinkedIn: [{founder['linkedin']}]({founder['linkedin']})\n\n"
            
            content += "---\n\n"
    
    # Add quick reference
    content += "## Quick Reference - All Founder LinkedIn URLs\n\n"
    for company in all_companies:
        if company['founder_profiles']:
            for founder in company['founder_profiles']:
                content += f"- {company['company'].replace('_', ' ')}: {founder['linkedin']}\n"
    
    # Save the file
    founder_file = Path(output_dir) / "Founder_LinkedIn.md"
    with open(founder_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return founder_file

def create_important_clues_file(all_companies, output_dir):
    """Create the Important_clues.md file with recent LinkedIn posts"""
    
    content = f"""# Important Clues - Recent LinkedIn Posts

*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*

Most recent LinkedIn posts from founders/CEOs and VPs of Engineering.
Perfect timing clues for outreach - engage when they're active!

---

"""
    
    # Add summary
    total_posts = sum(len(c['recent_posts']) for c in all_companies)
    companies_with_posts = sum(1 for c in all_companies if c['recent_posts'])
    
    content += f"""## Summary

- **Companies with Recent Posts**: {companies_with_posts}
- **Total Recent Posts Found**: {total_posts}

---

## Recent LinkedIn Activity by Company

"""
    
    # Add recent posts by company
    for company in sorted(all_companies, key=lambda x: x['company']):
        if company['recent_posts']:
            content += f"### {company['company'].replace('_', ' ')}\n\n"
            
            # Add founder info for context
            if company['founder_profiles']:
                content += "**Key People:**\n"
                for founder in company['founder_profiles']:
                    content += f"- {founder['name']} ({founder['title']})\n"
                content += "\n"
            
            content += "**Recent LinkedIn Activity:**\n\n"
            
            for i, post in enumerate(company['recent_posts'][:3], 1):  # Limit to 3 most recent
                content += f"{i}. **Recent Post**\n"
                content += f"   - URL: [{post['url']}]({post['url']})\n"
                if post['context']:
                    content += f"   - Context: {post['context']}\n"
                content += f"   - 💡 **Outreach Tip**: Engage with this recent activity!\n\n"
            
            content += "---\n\n"
    
    # Add companies without recent posts
    companies_without_posts = [c for c in all_companies if not c['recent_posts']]
    if companies_without_posts:
        content += "## Companies Without Recent Posts Found\n\n"
        content += "*Consider checking their LinkedIn profiles directly for recent activity*\n\n"
        
        for company in companies_without_posts:
            content += f"### {company['company'].replace('_', ' ')}\n"
            if company['founder_profiles']:
                for founder in company['founder_profiles']:
                    content += f"- {founder['name']}: [{founder['linkedin']}]({founder['linkedin']})\n"
            content += "\n"
    
    # Save the file
    clues_file = Path(output_dir) / "Important_clues.md"
    with open(clues_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return clues_file

def main():
    """Main function to extract LinkedIn data and create both files"""
    import sys
    
    # Default to research_results directory
    research_dir = "research_results"
    if len(sys.argv) > 1:
        research_dir = sys.argv[1]
    
    results_path = Path(research_dir)
    if not results_path.exists():
        print(f"Research results directory not found: {research_dir}")
        return
    
    all_companies = []
    
    # Process all research reports
    for report_file in results_path.glob("*_research.md"):
        print(f"Processing: {report_file.name}")
        company_info = extract_linkedin_from_report(report_file)
        all_companies.append(company_info)
    
    if not all_companies:
        print("No research reports found!")
        return
    
    # Create both files
    output_dir = results_path.parent
    
    # Create Founder_LinkedIn.md
    founder_file = create_founder_linkedin_file(all_companies, output_dir)
    print(f"✅ {founder_file.name} created successfully!")
    
    # Create Important_clues.md
    clues_file = create_important_clues_file(all_companies, output_dir)
    print(f"✅ {clues_file.name} created successfully!")
    
    # Summary
    total_founders = sum(len(c['founder_profiles']) for c in all_companies)
    total_posts = sum(len(c['recent_posts']) for c in all_companies)
    
    print(f"\n📊 Summary:")
    print(f"   - Companies processed: {len(all_companies)}")
    print(f"   - Founder profiles: {total_founders}")
    print(f"   - Recent posts found: {total_posts}")
    print(f"   - Files created: {founder_file.name}, {clues_file.name}")

if __name__ == "__main__":
    main()
