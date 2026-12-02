import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from pandas import Series
def evaluate(value):
    try:
        x=json.loads(value)
        if not isinstance(x,dict) or set(x)!={"values","index","key"}:raise ValueError("expected values index key")
        s=Series(x["values"],index=x["index"]); out=s[x["key"]]
        return {"stage":"series getitem","status":"returned","value":{"index":list(out.index),"values":out.tolist()}}
    except Exception as e:return {"stage":"series getitem","status":"raised","exception":type(e).__name__,"message":str(e)}
def main():
    p=argparse.ArgumentParser();p.add_argument("--inputs",type=Path,required=True);a=p.parse_args();xs=json.loads(a.inputs.read_text());print(json.dumps({"rows":[{"input":x,**evaluate(x)} for x in xs]}))
if __name__=="__main__":main()
