const fs=require("node:fs");
const validate=require("gltf-validator");
(async () => {
  for (const name of process.argv.slice(2)) {
    const report=await validate.validateBytes(new Uint8Array(fs.readFileSync(name)),{uri:name,maxIssues:15000});
    const counts={};
    for (const m of report.issues.messages) counts[m.code]=(counts[m.code]||0)+1;
    const q={name,errors:report.issues.numErrors,warnings:report.issues.numWarnings,info:report.issues.numInfos,
      hints:report.issues.numHints,counts,truncated:report.issues.truncated,
      examples:report.issues.messages.filter(x=>x.severity<2).slice(0,8)};
    fs.writeFileSync(name+".qa.json",JSON.stringify(q,null,2)+"\n");
    console.log(name,q.errors,'errors',q.warnings,'warnings',counts);
    if(q.errors)process.exitCode=1;
  }
})();
