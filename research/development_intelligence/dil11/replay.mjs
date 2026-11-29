import {readFileSync} from 'node:fs';
import {benchmark} from './audit.mjs';
const cases=JSON.parse(readFileSync(new URL('./CASES.json',import.meta.url),'utf8'));
console.log(JSON.stringify(benchmark(cases),null,2));
