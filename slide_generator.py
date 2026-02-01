import argparse
import json
import os
import re
from html import escape
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

THEME = {
    "name": "Light Earth Brown",
    "background": "#f5efe6",
    "surface": "#fffaf3",
    "text": "#5a3e2b",
    "muted": "#7a5c43",
    "accent": "#d1b59b",
    "accent_dark": "#a07a5a",
}

HTML_SLIDE_WIDTH = 1280
HTML_SLIDE_HEIGHT = 720


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate HTML slides with a light earth brown theme and "
            "convert them to a 16:9 PPTX using python-pptx."
        )
    )
    parser.add_argument("--prompt", help="Slide topic/content prompt.")
    parser.add_argument("--prompt-file", help="Path to a text file with the prompt.")
    parser.add_argument("--slides", type=int, help="Number of slides to generate.")
    parser.add_argument("--output-dir", default="output/slides", help="Output directory.")
    parser.add_argument("--html-name", default="slides.html", help="HTML file name.")
    parser.add_argument("--pptx-name", default="slides.pptx", help="PPTX file name.")
    parser.add_argument(
        "--api-url",
        default=os.getenv("AI_REFINERY_API_URL", ""),
        help="AI Refinery API URL.",
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("AI_REFINERY_API_KEY", ""),
        help="AI Refinery API key.",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("AI_REFINERY_MODEL", "ai-refinery"),
        help="AI Refinery model name.",
    )
    parser.add_argument(
        "--api-mode",
        choices=("chat", "completion"),
        default=os.getenv("AI_REFINERY_API_MODE", "chat"),
        help="API payload mode to use for the AI Refinery endpoint.",
    )
    parser.add_argument("--temperature", type=float, default=0.4, help="Model temperature.")
    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Skip AI Refinery call and use a local fallback generator.",
    )
    return parser.parse_args()


def read_prompt(prompt: Optional[str], prompt_file: Optional[str]) -> str:
    if prompt_file:
        return Path(prompt_file).read_text(encoding="utf-8").strip()
    return (prompt or "").strip()


def prompt_for_missing(prompt_text: str, slide_count: Optional[int]) -> Tuple[str, int]:
    if not prompt_text:
        prompt_text = input("Enter slide content/topic: ").strip()
    if slide_count is not None and slide_count <= 0:
        print("Slide count must be positive. Please enter again.")
        slide_count = None
    while not slide_count:
        raw = input("Number of slides: ").strip()
        if raw.isdigit() and int(raw) > 0:
            slide_count = int(raw)
        else:
            print("Please enter a positive integer.")
    return prompt_text, slide_count


def build_ai_prompt(prompt_text: str, slide_count: int) -> str:
    return (
        "Create a slide deck outline in JSON. "
        "Return ONLY valid JSON without code fences.\n"
        "Schema:\n"
        "{\n"
        '  "slides": [\n'
        '    {"title": "string", "bullets": ["string", "..."]}\n'
        "  ]\n"
        "}\n"
        f"Slide count: {slide_count}\n"
        f"Topic: {prompt_text}\n"
        "Rules: 3-5 bullets per slide, concise phrases, no markdown."
    )


def call_ai_refinery(
    prompt_text: str,
    slide_count: int,
    model: str,
    api_url: str,
    api_key: str,
    temperature: float,
    api_mode: str,
) -> Dict:
    if not api_url or not api_key:
        raise ValueError("AI_REFINERY_API_URL and AI_REFINERY_API_KEY are required.")

    system_message = (
        "You are a presentation designer. Follow the JSON schema exactly. "
        "Do not include markdown or commentary."
    )
    user_prompt = build_ai_prompt(prompt_text, slide_count)
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    if api_mode == "chat":
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }
    else:
        payload = {
            "model": model,
            "prompt": f"{system_message}\n\n{user_prompt}",
            "temperature": temperature,
            "max_tokens": 1200,
        }

    response = requests.post(api_url, headers=headers, json=payload, timeout=90)
    response.raise_for_status()
    data = response.json()
    content = extract_text_from_response(data)
    return parse_json_from_text(content)


def extract_text_from_response(data: Dict) -> str:
    if "choices" in data and data["choices"]:
        choice = data["choices"][0]
        if isinstance(choice, dict):
            if "message" in choice and isinstance(choice["message"], dict):
                content = choice["message"].get("content")
                if content:
                    return content
            if "text" in choice and choice["text"]:
                return choice["text"]
    for key in ("output", "content", "result", "data"):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value
    raise ValueError("Unrecognized AI Refinery response format.")


