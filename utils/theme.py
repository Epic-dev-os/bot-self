from __future__ import annotations

import json
from pathlib import Path

THEME_FILE = Path(__file__).resolve().parent.parent / "data" / "themes.json"

DEFAULT_THEMES = {
    "brand_name": "Nova Selfbot 5.3",
    "active_theme": "obsidian",
    "custom_emojis": {},
    "presets": {
        "obsidian": {"style": "clean", "sep": "━", "bullet": "▸", "icons": {"brand": "👑", "ok": "✅", "err": "❌", "spark": "✨", "star": "⭐", "gear": "⚙️", "diamond": "💎", "money": "💳"}},
        "crimson": {"style": "bold", "sep": "═", "bullet": "◈", "icons": {"brand": "🩸", "ok": "✔", "err": "✖", "spark": "🔥", "star": "★", "gear": "⚙", "diamond": "♦", "money": "💰"}},
        "cyber": {"style": "tech", "sep": "─", "bullet": "»", "icons": {"brand": "⚡", "ok": "☑", "err": "☒", "spark": "⚡", "star": "✦", "gear": "🔧", "diamond": "💠", "money": "🪙"}},
        "minimal": {"style": "lite", "sep": "—", "bullet": "•", "icons": {"brand": "•", "ok": "✓", "err": "✗", "spark": "·", "star": "·", "gear": "·", "diamond": "·", "money": "·"}},
        "royal": {"style": "luxe", "sep": "━", "bullet": "❖", "icons": {"brand": "⚜️", "ok": "🟣", "err": "🔺", "spark": "🔮", "star": "🌟", "gear": "🛡️", "diamond": "👑", "money": "💎"}},
        "emerald": {"style": "fresh", "sep": "─", "bullet": "▹", "icons": {"brand": "🍀", "ok": "🟢", "err": "🔴", "spark": "❇️", "star": "✳️", "gear": "🛠️", "diamond": "💚", "money": "💵"}},
        "gold": {"style": "vip", "sep": "═", "bullet": "◆", "icons": {"brand": "🏆", "ok": "🟡", "err": "❌", "spark": "💫", "star": "⭐", "gear": "⚙️", "diamond": "🔱", "money": "🪙"}},
        "sakura": {"style": "soft", "sep": "┈", "bullet": "✿", "icons": {"brand": "🌸", "ok": "🎀", "err": "🥀", "spark": "✨", "star": "🌷", "gear": "🩷", "diamond": "💮", "money": "🛍️"}},
        "frost": {"style": "ice", "sep": "━", "bullet": "❄", "icons": {"brand": "🧊", "ok": "🔵", "err": "✖", "spark": "❄️", "star": "✦", "gear": "⚙️", "diamond": "💎", "money": "💳"}},
        "void": {"style": "dark", "sep": "▬", "bullet": "▪", "icons": {"brand": "🌑", "ok": "☑️", "err": "⛔", "spark": "🕷️", "star": "☆", "gear": "⛓️", "diamond": "🖤", "money": "💸"}},
    },
}


def load_themes() -> dict:
    THEME_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not THEME_FILE.exists():
        THEME_FILE.write_text(json.dumps(DEFAULT_THEMES, indent=2), encoding="utf-8")
        return DEFAULT_THEMES
    try:
        data = json.loads(THEME_FILE.read_text(encoding="utf-8"))
        changed = False
        presets = data.setdefault("presets", {})
        for k, v in DEFAULT_THEMES["presets"].items():
            if k not in presets:
                presets[k] = v
                changed = True
        if changed:
            save_themes(data)
        return data
    except Exception:
        return DEFAULT_THEMES


def save_themes(data: dict) -> None:
    THEME_FILE.parent.mkdir(parents=True, exist_ok=True)
    THEME_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


class UI:
    @staticmethod
    def icon(slot: str, theme_override: str | None = None) -> str:
        data = load_themes()
        if slot in data.get("custom_emojis", {}):
            return data["custom_emojis"][slot]
        tname = theme_override or data.get("active_theme", "obsidian")
        preset = data["presets"].get(tname, data["presets"]["obsidian"])
        return preset["icons"].get(slot, "•")

    @staticmethod
    def status(text: str, ok: bool = True) -> str:
        ic = UI.icon("ok" if ok else "err")
        return f"{ic} {text}"

    @staticmethod
    def card(title: str, rows: list[tuple[str, str]], icon: str = "brand", footer: str = "", theme_override: str | None = None) -> str:
        data = load_themes()
        tname = theme_override or data.get("active_theme", "obsidian")
        preset = data["presets"].get(tname, data["presets"]["obsidian"])
        sep = preset["sep"] * 22
        bullet = preset["bullet"]
        brand = data.get("brand_name", "Nova Selfbot 5.3")
        ic = UI.icon(icon, theme_override)
        lines = [f"{ic} **{brand} — {title}**", sep]
        for k, v in rows:
            lines.append(f"{bullet} **{k}:** {v}")
        if footer:
            lines.append(sep)
            lines.append(f"*{footer}*")
        return "\n".join(lines)