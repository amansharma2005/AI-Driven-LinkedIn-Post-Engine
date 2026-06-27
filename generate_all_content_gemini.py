# © Aman Sharma
import json
import urllib.request
import ssl
import sys
import os
import datetime
import time
import traceback

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Read OpenRouter API key from .env
openrouter_key = None
with open("./.env") as f:
    for line in f:
        if line.startswith("OPENROUTER_API_KEY="):
            openrouter_key = line.strip().split("=", 1)[1]
            break

if not openrouter_key:
    print("Error: OPENROUTER_API_KEY not found in .env")
    exit(1)

# API Endpoint URL for OpenRouter
url = "https://openrouter.ai/api/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {openrouter_key}",
    "Content-Type": "application/json"
}

def call_gemini(system_prompt, prompt, max_tokens=4000):
    # Rename to call_gemini to avoid altering downstream calls, but route to OpenRouter
    payload = {
        "model": "google/gemini-2.5-flash",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 4000
    }
    
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )
    
    # Retry logic for rate limits (429)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, context=ctx) as res:
                resp = json.loads(res.read().decode("utf-8"))
                if resp and "choices" in resp and len(resp["choices"]) > 0:
                    text = resp["choices"][0]["message"]["content"]
                    return text
                else:
                    print(f"OpenRouter returned unexpected response format: {resp}")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print(f"Rate limited (429) on OpenRouter. Retrying in {10 * (attempt + 1)}s...")
                time.sleep(10 * (attempt + 1))
            else:
                print(f"HTTP Error calling OpenRouter: {e.code} - {e.reason}")
                try:
                    print("Error body:", e.read().decode("utf-8"))
                except:
                    pass
                break
        except Exception as e:
            traceback.print_exc()
            print(f"Error calling OpenRouter: {e}")
            break
        time.sleep(2)
    return None

# Load context data for references
reddit_posts = []
if os.path.exists("./reddit_data.json"):
    with open("./reddit_data.json") as f:
        reddit_posts = json.load(f)[:15]

ai_news = []
if os.path.exists("./ai_news_data.json"):
    with open("./ai_news_data.json") as f:
        ai_news = json.load(f)[:12]

# Shared writing instructions based on content-doctrine.md and voice-profile.md
writing_rules = """
WRITING RULES:
1. Third-person observer voice, no "I" or "my" or "we" statements. (Except in CTAs: "follow me for daily AI breakdowns", "follow me for more").
2. Exciting but grounded tone. Excitement should feel earned. Use sentence fragments, casual contractions, or conversational pivots.
3. Tailored for AI developers and data scientists. Do NOT shy away from technical terms (e.g., LLMs, parameters, tokens, inference, fine-tuning, RAG, quantization, embeddings, vector databases, weights, latency, evaluation, agents). Use them naturally to speak to a technical developer audience.
4. No em-dashes anywhere. Use normal commas, semicolons, or periods instead.
5. Do NOT include any headline, title, or header for the posts (like 'Headline: ...' or bold title lines). Start the content of the post directly with its first sentence/hook.
6. Post structure: Hook (1-2 lines) -> Pain point -> Actionable value -> Dream picture -> Engagement question -> CTA.
7. Banned words (NEVER USE ANY): delve, underscore, vibrant, tapestry, interplay, intricate, garner, pivotal, showcase, foster, align with, landscape, key (as adjective), leverages, encompasses, facilitates, utilized, commenced, subsequent to, prior to, in order to, stands as, serves as, is a testament to, plays a vital role, plays a significant role, plays a crucial role, enduring legacy, lasting impact, indelible mark, it's important to note, it's worth noting, no discussion would be complete without, moreover, furthermore, in addition, setting the stage for, marking a shift, evolving landscape, reflects broader trends, game-changer, supercharge, real results, real strategy, real conversations, disruptive, hustle, grind, crush it, synergy, paradigm shift, thought leader, go viral, revolutionary, groundbreaking, unprecedented, cutting-edge, state-of-the-art, next-generation, empower, unlock, journey, ecosystem, world-class, comprehensive, curated, innovative, transformative, passionate, excited to share.
8. Banned LinkedIn patterns:
   - "No X. No Y. Just Z."
   - "It's not just about X. It's about Y."
   - "If you're serious about X, [do this]"
   - "And here's the kicker"
   - "X changed everything"
   - "Enter:"
   - "The best part? [short answer]"
   - Email sign-off language ("To your success")
9. Banned contrast constructions:
   - "This isn't about X, it's about Y"
   - "Not because of X. But because of Y."
   - "Rather than X, do Y"
   - "But rather"
   - "Not just X, but also Y"
   - "Not only X, but Y"
10. Varied sentence lengths. Specific numbers over adjectives. No bullets where flowing prose works better.
"""

