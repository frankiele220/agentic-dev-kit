import crypto from 'node:crypto';
import fs from 'node:fs';
const [,, inPath, password, outPath, gatePath] = process.argv;
if(!inPath||!password||!outPath||!gatePath){console.error('usage: node encrypt.mjs <in.html> <password> <out.html> <gate-template.html>');process.exit(1);}
const html=fs.readFileSync(inPath,'utf8');
const salt=crypto.randomBytes(16), iv=crypto.randomBytes(12), iters=250000;
const key=crypto.pbkdf2Sync(password,salt,iters,32,'sha256');
const c=crypto.createCipheriv('aes-256-gcm',key,iv);
const ct=Buffer.concat([c.update(html,'utf8'),c.final()]);
const payload=Buffer.concat([salt,iv,ct,c.getAuthTag()]).toString('base64');
let gate=fs.readFileSync(gatePath,'utf8').replace('__PAYLOAD__',payload).replace('__ITERS__',String(iters));
fs.writeFileSync(outPath,gate);
console.log('wrote',outPath,'('+gate.length+' bytes, payload '+payload.length+' b64 chars)');
