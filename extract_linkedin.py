#!/usr/bin/env python3
"""
LinkedIn Profile Extractor for Company Research Reports
Extracts founder/CEO and VP of Engineering LinkedIn profiles from research reports
and creates an "Important_clues" file for easy access.
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime

def extract_linkedin_from_report(report_path):
    """Extract LinkedIn profiles from a single research report"""
    with open(report_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    company_name = Path(report_path).stem.replace('_research', '')
    
    # Extract company info
    company_info = {
        'company': company_name,
        'founder_ceo': None,
        'vp_engineering': None,
        'other_executives': [],
        'company_linkedin': None
    }
    
    # Look for LinkedIn Profiles section
    linkedin_section_match = re.search(r'## LinkedIn Profiles.*?(?=##|$)', content, re.DOTALL)
    if linkedin_section_match:
        linkedin_section = linkedin_section_match.group(0)
        
        # Extract founder/CEO LinkedIn
        founder_match = re.search(r'\*\*(.*?(?:Founder|CEO).*?)\*\*.*?LinkedIn Profile: \[(.*?)\]\((.*?)\)', linkedin_section, re.DOTALL | re.IGNORECASE)
        if founder_match:
            company_info['founder_ceo'] = {
                'name': founder_match.group(1).strip(),
                'title': 'Founder/CEO',
                'linkedin': founder_match.group(3).strip()
            }
        
        # Extract VP Engineering/CTO LinkedIn
        vp_match = re.search(r'\*\*(.*?(?:VP|Engineering|CTO).*?)\*\*.*?LinkedIn Profile: \[(.*?)\]\((.*?)\)', linkedin_section, re.DOTALL | re.IGNORECASE)
        if vp_match:
            company_info['vp_engineering'] = {
                'name': vp_match.group(1).strip(),
                'title': 'VP Engineering/CTO',
                'linkedin': vp_match.group(3).strip()
            }
        
        # Extract company LinkedIn
        company_linkedin_match = re.search(r'Company Page: \[(.*?)\]\((.*?)\)', linkedin_section)
        if company_linkedin_match:
            company_info['company_linkedin'] = company_linkedin_match.group(2).strip()
    
    # Fallback: Look for LinkedIn URLs in Key People section
    if not company_info['founder_ceo'] and not company_info['vp_engineering']:
        key_people_match = re.search(r'## Key People.*?(?=##|$)', content, re.DOTALL)
        if key_people_match:
            key_people_section = key_people_match.group(0)
            
            # Extract all LinkedIn profiles from Key People
            linkedin_matches = re.findall(r'\*\*(.*?)\*\*.*?\[LinkedIn\]\((.*?)\)', key_people_section, re.DOTALL)
            for name, linkedin_url in linkedin_matches:
                name = name.strip()
                if any(title in name.lower() for title in ['ceo', 'founder', 'co-founder']):
                    company_info['founder_ceo'] = {
                        'name': name,
                        'title': 'CEO/Founder',
                        'linkedin': linkedin_url.strip()
                    }
                elif any(title in name.lower() for title in ['cto', 'vp', 'engineering', 'technical']):
                    company_info['vp_engineering'] = {
                        'name': name,
                        'title': 'CTO/VP Engineering',
                        'linkedin': linkedin_url.strip()
                    }
                else:
                    company_info['other_executives'].append({
                        'name': name,
                        'linkedin': linkedin_url.strip()
                    })
    
    # Look for any LinkedIn URLs in the content as fallback
    if not company_info['founder_ceo'] and not company_info['vp_engineering']:
        all_linkedin_urls = re.findall(r'https://(?:www\.)?linkedin\.com/in/[^\s\)]+', content)
        if all_linkedin_urls:
            # Take the first few as potential executive profiles
            for i, url in enumerate(all_linkedin_urls[:3]):
                company_info['other_executives'].append({
                    'name': f'Executive {i+1}',
                    'linkedin': url
                })
    
    return company_info

def create_important_clues_file(research_results_dir):
    """Create the Important_clues file with all LinkedIn profiles"""
    
    results_path = Path(research_results_dir)
    if not results_path.exists():
        print(f"Research results directory not found: {research_results_dir}")
        return
    
    all_companies = []
    
    # Process all research reports
    for report_file in results_path.glob("*_research.md"):
        print(f"Processing: {report_file.name}")
        company_info = extract_linkedin_from_report(report_file)
        if company_info['founder_ceo'] or company_info['vp_engineering'] or company_info['other_executives']:
            all_companies.append(company_info)
    
    # Create Important_clues.md file
    clues_content = f"""# Important Clues - LinkedIn Profiles for Outreach

