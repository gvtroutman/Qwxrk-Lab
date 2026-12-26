"""Render the two-page forecast paper from the verified event table."""
from pathlib import Path
from hashlib import sha256
import json
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from manuscript_render import Image,ImageDraw,ImageFont,font_path,render
from tess_forecast import summarize

folder=ROOT/"dist/tess-forecast"
folder.mkdir(exist_ok=True,parents=True)
source=(ROOT/"examples/forecast.qwxrk").read_bytes()
project=json.loads(source)
s=summarize(project["inputs"])
if s!=project["expected"] or s["primary"]["difference"]!=105.4:
    raise ValueError("Reassess the interpretation before publishing a changed result.")
im=Image.new("RGB",(2600,760),"white")
draw=ImageDraw.Draw(im)
font=ImageFont.truetype(font_path(),56)
bold=ImageFont.truetype(font_path(True),56)
for v in (-100,-50,0,50,100):
    y=360-v*2.5
    draw.line((190,y,2550,y),fill="#6a7476" if v==0 else "#d7dfe2",width=4)
    draw.text((164,y),str(v),font=font,fill="#203731",anchor="rm")
for r in s["phases"]:
    x=266+r["step"]*147
    y=360-r["median"]*2.5
    ink={0:"#00685b",4:"#b24b17"}.get(r["step"],"#687d96")
    draw.rectangle((x-45,min(y,360),x+45,max(y,360)),fill=ink)
    draw.text((x,660),str(r["step"]),font=font,fill="#233b47",anchor="mm")
    if r["step"] in (0,4,8):
        draw.text((x,y-42),str(r["median"]),font=bold,fill=ink,anchor="mm")
draw.text((1360,724),"Phase offset in sixteenths of a period",font=font,fill="#233b47",anchor="mm")
im.save(folder/"figure-1.png",dpi=(400,400))
pages=[
[("title","A fixed timing test for dimming in the pi Mensae system"),
 ("small","qwxrk lab   /   Observational study 01   /   TIC 261136679"),
 ("h","Question and scope"),
 ("p","Can a schedule learned from TESS Sector 1 still locate dimming in Sector 8? We tested a known transiting system [1]. We fixed the protocol locally before inspecting Sector 8 flux. The study was neither blinded nor externally preregistered."),
 ("h","Forecast result"),
 ("p","Three eligible predictions had a median depth of 105.9 parts per million (ppm). Three controls a quarter cycle later had a median of 0.5 ppm. The 105.4 ppm difference passed both directional criteria. It was smaller than the previously observed 322.2 ppm difference in Sector 4."),
 ("paired_plot",None),
 ("small","Figure 1. Median corrected depth (ppm) across phase offsets in Sector 8. Green marks the forecast and orange the control. Positive values indicate dimming. The opposite phase reached 86.2 ppm. Each offset has two to four eligible events, so the rank is descriptive."),
 ("h","How much depends on one event?"),
 ("p","Predicted depths were 105.9, 121.3 and -16.3 ppm in cycles 31, 32 and 34. Control depths were -43.7, 67.9 and 0.5 ppm. Cycle 33 had no coverage. Omitting those observed cycles in turn gave differences of 18.3, 66.4 and 101.5 ppm."),
 ("p","Across all 27 ordered bootstrap samples of three matched cycles, the central 95% range was -16.8 to 149.6 ppm. The range includes zero. With only three cycles and possible correlated noise, these percentiles cannot provide reliable coverage.")],
[("title","Methods and checks"),
 ("h","Data and schedule"),
 ("p","We used NASA TESS two-minute light curves from MAST [2]. We kept quality-zero samples with finite times and finite positive corrected flux. Sectors 1, 4 and 8 retained 18,264, 14,642 and 12,935 samples. We divided PDCSAP flux by a 401-sample running median within each sector with nearest-edge padding. The filter can span gaps."),
 ("p","A box least squares search of Sector 1 ten-minute means over 0.8 to 9 days tested durations of 0.06, 0.10 and 0.15 days. We froze the fitted period of 6.265585308349193 days, epoch of 1325.5106549297964 BTJD and duration D of 0.102 days. Sector 4 was a previous check. We made no timing adjustment for Sector 8."),
 ("h","Decision and sensitivity"),
 ("p","For each center we subtracted median normalized flux within D/2 from the median at absolute offsets strictly between D and 2D. Each window required ten samples. We rounded depths to 0.1 ppm. With at least three events per group, the predicted median had to exceed zero and the quarter-period control median. Bootstrap samples paired the two windows by cycle and used linearly interpolated percentiles."),
 ("p","Using the same samples, one minus the ratio of inside to outside median SAP flux gave a 47.7 ppm difference between group medians. Scaling D to 80% and 120% gave corrected differences of 70.4 and 88.2 ppm. These checks share observations and cannot count as independent replications."),
 ("h","Interpretation and next test"),
 ("p","The direction persisted, while the magnitude varied with processing. Accumulated timing error could move a dip outside a window. Gaps, systematic errors and nearby stars could also affect depths. A fresh sector and a comparison with neighboring sources could test those explanations. This analysis alone cannot establish the cause."),
 ("h","Sources and reproducibility"),
 ("small","[1] Huang et al. (2018). TESS Discovery of a Transiting Super-Earth in the pi Mensae System. ApJL 868, L39. https://arxiv.org/abs/1809.05967"),
 ("small","[2] NASA TESS via MAST, TIC 261136679, Sectors 1, 4 and 8. The companion archive includes source URLs, checksums, extraction code, the event table and the forecast@1 replay project.")]]
render(folder,pages,[],dict(snapshot=sha256(source).hexdigest()),documents_only=True)
(folder/"manuscript.md").write_text("\n\n".join("![Sector 8 phase scan](figure-1.png)" if k=="paired_plot" else {"title":"# ","h":"## "}.get(k,"")+v for page in pages for k,v in page),encoding="utf8")
