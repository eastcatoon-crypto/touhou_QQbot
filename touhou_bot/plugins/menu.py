from nonebot import on_command
from nonebot.adapters.onebot.v11 import MessageEvent, Message, MessageSegment

# ========== 主菜单（带按钮） ==========
menu_cmd = on_command("菜单", aliases={"主菜单", "menu", "功能", "功能列表"}, priority=4)


@menu_cmd.handle()
async def _(event: MessageEvent):
    # 构造按钮键盘
    keyboard = _build_keyboard([
        # 第一行
        [
            {"label": "🎴 单抽", "cmd": "/单抽"},
            {"label": "📅 签到", "cmd": "/签到"},
            {"label": "🔮 运势", "cmd": "/今日运势"},
        ],
        # 第二行
        [
            {"label": "👤 我的", "cmd": "/我的"},
            {"label": "🏆 排行", "cmd": "/排行"},
            {"label": "🎮 猜角色", "cmd": "/猜角色"},
        ],
        # 第三行
        [
            {"label": "🔍 角色查询", "cmd": "/角色"},
            {"label": "✨ 符卡查询", "cmd": "/符卡"},
            {"label": "🎵 原曲查询", "cmd": "/原曲"},
        ],
    ])

    text = """🤖 东方Project机器人
━━━━━━━━━━━━━━
请选择你要使用的功能：

💡 点击下方按钮即可使用
━━━━━━━━━━━━━━
发送 /帮助 查看详细说明"""

    msg = Message()
    msg.append(MessageSegment.text(text))
    msg.append(MessageSegment("keyboard", keyboard))

    await menu_cmd.finish(msg)


# ========== 工具函数：构造键盘 ==========
def _build_keyboard(rows: list) -> dict:
    """
    构造键盘按钮数据
    rows: 二维列表，每行是一组按钮
    每个按钮: {"label": "显示文字", "cmd": "点击后发送的指令"}
    """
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
                    "style": 0,  # 0=灰色，1=蓝色
                    "visited_label": btn["label"]
                },
                "action": {
                    "type": 2,  # 2=点击后发送消息
                    "data": btn["cmd"],
                    "permission": {
                        "type": 0  # 0=所有人可用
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
