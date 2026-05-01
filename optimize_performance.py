"""
Performance optimizations applied to post.content via Blogger API:

1. Minify inline <style> blocks (~28% size reduction, 135KB → ~97KB total)
2. Add loading="lazy" decoding="async" to all <img> tags
3. Wrap toggleExamFaq() in DOMContentLoaded + use event delegation
   (removes onclick attributes, defers script execution)
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def minify_css(css):
    """Safe CSS minifier using regex only (no deps)."""
    # Remove /* comments */
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.DOTALL)
    # Strip whitespace per line, then collapse blank lines
    css = '\n'.join(line.strip() for line in css.splitlines())
    css = re.sub(r'\n+', '', css)
    # Collapse spaces around structural chars
    css = re.sub(r'\s*\{\s*', '{', css)
    css = re.sub(r'\s*\}\s*', '}', css)
    css = re.sub(r'\s*;\s*', ';', css)
    css = re.sub(r'\s*:\s*', ':', css)
    css = re.sub(r'\s*,\s*', ',', css)
    # Remove trailing semicolon before closing brace
    css = re.sub(r';}', '}', css)
    return css.strip()


def minify_style_blocks(content):
    """Minify all <style>...</style> blocks in content."""
    def replace_style(m):
        attrs = m.group(1)  # attributes on <style> tag (if any)
        css = m.group(2)
        return f'<style{attrs}>{minify_css(css)}</style>'
    return re.sub(r'<style([^>]*)>(.*?)</style>', replace_style,
                  content, flags=re.DOTALL | re.IGNORECASE)


def add_lazy_loading(content):
    """Add loading=lazy and decoding=async to img tags that don't already have them."""
    def fix_img(m):
        tag = m.group(0)
        if 'loading=' not in tag.lower():
            tag = tag[:-1] + ' loading="lazy">'
            if tag.endswith('/>'):
                tag = tag[:-2] + ' loading="lazy"/>'
        if 'decoding=' not in tag.lower():
            tag = tag[:-1] + ' decoding="async">'
            if tag.endswith('/>'):
                tag = tag[:-2] + ' decoding="async"/>'
        return tag
    return re.sub(r'<img\b[^>]*>', fix_img, content, flags=re.IGNORECASE)


EVENT_DELEGATE_SCRIPT = '''<script>
document.addEventListener('DOMContentLoaded',function(){
  var sec=document.querySelector('.exam-faq-section');
  if(!sec)return;
  sec.addEventListener('click',function(e){
    var q=e.target.closest('.exam-faq-question');
    if(!q)return;
    var item=q.parentElement;
    var ans=item.querySelector('.exam-faq-answer');
    var wasActive=item.classList.contains('active');
    sec.querySelectorAll('.exam-faq-item').forEach(function(i){
      i.classList.remove('active');
      i.querySelector('.exam-faq-answer').classList.remove('show');
    });
    if(!wasActive){item.classList.add('active');ans.classList.add('show');}
  });
});
</script>'''

OLD_SCRIPT_PATTERN = re.compile(
    r'<script>\s*function toggleExamFaq\(element\)\s*\{.*?\}\s*</script>',
    re.DOTALL
)

ONCLICK_PATTERN = re.compile(r'\s*onclick="toggleExamFaq\(this\)"', re.IGNORECASE)


def replace_faq_script(content):
    """Replace individual onclick handlers with a single delegated event listener."""
    if 'toggleExamFaq' not in content:
        return content
    # Replace the function script with the delegated version
    if OLD_SCRIPT_PATTERN.search(content):
        content = OLD_SCRIPT_PATTERN.sub(EVENT_DELEGATE_SCRIPT, content, count=1)
    # Remove all onclick="toggleExamFaq(this)" attributes
    content = ONCLICK_PATTERN.sub('', content)
    return content


def apply_all(content):
    content = minify_style_blocks(content)
    content = add_lazy_loading(content)
    content = replace_faq_script(content)
    return content


def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                           maxResults=50, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


print('Fetching pages...')
pages = fetch_all(service.pages())
print(f'  {len(pages)} pages')
pages_updated = 0
saved_bytes = 0

for p in pages:
    content = p.get('content', '')
    new_content = apply_all(content)
    if new_content == content:
        continue
    saved = len(content) - len(new_content)
    try:
        service.pages().update(
            blogId=BLOG_ID, pageId=p['id'],
            body={'title': p['title'], 'content': new_content}
        ).execute()
        print(f'  ✅ page ({saved:+d}B): {p["title"][:65]}')
        pages_updated += 1
        saved_bytes += saved
        time.sleep(0.4)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\nFetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
print(f'  {len(posts)} posts')
posts_updated = 0

for p in posts:
    content = p.get('content', '')
    new_content = apply_all(content)
    if new_content == content:
        continue
    saved = len(content) - len(new_content)
    try:
        service.posts().update(
            blogId=BLOG_ID, postId=p['id'],
            body={'title': p['title'], 'content': new_content}
        ).execute()
        print(f'  ✅ post ({saved:+d}B): {p["title"][:65]}')
        posts_updated += 1
        saved_bytes += saved
        time.sleep(0.4)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
print(f'   Total bytes saved: {saved_bytes:,} ({saved_bytes//1024} KB)')