*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*

This file contains extracted LinkedIn profiles of key decision-makers from company research reports.
Perfect for sales outreach, partnership discussions, and lead generation.

---

"""
    
    # Add summary statistics
    total_companies = len(all_companies)
    founder_profiles = sum(1 for c in all_companies if c['founder_ceo'])
    vp_profiles = sum(1 for c in all_companies if c['vp_engineering'])
    
    clues_content += f"""## Summary

- **Total Companies Researched**: {total_companies}
- **Founder/CEO Profiles Found**: {founder_profiles}
- **VP Engineering/CTO Profiles Found**: {vp_profiles}

---

## LinkedIn Profiles by Company

"""
    
    # Add each company's LinkedIn profiles
    for company in sorted(all_companies, key=lambda x: x['company']):
        clues_content += f"### {company['company'].replace('_', ' ')}\n\n"
        
        if company['founder_ceo']:
            clues_content += f"**👤 {company['founder_ceo']['name']}** - {company['founder_ceo']['title']}\n"
            clues_content += f"- LinkedIn: [{company['founder_ceo']['linkedin']}]({company['founder_ceo']['linkedin']})\n\n"
        
        if company['vp_engineering']:
            clues_content += f"**⚙️ {company['vp_engineering']['name']}** - {company['vp_engineering']['title']}\n"
            clues_content += f"- LinkedIn: [{company['vp_engineering']['linkedin']}]({company['vp_engineering']['linkedin']})\n\n"
        
        if company['other_executives']:
            for exec in company['other_executives']:
                clues_content += f"**👔 {exec['name']}**\n"
                clues_content += f"- LinkedIn: [{exec['linkedin']}]({exec['linkedin']})\n\n"
        
        if company['company_linkedin']:
            clues_content += f"**🏢 Company Page**\n"
            clues_content += f"- LinkedIn: [{company['company_linkedin']}]({company['company_linkedin']})\n\n"
        
        clues_content += "---\n\n"
    
    # Add quick reference section
    clues_content += "## Quick Reference - All LinkedIn URLs\n\n"
    clues_content += "### Founders & CEOs\n"
    for company in all_companies:
        if company['founder_ceo']:
            clues_content += f"- {company['company'].replace('_', ' ')}: {company['founder_ceo']['linkedin']}\n"
    
    clues_content += "\n### VP Engineering & CTOs\n"
    for company in all_companies:
        if company['vp_engineering']:
            clues_content += f"- {company['company'].replace('_', ' ')}: {company['vp_engineering']['linkedin']}\n"
    
    # Save the file
    clues_file = results_path.parent / "Important_clues.md"
    with open(clues_file, 'w', encoding='utf-8') as f:
        f.write(clues_content)
    
    print(f"\n✅ Important_clues.md created successfully!")
    print(f"📁 Location: {clues_file}")
    print(f"📊 Summary: {total_companies} companies, {founder_profiles} founders, {vp_profiles} VPs")
    
    # Also create a JSON version for programmatic access
    json_data = {
        'generated_at': datetime.now().isoformat(),
        'summary': {
            'total_companies': total_companies,
            'founder_profiles': founder_profiles,
            'vp_profiles': vp_profiles
        },
        'companies': all_companies
    }
    
    json_file = results_path.parent / "Important_clues.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)
    
    print(f"📄 JSON version: {json_file}")
    
    return clues_file

if __name__ == "__main__":
    import sys
    
    # Default to research_results directory
    research_dir = "research_results"
    if len(sys.argv) > 1:
        research_dir = sys.argv[1]
    
    create_important_clues_file(research_dir)
