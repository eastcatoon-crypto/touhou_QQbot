import json
import random
from pathlib import Path
from nonebot import on_command
from nonebot.adapters.onebot.v11 import MessageEvent, Message, MessageSegment
from sqlalchemy import select
from database import async_session
from database.models import User

# ========== 卡池数据 ==========
DATA_DIR = Path(__file__).parent.parent / "data"

with open(DATA_DIR / "characters.json", "r", encoding="utf-8") as f:
    characters = json.load(f)

# 稀有度概率
RARITY_RATES = {
    "SSR": 0.02,   # 2%
    "SR": 0.15,    # 15%
    "R": 0.83      # 83%
}

# 稀有度颜色
RARITY_COLORS = {
    "SSR": "🌟",
    "SR": "⭐",
    "R": "✨"
}

# 单抽消耗
SINGLE_COST = 30
TEN_COST = 270  # 十连九折


# ========== 工具函数 ==========
def roll_rarity() -> str:
    """随机抽取稀有度"""
    rand = random.random()
    cumulative = 0
    for rarity, rate in RARITY_RATES.items():
        cumulative += rate
        if rand < cumulative:
            return rarity
    return "R"


def roll_character(rarity: str) -> dict:
    """根据稀有度抽取角色"""
    # 简单分配：前几个角色SSR，中间SR，后面R
    if rarity == "SSR":
        pool = characters[:5]  # 前5个SSR
    elif rarity == "SR":
        pool = characters[5:12]  # 中间7个SR
    else:
        pool = characters[12:]  # 剩下的R
    return random.choice(pool)


def format_card(char: dict, rarity: str) -> str:
    """格式化单张卡"""
    star = RARITY_COLORS[rarity]
    return f"{star} [{rarity}] {char['name']}"


# ========== 单抽 ==========
gacha_single = on_command("单抽", aliases={"抽卡", "gacha"}, priority=5)


@gacha_single.handle()
async def _(event: MessageEvent):
    user_id = int(event.user_id)

    async with async_session() as session:
        result = await session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            await gacha_single.finish("你还没有账号哦，先发送 /签到 注册吧~")

        if user.points < SINGLE_COST:
            await gacha_single.finish(
                f"灵力不足！单抽需要 {SINGLE_COST} 灵力\n"
                f"当前灵力：{user.points}\n"
                f"快去 /签到 获取灵力吧~"
            )

        # 扣灵力
        user.points -= SINGLE_COST

        # 抽卡
        rarity = roll_rarity()
        char = roll_character(rarity)

        await session.commit()

    text = f"""🎴 单抽结果
━━━━━━━━━━━━━━
{format_card(char, rarity)}
━━━━━━━━━━━━━━
💫 消耗灵力：{SINGLE_COST}
📊 剩余灵力：{user.points}"""

    if rarity == "SSR":
        text += "\n\n🎉 恭喜出货！运气也太好了吧！"

    msg = _build_msg_with_keyboard(text, [
        [
            {"label": "🎴 再来一次", "cmd": "/单抽"},
            {"label": "🎰 十连", "cmd": "/十连"},
            {"label": "👤 我的", "cmd": "/我的"},
        ]
    ])

    await gacha_single.finish(msg)


# ========== 十连 ==========
gacha_ten = on_command("十连", aliases={"十连抽", "10连"}, priority=5)


@gacha_ten.handle()
async def _(event: MessageEvent):
    user_id = int(event.user_id)

    async with async_session() as session:
        result = await session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            await gacha_ten.finish("你还没有账号哦，先发送 /签到 注册吧~")

        if user.points < TEN_COST:
            await gacha_ten.finish(
                f"灵力不足！十连需要 {TEN_COST} 灵力\n"
                f"当前灵力：{user.points}\n"
                f"快去 /签到 获取灵力吧~"
            )

        # 扣灵力
        user.points -= TEN_COST

        # 十连抽
        results = []
        has_ssr = False
        has_sr = False

        for i in range(10):
            rarity = roll_rarity()
            char = roll_character(rarity)
            results.append((char, rarity))
            if rarity == "SSR":
                has_ssr = True
            if rarity == "SR":
                has_sr = True

        await session.commit()

    # 格式化结果
    lines = ["🎴 十连抽结果", "━━━━━━━━━━━━━━"]

    for i, (char, rarity) in enumerate(results):
        lines.append(f"{i+1:2d}. {format_card(char, rarity)}")

    lines.append("━━━━━━━━━━━━━━")
    lines.append(f"💫 消耗灵力：{TEN_COST}")
    lines.append(f"📊 剩余灵力：{user.points}")

    if has_ssr:
        lines.append("\n🎉 十连出SSR！太欧了！")
    elif has_sr:
        lines.append("\n✨ 有SR卡，还不错~")
    else:
        lines.append("\n💧 全是R卡…下次一定！")

    text = "\n".join(lines)

    msg = _build_msg_with_keyboard(text, [
        [
            {"label": "🎰 再来一次", "cmd": "/十连"},
            {"label": "🎴 单抽", "cmd": "/单抽"},
            {"label": "👤 我的", "cmd": "/我的"},
        ]
    ])

    await gacha_ten.finish(msg)


# ========== 工具函数 ==========
def _build_keyboard(rows: list) -> dict:
    """构造键盘按钮数据"""
    button_rows = []
    btn_id = 0

    for row in rows:
        buttons = []
        for btn in row:
            btn_id += 1
            buttons.append({
                "id": str(btn_id),
                "render_data": {
                    "label": btn["label"],
                    "style": 0,
                    "visited_label": btn["label"]
                },
                "action": {
                    "type": 2,
                    "data": btn["cmd"],
                    "permission": {
                        "type": 0
                    },
                    "unsupport_tips": ""
                }
            })
        button_rows.append({"buttons": buttons})

    return {
        "content": {
            "rows": button_rows
        }
    }


def _build_msg_with_keyboard(text: str, keyboard_rows: list) -> Message:
    """构造带按钮的消息"""
    msg = Message()
    msg.append(MessageSegment.text(text))
    msg.append(MessageSegment("keyboard", _build_keyboard(keyboard_rows)))
    return msg