reddit_context = "\n".join([f"- Title: {p['title']}\n  Subreddit: {p['subreddit']}\n  Content: {p['selftext'][:400]}" for p in reddit_posts[:8]])
ai_news_context = "\n".join([f"- Title: {n['title']}\n  Source: {n['source']}\n  Description: {n['description'][:400]}" for n in ai_news[:8]])

system_prompt_main = f"""You are Aman Sharma's AI copywriter. Write a single, highly engaging LinkedIn post based on the instructions.
{writing_rules}
"""

posts_to_generate = [
    {
        "id": "1. COLLABORATIVE ARTICLE",
        "prompt": f"""Write a COLLABORATIVE ARTICLE post.
Topic: Multi-agent systems, orchestration frameworks, or vector database scaling in production.
Instructions: Speak directly to AI developers and data scientists. Contrast raw API prompt engineering with structured frameworks (like LangGraph, CrewAI, or AutoGen). Discuss the architectural trade-offs between orchestration complexity, token costs, latency, and reliability. 
Here is context from today's tech news and discussions:
{ai_news_context}
{reddit_context}
Write exactly 1500 to 2000 characters of flowing prose. Start directly with the hook. No titles.
"""
    },
    {
        "id": "2. POLL",
        "prompt": f"""Write a POLL post.
Topic: The biggest production bottleneck in AI application engineering.
Setup: Ask AI engineers and data scientists what holds back their AI systems from scaling or being deployed in production (e.g. latency, cost, evaluations/hallucination, or prompt fragility).
Question: What is the most critical bottleneck for AI and data science teams moving from prototype to production?
Options:
☐ Model latency & API costs
☐ Evaluating agent reliability
☐ Vector search & RAG accuracy
☐ GPU compute & deployment
Provide Setup, Question, Options, and Explanation. No titles.
"""
    },
    {
        "id": "3. CAROUSEL",
        "prompt": f"""Write a CAROUSEL post content.
Topic: Premium Paid LLM APIs vs. Local Open-Source Stacks.
Chosen Hook Style: Before-After (6-8 words max, curiosity gap).
Slide 1 Hook: "Paid LLM APIs vs. Local Open Source Stacks"
Slides 2-6: Step-by-step technical comparison:
- Slide 2: Premium APIs (OpenAI, Claude) offer high reasoning out-of-the-box but create privacy, cost, and rate-limit issues.
- Slide 3: Local LLMs (via Ollama or vLLM) run free on consumer GPUs (like RTX 4090 or Apple Silicon) keeping all data private.
- Slide 4: IDE tools: Cursor Pro ($20/mo) vs. VS Code + Continue.dev (100% open-source and customizable).
- Slide 5: Quantization: running GGUF/EXL2 weights on local setups now matches GPT-3.5/Sonnet capability for standard coding tasks.
- Slide 6: The developer's sweet spot: hybrid pipelines using local models for drafting and basic tasks, and commercial APIs only for final complex routing.
Slide 7 CTA: "Follow for more AI engineering stacks."
Caption: Slide 1 hook, what the carousel covers, engagement question, CTA to save/repost. Max 4 lines.
Format clearly labeled with Slide 1, Slide 2, etc. and CAROUSEL CAPTION:
"""
    },
    {
        "id": "4. INFOGRAPHIC",
        "prompt": f"""Write an INFOGRAPHIC caption.
Topic: LLM token pricing and inference speed (tokens/sec) comparison.
Caption: Compare token pricing and latency benchmarks of leading model stacks (e.g. GPT-4o, Claude 3.5 Sonnet, DeepSeek-V3, and Llama 3.1). Show how choosing the right model size (e.g., 8B local vs. 405B API) impacts infrastructure costs and latency budgets for real applications.
Here is news/data context:
{ai_news_context}
Do not include titles.
"""
    },
    {
        "id": "5. POST 1",
        "prompt": f"""Write POST 1 (Tool Spotlight).
Topic: Spotlighting a new open-source AI developer tool, framework, or inference library (e.g., vLLM, Ollama, LangGraph, or llama.cpp) from the feeds.
Here is today's feed context:
{ai_news_context}
{reddit_context}
Archetype: Tool Spotlight | Emotion: WOW.
Start directly with the hook. No titles.
"""
    },
    {
        "id": "6. POST 2",
        "prompt": f"""Write POST 2 (Weekly Roundup).
Summarize 4 major AI developer, technology, and AI business updates from the past week. Focus on actual technological releases, API cost changes, or AI company actions:
Here is today's AI news feed:
{ai_news_context}
Archetype: Weekly Roundup | Emotion: OHHH.
Format: Intro hook, numbered list (each item max 2 lines), closing, question. No titles.
"""
    },
    {
        "id": "7. POST 3",
        "prompt": f"""Write POST 3 (Plain English Breakdown).
Topic: A complex AI model architecture or developer technique (e.g., Model Quantization GGUF/EXL2, Retrieval-Augmented Generation (RAG) chunking strategy, Mixture of Experts (MoE), or Agentic Evaluation).
Explain in clear, technical yet simple terms how this technology works, how to implement it, and why it benefits AI systems.
Archetype: Plain English Breakdown | Emotion: OHHH.
Start directly with the hook. No titles.
"""
    },
    {
        "id": "8. POST 4",
        "prompt": f"""Write POST 4 (Unfair Advantage).
Topic: How local open-source AI developer stacks give independent engineers and data scientists an unfair advantage over slow-moving enterprise architectures.
MUST naturally mention "FounderWing" as the platform that connects developers to optimized AI deployment pipelines.
Archetype: Unfair Advantage | Emotion: WOW.
Start directly with the hook. No titles.
"""
    },
    {
        "id": "9. POST 5",
        "prompt": f"""Write POST 5 (Career/Income).
Topic: High-income skills for AI developers and data scientists in 2026. Focus on areas like LLM evaluations, custom fine-tuning pipelines, low-latency inference setups, and custom RAG databases.
Archetype: Career/Income | Emotion: AHA.
Start directly with the hook. No titles.
"""
    },
    {
        "id": "10. POST 6",
        "prompt": f"""Write POST 6 (Hot Take).
Topic: Contrarian take on overhyped AI developer trends (e.g. why simple prompt engineering is dead and software engineering is back, why complex multi-agent frameworks are too fragile for production, or why wrapper apps face instant death).
MUST naturally mention "FounderWing".
Archetype: Hot Take | Emotion: THINK.
Start directly with the hook. No titles.
"""
    },
    {
        "id": "11. POST 7",
        "prompt": f"""Write POST 7 (Steal This).
Topic: A copy-pasteable Python script or configuration workflow for AI developers or data scientists (e.g., setting up a local LLM client using OpenAI-compatible libraries, running a quantization script, or evaluating an LLM output).
Length: Under 120 words.
Archetype: Steal This | Emotion: WOW.
Start directly with the hook. No titles.
"""
    }
]

