// Evaluated by ego-browser nodejs; Python supplies JSON-serialized config.
const fs = await import('node:fs/promises');
const path = await import('node:path');
const {pathToFileURL} = await import('node:url');
const {createHash} = await import('node:crypto');
const task = await taskSpace(config.spaceId ?? '小红书 SVG 排版与 PNG 导出');
const page = task.page('p1');
console.log(JSON.stringify({spaceId:task.spaceId}));
const report = {spaceId:task.spaceId,scale:config.scale,pages:[]};
await page.cdp('Emulation.setDeviceMetricsOverride',{
  width:1200*config.scale,height:1600*config.scale,deviceScaleFactor:1,mobile:false
});
for (const stem of config.pages) {
  await page.goto(pathToFileURL(path.join(config.folder,stem+'.html')).href);
  const geometry = await page.evaluate(async (scale) => {
    await document.fonts.ready;
    const svg = document.querySelector('svg');
    svg.style.width = (1200*scale)+'px';
    svg.style.height = (1600*scale)+'px';
    const images = [...svg.querySelectorAll('image')];
    await Promise.all(images.map(async node => {
      const image = new Image();image.src=node.getAttribute('href');await image.decode();
    }));
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    const text = [...svg.querySelectorAll('text')];
    const boxes = text.map(node=>{
      const b=node.getBBox();
      return {role:node.dataset.role,text:node.textContent,x:b.x,y:b.y,width:b.width,height:b.height};
    });
    const bad = boxes.filter(b=>b.width>0 && (b.x<94 || b.x+b.width>1106 || b.y<0 || b.y+b.height>1600 ||
      ((b.role==='body'||b.role==='caption') && b.y+b.height>1464)));
    const body = boxes.filter(b=>b.role==='body'||b.role==='caption');
    const title = boxes.filter(b=>b.role==='title');
    if (!title.length || (!body.length && !images.length)) throw new Error('页面缺标题或正文');
    if (body.length && Math.min(...body.map(b=>b.y)) < Math.max(...title.map(b=>b.y+b.height))) {
      throw new Error('标题与正文重叠');
    }
    if (bad.length) throw new Error('文字超出边界：'+JSON.stringify(bad));
    return {text_nodes:boxes.length,body_text_nodes:body.length,image_nodes:images.length,
            title:title.map(b=>b.text).join(''),bounds:'passed'};
  },config.scale);
  await page.cdp('DOM.enable');await page.cdp('CSS.enable');
  const dom=await page.cdp('DOM.getDocument');
  const fonts={};
  for (const role of ['title','body']) {
    const node=await page.cdp('DOM.querySelector',{nodeId:dom.root.nodeId,selector:`text[data-role="${role}"]`});
    if (node.nodeId) {
      const result=await page.cdp('CSS.getPlatformFontsForNode',{nodeId:node.nodeId});
      fonts[role]=result.fonts;
      if (config.fontFamily && !result.fonts.some(f=>f.familyName===config.fontFamily)) {
        throw new Error('浏览器实际字体与排版测量字体不一致：'+JSON.stringify(result.fonts));
      }
    }
  }
  await page.screenshot({path:path.join(config.folder,stem+'.png'),
    clip:{x:0,y:0,width:1200*config.scale,height:1600*config.scale}});
  const svg=await fs.readFile(path.join(config.folder,stem+'.svg'));
  report.pages.push({svg:stem+'.svg',html:stem+'.html',png:stem+'.png',
    svg_sha256:createHash('sha256').update(svg).digest('hex'),geometry,fonts});
  await fs.writeFile(path.join(config.folder,'browser-report.json'),JSON.stringify(report,null,2)+'\n');
}
// Return the same Page to the editable source gallery after conversion.
await page.cdp('Emulation.clearDeviceMetricsOverride');
await page.goto(pathToFileURL(path.join(config.folder,'index.html')).href);
console.log(JSON.stringify({status:'exported',spaceId:task.spaceId,pages:report.pages.length}));
