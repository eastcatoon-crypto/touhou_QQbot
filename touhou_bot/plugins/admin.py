import nonebot
from nonebot import on_command, get_driver
from nonebot.adapters.onebot.v11 import MessageEvent
from nonebot.permission import SUPERUSER

# ========== 管理员指令 ==========
# 状态查看（所有人都能用）
status_cmd = on_command("状态", aliases={"status", "机器人状态"}, priority=5)


@status_cmd.handle()
async def _(event: MessageEvent):
    msg = """🤖 东方Project机器人
━━━━━━━━━━━━━━
✅ 运行状态：正常
📦 已加载插件：
  • 东方百科（角色/符卡/原曲查询）
  • 每日签到
  • 抽卡系统
  • 今日运势
  • 用户系统

📝 发送 /帮助 查看所有指令"""

    await status_cmd.finish(msg)


# 帮助指令
help_cmd = on_command("帮助", aliases={"help", "菜单", "指令"}, priority=5)


@help_cmd.handle()
async def _(event: MessageEvent):
    msg = """📖 指令帮助
━━━━━━━━━━━━━━

🔍 查询类：
  /角色 名字  — 查询角色信息
  /符卡 名字  — 查询符卡信息
  /原曲 名字  — 查询原曲信息

📅 日常类：
  /签到      — 每日签到，获取灵力
  /我的      — 查看个人信息
  /排行      — 查看积分排行榜
  /今日运势  — 抽取今日运势

🎮 娱乐类：
  /单抽      — 单抽角色卡
  /十连      — 十连抽角色卡

⚙️ 其他：
  /状态      — 查看机器人状态
  /帮助      — 查看帮助菜单

━━━━━━━━━━━━━━
💡 提示：指令前缀可以是 / 或直接发送"""

    await help_cmd.finish(msg)


# 管理员：重载插件（需要超级用户权限）
reload_cmd = on_command("重载", aliases={"reload", "重载插件"}, priority=1, permission=SUPERUSER)


@reload_cmd.handle()
async def _(event: MessageEvent):
    """简单的重载提示（实际重载需要重启进程）"""
    await reload_cmd.finish(
        "🔄 插件重载功能需要重启机器人进程\n"
        "请在终端重启 bot.py 来加载新插件~"
    )
