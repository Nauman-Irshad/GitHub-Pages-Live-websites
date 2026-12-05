// Node.js research reproduction script; no dependencies. Run with input JSON file.
const fs=require('node:fs');
function experiment(rows,config){
  const {features,target,zeroMissing=[]}=config;
  const clean=rows.map(r=>({x:features.map(k=>r[k]===null||r[k]===undefined||(zeroMissing.includes(k)&&r[k]===0)?null:Number(r[k])),y:target(r)}));
  const rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
  const shuffle=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){let j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
  const train=[],test=[];for(let y of [0,1]){let a=shuffle(clean.filter(r=>r.y===y),rng(20261206+y));let n=Math.round(.2*a.length);test.push(...a.slice(0,n));train.push(...a.slice(n))}
  const med=features.map((_,i)=>{let a=train.map(r=>r.x[i]).filter(Number.isFinite).sort((a,b)=>a-b);if(!a.length)throw Error("Empty feature");let j=Math.floor(a.length/2);return a.length%2?a[j]:(a[j-1]+a[j])/2});
  const impute=r=>r.x.map((x,i)=>x===null?med[i]:x);
  const trRaw=train.map(impute),teRaw=test.map(impute);
  const mean=features.map((_,j)=>trRaw.reduce((a,r)=>a+r[j],0)/trRaw.length);
  const sd=features.map((_,j)=>Math.sqrt(trRaw.reduce((a,r)=>a+(r[j]-mean[j])**2,0)/trRaw.length)||1);
  const scale=r=>r.map((v,j)=>(v-mean[j])/sd[j]);
  const X=trRaw.map(scale),Y=train.map(r=>r.y),T=teRaw.map(scale),Z=test.map(r=>r.y);
  const sigmoid=z=>1/(1+Math.exp(-Math.max(-40,Math.min(40,z))));
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
  let w=features.map(()=>0),b=0;
  const losses=[];
  for(let epoch=0;epoch<1500;epoch++){let dw=w.map(()=>0),db=0,loss=0;for(let i=0;i<X.length;i++){let p=sigmoid(dot(w,X[i])+b),d=p-Y[i];db+=d;for(let j=0;j<w.length;j++)dw[j]+=d*X[i][j];loss-=Y[i]*Math.log(Math.max(p,1e-12))+(1-Y[i])*Math.log(Math.max(1-p,1e-12))}if(epoch%150===0||epoch===1499)losses.push({epoch:epoch+1,training_log_loss:loss/X.length});for(let j=0;j<w.length;j++)w[j]-=.08*(dw[j]/X.length+.01*w[j]);b-=.08*db/X.length}
  const gini=(p)=>2*p*(1-p);
  function treeBuild(indices,depth){const p=indices.reduce((a,i)=>a+Y[i],0)/indices.length; if(depth>=4||indices.length<20||p===0||p===1)return{p,n:indices.length};let best=null,bestGain=0;for(let j=0;j<features.length;j++){let a=indices.slice().sort((i,k)=>X[i][j]-X[k][j]),pos=0,total=indices.reduce((s,i)=>s+Y[i],0);for(let k=0;k<a.length-1;k++){pos+=Y[a[k]];let l=k+1,r=a.length-l;if(l<10||r<10||X[a[k]][j]===X[a[k+1]][j])continue;let gain=gini(p)-(l*gini(pos/l)+r*gini((total-pos)/r))/a.length;if(gain>bestGain+1e-12){bestGain=gain;best={j,t:(X[a[k]][j]+X[a[k+1]][j])/2,left:a.slice(0,l),right:a.slice(l)}}}}if(!best)return{p,n:indices.length};return{feature:best.j,threshold:best.t,left:treeBuild(best.left,depth+1),right:treeBuild(best.right,depth+1)}}
  const tree=treeBuild(X.map((_,i)=>i),0);const predictTree=(r,n)=>n.p!==undefined?n.p:predictTree(r,r[n.feature]<=n.threshold?n.left:n.right);
  function metrics(probs){let tp=0,tn=0,fp=0,fn=0;for(let i=0;i<Z.length;i++){let p=probs[i]>=.5;if(p&&Z[i])tp++;else if(p)fp++;else if(Z[i])fn++;else tn++}let pairs=0,wins=0;for(let i=0;i<Z.length;i++)if(Z[i])for(let j=0;j<Z.length;j++)if(!Z[j]){pairs++;wins+=probs[i]>probs[j]?1:probs[i]===probs[j]?.5:0}const div=(a,b)=>b?a/b:0,precision=div(tp,tp+fp),recall=div(tp,tp+fn);return{accuracy:div(tp+tn,Z.length),precision,recall,specificity:div(tn,tn+fp),f1:div(2*precision*recall,precision+recall),roc_auc:div(wins,pairs),confusion:{tn,fp,fn,tp},brier:probs.reduce((a,p,i)=>a+(p-Z[i])**2,0)/Z.length}}
  const prior=Y.reduce((a,b)=>a+b,0)/Y.length;
  const result={dataset:config.name,task:config.task,n:clean.length,train:train.length,test:test.length,train_positive:Y.reduce((a,b)=>a+b,0),test_positive:Z.reduce((a,b)=>a+b,0),split:"Deterministic stratified 80/20 row split, seeds 20261206 and 20261207; no tuning on test set; not external validation.",features,preprocessing:"Training-set median imputation and z-score scaling; numeric codes retained as numeric; missing markers preserved before imputation.",zero_missing:zeroMissing,models:[{name:"Majority baseline",...metrics(Z.map(()=>prior))},{name:"Logistic regression",...metrics(T.map(r=>sigmoid(dot(w,r)+b)))},{name:"Decision tree (depth ≤ 4)",...metrics(T.map(r=>predictTree(r,tree)))}],loss_curve:losses,limitations:config.limitations,clinical_use:false};
  return {result,model:{features,median:med,mean,sd,logistic:{weights:w,intercept:b},tree,warning:"Research only. No clinical use. Never used for patient decisions."}};
}
const rows=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const config={
  "name": "Pima Indians Diabetes dataset",
  "features": [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age"
  ],
  "zeroMissing": [
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI"
  ],
  "task": "Classify recorded diabetes outcome in historical cohort; not a Pakistan risk prediction.",
  "limitations": "Historical cohort of women of Pima heritage; no Pakistan validation or external test; zero measurements imputed for five variables; row-level split only. No clinical use.",
  "source": "https://github.com/plotly/datasets/blob/master/diabetes.csv"
};
config.target=r=>r.Outcome;
const out=experiment(rows,config);out.result.source=config.source;console.log(JSON.stringify(out,null,2));
