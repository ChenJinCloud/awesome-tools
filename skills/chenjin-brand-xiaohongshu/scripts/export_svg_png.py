#!/usr/bin/env python3
"""Regenerate HTML from editable SVG and convert it to PNG in Ego Lite."""
import argparse
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from PIL import Image, ImageCms


def svg_files(folder):
    paths = sorted((p for p in folder.glob("*.svg") if re.fullmatch(r"\d+", p.stem)),
                   key=lambda p: int(p.stem))
    if not paths:
        raise ValueError("目录中没有编号 SVG")
    return paths


def space_from_output(output, default=None):
    if isinstance(output, bytes):
        output = output.decode('utf-8', errors='replace')
    for line in (output or '').splitlines():
        try:
            item = json.loads(line)
            if isinstance(item, dict) and item.get('spaceId') is not None:
                default = item['spaceId']
        except (ValueError, TypeError):
            pass
    return default


def write_html(folder):
    figures = []
    for path in svg_files(folder):
        svg = path.read_text(encoding="utf-8")
        root = ET.fromstring(svg)
        if root.tag != '{http://www.w3.org/2000/svg}svg' or root.get('viewBox') != '0 0 1200 1600':
            raise ValueError(f"SVG 画布需为 1200×1600：{path}")
        if any(e.tag.rsplit('}', 1)[-1] in ('script', 'foreignObject') for e in root.iter()):
            raise ValueError("SVG 不应含脚本或 foreignObject")
        if any(k.rsplit('}', 1)[-1].lower().startswith('on') for e in root.iter() for k in e.attrib):
            raise ValueError("SVG 不应含事件处理代码")
        for e in root.iter():
            for k, v in e.attrib.items():
                if k.rsplit('}', 1)[-1] == 'href' and not v.startswith(('data:image/', '#')):
                    raise ValueError("配图须嵌入 SVG，不能依赖外部地址")
        title = next((''.join(e.itertext()) for e in root.iter() if e.get('data-role') == 'title'), path.stem)
        doc = '<!doctype html><html lang="zh-CN"><meta charset="utf-8">' + \
              f'<title>{escape(title)}</title><style>html,body{{margin:0;padding:0;background:#EFF8F4}}svg{{display:block}}</style><body>{svg}</body></html>'
        path.with_suffix('.html').write_text(doc, encoding='utf-8')
        figures.append(f'<figure><a href="{path.stem}.html">{svg}</a><figcaption>'
                       f'<a href="{path.name}">SVG {path.stem}</a> · '
                       f'<a href="{path.stem}.png">PNG {path.stem}</a></figcaption></figure>')
    gallery = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>小红书图文排版预览</title>' + \
        '<style>body{margin:24px;background:#D0E1D8;font-family:system-ui;display:flex;flex-wrap:wrap;gap:24px}' + \
        'figure{margin:0;width:360px;max-width:100%}svg{display:block;width:100%;height:auto}' + \
        'figcaption{padding:12px 0}a{color:#223939;text-decoration:none}</style><body>' + ''.join(figures) + '</body></html>'
    (folder/'index.html').write_text(gallery, encoding='utf-8')


def export_folder(folder, scale=2, space_id=None):
    if not shutil.which('ego-browser'):
        raise ValueError("PNG 导出需要 ego-browser；SVG/HTML 源文件已保留")
    folder = folder.resolve()
    write_html(folder)
    report_path = folder/'render-report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    config = {'folder': str(folder), 'scale': scale, 'spaceId': space_id,
              'fontFamily': report.get('font_family'), 'pages': [p.stem for p in svg_files(folder)]}
    source = 'const config = ' + json.dumps(config, ensure_ascii=False) + ';\n' + \
             Path(__file__).with_name('export_svg_png.mjs').read_text(encoding='utf-8')
    try:
        run = subprocess.run(['ego-browser', 'nodejs'], input=source, text=True, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired as exc:
        report['space_id'] = space_from_output(exc.stdout, space_id)
        report['status'] = 'export_failed'
        report['export_error'] = 'Ego Lite 转换超时；SVG/HTML 已保留，使用原 Space 修复后重导出。'
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        raise ValueError(report['export_error']) from exc
    report['space_id'] = space_from_output(run.stdout, space_id)
    if run.returncode:
        report['status'] = 'export_failed'
        report['export_error'] = (run.stderr or run.stdout)[-3000:]
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        raise ValueError("浏览器导出未完成，源文件保留。" + report['export_error'])
    browser = json.loads((folder/'browser-report.json').read_text(encoding='utf-8'))
    previous = {p.get('svg'):p.get('svg_sha256') for p in report.get('pages',[]) if p.get('svg_sha256')}
    if any(previous.get(p['svg']) and previous[p['svg']] != p['svg_sha256'] for p in browser['pages']):
        report['text_integrity'] = 'svg_modified_recheck_source'
    thumbnails, pages = [], []
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB'))
    for entry in browser['pages']:
        with Image.open(folder/entry['png']) as im:
            if im.size != (1200*scale, 1600*scale):
                raise ValueError(f"导出 PNG 尺寸有误：{entry['png']} {im.size}")
            entry['png_size'] = list(im.size)
            if im.info.get('icc_profile'):
                profile = ImageCms.ImageCmsProfile(BytesIO(im.info['icc_profile']))
                normalized = ImageCms.profileToProfile(im, profile, srgb, outputMode='RGB')
            else:
                normalized = im.convert('RGB')
        normalized.save(folder/entry['png'], icc_profile=srgb.tobytes())
        thumbnails.append(normalized.resize((360,480), Image.Resampling.LANCZOS))
        pages.append(entry)
    cols, gap = min(3,len(thumbnails)),24
    preview = Image.new('RGB',(cols*384+gap,((len(thumbnails)+cols-1)//cols)*504+gap),'#D0E1D8')
    for i, im in enumerate(thumbnails):
        preview.paste(im,(gap+(i%cols)*384,gap+(i//cols)*504))
    preview.save(folder/'preview.jpg',quality=94)
    report.update({'status':'exported','pipeline':'SVG → HTML → Ego Lite → PNG',
                   'scale':scale,'png_width':1200*scale,'png_height':1600*scale,
                   'space_id':browser['spaceId'],'browser_geometry':'passed','pages':pages,
                   'page_count':len(pages),'vector_sources':True,'png_color_space':'sRGB'})
    report.pop('export_error',None)
    report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return report


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--scale',type=int,choices=(1,2),default=2)
    p.add_argument('--space',type=int)
    args=p.parse_args()
    try:
        report=export_folder(args.folder,args.scale,args.space)
        print(json.dumps({'status':report['status'],'pages':report['page_count'],
                          'space_id':report['space_id']},ensure_ascii=False))
    except (ValueError,OSError,subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc))
