"""SEO analysis and optimization tools."""

import re
from typing import List, Tuple, Dict
from collections import Counter


class SEOAnalyzer:
    """Analyzes and scores content for SEO."""

    STOP_WORDS = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
        "being", "have", "has", "had", "do", "does", "did", "will", "would",
        "could", "should", "may", "might", "shall", "can", "need", "dare",
        "ought", "used", "it", "its", "this", "that", "these", "those",
    }

    @staticmethod
    def extract_keywords(text: str, top_n: int = 10) -> List[Tuple[str, int]]:
        """Extract top keywords from text."""
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        filtered = [w for w in words if w not in SEOAnalyzer.STOP_WORDS]
        return Counter(filtered).most_common(top_n)

    @staticmethod
    def check_heading_structure(content: str) -> Dict:
        """Analyze heading structure."""
        h1s = re.findall(r'^# [^#].*$', content, re.MULTILINE)
        h2s = re.findall(r'^## [^#].*$', content, re.MULTILINE)
        h3s = re.findall(r'^### [^#].*$', content, re.MULTILINE)

        issues = []
        if len(h1s) == 0:
            issues.append("❌ No H1 heading found")
        elif len(h1s) > 1:
            issues.append(f"⚠️ Multiple H1s ({len(h1s)}): use only one")
        if len(h2s) == 0:
            issues.append("⚠️ No H2 headings found")
        if len(h2s) < 2:
            issues.append("💡 Consider adding more H2 sections")

        return {
            "h1_count": len(h1s),
            "h2_count": len(h2s),
            "h3_count": len(h3s),
            "issues": issues,
            "score": min(100, 50 + len(h2s) * 10),
        }

    @staticmethod
    def keyword_density(content: str, keyword: str) -> Dict:
        """Calculate keyword density."""
        words = content.lower().split()
        total = len(words)
        kw_count = content.lower().count(keyword.lower())
        density = (kw_count / total * 100) if total > 0 else 0

        status = (
            "✅ Optimal" if 0.5 <= density <= 2.5
            else "⚠️ Low" if density < 0.5
            else "⚠️ High (possible stuffing)"
        )

        return {
            "keyword": keyword,
            "count": kw_count,
            "total_words": total,
            "density": round(density, 2),
            "status": status,
        }

    @staticmethod
    def readability_score(text: str) -> Dict:
        """Calculate Flesch-Kincaid readability."""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 0]

        words = text.split()
        if not sentences or not words:
            return {"score": 0, "level": "Unknown"}

        total_words = len(words)
        total_sentences = len(sentences)
        total_syllables = sum(SEOAnalyzer._count_syllables(w) for w in words)

        if total_sentences == 0:
            return {"score": 0, "level": "Unknown"}

        score = 206.835 - 1.015 * (total_words / total_sentences) - 84.6 * (total_syllables / total_words)
        score = max(0, min(100, score))

        if score >= 90:
            level = "5th grade (Very easy)"
        elif score >= 80:
            level = "6th grade (Easy)"
        elif score >= 70:
            level = "7th grade (Fairly easy)"
        elif score >= 60:
            level = "8-9th grade (Standard)"
        elif score >= 50:
            level = "10-12th grade (Fairly difficult)"
        elif score >= 30:
            level = "College (Difficult)"
        else:
            level = "College graduate (Very difficult)"

        return {
            "score": round(score, 1),
            "level": level,
            "sentences": total_sentences,
            "words": total_words,
            "words_per_sentence": round(total_words / total_sentences, 1),
        }

    @staticmethod
    def _count_syllables(word: str) -> int:
        """Rough syllable counter."""
        word = word.lower().strip(".:;?!")
        if len(word) <= 3:
            return 1
        count = len(re.findall(r'[aeiouy]+', word))
        if word.endswith('e') and count > 1:
            count -= 1
        return max(1, count)

    @staticmethod
    def full_analysis(content: str, primary_keyword: str = "") -> Dict:
        """Run comprehensive SEO analysis."""
        heading = SEOAnalyzer.check_heading_structure(content)
        keywords = SEOAnalyzer.extract_keywords(content)
        readability = SEOAnalyzer.readability_score(content)
        word_count = len(content.split())

        kw_analysis = None
        if primary_keyword:
            kw_analysis = SEOAnalyzer.keyword_density(content, primary_keyword)

        issues = list(heading.get("issues", []))
        if word_count < 500:
            issues.append("⚠️ Post is short (< 500 words). Aim for 1000+")
        if readability["score"] < 30:
            issues.append("⚠️ Readability is very difficult. Simplify sentences.")
        if readability["score"] > 90:
            issues.append("💡 Content may be too simple for topic authority.")

        overall_score = min(100, 
            heading.get("score", 0) * 0.3 +
            min(100, word_count / 10) * 0.3 +
            readability["score"] * 0.4
        )

        return {
            "word_count": word_count,
            "primary_keyword": primary_keyword,
            "keyword_density": kw_analysis,
            "heading_structure": heading,
            "top_keywords": keywords[:5],
            "readability": readability,
            "issues": issues,
            "overall_seo_score": round(overall_score, 1),
        }


def generate_meta_description(content: str, max_chars: int = 160) -> str:
    """Generate a meta description from content."""
    # Get first meaningful paragraph
    paragraphs = [p.strip() for p in content.split('\n\n') if len(p.strip()) > 50]
    if paragraphs:
        desc = paragraphs[0]
        if len(desc) > max_chars:
            desc = desc[:max_chars-3].rsplit(' ', 1)[0] + '...'
        return desc
    return content[:max_chars]
