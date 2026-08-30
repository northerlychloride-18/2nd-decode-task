"""
Automated Copywriting & Tone Transformer
-----------------------------------------
Takes a product description + variables (name, platform, tone) and asks
Claude to generate platform-tailored marketing copy, returned as clean,
validated structured data (not a messy paragraph you have to parse by hand).

Run it like:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python generate.py --product "EcoBottle" --platform instagram --tone witty \
        --description "A reusable water bottle that keeps drinks cold for 24 hours."
"""

import argparse
import json
import os
import sys

from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError


# ---------------------------------------------------------------------------
# STEP 1: Define the shape of the output we want.
# This is the "Pydantic Model" the slides mention. Instead of hoping the
# model gives us clean text, we DESCRIBE the exact structure we want back,
# then validate whatever comes out against it. If it doesn't match -> error,
# not garbage silently flowing downstream.
# ---------------------------------------------------------------------------
class MarketingCopy(BaseModel):
    headline: str = Field(..., description="A short, punchy headline")
    body: str = Field(..., description="The main marketing copy")
    hashtags: list[str] = Field(default_factory=list, description="Relevant hashtags, empty list if not applicable")
    call_to_action: str = Field(..., description="A short CTA, e.g. 'Shop now'")


# ---------------------------------------------------------------------------
# STEP 2: Platform-specific constraints.
# This is the "Platform-Specific Filtering" idea from the slides — different
# platforms have different rules (character limits, tone norms, etc).
# We keep this as plain data so it's easy to extend later.
# ---------------------------------------------------------------------------
PLATFORM_RULES = {
    "linkedin": "Professional tone, up to 3000 characters, no hashtag spam (max 3 hashtags).",
    "instagram": "Casual, visual, emoji-friendly, up to 2200 characters, use 5-10 relevant hashtags.",
    "email": "Structured with a clear subject-line feel in the headline, no hashtags, persuasive but not pushy.",
    "twitter": "Extremely concise, under 280 characters total for headline+body combined, 1-2 hashtags max.",
}


# ---------------------------------------------------------------------------
# STEP 3: The Master Instruction Template.
# This is the "locked" prompt structure the slides call the gatekeeper.
# The END USER only ever supplies raw facts (product, tone, platform).
# The CODE is what enforces structure, tone rules, and platform constraints
# — the user can't override our instructions, they can only fill in blanks.
# ---------------------------------------------------------------------------
def build_prompt(product_name: str, description: str, platform: str, tone: str) -> str:
    platform_rule = PLATFORM_RULES.get(platform.lower(), "Standard marketing best practices.")

    # This f-string IS the "dynamic string template compilation" the slides
    # keep referring to. Variables get injected into a fixed skeleton.
    return f"""You are a professional marketing copywriter.

Product name: {product_name}
Product description: {description}
Target platform: {platform}
Platform rules: {platform_rule}
Requested tone: {tone}

Write marketing copy for this product tailored to the platform and tone above.
Respond with ONLY a JSON object matching this exact schema, no other text:

{{
  "headline": "string",
  "body": "string",
  "hashtags": ["string", "..."],
  "call_to_action": "string"
}}
"""


# ---------------------------------------------------------------------------
# STEP 4: The actual model call, with temperature/top_p exposed as knobs.
# temperature: 0 = deterministic/safe, 1 = wild/creative variance.
# top_p: nucleus sampling cutoff; lower = more focused vocabulary.
# The slides' "Parameter Tuning Spectrum" slide is exactly this trade-off.
# ---------------------------------------------------------------------------
def generate_copy(
    product_name: str,
    description: str,
    platform: str,
    tone: str,
    temperature: float = 0.7,
    top_p: float = 0.9,
    model: str = "openai/gpt-oss-20b",
) -> MarketingCopy:
    client = OpenAI(
        api_key=os.environ["GROQ_API_KEY"],
        base_url="https://api.groq.com/openai/v1",
    )

    prompt = build_prompt(product_name, description, platform, tone)

    response = client.chat.completions.create(
        model=model,
        max_tokens=800,
        temperature=temperature,
        top_p=top_p,
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = response.choices[0].message.content.strip()

    # The model sometimes wraps JSON in ```json fences even when told not to.
    # Strip those defensively before parsing.
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    try:
        data = json.loads(raw_text)
        return MarketingCopy(**data)
    except (json.JSONDecodeError, ValidationError) as e:
        print("⚠️  Model output didn't match the expected schema.", file=sys.stderr)
        print("Raw output was:\n", raw_text, file=sys.stderr)
        raise e


# ---------------------------------------------------------------------------
# STEP 5: CLI entry point using argparse.
# This is the "Ingestion Layer" from the architecture diagram — capturing
# user-supplied variables from the command line.
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Generate platform-tailored marketing copy from a product description."
    )
    parser.add_argument("--product", required=True, help="Product name")
    parser.add_argument("--description", required=True, help="Raw product description")
    parser.add_argument(
        "--platform",
        required=True,
        choices=list(PLATFORM_RULES.keys()),
        help="Target platform",
    )
    parser.add_argument("--tone", required=True, help="Desired tone, e.g. witty, professional, urgent")
    parser.add_argument("--temperature", type=float, default=0.7, help="Model creativity (0.0-1.0)")
    parser.add_argument("--top-p", type=float, default=0.9, dest="top_p", help="Nucleus sampling cutoff")

    args = parser.parse_args()

    if not os.environ.get("GROQ_API_KEY"):
        print("ERROR: Set the GROQ_API_KEY environment variable first.", file=sys.stderr)
        sys.exit(1)

    result = generate_copy(
        product_name=args.product,
        description=args.description,
        platform=args.platform,
        tone=args.tone,
        temperature=args.temperature,
        top_p=args.top_p,
    )

    print("\n=== GENERATED COPY ===")
    print(f"Headline: {result.headline}")
    print(f"\nBody:\n{result.body}")
    if result.hashtags:
        print(f"\nHashtags: {' '.join(result.hashtags)}")
    print(f"\nCTA: {result.call_to_action}")


if __name__ == "__main__":
    main()
