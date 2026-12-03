// Synthetic analytical ring fixture only. Not Blender or human anatomy validation.
function probe(){
 const angles=[-90,-60,-30,0,30,60,90], bends=[-30,0,30], N=16, M=24,R=.12;
 const rad=x=>x*Math.PI/180;
 const profiles={distal_only:t=>t===1?1:0,linear:t=>t,smoothstep:t=>t*t*(3-2*t)};
 const d=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
 const rz=(p,a)=>[p[0]*Math.cos(a)-p[1]*Math.sin(a),p[0]*Math.sin(a)+p[1]*Math.cos(a),p[2]];
 const rx=(p,a)=>[p[0],p[1]*Math.cos(a)-p[2]*Math.sin(a),p[1]*Math.sin(a)+p[2]*Math.cos(a)];
 const rows=[];
 for(const [method,f] of Object.entries(profiles))for(const angle of angles)for(const bend of bends){
  const rings=Array.from({length:N+1},(_,i)=>Array.from({length:M},(_,j)=>rz([R*Math.cos(j*2*Math.PI/M),R*Math.sin(j*2*Math.PI/M),i/N],rad(angle*f(i/N)))));
  let maxEdge=0,maxRingError=0, maxStep=0, centerError=0;
  for(let i=0;i<=N;i++){
   const c=[0,1,2].map(k=>rings[i].reduce((s,p)=>s+p[k],0)/M);
   centerError=Math.max(centerError,d(c,[0,0,i/N]));
   for(let j=0;j<M;j++){
    maxRingError=Math.max(maxRingError,Math.abs(d(rings[i][j],rings[i][(j+1)%M])-2*R*Math.sin(Math.PI/M)));
    if(i)maxEdge=Math.max(maxEdge,d(rings[i][j],rings[i-1][j])*N);
   }
   if(i)maxStep=Math.max(maxStep,Math.abs(angle*(f(i/N)-f((i-1)/N))));
  }
  // Separate axial rotation about the forearm's Z axis from flexion in the rotated hand's local X axis.
  const handLong=rz(rx([0,0,1],rad(bend)),rad(angle));
  const handThumb=rz(rx([1,0,0],rad(bend)),rad(angle));
  const handTip=handLong.map((v,i)=>v*.25+(i===2?1:0));
  const wristThumb=rings[N][0].map((v,i)=>(v-(i===2?1:0))/R);
  const thumbError=d(handThumb,wristThumb);
  const flexError=Math.abs(Math.acos(Math.max(-1,Math.min(1,handLong[2])))*180/Math.PI-Math.abs(bend));
  const elbowError=d(rings[0][0],[R,0,0]);
  const pass=[maxEdge,maxRingError,maxStep,centerError,thumbError,flexError,elbowError,...handTip].every(Number.isFinite)&&maxRingError<1e-12&&centerError<1e-12&&thumbError<1e-12&&flexError<1e-5&&elbowError<1e-12;
  rows.push({method,angle,bend,maxEdge,maxStep,maxRingError,centerError,thumbError,flexError,elbowError,pass});
 }
 let separation=0; for(const method of Object.keys(profiles))for(const angle of angles){const x=rows.filter(r=>r.method===method&&r.angle===angle);separation=Math.max(separation,...x.map(r=>Math.abs(r.maxEdge-x[0].maxEdge)));}
 return {conditions:rows.length,pass:rows.filter(r=>r.pass).length,bend_independence_edge_difference:separation,at90:rows.filter(r=>r.angle===90&&r.bend===0),rows};
}
console.log(JSON.stringify(probe(),null,2));
