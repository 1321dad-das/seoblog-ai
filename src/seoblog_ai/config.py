"""Configuration management for SEOBlog AI."""

import os
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

CONFIG_DIR = Path.home() / ".seoblog-ai"
CONFIG_FILE = CONFIG_DIR / "config.yaml"


@dataclass
class AffiliateProgram:
    """An affiliate program configuration."""
    name: str
    base_url: str
    default_link_template: str
    commission_rate: str = ""
    cookie_days: int = 30
    category: str = "general"


# Built-in affiliate programs
BUILTIN_PROGRAMS = {
    "amazon": AffiliateProgram(
        name="Amazon Associates",
        base_url="https://amazon.com",
        default_link_template="{base_url}/dp/{product_id}?tag={affiliate_id}",
        commission_rate="1-10%",
        cookie_days=1,
        category="general",
    ),
    "clickbank": AffiliateProgram(
        name="ClickBank",
        base_url="https://clickbank.com",
        default_link_template="{affiliate_id}.{product_id}.hop.clickbank.net",
        commission_rate="Up to 75%",
        cookie_days=60,
        category="digital",
    ),
    "shareasale": AffiliateProgram(
        name="ShareASale",
        base_url="https://shareasale.com",
        default_link_template="{base_url}/r.cfm?b={product_id}&u={affiliate_id}&m={merchant_id}",
        commission_rate="Varies",
        cookie_days=30,
        category="general",
    ),
    "semrush": AffiliateProgram(
        name="SEMrush",
        base_url="https://semrush.com",
        default_link_template="https://semrush.sjv.io/c/{affiliate_id}/{product_id}",
        commission_rate="40% recurring",
        cookie_days=120,
        category="saas",
    ),
    "ahrefs": AffiliateProgram(
        name="Ahrefs",
        base_url="https://ahrefs.com",
        default_link_template="https://ahrefs.com/#aff={affiliate_id}",
        commission_rate="30% recurring",
        cookie_days=60,
        category="saas",
    ),
    "shopify": AffiliateProgram(
        name="Shopify",
        base_url="https://shopify.com",
        default_link_template="https://shopify.pxf.io/c/{affiliate_id}/{product_id}",
        commission_rate="Up to $150 per referral",
        cookie_days=30,
        category="saas",
    ),
    "hostinger": AffiliateProgram(
        name="Hostinger",
        base_url="https://hostinger.com",
        default_link_template="https://hostinger.com?REFERRALCODE={affiliate_id}",
        commission_rate="Up to 60%",
        cookie_days=30,
        category="hosting",
    ),
    "bluehost": AffiliateProgram(
        name="Bluehost",
        base_url="https://bluehost.com",
        default_link_template="https://bluehost.com/track/{affiliate_id}",
        commission_rate="$65+ per signup",
        cookie_days=90,
        category="hosting",
    ),
    "notion": AffiliateProgram(
        name="Notion",
        base_url="https://notion.so",
        default_link_template="https://affiliate.notion.so/{affiliate_id}",
        commission_rate="50% for 12 months",
        cookie_days=30,
        category="saas",
    ),
    "alibaba": AffiliateProgram(
        name="阿里妈妈/淘宝联盟",
        base_url="https://alimama.com",
        default_link_template="{product_link}?aff_id={affiliate_id}",
        commission_rate="1-50%",
        cookie_days=15,
        category="ecommerce",
    ),
}


@dataclass
class Config:
    """Main configuration."""
    openai_api_key: str = ""
    openai_base_url: str = ""
    openai_model: str = "gpt-4o-mini"
    affiliate_id: str = ""
    affiliate_programs: dict = field(default_factory=dict)
    default_language: str = "en"
    output_dir: str = "./output"
    max_tokens_per_post: int = 3000
    temperature: float = 0.7

    @classmethod
    def load(cls) -> "Config":
        """Load config from file or create default."""
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
        else:
            data = {}

        config = cls(
            openai_api_key=data.get("openai_api_key", os.getenv("OPENAI_API_KEY", "")),
            openai_base_url=data.get("openai_base_url", os.getenv("OPENAI_BASE_URL", "")),
            openai_model=data.get("openai_model", "gpt-4o-mini"),
            affiliate_id=data.get("affiliate_id", ""),
            default_language=data.get("default_language", "en"),
            output_dir=data.get("output_dir", "./output"),
            max_tokens_per_post=data.get("max_tokens_per_post", 3000),
            temperature=data.get("temperature", 0.7),
        )

        # Load custom affiliate programs
        custom_programs = data.get("affiliate_programs", {})
        config.affiliate_programs = {**BUILTIN_PROGRAMS, **custom_programs}

        return config

    def save(self):
        """Save config to file."""
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            "openai_api_key": self.openai_api_key,
            "openai_base_url": self.openai_base_url,
            "openai_model": self.openai_model,
            "affiliate_id": self.affiliate_id,
            "affiliate_programs": self.affiliate_programs,
            "default_language": self.default_language,
            "output_dir": self.output_dir,
            "max_tokens_per_post": self.max_tokens_per_post,
            "temperature": self.temperature,
        }
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