generated_posts = {}
all_output_text = ""

print("Generating 11 Main Posts...")
for item in posts_to_generate:
    print(f"Generating {item['id']}...")
    result = call_gemini(system_prompt_main, item["prompt"], max_tokens=4000)
    if not result:
        print(f"Error: Failed to generate {item['id']}.")
        sys.exit(1)
    
    generated_posts[item["id"]] = result
    
    # Format text block
    all_output_text += "==================================================\n"
    all_output_text += f"{item['id']}\n"
    all_output_text += "==================================================\n"
    all_output_text += result.strip() + "\n\n"
    time.sleep(1)

# Write output text files
date_compact = datetime.date.today().isoformat().replace("-", "")
with open("linkedin_posts_today.txt", "w") as f:
    f.write(all_output_text)
with open(f"linkedin_posts_{date_compact}.txt", "w") as f:
    f.write(all_output_text)
print(f"11 Main Posts saved to linkedin_posts_{date_compact}.txt")


# Now generate the Carousel JSON
print("Generating Carousel JSON...")
carousel_json_prompt = f"""
You are Aman Sharma's AI visual content designer.
Based on the generated Carousel post (Post 3) below, you must generate the structured JSON configuration for the Carousel slides.

Post Content:
{generated_posts.get("3. CAROUSEL", "")}

Format your output as a single valid JSON object. Do NOT wrap it in any markdown code block, and do NOT include any other text before or after the JSON.
Your JSON must strictly follow this structure:
{{
  "1": {{
    "HEADER_LABEL": "FOUNDER JOURNEY",
    "HOOK_PART_1": "From ignored student",
    "HOOK_PART_2": "to stage panel",
    "HOOK_EMPHASIS": "STAGE PANEL",
    "SUBTITLE": "A student spent 6 years in a dorm room building a medical startup while being ignored by professors. Yesterday, they returned to speak on a panel next to VCs."
  }},
  "2": {{
    "PILL_LABEL": "THE GRIND",
    "EYEBROW": "YEAR ONE",
    "HEADLINE_PART_1": "Ignored in the",
    "HEADLINE_PART_2": "college dorm room",
    "HEADLINE_EMPHASIS": "IGNORED",
    "SUBHEAD": "Losing pitch competitions and dismissed by professors.",
    "BODY_TEXT": "The early days were spent cutting up metal cans in a dorm, trying to figure out how to send electricity through tape."
  }},
  "3": {{
    "HEADER_LABEL": "THE SHIFT",
    "HUGE_STAT": "6 Yrs",
    "CIRCLE_WORD_1": "Unsexy",
    "CIRCLE_WORD_2": "Work",
    "HEADLINE_PART_1": "The long road",
    "HEADLINE_PART_2": "to build credibility",
    "HEADLINE_EMPHASIS": "CREDIBILITY",
    "BODY_TEXT": "No venture funding, no public applause. Just years of private execution making the product undeniable."
  }},
  "4": {{
    "PILL_LABEL": "THE RETURN",
    "EYEBROW": "YEAR SIX",
    "HEADLINE_PART_1": "Invited back to",
    "HEADLINE_PART_2": "speak on stage",
    "HEADLINE_EMPHASIS": "STAGE",
    "SUBHEAD": "Sitting between VCs and executives.",
    "BODY_TEXT": "The very professor who watched them lose pitch competitions years ago reached out to invite them back to teach others."
  }},
  "5": {{
    "HEADER_LABEL": "THE LESSON",
    "HUGE_STAT": "Work",
    "CIRCLE_WORD_1": "First",
    "CIRCLE_WORD_2": "Always",
    "HEADLINE_PART_1": "Credibility does not",
    "HEADLINE_PART_2": "come before the product",
    "HEADLINE_EMPHASIS": "PRODUCT",
    "BODY_TEXT": "You don't get the seat by being interesting. You get it by doing unsexy work that nobody is watching."
  }},
  "6": {{
    "HEADER_LABEL": "THE ADVICE",
    "HUGE_STAT": "Trust",
    "HEADLINE_PART_1": "People won't see",
    "HEADLINE_PART_2": "your future early on",
    "HEADLINE_EMPHASIS": "FUTURE",
    "SUBHEAD": "Most people can't see the future from where they stand.",
    "BODY_TEXT": "That is not their fault. It is just the geometry of being early. Keep building anyway."
  }},
  "7": {{
    "HEADLINE_PART_1": "Build the future",
    "HEADLINE_PART_2": "and protect your stack",
    "HEADLINE_EMPHASIS": "BUILD",
    "SUBHEAD": "Follow @founderswing for more breakdowns on startup loops and strategy."
  }}
}}
Generate slide JSON configs reflecting today's Carousel content. Make sure all values are filled in.
"""

