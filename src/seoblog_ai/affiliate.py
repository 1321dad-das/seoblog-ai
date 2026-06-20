"""Affiliate link management and insertion."""

import re
from typing import List, Dict, Optional
from .config import Config, AffiliateProgram


class AffiliateLinker:
    """Manages affiliate link insertion into blog content."""

    PLACEHOLDER_PATTERN = re.compile(r'\[AFFILIATE_LINK:(.*?)\]')

    def __init__(self, config: Config):
        self.config = config
        self.affiliate_id = config.affiliate_id

    def get_program(self, name: str) -> Optional[AffiliateProgram]:
        """Find an affiliate program by name or partial match."""
        name_lower = name.lower()

        # Exact match
        if name_lower in self.config.affiliate_programs:
            return self.config.affiliate_programs[name_lower]

        # Partial match
        for key, prog in self.config.affiliate_programs.items():
            if key in name_lower or name_lower in key:
                return prog
            if prog.name.lower() in name_lower or name_lower in prog.name.lower():
                return prog

        return None

    def generate_link(self, program_name: str, product_id: str = "") -> str:
        """Generate an affiliate link for a program."""
        prog = self.get_program(program_name)
        if not prog:
            return f"[No affiliate program found for: {program_name}]"

        template = prog.default_link_template
        link = template.format(
            base_url=prog.base_url,
            affiliate_id=self.affiliate_id or "YOUR_AFFILIATE_ID",
            product_id=product_id or "PRODUCT_ID",
            merchant_id="MERCHANT_ID",
        )
        return link

    def process_content(self, content: str, link_map: Dict[str, str] = None) -> str:
        """Replace all [AFFILIATE_LINK:name] placeholders with actual links."""
        link_map = link_map or {}

        def replacer(match):
            name = match.group(1).strip()
            if name in link_map:
                return link_map[name]

            prog = self.get_program(name)
            if prog:
                link = self.generate_link(name)
                return f"[{prog.name}]({link}) (Affiliate Link)"
            return f"*{name}* (affiliate link pending)"

        return self.PLACEHOLDER_PATTERN.sub(replacer, content)

    def find_link_opportunities(self, content: str) -> List[Dict]:
        """Find all affiliate link placeholders in content."""
        matches = self.PLACEHOLDER_PATTERN.finditer(content)
        opportunities = []
        for m in matches:
            name = m.group(1).strip()
            prog = self.get_program(name)
            opportunities.append({
                "name": name,
                "position": m.start(),
                "has_program": prog is not None,
                "program": prog.name if prog else None,
                "commission": prog.commission_rate if prog else "Unknown",
            })
        return opportunities

    def suggest_links(self, content: str, keywords: List[str]) -> List[Dict]:
        """Suggest affiliate opportunities based on content analysis."""
        suggestions = []
        content_lower = content.lower()

        for key, prog in self.config.affiliate_programs.items():
            # Check if content mentions this program's category
            if prog.category in content_lower or key in content_lower:
                suggestions.append({
                    "program": prog.name,
                    "key": key,
                    "category": prog.category,
                    "commission": prog.commission_rate,
                    "cookie_days": prog.cookie_days,
                    "relevance": "Direct mention" if key in content_lower else "Category match",
                })
                continue

            # Check keyword overlap
            for kw in keywords:
                if kw[0] in key or key in kw[0]:
                    suggestions.append({
                        "program": prog.name,
                        "key": key,
                        "category": prog.category,
                        "commission": prog.commission_rate,
                        "cookie_days": prog.cookie_days,
                        "relevance": f"Keyword match: {kw[0]}",
                    })
                    break

        # Sort by commission rate (rough)
        def sort_key(s):
            rate = s["commission"]
            try:
                return int(re.findall(r'\d+', rate)[0])
            except:
                return 0
        suggestions.sort(key=sort_key, reverse=True)

        return suggestions[:5]
