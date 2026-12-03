import { moo } from "./moo.js";
import { say } from "cowsay";
var name = "Mohamed";
console.log("moo, ".concat(name, "!"));
console.log(moo(name));
console.log(say({
  text: moo(name)
}));
