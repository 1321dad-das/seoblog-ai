# 🚀 SEOBlog AI

**AI-powered SEO blog generator for affiliate marketing.**  
Create SEO-optimized blog posts with smart affiliate link insertion in minutes.

> 💰 Built for affiliate marketers who want to scale content creation without hiring writers.

## Features

- 🤖 **AI-Powered Generation** — Uses GPT-4/DeepSeek/any OpenAI-compatible API
- 📝 **4 Content Templates** — Reviews, Comparisons, How-to Guides, Listicles
- 🔗 **Smart Affiliate Links** — 10+ built-in programs (Amazon, ClickBank, SEMrush, Shopify...)
- 📊 **Built-in SEO Analysis** — Scores your content, checks headings, keywords, readability
- 🇨🇳 **China-friendly** — Works with DeepSeek API, 阿里妈妈/淘宝联盟
- 📦 **Batch Mode** — Generate 10, 50, 100+ posts at once
- 🎨 **Beautiful CLI** — Rich formatting with progress indicators

## Quick Start

```bash
# Install
pip install seoblog-ai

# Setup (one time)
seoblog setup

# Generate your first post
seoblog generate --topic "Best Python IDE for Beginners 2025" --template review

# Generate a comparison
seoblog generate --topic "VS Code vs PyCharm" --template comparison --products "VS Code,PyCharm"

# Batch generate from a topic list
seoblog batch --topics topics.txt --template review --output ./blog-posts/
```

## Templates

| Template | Best For | Example |
|----------|----------|---------|
| `review` | Product reviews | "Semrush Review 2025" |
| `comparison` | Product comparisons | "Ahrefs vs Semrush" |
| `guide` | How-to tutorials | "How to Start a Blog" |
| `listicle` | Top-N lists | "10 Best Web Hosting Services" |

## Built-in Affiliate Programs

Amazon Associates · ClickBank · ShareASale · SEMrush · Ahrefs · Shopify · Hostinger · Bluehost · Notion · 阿里妈妈/淘宝联盟

Add your own in `~/.seoblog-ai/config.yaml`.

## Requirements

- Python 3.9+
- OpenAI API key (or DeepSeek, or any compatible API)

## Pricing

**$29** — Lifetime license with 1 year of updates.

## Documentation

Full docs: [docs.seoblog.ai](https://docs.seoblog.ai)

## License

MIT License — see [LICENSE](LICENSE)
