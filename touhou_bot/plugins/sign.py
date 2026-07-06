from datetime import date
from nonebot import on_command
from nonebot.adapters.onebot.v11 import MessageEvent, Message, MessageSegment
from sqlalchemy import select
from database import async_session
from database.models import User, SignRecord

# ========== 签到指令 ==========
sign_cmd = on_command("签到", aliases={"每日签到", "sign"}, priority=5)


@sign_cmd.handle()
async def _(event: MessageEvent):
    user_id = int(event.user_id)
    today = date.today().isoformat()

    async with async_session() as session:
        # 查找或创建用户
        result = await session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            # 新用户，自动创建账号
            nickname = event.sender.nickname or "幻想乡新人"
            user = User(user_id=user_id, nickname=nickname, points=0, sign_streak=0)
            session.add(user)
            await session.flush()

        # 检查今天是否已签到
        sign_result = await session.execute(
            select(SignRecord).where(
                SignRecord.user_id == user_id,
                SignRecord.sign_date == today
            )
        )
        already_signed = sign_result.scalar_one_or_none()

        if already_signed:
            text = f"""你今天已经签到过啦~
━━━━━━━━━━━━━━
📊 当前灵力：{user.points}
🔥 连续签到：{user.sign_streak} 天"""

            msg = _build_msg_with_keyboard(text, [
                [
                    {"label": "🎴 去抽卡", "cmd": "/单抽"},
                    {"label": "👤 看我的", "cmd": "/我的"},
                    {"label": "🏆 排行榜", "cmd": "/排行"},
                ]
            ])

            await sign_cmd.finish(msg)

        # 计算签到奖励
        base_points = 20
        streak_bonus = min(user.sign_streak, 7) * 2  # 连续签到最多额外+14
        total_points = base_points + streak_bonus

        # 更新用户数据
        user.points += total_points
        user.sign_streak += 1
        user.nickname = event.sender.nickname or user.nickname

        # 记录签到
        sign_record = SignRecord(
            user_id=user_id,
            sign_date=today,
            points_earned=total_points
        )
        session.add(sign_record)

        await session.commit()

    # 构造回复
    text = f"""⛩️ 签到成功！
━━━━━━━━━━━━━━
🎁 获得灵力：+{total_points}
   基础奖励：{base_points}
   连续签到加成：+{streak_bonus}
📊 当前灵力：{user.points}
🔥 连续签到：{user.sign_streak} 天"""

    if user.sign_streak >= 7:
        text += "\n\n✨ 已经连续签到一周啦，继续加油哦！"

    msg = _build_msg_with_keyboard(text, [
        [
            {"label": "🎴 单抽", "cmd": "/单抽"},
            {"label": "🎰 十连", "cmd": "/十连"},
            {"label": "👤 我的", "cmd": "/我的"},
        ]
    ])

    await sign_cmd.finish(msg)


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
