import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { bake } from './src/bake.mjs';
import { createReducer } from './src/reducer.mjs';
import { createFinish } from './src/finish.mjs';
import { createFacade } from './src/runtime.mjs';
import { setupViews } from './src/views.mjs';
import { assemble } from './src/assemble.mjs';

const file=name=>new URL(name,import.meta.url);
const gitBlob=body=>createHash('sha1').update('blob '+body.length+'\0').update(body).digest('hex');

export function build(){
  const base=readFileSync(file('../web_v2.1/Flight_v2.1.html'));
  if(gitBlob(base)!=='483d2f3b0da9a74242b6ad3f1a06e117b0e5d6aa')
    throw Error('Expected the unchanged v2.1 base. Re-audit Three.js and loader hooks before rebasing.');
  const pixels=Buffer.from(bake());
  const html=assemble(base.toString('utf8'),pixels.toString('base64'),{
    runtime:createFacade.toString(),reducer:createReducer.toString(),
    shader:createFinish.toString(),views:setupViews.toString()
  });
  return {html,pixels};
}
if(process.argv[1]&&fileURLToPath(import.meta.url)===resolve(process.argv[1])){
  const {html,pixels}=build();
  const entries=[['Flight_Facade_v1.0.html',Buffer.from(html)],['Relief_v1.0.rgba',pixels]];
  for(const [name,bytes] of entries){
    if(process.argv.includes('--write'))writeFileSync(file(name),bytes);
    else if(!readFileSync(file(name)).equals(bytes))throw Error('Mismatch '+name);
    console.log(name,bytes.length,gitBlob(bytes));
  }
}
