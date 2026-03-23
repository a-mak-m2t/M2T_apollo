"""字体设置工具"""

import pathlib
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm


def setup_chinese_font(font_filename: str = "simhei.ttf"):
    """
    设置中文字体

    Args:
        font_filename: 字体文件名
    """
    # 查找字体文件路径
    assets_dir = pathlib.Path(__file__).parent.parent / "assets"
    font_path = assets_dir / font_filename

    # 如果assets目录中没有，尝试在根目录查找
    if not font_path.exists():
        font_path = pathlib.Path(__file__).parent.parent / font_filename

    if font_path.exists():
        # 注册字体到matplotlib
        fm.fontManager.addfont(str(font_path))
        font_prop = fm.FontProperties(fname=str(font_path))
        plt.rcParams["font.sans-serif"] = [font_prop.get_name()]
        plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题
        return True
    else:
        # 如果找不到字体文件，使用默认设置
        print(f"Warning: Font file {font_filename} not found. Using default font.")
        return False
