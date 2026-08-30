# Automated Copywriting & Tone Transformer

Generative AI — Project 2 | DecodeLabs Industrial Training Kit | Batch 2026

A CLI tool that generates platform-tailored marketing copy from a raw product description using an LLM, with structured (Pydantic-validated) JSON output.

## Features
- Dynamic prompt templating (product name, description, platform, tone)
- Platform-specific rules (LinkedIn, Instagram, Email, Twitter)
- Tunable inference parameters (`temperature`, `top_p`)
- Structured, validated output (headline, body, hashtags, call-to-action)

## Setup

```bash
pip install openai pydantic
```

Get a free API key from [Groq Cloud](https://console.groq.com/keys), then set it:

```bash
# Windows (PowerShell)
$env:GROQ_API_KEY="your-key-here"

# Windows (cmd)
set GROQ_API_KEY=your-key-here

# Mac/Linux
export GROQ_API_KEY="your-key-here"
```

## Usage

```bash
python generate.py \
  --product "EcoBottle" \
  --description "A reusable water bottle that keeps drinks cold for 24 hours." \
  --platform instagram \
  --tone witty
```

### Optional flags
| Flag | Default | Description |
|---|---|---|
| `--temperature` | 0.7 | Creativity (0.0 = deterministic, 1.0 = highly varied) |
| `--top-p` | 0.9 | Nucleus sampling cutoff |

### Supported platforms
`linkedin`, `instagram`, `email`, `twitter`

## Example Output

```
=== GENERATED COPY ===
Headline: Chill Like a Boss with EcoBottle

Body: Tired of your drinks turning into lukewarm puddles? Meet EcoBottle —
the eco-friendly, 24-hour chill champ...

Hashtags: #EcoBottle #StayCool #ZeroWaste #HydrationHero #EcoFriendly

CTA: Grab yours now & keep your drinks icy for 24hrs!
```

## Project Report

See `Project2_Report.docx` for the full write-up covering architecture, experimentation, and lessons learned.