def parse_json_from_text(text: str) -> Dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.S)
        if match:
            return json.loads(match.group(0))
    raise ValueError("AI Refinery response did not contain valid JSON.")


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def normalize_slides(slides: List[Dict], slide_count: int) -> List[Dict]:
    normalized: List[Dict] = []
    for slide in slides:
        title = clean_text(str(slide.get("title", ""))) or "Untitled Slide"
        bullets = [clean_text(str(b)) for b in slide.get("bullets", []) if clean_text(str(b))]
        bullets = normalize_bullets(bullets)
        normalized.append({"title": title, "bullets": bullets})

    if len(normalized) < slide_count:
        for idx in range(len(normalized), slide_count):
            normalized.append(
                {
                    "title": f"Additional Insights {idx + 1}",
                    "bullets": normalize_bullets([]),
                }
            )
    return normalized[:slide_count]


def normalize_bullets(bullets: List[str]) -> List[str]:
    filler = [
        "Key takeaway for this section",
        "Supporting detail or example",
        "Implication or next step",
        "Metric, proof point, or insight",
    ]
    cleaned = [b for b in bullets if b]
    if len(cleaned) < 3:
        cleaned.extend(filler[: 3 - len(cleaned)])
    return cleaned[:5]


def fallback_generate_slides(prompt_text: str, slide_count: int) -> Dict:
    sentences = re.split(r"(?<=[.!?])\s+", prompt_text.strip())
    sentences = [s for s in sentences if s]
    if not sentences:
        sentences = [prompt_text or "Overview"]

    chunk_size = max(1, (len(sentences) + slide_count - 1) // slide_count)
    slides: List[Dict] = []
    base_title = " ".join(prompt_text.split()[:6]) or "Presentation"

    for idx in range(slide_count):
        chunk = sentences[idx * chunk_size : (idx + 1) * chunk_size]
        bullets = normalize_bullets(chunk)
        title = base_title if slide_count == 1 else f"{base_title} - Part {idx + 1}"
        slides.append({"title": title, "bullets": bullets})

    return {"slides": slides}


def build_html_deck(slides: List[Dict], theme: Dict) -> str:
    slide_blocks = []
    total = len(slides)
    for idx, slide in enumerate(slides, start=1):
        bullets_html = "\n".join(f"<li>{escape(bullet)}</li>" for bullet in slide["bullets"])
        slide_blocks.append(
            "\n".join(
                [
                    f'<section class="slide" data-index="{idx}">',
                    '  <div class="accent-bar"></div>',
                    '  <div class="slide-header">',
                    f"    <h1>{escape(slide['title'])}</h1>",
                    "  </div>",
                    f"  <ul>{bullets_html}</ul>",
                    f'  <div class="slide-footer">Slide {idx} / {total}</div>',
                    "</section>",
                ]
            )
        )

    slide_data = {"theme": theme, "slides": slides}
    slide_json = json.dumps(slide_data, ensure_ascii=True, indent=2)

    return "\n".join(
        [
            "<!doctype html>",
            "<html lang=\"en\">",
            "<head>",
            "  <meta charset=\"utf-8\">",
            "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
            "  <title>AI Refinery Slide Deck</title>",
            "  <style>",
            "    :root {",
            f"      --bg: {theme['background']};",
            f"      --surface: {theme['surface']};",
            f"      --text: {theme['text']};",
            f"      --muted: {theme['muted']};",
            f"      --accent: {theme['accent']};",
            f"      --accent-dark: {theme['accent_dark']};",
            "    }",
            "    * { box-sizing: border-box; }",
            "    body {",
            "      margin: 0;",
            "      padding: 32px;",
            "      font-family: \"Segoe UI\", \"Helvetica Neue\", Arial, sans-serif;",
            "      background: var(--bg);",
            "      color: var(--text);",
            "    }",
            "    .slide {",
            f"      width: {HTML_SLIDE_WIDTH}px;",
            f"      height: {HTML_SLIDE_HEIGHT}px;",
            "      margin: 32px auto;",
            "      background: var(--surface);",
            "      border-radius: 18px;",
            "      border: 2px solid var(--accent);",
            "      box-shadow: 0 18px 40px rgba(90, 62, 43, 0.15);",
            "      position: relative;",
            "      overflow: hidden;",
            "    }",
            "    .accent-bar {",
            "      height: 14px;",
            "      background: linear-gradient(90deg, var(--accent-dark), var(--accent));",
            "    }",
            "    .slide-header {",
            "      padding: 36px 64px 12px;",
            "    }",
            "    .slide-header h1 {",
            "      margin: 0;",
            "      font-size: 44px;",
            "      letter-spacing: 0.4px;",
            "    }",
            "    .slide ul {",
            "      margin: 8px 0 0 84px;",
            "      padding: 0 60px 0 0;",
            "      font-size: 26px;",
            "      line-height: 1.55;",
            "    }",
            "    .slide-footer {",
            "      position: absolute;",
            "      right: 40px;",
            "      bottom: 26px;",
            "      font-size: 16px;",
            "      color: var(--muted);",
            "    }",
            "  </style>",
            "</head>",
            "<body>",
            "\n".join(slide_blocks),
            "  <script type=\"application/json\" id=\"slide-data\">",
            slide_json,
            "  </script>",
            "</body>",
            "</html>",
        ]
    )


def load_slide_data_from_html(html_path: str) -> Dict:
    content = Path(html_path).read_text(encoding="utf-8")
    match = re.search(
        r'<script type="application/json" id="slide-data">(.*?)</script>',
        content,
        re.S,
    )
    if not match:
        raise ValueError("Slide data JSON not found in HTML.")
    payload = match.group(1).strip()
    return json.loads(payload)


def hex_to_rgb(hex_value: str) -> RGBColor:
    value = hex_value.lstrip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def convert_html_to_pptx(html_path: str, pptx_path: str) -> None:
    data = load_slide_data_from_html(html_path)
    slides = data.get("slides", [])
    theme = data.get("theme", THEME)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    width = prs.slide_width
    height = prs.slide_height
    background_color = hex_to_rgb(theme["background"])
    text_color = hex_to_rgb(theme["text"])
    muted_color = hex_to_rgb(theme["muted"])
    accent_color = hex_to_rgb(theme["accent"])
    accent_dark = hex_to_rgb(theme["accent_dark"])

    for idx, slide_data in enumerate(slides, start=1):
        slide = prs.slides.add_slide(blank_layout)

        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = background_color

        border = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.35), Inches(0.35), width - Inches(0.7), height - Inches(0.7)
        )
        border.fill.background()
        border.line.color.rgb = accent_color
        border.line.width = Pt(1.5)

        accent_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, width, Inches(0.35))
        accent_bar.fill.solid()
        accent_bar.fill.fore_color.rgb = accent_dark
        accent_bar.line.fill.background()

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.8), width - Inches(1.6), Inches(1.0))
        title_frame = title_box.text_frame
        title_frame.clear()
        title_paragraph = title_frame.paragraphs[0]
        title_paragraph.text = slide_data.get("title", "Untitled Slide")
        title_paragraph.font.size = Pt(36)
        title_paragraph.font.color.rgb = text_color
        title_paragraph.font.bold = True

        body_box = slide.shapes.add_textbox(Inches(1.0), Inches(2.0), width - Inches(2.0), Inches(4.3))
        body_frame = body_box.text_frame
        body_frame.clear()
        body_frame.word_wrap = True

        bullets = slide_data.get("bullets", [])
        if bullets:
            first_paragraph = body_frame.paragraphs[0]
            first_paragraph.text = f"- {bullets[0]}"
            first_paragraph.font.size = Pt(24)
            first_paragraph.font.color.rgb = text_color
            first_paragraph.space_after = Pt(8)
            for bullet in bullets[1:]:
                paragraph = body_frame.add_paragraph()
                paragraph.text = f"- {bullet}"
                paragraph.font.size = Pt(24)
                paragraph.font.color.rgb = text_color
                paragraph.space_after = Pt(8)

        footer_box = slide.shapes.add_textbox(Inches(0.8), height - Inches(0.7), width - Inches(1.6), Inches(0.4))
        footer_frame = footer_box.text_frame
        footer_frame.clear()
        footer_paragraph = footer_frame.paragraphs[0]
        footer_paragraph.text = f"Slide {idx} / {len(slides)}"
        footer_paragraph.font.size = Pt(12)
        footer_paragraph.font.color.rgb = muted_color
        footer_paragraph.alignment = PP_ALIGN.RIGHT

    prs.save(pptx_path)


