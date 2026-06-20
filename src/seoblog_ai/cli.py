"""Command-line interface for SEOBlog AI."""

import sys
import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

from .config import Config, BUILTIN_PROGRAMS
from .generator import BlogGenerator, BLOG_TEMPLATES
from .seo import SEOAnalyzer, generate_meta_description
from .affiliate import AffiliateLinker

console = Console()


@click.group()
@click.version_option(version="1.0.0", prog_name="seoblog-ai")
def main():
    """🚀 SEOBlog AI - Generate SEO-optimized affiliate blog posts with AI.

    Create high-quality, SEO-friendly blog content with smart affiliate
    link insertion in minutes. Supports product reviews, comparisons,
    how-to guides, and listicles.

    Get started:
      1. seoblog setup        # Configure your API key
      2. seoblog generate     # Create your first post
    """
    pass


@main.command()
def setup():
    """Interactive setup wizard."""
    console.print(Panel.fit(
        "[bold green]🛠️  SEOBlog AI - Setup Wizard[/bold green]\n"
        "Let's configure your environment.",
        border_style="green"
    ))

    config = Config.load()

    api_key = click.prompt("OpenAI API Key (or DeepSeek compatible)", 
                           default=config.openai_api_key or "", 
                           show_default=False)
    base_url = click.prompt("API Base URL (leave empty for OpenAI default)",
                            default=config.openai_base_url or "",
                            show_default=False)
    model = click.prompt("Model name", default=config.openai_model)
    affiliate_id = click.prompt("Your default affiliate ID", 
                                default=config.affiliate_id or "",
                                show_default=False)

    config.openai_api_key = api_key
    config.openai_base_url = base_url
    config.openai_model = model
    config.affiliate_id = affiliate_id

    config.save()
    console.print("\n[bold green]✅ Configuration saved![/bold green]")
    console.print(f"   Config file: {Config.CONFIG_FILE}")


@main.command()
def programs():
    """List available affiliate programs."""
    config = Config.load()

    table = Table(title="📋 Available Affiliate Programs")
    table.add_column("Key", style="cyan")
    table.add_column("Program", style="green")
    table.add_column("Commission", style="yellow")
    table.add_column("Cookie (days)", style="magenta")
    table.add_column("Category", style="blue")

    for key, prog in sorted(config.affiliate_programs.items()):
        table.add_row(
            key,
            prog.name,
            prog.commission_rate,
            str(prog.cookie_days),
            prog.category,
        )

    console.print(table)
    console.print(f"\n[dim]Your affiliate ID: {config.affiliate_id or 'Not set'}[/dim]")


@main.command()
@click.option("--topic", "-t", required=True, help="Blog post topic")
@click.option("--template", "-m", default="review",
              type=click.Choice(list(BLOG_TEMPLATES.keys())),
              help="Content template to use")
@click.option("--audience", "-a", default="beginners",
              help="Target audience")
@click.option("--tone", default="conversational and helpful",
              help="Writing tone")
@click.option("--length", "-l", default=1500, type=int,
              help="Target word count")
@click.option("--key-points", "-k", default="",
              help="Specific points to cover (comma-separated)")
@click.option("--products", "-p", default="",
              help="Products to feature (comma-separated)")
@click.option("--count", "-n", default=5, type=int,
              help="Number of items (for listicle)")
@click.option("--skill-level", default="beginner",
              help="Reader skill level (for guides)")
@click.option("--affiliate", default="",
              help="Affiliate program to target")
@click.option("--output", "-o", default="",
              help="Output directory")
@click.option("--analyze/--no-analyze", default=True,
              help="Run SEO analysis after generation")
def generate(topic, template, audience, tone, length, key_points, products,
             count, skill_level, affiliate, output, analyze):
    """Generate a blog post."""
    config = Config.load()

    if not config.openai_api_key:
        console.print("[red]❌ No API key configured. Run 'seoblog setup' first.[/red]")
        sys.exit(1)

    console.print(f"[bold]🎯 Generating {template} post:[/bold] {topic}")

    gen = BlogGenerator(config)

    try:
        content = gen.generate(
            topic=topic,
            template=template,
            audience=audience,
            tone=tone,
            key_points=key_points,
            products=products,
            count=count,
            length=length,
            skill_level=skill_level,
            affiliate_program=affiliate,
        )
    except Exception as e:
        console.print(f"[red]❌ Generation failed: {e}[/red]")
        sys.exit(1)

    # Save
    out_dir = output or config.output_dir
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    filename = topic.lower().replace(" ", "-").replace(":", "")[:50] + ".md"
    filepath = Path(out_dir) / filename

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    console.print(f"\n[green]✅ Post saved:[/green] {filepath}")
    console.print(f"   Words: {len(content.split())}")

    if analyze:
        console.print("\n[bold]📊 SEO Analysis:[/bold]")
        analysis = SEOAnalyzer.full_analysis(content, primary_keyword=topic)
        
        console.print(f"   SEO Score: [bold]{analysis['overall_seo_score']}/100[/bold]")
        console.print(f"   Readability: {analysis['readability']['level']}")
        console.print(f"   Headings: H1={analysis['heading_structure']['h1_count']}, "
                      f"H2={analysis['heading_structure']['h2_count']}, "
                      f"H3={analysis['heading_structure']['h3_count']}")
        console.print(f"   Avg sentence: {analysis['readability']['words_per_sentence']} words")

        if analysis["issues"]:
            console.print("\n  [yellow]Issues:[/yellow]")
            for issue in analysis["issues"]:
                console.print(f"    {issue}")

        if analysis["top_keywords"]:
            kws = ", ".join(f"{w}({c})" for w, c in analysis["top_keywords"])
            console.print(f"\n  [dim]Top keywords: {kws}[/dim]")


