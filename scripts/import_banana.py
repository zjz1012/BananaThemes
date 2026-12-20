import json
import shutil
import sys
from pathlib import Path
from build import ROOT, parse, package

REV = 'b1ca1ff3c7d2c64880057feb0955800cf553dd7d'
DESCRIPTIONS = {
    'canvas':'自定义布局入门示例，适合在 Studio 中拆解双屏元素。',
    'comic-panel':'漫画网点、对白气泡和醒目的 POW! 选中效果。',
    'coral-reef':'光束穿过海水，气泡沿着贝壳形列表升起。',
    'felt-table':'绿色牌桌上，主机以扇形扑克牌展开。',
    'glass-dark':'深色磨砂玻璃面板搭配圆角主机图标。',
    'glass-light':'明亮的白色毛玻璃面板和圆角主机图标。',
    'neon-arcade':'霓虹落日与透视网格，复古街机厅的高分榜。',
    'oak-bookshelf':'暖色橡木书架，配有黄铜铭牌和索引卡抽屉。',
    'ocean':'深海蓝色面板，用青色高亮当前选择。',
    'orbital-hud':'科幻驾驶舱的瞄准环与任务日志。',
    'paper-notebook':'横线纸、便利贴和荧光笔标出的游戏清单。',
    'phosphor-terminal':'复古显示器风格的布局，模拟终端界面。',
    'plaza-dark':'夜间广场的彩色磁贴，使用 L、R 调整网格大小。',
    'plaza-light':'浅色条纹与圆点背景，搭配彩色主机磁贴。',
    'sakura':'以樱花粉为主色的系统配色。',
    'sunset':'两张日落壁纸配合半透明面板与橙色高亮。',
    'swiss-poster':'瑞士平面设计风格的海报排版。',
    'terminal':'黑底荧光绿，保留系统默认布局。',
    'vinyl-lounge':'以黑胶唱片为灵感的音乐休息室。',
    'classic':'经典双屏菜单布局，来自 BananaOS 文档示例。',
    'hillside':'复古桌面、任务栏与文件夹式游戏库。',
    'turntable':'上屏展示旋转唱片，下屏横向切换游戏磁贴。'
}


def main(src):
    base = src / 'system/rootfs/usr/share/banana/themes'
    for stem, desc in DESCRIPTIONS.items():
        path = base / (stem+'.json')
        if not path.exists():
            path = src / 'docs/themes' / path.name
        data = parse(path, True)
        key = 'bl-'+stem
        dest = ROOT / 'themes' / key
        dest.mkdir()
        assets = dest / key
        group = stem.split('-')[0]
        license_name = 'MIT'
        notice = (src/'LICENSE').read_text(encoding='utf8')
        notice += f'\nSource: https://github.com/zjz1012/BananaLinux/blob/{REV}/{path.relative_to(src).as_posix()}\nRepackaged with isolated resource paths by BananaThemes.\n'
        raw = path.read_text(encoding='utf8')
        if (base/group).is_dir():
            shutil.copytree(base/group, assets)
            raw = raw.replace(group+'/', key+'/')
        else:
            assets.mkdir()
        if group in ('glass','plaza'):
            for line in (src/'THIRD_PARTY.md').read_text(encoding='utf8').splitlines():
                if 'themes/'+group+'/' in line:
                    notice += line+'\n'
            if group == 'plaza':
                license_name += ' + CC BY 4.0 + OFL 1.1'
                notice += 'https://creativecommons.org/licenses/by/4.0/\n'
            else:
                license_name += ' + CC0'
                notice += 'https://creativecommons.org/publicdomain/zero/1.0/\n'
        (assets/'NOTICE.txt').write_text(notice,encoding='utf8')
        meta = dict(id=key, entry=key+'.json', name=data['name'], author=data['author'],
                    type='layout' if 'screens' in data else 'color', license=license_name,
                    version='1.0.0',description=desc)
        (dest/meta['entry']).write_text(raw,encoding='utf8')
        (dest/'manifest.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2)+'\n',encoding='utf8')
        package(dest)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
