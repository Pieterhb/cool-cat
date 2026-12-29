import os
import re
import sys
import time
import subprocess

def auto_deploy():
    print("Starting automatic cache-bust and deployment...")
    
    # 1. Find the current styles file
    css_files = [f for f in os.listdir('.') if f.startswith('styles-') and f.endswith('.css')]
    if not css_files:
        print("Could not find styles CSS file.")
        return
        
    old_css = css_files[0]
    timestamp = int(time.time())
    
    # Use query-string cache-busting instead of renaming the CSS file so old cached URLs never 404
    print(f"Busting cache for {old_css} with ?v={timestamp}...")
    pattern = re.compile(rf'({re.escape(old_css)})(\?v=\d+)?')
    
    # 2. Update root HTML files (including pseo_template.html)
    html_files = [f for f in os.listdir('.') if f.endswith('.html') and '_backup' not in f]
    for html_file in html_files:
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = pattern.sub(rf'\1?v={timestamp}', content)
        if new_content != content:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
    # 3. Generate pSEO pages
    print("Running pSEO generator...")
    subprocess.run(['python', 'generate_pseo.py'], check=True)
    
    # 4. Commit to Git
    print("Committing changes to Git...")
    commit_msg = sys.argv[1] if len(sys.argv) > 1 else 'fix: Finalize Paystack live key sync, quote merge accumulation, 3DS recovery & webhook fallback'
    subprocess.run(['git', 'add', '.'], check=True)
    subprocess.run(['git', 'commit', '-m', commit_msg], check=True)
    subprocess.run(['git', 'push'], check=True)
    
    # 5. Deploy to Cloudflare
    print("Deploying to Cloudflare Pages...")
    # Use shell=True for npx on Windows
    subprocess.run('npx wrangler pages deploy . --project-name cool-cat-site --branch production', shell=True, check=True)
    
    print("===================================================")
    print(" DONE! Your website is live and the cache is busted!")
    print("===================================================")

if __name__ == '__main__':
    auto_deploy()
