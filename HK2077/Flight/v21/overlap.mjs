// Isolate the affected West Kowloon blocks as their own reversible draw batches.
// The base meshes, walk data, plinths outside the affected sites and all of IFC survive a toggle.
const reserved=[
 [440,2630,147,139],[-32,2114,102,113],[930,2410,120,124],[531,2190,84,85],
 [453,2386,70,72],[725,2053,174,96],[708,1905,127,67],[724.5,1966.5,251,49],
 [109.5,2037.5,127.2,152.4],[565.5,2191.5,135,279]
];
const ids=/3458318302T20090317|3499118543T20260615|3503618508T20260615|3502018393T20260615|3499118344T20260615|環球貿易廣場/;
export function replaced(item,c){
 if(c[1]<1690||c[1]>2850||c[0]<-170||c[0]>1100)return false;
 if(ids.test([item.name,item.id,item.label].join(' ')))return true;
 const [x0,y0]=item.min,[x1,y1]=item.max;
 const area=(x1-x0)*(y1-y0);
 if(area<=0)return false;
 for(const [x,y,w,h] of reserved){
   const dx=Math.max(0,Math.min(x1,x+w/2)-Math.max(x0,x-w/2));
   const dy=Math.max(0,Math.min(y1,y+h/2)-Math.max(y0,y-h/2));
   if(dx*dy>area*.32)return true;
 }
 return false
}
