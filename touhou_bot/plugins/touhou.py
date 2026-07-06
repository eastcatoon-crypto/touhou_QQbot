import json
import os
from pathlib import Path
from nonebot import on_command
from nonebot.adapters.onebot.v11 import MessageEvent, Message
from nonebot.params import CommandArg

# ========== 数据加载 ==========
DATA_DIR = Path(__file__).parent.parent / "data"


def load_json(filename: str) -> list:
    """加载 JSON 数据文件"""
    filepath = DATA_DIR / filename
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


# 预加载数据
characters_data = load_json("characters.json")
spellcards_data = load_json("spellcards.json")
music_data = load_json("music.json")


# ========== 工具函数 ==========
def fuzzy_search(data: list, keyword: str, key: str = "name") -> list:
    """模糊搜索，关键词包含在字段中即匹配"""
    keyword = keyword.strip()
    if not keyword:
        return []
    return [item for item in data if keyword in item.get(key, "")]


def format_character(char: dict) -> str:
    """格式化角色信息"""
    return f"""🌸 {char['name']}
━━━━━━━━━━━━━━
🌐 英文名：{char['english']}
👤 种族：{char['species']}
✨ 能力：{char['ability']}
🎮 首次登场：{char['game']}"""


def format_spellcard(card: dict) -> str:
    """格式化符卡信息"""
    difficulty_color = {
        "Easy": "🟢 Easy",
        "Normal": "🔵 Normal",
        "Hard": "🟡 Hard",
        "Lunatic": "🔴 Lunatic"
    }
    diff = difficulty_color.get(card['difficulty'], card['difficulty'])
    return f"""✨ {card['name']}
━━━━━━━━━━━━━━
👤 使用者：{card['owner']}
⚡ 难度：{diff}
🎮 出处：{card['game']}"""


def format_music(song: dict) -> str:
    """格式化原曲信息"""
    return f"""🎵 {song['title']}
━━━━━━━━━━━━━━
🎮 出处：{song['game']}
🎼 作曲：{song['composer']}"""


# ========== 角色查询 ==========
char_cmd = on_command("角色", aliases={"角色查询", "查角色", "人物"}, priority=5)


@char_cmd.handle()
async def _(event: MessageEvent, args: Message = CommandArg()):
    keyword = args.extract_plain_text().strip()

    if not keyword:
        await char_cmd.finish("请输入要查询的角色名~\n例如：/角色 灵梦")

    results = fuzzy_search(characters_data, keyword, "name")

    if not results:
        # 试试英文名
        results = fuzzy_search(characters_data, keyword, "english")

    if not results:
        await char_cmd.finish(f"没有找到「{keyword}」相关的角色呢…")

    if len(results) == 1:
        await char_cmd.finish(format_character(results[0]))
    else:
        # 多个结果，列出匹配的角色名
        names = "、".join([r["name"] for r in results[:10]])
        msg = f"找到 {len(results)} 个相关角色：{names}\n\n请输入更精确的名字哦~"
        if len(results) > 10:
            msg += f"\n（还有 {len(results) - 10} 个未显示）"
        await char_cmd.finish(msg)


# ========== 符卡查询 ==========
spell_cmd = on_command("符卡", aliases={"符卡查询", "查符卡", "spellcard"}, priority=5)


@spell_cmd.handle()
async def _(event: MessageEvent, args: Message = CommandArg()):
    keyword = args.extract_plain_text().strip()

    if not keyword:
        await spell_cmd.finish("请输入要查询的符卡名~\n例如：/符卡 梦想封印")

    results = fuzzy_search(spellcards_data, keyword, "name")

    if not results:
        # 试试按使用者搜索
        results = fuzzy_search(spellcards_data, keyword, "owner")

    if not results:
        await spell_cmd.finish(f"没有找到「{keyword}」相关的符卡呢…")

    if len(results) <= 3:
        # 3个以内全部展示
        msg = "\n\n".join([format_spellcard(r) for r in results])
        await spell_cmd.finish(msg)
    else:
        # 多个结果，列出符卡名
        names = "\n".join([f"• {r['name']}" for r in results[:10]])
        msg = f"找到 {len(results)} 张相关符卡：\n{names}\n\n请输入更精确的名字哦~"
        if len(results) > 10:
            msg += f"\n（还有 {len(results) - 10} 张未显示）"
        await spell_cmd.finish(msg)


# ========== 原曲查询 ==========
music_cmd = on_command("原曲", aliases={"原曲查询", "查原曲", "音乐", "BGM"}, priority=5)


@music_cmd.handle()
async def _(event: MessageEvent, args: Message = CommandArg()):
    keyword = args.extract_plain_text().strip()

    if not keyword:
        await music_cmd.finish("请输入要查询的原曲名~\n例如：/原曲 U.N.Owen")

    results = fuzzy_search(music_data, keyword, "title")

    if not results:
        # 试试按作品搜索
        results = fuzzy_search(music_data, keyword, "game")

    if not results:
        await music_cmd.finish(f"没有找到「{keyword}」相关的原曲呢…")

    if len(results) <= 3:
        msg = "\n\n".join([format_music(r) for r in results])
        await music_cmd.finish(msg)
    else:
        names = "\n".join([f"• {r['title']}" for r in results[:10]])
        msg = f"找到 {len(results)} 首相关曲目：\n{names}\n\n请输入更精确的名字哦~"
        if len(results) > 10:
            msg += f"\n（还有 {len(results) - 10} 首未显示）"
        await music_cmd.finish(msg)
