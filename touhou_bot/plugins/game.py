import json
import random
from pathlib import Path
from nonebot import on_command, on_message
from nonebot.adapters.onebot.v11 import MessageEvent
from nonebot.rule import Rule
from nonebot.matcher import Matcher

# ========== 数据加载 ==========
DATA_DIR = Path(__file__).parent.parent / "data"

with open(DATA_DIR / "characters.json", "r", encoding="utf-8") as f:
    characters = json.load(f)

# 游戏状态存储（简单版，用字典存）
game_sessions = {}


# ========== 猜角色游戏 ==========
guess_cmd = on_command("猜角色", aliases={"猜人物", "猜角色游戏"}, priority=5)


@guess_cmd.handle()
async def _(event: MessageEvent, matcher: Matcher):
    user_id = event.user_id

    # 随机选一个角色
    target = random.choice(characters)

    # 给出提示（能力和种族）
    hint = f"""🎮 猜角色游戏开始！
━━━━━━━━━━━━━━
💡 提示：
  种族：{target['species']}
  能力：{target['ability']}
  出处：{target['game']}

请直接回复角色名，猜对有奖哦~
（发送 取消 退出游戏）"""

    # 保存游戏状态
    game_sessions[user_id] = {
        "target": target,
        "tries": 0
    }

    await guess_cmd.finish(hint)


# 监听消息，判断是否在游戏中
async def is_in_game(event: MessageEvent) -> bool:
    return event.user_id in game_sessions


guess_answer = on_message(rule=Rule(is_in_game), priority=10)


@guess_answer.handle()
async def _(event: MessageEvent):
    user_id = event.user_id
    game = game_sessions.get(user_id)

    if not game:
        return

    answer = event.get_plaintext().strip()

    # 取消游戏
    if answer in ["取消", "退出", "不玩了"]:
        del game_sessions[user_id]
        await guess_answer.finish("游戏已取消，下次再来玩哦~")

    target = game["target"]
    game["tries"] += 1

    # 判断是否猜对（模糊匹配）
    if answer in target["name"] or target["name"] in answer:
        del game_sessions[user_id]
        msg = f"""🎉 恭喜你猜对了！
━━━━━━━━━━━━━━
✅ 答案：{target['name']}
🔄 尝试次数：{game['tries']} 次
💫 奖励：+10 灵力（待实装）"""
        await guess_answer.finish(msg)
    else:
        if game["tries"] >= 3:
            # 3次机会用完
            del game_sessions[user_id]
            msg = f"""💧 三次机会用完了…
━━━━━━━━━━━━━━
❌ 正确答案：{target['name']}
💡 下次加油哦~"""
            await guess_answer.finish(msg)
        else:
            remaining = 3 - game["tries"]
            await guess_answer.finish(
                f"不对哦~ 再想想吧！\n还剩 {remaining} 次机会\n（发送 取消 退出游戏）"
            )