def generate_slide_data(args: argparse.Namespace, prompt_text: str, slide_count: int) -> Dict:
    if args.no_ai:
        return fallback_generate_slides(prompt_text, slide_count)

    try:
        data = call_ai_refinery(
            prompt_text=prompt_text,
            slide_count=slide_count,
            model=args.model,
            api_url=args.api_url,
            api_key=args.api_key,
            temperature=args.temperature,
            api_mode=args.api_mode,
        )
        return data
    except Exception as exc:  # noqa: BLE001 - keep CLI resilient
        print(f"AI Refinery call failed, using fallback generator. Reason: {exc}")
        return fallback_generate_slides(prompt_text, slide_count)


def main() -> None:
    args = parse_args()
    prompt_text = read_prompt(args.prompt, args.prompt_file)
    prompt_text, slide_count = prompt_for_missing(prompt_text, args.slides)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_data = generate_slide_data(args, prompt_text, slide_count)
    slides = normalize_slides(raw_data.get("slides", []), slide_count)

    html_output = output_dir / args.html_name
    pptx_output = output_dir / args.pptx_name

    html_content = build_html_deck(slides, THEME)
    html_output.write_text(html_content, encoding="utf-8")
    convert_html_to_pptx(str(html_output), str(pptx_output))

    print(f"HTML slides saved to: {html_output}")
    print(f"PPTX deck saved to: {pptx_output}")


if __name__ == "__main__":
    main()
