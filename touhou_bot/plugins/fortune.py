import json
import random
import hashlib
from datetime import date
from pathlib import Path
from nonebot import on_command
from nonebot.adapters.onebot.v11 import MessageEvent

# ========== 数据加载 ==========
DATA_DIR = Path(__file__).parent.parent / "data"

with open(DATA_DIR / "characters.json", "r", encoding="utf-8") as f:
    characters = json.load(f)

with open(DATA_DIR / "music.json", "r", encoding="utf-8") as f:
    music_list = json.load(f)

# 运势文案
fortune_texts = [
    "大凶",
    "凶",
    "小凶",
    "末吉",
    "小吉",
    "中吉",
    "吉",
    "大吉"
]

# 宜忌事项
good_things = [
    "参拜博丽神社",
    "去红魔馆喝茶",
    "在冥界赏樱",
    "收集符卡",
    "和妖精玩耍",
    "去永远亭买药",
    "在妖怪之山散步",
    "读稗田阿求的书",
    "参加花映塚",
    "去地灵殿探险"
]

bad_things = [
    "挑衅八云紫",
    "偷吃幽幽子的食物",
    "和琪露诺比聪明",
    "进入永远亭",
    "在迷途竹林迷路",
    "打扰芙兰朵露",
    "拒绝灵梦的赛钱",
    "和魔理沙打赌",
    "去太阳花田",
    "对四季映姬说谎"
]


# ========== 工具函数 ==========
def get_daily_seed(user_id: str) -> int:
    """根据用户ID和日期生成每日固定种子，保证同一天运势相同"""
    today = date.today().isoformat()
    seed_str = f"{user_id}_{today}"
    return int(hashlib.md5(seed_str.encode()).hexdigest(), 16)


def get_daily_random(user_id: str):
    """获取每日固定的随机数生成器"""
    seed = get_daily_seed(str(user_id))
    return random.Random(seed)


# ========== 今日运势 ==========
fortune_cmd = on_command("今日运势", aliases={"运势", "fortune", "抽签"}, priority=5)


@fortune_cmd.handle()
async def _(event: MessageEvent):
    user_id = event.user_id
    nickname = event.sender.nickname or "你"

    rng = get_daily_random(user_id)

    # 随机运势
    fortune_index = rng.randint(0, len(fortune_texts) - 1)
    fortune = fortune_texts[fortune_index]
    stars = "★" * (fortune_index + 1)
    stars_empty = "☆" * (len(fortune_texts) - fortune_index - 1)

    # 幸运角色
    lucky_char = rng.choice(characters)

    # 幸运数字
    lucky_number = rng.randint(1, 99)

    # 幸运BGM
    lucky_bgm = rng.choice(music_list)

    # 宜忌
    good = rng.sample(good_things, 2)
    bad = rng.sample(bad_things, 2)

    msg = f"""🔮 {nickname} 的今日运势
━━━━━━━━━━━━━━
📊 运势：{fortune} {stars}{stars_empty}

🌸 幸运角色：{lucky_char['name']}
🔢 幸运数字：{lucky_number}
🎵 幸运BGM：{lucky_bgm['title']}

✅ 宜：
  • {good[0]}
  • {good[1]}

❌ 忌：
  • {bad[0]}
  • {bad[1]}
━━━━━━━━━━━━━━
💫 每天运势固定，明天再来看看吧~"""

    await fortune_cmd.finish(msg)