carousel_json_str = call_gemini("You are a JSON writer. Only output raw JSON.", carousel_json_prompt, max_tokens=4000)
if carousel_json_str:
    carousel_json_str = carousel_json_str.strip()
    if carousel_json_str.startswith("```json"):
        carousel_json_str = carousel_json_str[7:]
    elif carousel_json_str.startswith("```"):
        carousel_json_str = carousel_json_str[3:]
    if carousel_json_str.endswith("```"):
        carousel_json_str = carousel_json_str[:-3]
    carousel_json_str = carousel_json_str.strip()
    
    try:
        carousel_data = json.loads(carousel_json_str)
        with open("./carousel_data.json", "w") as f:
            json.dump(carousel_data, f, indent=2)
        print("Saved carousel_data.json successfully!")
    except Exception as e:
        print(f"Error parsing Carousel JSON: {e}")
        print("Raw text:", carousel_json_str)

# Now generate the Infographic JSON
print("Generating Infographic JSON...")
infographic_json_prompt = f"""
You are Aman Sharma's AI visual content designer.
Based on the generated Infographic post (Post 4) below, you must generate the structured JSON configuration for the Infographic.

Post Content:
{generated_posts.get("4. INFOGRAPHIC", "")}

Format your output as a single valid JSON object. Do NOT wrap it in any markdown code block, and do NOT include any other text before or after the JSON.
Your JSON must strictly follow this structure:
{{
  "title_main": "The Daily Workplace Noise Index",
  "title_span": "Workplace Interruption Stats",
  "subtitle": "How the constant stream of emails, chats, and meetings fragments the modern workday.",
  "badge": "📊 WORKPLACE NOISE",
  "date_label": "2025 Microsoft Report",
  "takeaway_num": "2 Mins",
  "takeaway_text": "is the average time between interruptions for a typical employee, leading to severe focus fragmentation.",
  "source": "Source: Microsoft Work Trend Index | @founderswing",
  "bars": [
    {{ "label": "Daily Interruptions (Meetings/Chats) - 275", "value": "91%", "color": "#E63946" }},
    {{ "label": "Lack of Time/Energy to Finish Work", "value": "80%", "color": "#D9785B" }},
    {{ "label": "Teams Messages Received Daily - 153", "value": "51%", "color": "#E8A33D" }},
    {{ "label": "Checking Email Before 6:00 AM", "value": "40%", "color": "#5E6AD2" }},
    {{ "label": "Emails Received Daily - 117", "value": "39%", "color": "#5A5A5A" }}
  ]
}}
Generate a similar JSON for the infographic based on the Microsoft Work Trend Index data.
"""

