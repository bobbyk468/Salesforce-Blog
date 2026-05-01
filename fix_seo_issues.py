#!/usr/bin/env python3
import glob
import re

def fix_files():
    html_files = glob.glob('generated-pages/*.html')
    fixed_count = 0
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # 1. Fix duplicate >> in meta tags
        content = content.replace('<meta name="author" content="KrishnaMohan">>', '<meta name="author" content="KrishnaMohan">')
        content = content.replace('<meta property="article:author" content="KrishnaMohan">>', '<meta property="article:author" content="KrishnaMohan">')
        
        # 2. Fix target="_blank" links missing nofollow (optional but good for SEO)
        # We will replace rel="noopener" with rel="noopener nofollow" for external links
        # Looking at previous grep, we have: rel="noopener" or rel="noopener noreferrer"
        # Let's just add nofollow to social links and webassessor
        content = re.sub(r'rel="noopener"', 'rel="noopener nofollow"', content)
        content = re.sub(r'rel="noopener noreferrer"', 'rel="noopener noreferrer nofollow"', content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            fixed_count += 1
            
    print(f"Fixed SEO issues in {fixed_count} files.")

if __name__ == '__main__':
    fix_files()
