import json
from pathlib import Path
import joblib, numpy as np, pandas as pd
from sklearn.datasets import fetch_california_housing
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import r2_score,mean_absolute_error,mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
class HousingProject:
    features=['MedInc','HouseAge','AveRooms','AveBedrms','Population','AveOccup','Latitude','Longitude']
    def __init__(self,root):
        self.root=Path(root); self.csv=self.root/'data'/'california_housing.csv'; self.model=self.root/'models'/'best.joblib'
    def data(self):
        if self.csv.exists(): return pd.read_csv(self.csv)
        try: b=fetch_california_housing(as_frame=True)
        except Exception as e: raise RuntimeError('Dataset download failed. Check internet access and retry.') from e
        d=b.frame; self.csv.parent.mkdir(parents=True,exist_ok=True); d.to_csv(self.csv,index=False); return d
    def summary(self):
        d=self.data(); return {'rows':len(d),'features':len(self.features),'mean':float(d.MedHouseVal.mean()),'missing':int(d.isna().sum().sum())}
    def train(self):
        d=self.data(); X=d[self.features]; y=d.MedHouseVal; xt,xv,yt,yv=train_test_split(X,y,test_size=.2,random_state=42)
        estimators={'Random Forest':RandomForestRegressor(n_estimators=100,min_samples_leaf=2,n_jobs=-1,random_state=42),'Gradient Boosting':HistGradientBoostingRegressor(max_iter=150,learning_rate=.08,random_state=42)}
        rows=[]; fitted={}
        for name,est in estimators.items():
            m=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),est); m.fit(xt,yt); p=m.predict(xv); mse=mean_squared_error(yv,p)
            rows.append({'model':name,'r2':round(r2_score(yv,p),4),'mae':round(mean_absolute_error(yv,p),4),'mse':round(mse,4),'rmse':round(float(np.sqrt(mse)),4)}); fitted[name]=m
        best=max(rows,key=lambda x:x['r2'])['model']; self.model.parent.mkdir(parents=True,exist_ok=True); joblib.dump(fitted[best],self.model)
        report=self.root/'reports'/'metrics.json'; report.parent.mkdir(exist_ok=True); report.write_text(json.dumps({'best':best,'models':rows},indent=2)); return rows
    def predict(self,values):
        if not self.model.exists(): self.train()
        m=joblib.load(self.model); row=pd.DataFrame([[values[k] for k in self.features]],columns=self.features)
        return float(m.predict(row)[0]*100000)
