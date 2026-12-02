import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"lib"))
from matplotlib.markers import MarkerStyle
def evaluate(value):
    try:
        x=json.loads(value)
        if not isinstance(x,dict) or set(x)!={"marker","fillstyle"}: raise ValueError("expected marker and fillstyle")
        m=MarkerStyle(x["marker"],fillstyle=x["fillstyle"])
        return {"stage":"marker style","status":"returned","value":{"filled":m.is_filled(),"fillstyle":m.get_fillstyle()}}
    except Exception as e:return {"stage":"marker style","status":"raised","exception":type(e).__name__,"message":str(e)}
def main():
    p=argparse.ArgumentParser();p.add_argument("--inputs",type=Path,required=True);a=p.parse_args();xs=json.loads(a.inputs.read_text());print(json.dumps({"rows":[{"input":x,**evaluate(x)} for x in xs]}))
if __name__=="__main__":main()