infographic_json_str = call_gemini("You are a JSON writer. Only output raw JSON.", infographic_json_prompt, max_tokens=4000)
if infographic_json_str:
    infographic_json_str = infographic_json_str.strip()
    if infographic_json_str.startswith("```json"):
        infographic_json_str = infographic_json_str[7:]
    elif infographic_json_str.startswith("```"):
        infographic_json_str = infographic_json_str[3:]
    if infographic_json_str.endswith("```"):
        infographic_json_str = infographic_json_str[:-3]
    infographic_json_str = infographic_json_str.strip()
    
    try:
        infographic_data = json.loads(infographic_json_str)
        with open("./infographic_data.json", "w") as f:
            json.dump(infographic_data, f, indent=2)
        print("Saved infographic_data.json successfully!")
    except Exception as e:
        print(f"Error parsing Infographic JSON: {e}")
        print("Raw text:", infographic_json_str)


# Now generate the 5 Performance posts
print("Generating 5 Performance Posts...")
performance_system_prompt = f"""You are the Founders Wing Performance Engine. Write 5 report-driven posts reverse-engineered from actual analytics.
{writing_rules}
"""

perf_posts_list = [
    {
        "id": "1. FOUNDER PSYCHOLOGY CONTRARIAN",
        "prompt": f"""Write the FOUNDER PSYCHOLOGY CONTRARIAN performance post.
Topic: Stop chasing every new model release. True AI developers focus on core product experience and reliable system evaluations rather than shifting their entire stack for a 2% benchmark gain. Real engineering beats benchmark hype.
Start directly with the hook. No titles.
"""
    },
    {
        "id": "2. LOADED POLL",
        "prompt": f"""Write the LOADED POLL performance post.
Topic: "What is your primary vector database choice for RAG in production?"
Question: What is your primary vector database choice for RAG in production?
Options:
☐ pgvector (Postgres-based)
☐ Qdrant / Pinecone (dedicated cloud)
☐ Milvus / Qdrant (self-hosted native)
☐ Chroma / FAISS (local in-memory)
Provide Setup, Question, Options, and Explanation. No titles.
"""
    },
    {
        "id": "3. AI NEWS + IMPLICATIONS",
        "prompt": f"""Write the AI NEWS + IMPLICATIONS performance post.
Topic: A major news update or model release from today's feed and its architectural implications for AI developers and data scientists.
Here is today's feed context:
{ai_news_context}
Implication: Explain what this means for engineering pipelines, GPU deployment budgets, or context length usage.
Start directly with the hook. No titles.
"""
    },
    {
        "id": "4. STORY CAROUSEL",
        "prompt": f"""Write the STORY CAROUSEL performance post content.
Topic: Custom model fine-tuning vs. commercial API dependency.
Slide 1: "Slashing API costs by 80%"
Slides 2-6: Case study of how an AI engineer spent months building an agentic pipeline using expensive commercial LLM APIs, hit severe billing limits, and successfully migrated 80% of routine categorization and extraction tasks to a local fine-tuned 8B parameters model (like Llama 3) running on vLLM, saving thousands of dollars per month while reducing latency.
Slide 7: "Local specialization beats generic APIs."
CAROUSEL CAPTION: [prose caption]
No titles. Format clearly labeled.
"""
    },
    {
        "id": "5. DATA VISUAL + HOOK",
        "prompt": f"""Write the DATA VISUAL + HOOK performance post.
Topic: LLM latency vs. accuracy trade-off.
Caption: Explain that companies over-optimize for absolute benchmark accuracy, whereas for real-world interactive features, model latency (tokens per second) is the primary driver of user engagement. Show how to make smart trade-offs between quantized sizes and model types.
Start directly with the hook. No titles.
"""
    }
]

print("Generating 5 Performance Posts sequentially...")
performance_posts_text = ""
for item in perf_posts_list:
    print(f"Generating {item['id']}...")
    result = call_gemini(performance_system_prompt, item["prompt"], max_tokens=4000)
    if not result:
        print(f"Error: Failed to generate {item['id']}.")
        sys.exit(1)
        
    # Format text block
    performance_posts_text += "==================================================\n"
    performance_posts_text += f"{item['id']}\n"
    performance_posts_text += "==================================================\n"
    performance_posts_text += result.strip() + "\n\n"
    time.sleep(1)

with open(f"performance_posts_{date_compact}.txt", "w") as f:
    f.write(performance_posts_text)
print(f"5 Performance Posts saved to performance_posts_{date_compact}.txt")

print("\n--- Content Generation Completed Successfully ---")
