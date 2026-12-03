import { moo } from "./moo.js";
import { say } from "cowsay";

const name = "Mohamed"
console.log(`moo, ${name}!`);

console.log(moo(name));

console.log(say({text: moo(name)}))