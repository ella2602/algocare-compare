import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
def o(x0,y0,x1,y1): return (int(x0/2+180), int(y0/2+600), int(x1/2+180), int(y1/2+600))
CFG = {
 "multi":  [(o(255,350,545,545),"v")],
 "mela":   [(o(255,350,545,545),"v"), (o(620,360,782,425),"v")],
 "lutein": [(o(255,350,545,545),"v")],
 "rhod":   [(o(255,350,545,545),"v")],
}
rng = np.random.default_rng(7)
for k, regs in CFG.items():
    im = np.asarray(Image.open(f"{src}/{k}_bottle.jpg").convert("RGB")).astype(float)
    for (x0,y0,x1,y1), mode in regs:
        h, w = y1-y0, x1-x0
        if mode == "v":   # 같은 열의 위·아래 경계 평균을 세로로 보간
            top = im[y0-6:y0-1, x0:x1].mean(0); bot = im[y1+1:y1+6, x0:x1].mean(0)
            t = np.linspace(0,1,h)[:,None,None]
            fill = top[None]*(1-t) + bot[None]*t
        else:             # 같은 행의 좌·우 경계 평균을 가로로 보간
            lef = im[y0:y1, x0-6:x0-1].mean(1); rig = lef
            t = np.linspace(0,1,w)[None,:,None]
            fill = lef[:,None]*(1-t) + rig[:,None]*t
        k5 = np.ones(5)/5
        fill = np.apply_along_axis(lambda v: np.convolve(np.pad(v,2,mode='edge'),k5,'valid'), 0, fill)
        fill = np.apply_along_axis(lambda v: np.convolve(np.pad(v,2,mode='edge'),k5,'valid'), 1, fill)
        sd = im[y1+8:y1+20, x0:x1].std() if mode == "v" else 2.0
        fill = fill + rng.normal(0,1,(h,w,1))*min(sd,2.5)*0.8
        im[y0:y1, x0:x1] = fill
    Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(f"{out}/{k}_clean.png")
print("ok")
