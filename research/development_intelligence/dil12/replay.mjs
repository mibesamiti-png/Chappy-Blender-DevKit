import {readFileSync} from 'node:fs';
import {benchmark} from './selection.mjs';
const {graph,cases}=JSON.parse(readFileSync(new URL('./FIXTURE.json',import.meta.url),'utf8'));
console.log(JSON.stringify(benchmark(graph,cases),null,2));
