"""Core content generation engine."""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from openai import OpenAI

from .config import Config


BLOG_TEMPLATES = {
    "review": {
        "name": "Product Review",
        "structure": [
            "Introduction & hook",
            "Product overview & key features",
            "In-depth feature breakdown",
            "Pros and cons",
            "Comparison with alternatives",
            "Who is this for?",
            "Final verdict & affiliate CTA",
        ],
        "prompt": """Write a comprehensive, honest product review blog post about {topic}.

Target audience: {audience}
Tone: {tone}
Key points to cover: {key_points}
Affiliate program to promote: {affiliate_program}

Structure the post as follows:
1. Engaging introduction that hooks the reader
2. Detailed product overview
3. Key features explained in depth
4. Honest pros and cons
5. Comparison with 1-2 alternatives
6. Who should buy this
7. Clear call-to-action with affiliate link placement [AFFILIATE_LINK:{product_name}]

SEO requirements:
- Use the primary keyword in H1, first paragraph, and at least 2 H2s
- Include LSI keywords naturally
- Meta description at the top (wrapped in <!-- meta: ... -->)
- Target length: {length} words
- Readability: Grade 8-10 level

IMPORTANT:
- Mark affiliate link placements with [AFFILIATE_LINK:description]
- Be genuinely helpful, not salesy
- Use real technical details and specifications
- Include practical examples and use cases""",
    },
    "comparison": {
        "name": "Product Comparison",
        "structure": [
            "Introduction: why compare these",
            "Quick overview table",
            "Detailed comparison by feature",
            "Pricing comparison",
            "Use case scenarios",
            "Winner per category",
            "Final recommendation + affiliate links",
        ],
        "prompt": """Write an in-depth comparison blog post: {topic}.

Products to compare: {products}
Target audience: {audience}
Tone: {tone}

Structure:
1. Introduction explaining why this comparison matters
2. Quick comparison table (markdown)
3. Detailed feature-by-feature comparison
4. Pricing breakdown
5. Best use cases for each product
6. Category winners (best for X, best for Y)
7. Final recommendation with affiliate links for BOTH products

SEO requirements:
- Use "vs" and "comparison" keywords naturally
- Include a comparison table
- Meta description at top
- Target length: {length} words

IMPORTANT:
- Be FAIR to both products
- Add affiliate links as [AFFILIATE_LINK:product_name]
- Include real specs and pricing""",
    },
    "guide": {
        "name": "How-to Guide",
        "structure": [
            "Problem statement",
            "What you'll learn",
            "Step-by-step instructions",
            "Tools/resources needed (affiliate opportunity)",
            "Common mistakes to avoid",
            "Advanced tips",
            "Conclusion + next steps",
        ],
        "prompt": """Write a step-by-step how-to guide: {topic}.

Target audience: {audience}
Skill level: {skill_level}
Tone: {tone}

Structure:
1. Problem statement - what problem does this solve?
2. What you'll learn (bullet list)
3. Prerequisites and tools needed
4. Detailed step-by-step instructions (numbered)
5. Tools and resources used (mark for affiliate: [AFFILIATE_LINK:tool_name])
6. Common mistakes and how to avoid them
7. Advanced tips and tricks
8. Conclusion and next steps

SEO requirements:
- Use "how to" in H1
- Include numbered steps
- Add FAQ section at the end
- Meta description at top
- Target length: {length} words

IMPORTANT:
- Each step should be ACTIONABLE
- Include code examples if relevant
- Mark affiliate opportunities with [AFFILIATE_LINK:description]
- Use real, working instructions""",
    },
    "listicle": {
        "name": "Listicle / Top N",
        "structure": [
            "Introduction with hook",
            "Selection criteria",
            "Each item with description + pros/cons + affiliate link",
            "Comparison table",
            "How to choose",
            "Conclusion",
        ],
        "prompt": """Write a "Top {count}" listicle blog post: {topic}.

Target audience: {audience}
Tone: {tone}
Items to cover: {key_points}

Structure:
1. Engaging introduction with a hook
2. How we selected these (criteria)
3. For each item:
   - Name and brief description
   - Key features
   - Pros and cons
   - Best for who
   - Affiliate link placement [AFFILIATE_LINK:item_name]
4. Quick comparison table
5. How to choose the right one
6. Conclusion

SEO requirements:
- Use "best", "top {count}" in H1
- Include comparison table
- Meta description at top
- Target length: {length} words

IMPORTANT:
- Vary descriptions, avoid repeating format
- Include realistic pricing
- Mark ALL product mentions for affiliate linking""",
    },
}


class BlogGenerator:
    """Generates SEO-optimized blog posts using AI."""

    def __init__(self, config: Config):
        self.config = config
        client_kwargs = {"api_key": config.openai_api_key}
        if config.openai_base_url:
            client_kwargs["base_url"] = config.openai_base_url
        self.client = OpenAI(**client_kwargs)
        self.model = config.openai_model

    def generate(
        self,
        topic: str,
        template: str = "review",
        audience: str = "beginners",
        tone: str = "conversational and helpful",
        key_points: str = "",
        products: str = "",
        count: int = 5,
        length: int = 1500,
        skill_level: str = "beginner",
        affiliate_program: str = "",
    ) -> str:
        """Generate a blog post."""

        if template not in BLOG_TEMPLATES:
            raise ValueError(f"Unknown template: {template}. Available: {list(BLOG_TEMPLATES.keys())}")

        tpl = BLOG_TEMPLATES[template]
        prompt = tpl["prompt"].format(
            topic=topic,
            audience=audience,
            tone=tone,
            key_points=key_points or "Cover the most important aspects",
            products=products or topic,
            count=count,
            length=length,
            skill_level=skill_level,
            affiliate_program=affiliate_program or "Choose the most relevant program",
            product_name=topic.split(":")[0] if ":" in topic else topic,
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert SEO blog writer specializing in affiliate marketing content. "
                    "You write helpful, honest, well-researched content that actually helps readers. "
                    "You naturally incorporate affiliate opportunities without being pushy. "
                    "You understand SEO best practices including keyword placement, meta descriptions, "
                    "heading structure, and readability.",
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=self.config.max_tokens_per_post,
            temperature=self.config.temperature,
        )

        content = response.choices[0].message.content

        # Post-process: add frontmatter
        today = datetime.now().strftime("%Y-%m-%d")
        slug = topic.lower().replace(" ", "-").replace(":", "")[:50]
        frontmatter = f"""---
title: "{topic}"
date: {today}
template: {template}
category: affiliate
slug: {slug}
---

"""
        return frontmatter + content

    def generate_batch(
        self,
        topics: list,
        template: str = "review",
        output_dir: Optional[str] = None,
        **kwargs,
    ) -> list:
        """Generate multiple blog posts."""
        output_dir = output_dir or self.config.output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        results = []
        for i, topic in enumerate(topics, 1):
            print(f"\n[{i}/{len(topics)}] Generating: {topic[:60]}...")
            content = self.generate(topic=topic, template=template, **kwargs)

            filename = topic.lower().replace(" ", "-").replace(":", "")[:50] + ".md"
            filepath = Path(output_dir) / filename
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

            results.append({"topic": topic, "file": str(filepath), "words": len(content.split())})
            print(f"  ✓ Saved to {filepath} ({len(content.split())} words)")

        return results
