from nonebot import on_command
from nonebot.adapters.onebot.v11 import MessageEvent
from sqlalchemy import select, func
from database import async_session
from database.models import User, SignRecord

# ========== 个人信息 ==========
profile_cmd = on_command("我的", aliases={"个人信息", "profile", "info"}, priority=5)


@profile_cmd.handle()
async def _(event: MessageEvent):
    user_id = int(event.user_id)

    async with async_session() as session:
        result = await session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            await profile_cmd.finish("你还没有账号哦，先发送 /签到 注册吧~")

        # 统计总签到天数
        sign_count = await session.execute(
            select(func.count(SignRecord.id)).where(SignRecord.user_id == user_id)
        )
        total_sign_days = sign_count.scalar() or 0

    # 计算等级（简单的等级公式）
    level = user.points // 100 + 1
    exp_in_level = user.points % 100

    # 等级称号
    titles = [
        "幻想乡新人",
        "博丽神社常客",
        "幻想乡居民",
        "妖怪之山行者",
        "月之使者",
        "幻想乡贤者"
    ]
    title_index = min(level - 1, len(titles) - 1)
    title = titles[title_index]

    msg = f"""👤 {user.nickname}
━━━━━━━━━━━━━━
🏆 等级：Lv.{level}（{title}）
💫 灵力：{user.points}
📊 升级进度：{exp_in_level}/100
🔥 连续签到：{user.sign_streak} 天
📅 累计签到：{total_sign_days} 天
📅 注册时间：{user.created_at.strftime('%Y-%m-%d') if user.created_at else '未知'}"""

    await profile_cmd.finish(msg)


# ========== 积分排行榜 ==========
rank_cmd = on_command("排行", aliases={"排行榜", "rank", "积分排行"}, priority=5)


@rank_cmd.handle()
async def _(event: MessageEvent):
    async with async_session() as session:
        result = await session.execute(
            select(User).order_by(User.points.desc()).limit(10)
        )
        top_users = result.scalars().all()

    if not top_users:
        await rank_cmd.finish("还没有人上榜哦，快来 /签到 抢占第一吧！")

    # 构造排行榜
    medals = ["🥇", "🥈", "🥉"]
    lines = ["🏆 灵力排行榜", "━━━━━━━━━━━━━━"]

    for i, user in enumerate(top_users):
        medal = medals[i] if i < 3 else f"  {i+1}."
        lines.append(f"{medal} {user.nickname} — {user.points} 灵力")

    lines.append("━━━━━━━━━━━━━━")
    lines.append("发送 /签到 获取灵力哦~")

    await rank_cmd.finish("\n".join(lines))