@main.command()
@click.option("--file", "-f", required=True, help="Markdown file to analyze")
def analyze(file):
    """Analyze an existing post for SEO."""
    config = Config.load()

    path = Path(file)
    if not path.exists():
        console.print(f"[red]❌ File not found: {file}[/red]")
        sys.exit(1)

    content = path.read_text(encoding="utf-8")

    console.print(f"[bold]📊 Analyzing:[/bold] {path.name}")

    analysis = SEOAnalyzer.full_analysis(content)

    # Overall score
    score_color = "green" if analysis['overall_seo_score'] >= 70 else "yellow" if analysis['overall_seo_score'] >= 50 else "red"
    console.print(f"\n  Overall SEO Score: [{score_color}]{analysis['overall_seo_score']}/100[/{score_color}]")
    console.print(f"  Word count: {analysis['word_count']}")
    console.print(f"  Readability: {analysis['readability']['level']} (score: {analysis['readability']['score']})")
    console.print(f"  Avg sentence length: {analysis['readability']['words_per_sentence']} words")
    console.print(f"  Headings: H1={analysis['heading_structure']['h1_count']}, "
                  f"H2={analysis['heading_structure']['h2_count']}, "
                  f"H3={analysis['heading_structure']['h3_count']}")

    # Keyword density
    if analysis.get("keyword_density"):
        kd = analysis["keyword_density"]
        console.print(f"\n  Keyword: '{kd['keyword']}'")
        console.print(f"  Density: {kd['density']}% - {kd['status']}")

    # Top keywords
    if analysis["top_keywords"]:
        console.print("\n  [bold]Top Keywords:[/bold]")
        for kw, count in analysis["top_keywords"]:
            console.print(f"    {kw}: {count}")

    # Issues
    if analysis["issues"]:
        console.print("\n  [bold yellow]Issues Found:[/bold yellow]")
        for issue in analysis["issues"]:
            console.print(f"    {issue}")

    # Affiliate opportunities
    linker = AffiliateLinker(config)
    opportunities = linker.find_link_opportunities(content)
    if opportunities:
        console.print(f"\n  [bold cyan]Affiliate Placeholders:[/bold cyan] {len(opportunities)}")
        for opp in opportunities[:5]:
            status = "✅" if opp["has_program"] else "⚠️"
            console.print(f"    {status} {opp['name']} -> {opp['program'] or 'No program found'}")


@main.command()
@click.option("--file", "-f", required=True, help="Markdown file to process")
@click.option("--output", "-o", help="Output file (default: overwrite)")
def linkify(file, output):
    """Replace affiliate placeholders with real links."""
    config = Config.load()

    path = Path(file)
    if not path.exists():
        console.print(f"[red]❌ File not found: {file}[/red]")
        sys.exit(1)

    content = path.read_text(encoding="utf-8")
    linker = AffiliateLinker(config)

    # Show opportunities first
    opps = linker.find_link_opportunities(content)
    if not opps:
        console.print("[yellow]No affiliate placeholders found in content.[/yellow]")
        return

    console.print(f"[bold]Found {len(opps)} affiliate placeholders:[/bold]")
    for opp in opps:
        status = "✅" if opp["has_program"] else "⚠️ No program"
        console.print(f"  {status} - {opp['name']}")

    # Process
    processed = linker.process_content(content)

    out_path = Path(output) if output else path
    out_path.write_text(processed, encoding="utf-8")
    console.print(f"\n[green]✅ Affiliate links inserted → {out_path}[/green]")


@main.command()
@click.option("--topics", "-t", required=True,
              help="File with one topic per line, or comma-separated list")
@click.option("--template", "-m", default="review",
              type=click.Choice(list(BLOG_TEMPLATES.keys())))
@click.option("--output", "-o", default="./output",
              help="Output directory")
@click.option("--length", "-l", default=1500, type=int)
def batch(topics, template, output, length):
    """Generate multiple blog posts at once."""
    config = Config.load()

    if not config.openai_api_key:
        console.print("[red]❌ No API key configured. Run 'seoblog setup' first.[/red]")
        sys.exit(1)

    # Parse topics
    topics_path = Path(topics)
    if topics_path.exists():
        topic_list = [t.strip() for t in topics_path.read_text().split('\n') if t.strip()]
    else:
        topic_list = [t.strip() for t in topics.split(',') if t.strip()]

    if not topic_list:
        console.print("[red]No topics found.[/red]")
        sys.exit(1)

    console.print(f"[bold]🚀 Generating {len(topic_list)} posts...[/bold]")

    gen = BlogGenerator(config)
    results = gen.generate_batch(
        topics=topic_list,
        template=template,
        output_dir=output,
        length=length,
    )

    console.print(f"\n[bold green]✅ Done! Generated {len(results)} posts in {output}[/bold green]")


if __name__ == "__main__":
    main()
