"""
LinkedIn Posts Analyzer with Claude
Analyzes scraped LinkedIn posts using Claude AI
"""

import json
import os
from anthropic import Anthropic
from typing import List, Dict


class LinkedInPostsAnalyzer:
    def __init__(self, api_key: str = None):
        """Initialize the analyzer with Anthropic API"""
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found. Set it as environment variable or pass it directly.")
        
        self.client = Anthropic(api_key=self.api_key)
    
    def load_posts(self, json_file: str) -> Dict:
        """Load posts from JSON file"""
        with open(json_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def format_posts_for_analysis(self, posts_data: Dict) -> str:
        """Format posts into a readable text for Claude"""
        posts = posts_data.get('posts', [])
        
        formatted = f"# LinkedIn Saved Posts Analysis\n\n"
        formatted += f"Total posts: {len(posts)}\n"
        formatted += f"Extraction date: {posts_data.get('extraction_date')}\n\n"
        formatted += "---\n\n"
        
        for i, post in enumerate(posts, 1):
            formatted += f"## Post {i}\n\n"
            
            # Author
            author = post.get('author', {})
            formatted += f"**Author:** {author.get('name', 'Unknown')}\n"
            formatted += f"**Title:** {author.get('headline', 'N/A')}\n\n"
            
            # Content
            content = post.get('content', {})
            formatted += f"**Content:**\n{content.get('text', 'N/A')}\n\n"
            
            # Timestamp
            formatted += f"**Posted:** {content.get('timestamp', 'N/A')}\n\n"
            
            # Hashtags
            hashtags = content.get('hashtags', [])
            if hashtags:
                formatted += f"**Hashtags:** {', '.join(hashtags)}\n\n"
            
            # Shared article
            article = content.get('shared_article')
            if article:
                formatted += f"**Shared Article:**\n"
                formatted += f"- Title: {article.get('title')}\n"
                formatted += f"- URL: {article.get('url')}\n\n"
            
            # Links
            links = post.get('links', [])
            if links:
                formatted += f"**Links:**\n"
                for link in links:
                    formatted += f"- {link.get('text', 'Link')}: {link.get('url')}\n"
                formatted += "\n"
            
            # Engagement
            engagement = post.get('engagement', {})
            formatted += f"**Engagement:** {engagement.get('reactions', '0')} reactions, {engagement.get('comments', '0')}\n\n"
            
            formatted += "---\n\n"
        
        return formatted
    
    def analyze_trends(self, posts_data: Dict) -> str:
        """Analyze trends and topics in the posts"""
        posts_text = self.format_posts_for_analysis(posts_data)
        
        prompt = f"""Analizza questi post salvati da LinkedIn e fornisci:

1. **Temi principali**: Identifica i 5-7 temi/argomenti più ricorrenti
2. **Autori più influenti**: Chi sono gli autori più rappresentati?
3. **Tendenze emergenti**: Quali nuove tecnologie o approcci vengono discussi?
4. **Risorse chiave**: Articoli, paper o link più rilevanti da approfondire
5. **Insight strategici**: Cosa suggeriscono questi post sul panorama AI/ML/DS attuale?

Ecco i post:

{posts_text}

Fornisci un'analisi dettagliata ma concisa, focalizzata su insights azionabili."""
        
        print("🤖 Analyzing posts with Claude...")
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return message.content[0].text
    
    def categorize_posts(self, posts_data: Dict) -> str:
        """Categorize posts by topic"""
        posts_text = self.format_posts_for_analysis(posts_data)
        
        prompt = f"""Categorizza questi post di LinkedIn in categorie tematiche.

Per ogni categoria, indica:
- Nome della categoria
- Numero di post
- Post principali (con titolo autore e breve descrizione)

Categorie possibili (ma sentiti libero di crearne altre se necessario):
- LLM e Foundation Models
- Machine Learning Applications
- Data Science e Analytics
- AI Ethics e Governance
- MLOps e Infrastructure
- Computer Vision
- NLP
- Reinforcement Learning
- AI Research
- Industry Applications
- Tools e Frameworks

Ecco i post:

{posts_text}

Fornisci una categorizzazione chiara e strutturata."""
        
        print("🗂️  Categorizing posts...")
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return message.content[0].text
    
    def extract_learning_path(self, posts_data: Dict, focus_area: str = None) -> str:
        """Create a learning path from the posts"""
        posts_text = self.format_posts_for_analysis(posts_data)
        
        focus_text = f" con focus su: {focus_area}" if focus_area else ""
        
        prompt = f"""Basandoti su questi post salvati, crea un percorso di apprendimento strutturato{focus_text}.

Il percorso dovrebbe includere:
1. **Fondamentali**: Concetti base da comprendere
2. **Risorse consigliate**: Articoli, paper, video dai post
3. **Progetti pratici**: Idee di progetti da implementare
4. **Sequenza di apprendimento**: Ordine consigliato di studio
5. **Competenze chiave**: Skills da sviluppare

Ecco i post:

{posts_text}

Crea un learning path pratico e azionabile."""
        
        print("📚 Creating learning path...")
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return message.content[0].text
    
    def summarize_key_insights(self, posts_data: Dict, question: str = None) -> str:
        """Answer specific questions about the posts or summarize"""
        posts_text = self.format_posts_for_analysis(posts_data)
        
        if question:
            prompt = f"""Basandoti su questi post salvati da LinkedIn, rispondi a questa domanda:

{question}

Ecco i post:

{posts_text}

Fornisci una risposta dettagliata e ben argomentata, citando i post rilevanti."""
        else:
            prompt = f"""Fornisci un sommario esecutivo di questi post salvati da LinkedIn.

Include:
- Panoramica generale
- Top 3 insights più importanti
- Azioni consigliate
- Risorse da non perdere

Ecco i post:

{posts_text}"""
        
        print("💡 Generating insights...")
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=3000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return message.content[0].text
    
    def save_analysis(self, analysis: str, filename: str):
        """Save analysis to file"""
        output_path = f'/mnt/user-data/outputs/{filename}'
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(analysis)
        print(f"💾 Analysis saved to {output_path}")
        return output_path


def main():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║        LinkedIn Posts AI Analyzer                          ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize analyzer
    api_key = os.getenv('ANTHROPIC_API_KEY') or input("Anthropic API Key: ").strip()
    analyzer = LinkedInPostsAnalyzer(api_key=api_key)
    
    # Load posts
    json_file = input("Path to JSON file (default: linkedin_saved_posts.json): ").strip()
    if not json_file:
        json_file = "linkedin_saved_posts.json"
    
    print(f"\n📂 Loading posts from {json_file}...")
    posts_data = analyzer.load_posts(json_file)
    print(f"✅ Loaded {len(posts_data.get('posts', []))} posts\n")
    
    # Interactive menu
    while True:
        print("\n" + "="*60)
        print("What would you like to do?")
        print("="*60)
        print("1. Analyze trends and main topics")
        print("2. Categorize posts by theme")
        print("3. Create learning path")
        print("4. Get summary and key insights")
        print("5. Ask a specific question")
        print("6. Exit")
        print("="*60)
        
        choice = input("\nChoice (1-6): ").strip()
        
        if choice == '1':
            analysis = analyzer.analyze_trends(posts_data)
            print("\n" + "="*60)
            print("TREND ANALYSIS")
            print("="*60)
            print(analysis)
            
            save = input("\nSave to file? (y/n): ").strip().lower()
            if save == 'y':
                analyzer.save_analysis(analysis, 'linkedin_trends_analysis.md')
        
        elif choice == '2':
            analysis = analyzer.categorize_posts(posts_data)
            print("\n" + "="*60)
            print("POST CATEGORIZATION")
            print("="*60)
            print(analysis)
            
            save = input("\nSave to file? (y/n): ").strip().lower()
            if save == 'y':
                analyzer.save_analysis(analysis, 'linkedin_categories.md')
        
        elif choice == '3':
            focus = input("Focus area (press Enter for general): ").strip()
            analysis = analyzer.extract_learning_path(posts_data, focus if focus else None)
            print("\n" + "="*60)
            print("LEARNING PATH")
            print("="*60)
            print(analysis)
            
            save = input("\nSave to file? (y/n): ").strip().lower()
            if save == 'y':
                analyzer.save_analysis(analysis, 'linkedin_learning_path.md')
        
        elif choice == '4':
            analysis = analyzer.summarize_key_insights(posts_data)
            print("\n" + "="*60)
            print("KEY INSIGHTS")
            print("="*60)
            print(analysis)
            
            save = input("\nSave to file? (y/n): ").strip().lower()
            if save == 'y':
                analyzer.save_analysis(analysis, 'linkedin_insights.md')
        
        elif choice == '5':
            question = input("\nYour question: ").strip()
            analysis = analyzer.summarize_key_insights(posts_data, question)
            print("\n" + "="*60)
            print("ANSWER")
            print("="*60)
            print(analysis)
            
            save = input("\nSave to file? (y/n): ").strip().lower()
            if save == 'y':
                filename = input("Filename (without extension): ").strip()
                analyzer.save_analysis(analysis, f'{filename}.md')
        
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice")


if __name__ == "__main__":
    main()
