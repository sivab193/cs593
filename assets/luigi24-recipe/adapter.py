import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from luigi.contrib.spark import SparkSubmitTask
def evaluate(value):
    try:
        data=json.loads(value)
        if not isinstance(data,dict) or not all(isinstance(k,str) and isinstance(v,(str,int,float,bool)) for k,v in data.items()): raise ValueError("expected scalar config object")
        return {"stage":"spark arguments","status":"returned","value":SparkSubmitTask._dict_arg(object(),"--conf",data)}
    except Exception as e: return {"stage":"spark arguments","status":"raised","exception":type(e).__name__,"message":str(e)}
def main():
    p=argparse.ArgumentParser(); p.add_argument("--inputs",type=Path,required=True); a=p.parse_args(); xs=json.loads(a.inputs.read_text()); print(json.dumps({"rows":[{"input":x,**evaluate(x)} for x in xs]}))
if __name__=="__main__": main()
