"""
LinkedIn Saved Posts Scraper (with .env support)
Enhanced version with environment variables and better configuration
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import json
import time
from datetime import datetime
from typing import List, Dict
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LinkedInScraper:
    def __init__(self, headless: bool = None):
        # Use env variable if not explicitly set
        if headless is None:
            headless = os.getenv('HEADLESS_MODE', 'False').lower() == 'true'
        
        self.headless = headless
        self.posts_data = []
        
    def human_delay(self, min_seconds: float = 1, max_seconds: float = 3):
        """Simulate human-like delays"""
        import random
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def login(self, page, email: str, password: str):
        """Login to LinkedIn"""
        print("🔐 Logging in to LinkedIn...")
        
        page.goto('https://www.linkedin.com/login')
        self.human_delay(2, 4)
        
        # Fill credentials
        page.fill('input[id="username"]', email)
        self.human_delay(0.5, 1.5)
        page.fill('input[id="password"]', password)
        self.human_delay(0.5, 1.5)
        
        # Click login
        page.click('button[type="submit"]')
        self.human_delay(3, 5)
        
        # Check if login successful
        if 'feed' in page.url or 'mynetwork' in page.url:
            print("✅ Login successful!")
            return True
        else:
            print("❌ Login might have failed - check manually")
            return False
    
    def navigate_to_saved(self, page):
        """Navigate to saved posts section"""
        print("📂 Navigating to saved posts...")
        
        # Go to saved items page
        page.goto('https://www.linkedin.com/my-items/saved-posts/')
        self.human_delay(3, 5)
        
        print("✅ On saved posts page")
    
    def scroll_to_load_all(self, page, max_scrolls: int = 20):
        """Scroll to load all saved posts"""
        print(f"📜 Scrolling to load posts (max {max_scrolls} scrolls)...")
        
        last_height = page.evaluate("document.body.scrollHeight")
        scrolls = 0
        
        while scrolls < max_scrolls:
            # Scroll down
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            self.human_delay(2, 4)
            
            # Calculate new height
            new_height = page.evaluate("document.body.scrollHeight")
            
            if new_height == last_height:
                print(f"✅ Reached end after {scrolls} scrolls")
                break
                
            last_height = new_height
            scrolls += 1
            print(f"   Scroll {scrolls}/{max_scrolls}")
        
        # Final delay to ensure all content loaded
        self.human_delay(2, 3)
    
    def expand_long_posts(self, page):
        """Click 'see more' buttons to expand truncated posts"""
        print("📖 Expanding truncated posts...")
        
        try:
            # Find all "see more" buttons (English and Italian)
            see_more_buttons = page.locator('button:has-text("…see more"), button:has-text("vedi altro"), button:has-text("see more")').all()
            
            print(f"   Found {len(see_more_buttons)} posts to expand")
            
            for i, button in enumerate(see_more_buttons):
                try:
                    if button.is_visible():
                        button.click()
                        self.human_delay(0.3, 0.7)
                        if (i + 1) % 10 == 0:
                            print(f"   Expanded {i + 1}/{len(see_more_buttons)}")
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"   Note: {str(e)}")
    
    def extract_post_data(self, post_element) -> Dict:
        """Extract all relevant data from a single post"""
        post_data = {
            'extracted_at': datetime.now().isoformat(),
            'author': {},
            'content': {},
            'engagement': {},
            'links': [],
            'media': []
        }
        
        try:
            # Author information
            try:
                author_name = post_element.locator('.update-components-actor__name').first.inner_text()
                post_data['author']['name'] = author_name.strip()
            except:
                post_data['author']['name'] = None
            
            try:
                author_headline = post_element.locator('.update-components-actor__description').first.inner_text()
                post_data['author']['headline'] = author_headline.strip()
            except:
                post_data['author']['headline'] = None
            
            try:
                author_link = post_element.locator('.update-components-actor__container a').first.get_attribute('href')
                post_data['author']['profile_url'] = author_link
            except:
                post_data['author']['profile_url'] = None
            
            # Post content
            try:
                content_text = post_element.locator('.feed-shared-update-v2__description, .update-components-text').first.inner_text()
                post_data['content']['text'] = content_text.strip()
            except:
                post_data['content']['text'] = None
            
            # Post timestamp
            try:
                timestamp = post_element.locator('.update-components-actor__sub-description, time').first.inner_text()
                post_data['content']['timestamp'] = timestamp.strip()
            except:
                post_data['content']['timestamp'] = None
            
            # Extract links from post text
            try:
                links = post_element.locator('.feed-shared-update-v2__description a, .update-components-text a').all()
                for link in links:
                    href = link.get_attribute('href')
                    text = link.inner_text()
                    if href:
                        post_data['links'].append({
                            'url': href,
                            'text': text.strip()
                        })
            except:
                pass
            
            # Hashtags
            try:
                hashtags = post_element.locator('a[href*="/feed/hashtag/"]').all()
                post_data['content']['hashtags'] = [h.inner_text().strip() for h in hashtags]
            except:
                post_data['content']['hashtags'] = []
            
            # Engagement metrics
            try:
                reactions = post_element.locator('.social-details-social-counts__reactions-count').first.inner_text()
                post_data['engagement']['reactions'] = reactions.strip()
            except:
                post_data['engagement']['reactions'] = None
            
            try:
                comments = post_element.locator('.social-details-social-counts__comments').first.inner_text()
                post_data['engagement']['comments'] = comments.strip()
            except:
                post_data['engagement']['comments'] = None
            
            # Media (images, videos)
            try:
                images = post_element.locator('img[src*="media"]').all()
                for img in images:
                    src = img.get_attribute('src')
                    alt = img.get_attribute('alt')
                    if src and 'media' in src:
                        post_data['media'].append({
                            'type': 'image',
                            'url': src,
                            'alt': alt
                        })
            except:
                pass
            
            # Article/external link preview
            try:
                article_link = post_element.locator('.feed-shared-article, .feed-shared-external-article').first
                if article_link:
                    article_url = article_link.locator('a').first.get_attribute('href')
                    article_title = article_link.locator('.feed-shared-article__title, .feed-shared-external-article__title').first.inner_text()
                    
                    post_data['content']['shared_article'] = {
                        'url': article_url,
                        'title': article_title.strip()
                    }
            except:
                post_data['content']['shared_article'] = None
            
        except Exception as e:
            print(f"   Error extracting post: {str(e)}")
        
        return post_data
    
    def extract_all_posts(self, page) -> List[Dict]:
        """Extract data from all visible posts"""
        print("🔍 Extracting post data...")
        
        # Find all post containers
        posts = page.locator('.feed-shared-update-v2, [data-id^="urn:li:activity"]').all()
        print(f"   Found {len(posts)} posts")
        
        posts_data = []
        for i, post in enumerate(posts):
            print(f"   Processing post {i + 1}/{len(posts)}")
            post_data = self.extract_post_data(post)
            
            # Only add if we got some meaningful data
            if post_data['author']['name'] or post_data['content']['text']:
                posts_data.append(post_data)
        
        print(f"✅ Extracted {len(posts_data)} posts with data")
        return posts_data
    
    def save_to_json(self, data: List[Dict], filename: str = 'linkedin_saved_posts.json'):
        """Save extracted data to JSON file"""
        output_path = f'/mnt/user-data/outputs/{filename}'
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump({
                'extraction_date': datetime.now().isoformat(),
                'total_posts': len(data),
                'posts': data
            }, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Data saved to {output_path}")
        return output_path
    
    def run(self, email: str = None, password: str = None, max_scrolls: int = None):
        """Main execution flow"""
        print("🚀 Starting LinkedIn scraper...")
        
        # Use env variables if not provided
        email = email or os.getenv('LINKEDIN_EMAIL')
        password = password or os.getenv('LINKEDIN_PASSWORD')
        max_scrolls = max_scrolls or int(os.getenv('MAX_SCROLLS', '30'))
        
        if not email or not password:
            raise ValueError("LinkedIn credentials not provided. Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env or pass them as arguments.")
        
        with sync_playwright() as p:
            # Launch browser
            browser = p.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox'
                ]
            )
            
            # Create context with realistic settings
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='it-IT'
            )
            
            page = context.new_page()
            
            try:
                # Login
                if not self.login(page, email, password):
                    print("❌ Login failed, stopping")
                    return None
                
                # Navigate to saved posts
                self.navigate_to_saved(page)
                
                # Scroll to load all posts
                self.scroll_to_load_all(page, max_scrolls)
                
                # Expand truncated posts
                self.expand_long_posts(page)
                
                # Extract all data
                posts_data = self.extract_all_posts(page)
                
                # Save to file
                if posts_data:
                    output_file = self.save_to_json(posts_data)
                    self.posts_data = posts_data
                    
                    print(f"\n✅ Successfully scraped {len(posts_data)} posts!")
                    return output_file
                else:
                    print("⚠️  No posts found")
                    return None
                    
            except Exception as e:
                print(f"❌ Error during scraping: {str(e)}")
                import traceback
                traceback.print_exc()
                return None
                
            finally:
                browser.close()


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║        LinkedIn Saved Posts Scraper v1.1                   ║
    ║        With .env support                                   ║
    ╚════════════════════════════════════════════════════════════╝
    
    This script will:
    1. Login to your LinkedIn account
    2. Navigate to your saved posts
    3. Extract detailed information from each post
    4. Save everything to a JSON file
    
    Configuration:
    - Create a .env file with LINKEDIN_EMAIL and LINKEDIN_PASSWORD
    - Or enter credentials when prompted
    """)
    
    # Try to load from .env first
    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')
    
    # If not in .env, ask for input
    if not email:
        email = input("LinkedIn email: ").strip()
    else:
        print(f"✅ Using email from .env: {email}")
    
    if not password:
        password = input("LinkedIn password: ").strip()
    else:
        print("✅ Using password from .env")
    
    # Create scraper instance
    scraper = LinkedInScraper()
    
    # Run the scraper
    output_file = scraper.run(email, password)
    
    if output_file:
        print(f"\n✅ All done! Check the output file: {output_file}")
        print("\n💡 Next step: Run linkedin_analyzer.py to analyze your posts with AI!")
    else:
        print("\n❌ Scraping failed")
