"""
公共工具函数（以下划线开头，不会被 NoneBot 当作插件加载）
"""
from nonebot.adapters.onebot.v11 import Message, MessageSegment


def build_keyboard(rows: list) -> dict:
    """
    构造键盘按钮数据

    Args:
        rows: 二维列表，每行是一组按钮
              每个按钮: {"label": "显示文字", "cmd": "点击后发送的指令"}

    Returns:
        keyboard 消息段数据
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


def text_with_keyboard(text: str, keyboard_rows: list) -> Message:
    """
    构造带按钮的文本消息

    Args:
        text: 文本内容
        keyboard_rows: 按钮行数据

    Returns:
        Message 对象
    """
    msg = Message()
    msg.append(MessageSegment.text(text))
    msg.append(MessageSegment("keyboard", build_keyboard(keyboard_rows)))
    return msg
