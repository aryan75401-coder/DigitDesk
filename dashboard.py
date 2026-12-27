"""Generate a standalone, interactive audit from prediction rows."""
import csv
import json
import sys
from pathlib import Path

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
with (root / "predictions.csv").open() as f:
    data = [[r["model"], r["batch"], int(r["truth"]), int(r["prediction"]),
             float(r["confidence"]), float(r["cutoff"]), int(r["sample"])]
            for r in csv.DictReader(f)]
html = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>DigitDesk | Review audit</title>
<style>
*{box-sizing:border-box}body{background:#f4f5f8;color:#16283b;margin:0;font:16px/1.5 system-ui}
main{max-width:980px;margin:auto;padding:5%}b{color:#11695f}h1{font-size:clamp(27px,5vw,44px);line-height:1.15;margin:12px 0}
section,article{background:white;border:1px solid #dae0e9;border-radius:17px;padding:20px;margin:18px 0}
select,button{padding:10px;font:inherit;border:1px solid #adbecd;border-radius:9px;background:white}
button{background:#14364c;color:white;cursor:pointer}input{width:100%;accent-color:#117869}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}h2{margin:0}p,small{color:#485e72}
.bar{display:flex;height:18px;border-radius:6px;overflow:hidden;margin:16px 0}i{display:block}
em{font-style:normal;font-weight:bold;font-size:32px}table{width:100%;border-collapse:collapse;font-size:14px}
td,th{text-align:left;padding:8px 3px;border-bottom:1px solid #dae0e9}
@media(max-width:700px){.grid{display:block}button{margin-top:10px}section,article{padding:14px}}
</style><main><b>DIGITDESK / MODEL AUDIT</b><h1>Which digits need a second look?</h1>
<p>Compare 360 held-out images with the same images shifted one pixel to the right. Move the threshold to change the review queue.</p>
<section><select id=model aria-label="Classifier"><option value="Logistic">Logistic regression</option><option value="Forest">Random forest</option></select>
<button id=reset>Use validation threshold</button>
<p><label for=cut>Send to review below <b id=value></b> confidence</label></p>
<input id=cut type=range min=0 max=1 step=any>
<small>Exploration only. Report the original validation threshold for comparisons.</small></section>
<div class=grid id=cards aria-live=polite></div>
<small>Green = correct automatic decisions · Gold = queued for review · Red = incorrect automatic decisions. Review outcomes are unknown. Scores are uncalibrated.</small></main>
<script>
const rows=__DATA__,get=id=>document.getElementById(id);
function render(){
 let threshold=+get('cut').value;
 get('value').textContent=(100*threshold).toFixed(3)+'%';
 get('cards').innerHTML=['clean','shifted'].map(batch=>{
 const group=rows.filter(r=>r[0]===get('model').value&&r[1]===batch);
 const accepted=group.filter(r=>r[4]>=threshold),wrong=accepted.filter(r=>r[2]!==r[3]).sort((a,b)=>b[4]-a[4]);
 const n=group.length,k=accepted.length,w=wrong.length;
 let bars=[k-w,n-k,w].map((count,i)=>'<i style="background:'+['#098273','#edb34b','#c34735'][i]+';width:'+100*count/n+'%"></i>').join('');
 return '<article><h2>'+(batch==='clean'?'Original digits':'One-pixel shift')+'</h2><div class=bar>'+bars+'</div><em>'+w+' / '+k+'</em><br>errors among accepted digits<p>'+ (n-k)+' sent for review · '+(k?(100*w/k).toFixed(2)+'% accepted error':'No automatic decisions')+'</p><b>Highest-confidence mistakes</b><table><tr><th>ID</th><th>True</th><th>Read</th><th>Score</th></tr>'+wrong.slice(0,4).map(r=>'<tr><td>'+r[6]+'</td><td>'+r[2]+'</td><td>'+r[3]+'</td><td>'+(100*r[4]).toFixed(1)+'%</td></tr>').join('')+'</table></article>'
 }).join('')
}
function reset(){get('cut').value=rows.find(r=>r[0]===get('model').value)[5];render()}
get('reset').onclick=reset;get('cut').oninput=render;get('model').onchange=reset;reset()
</script></html>"""
(root / "index.html").write_text(html.replace("__DATA__", json.dumps(data).replace("<",r"\u003c")),encoding="utf8")
