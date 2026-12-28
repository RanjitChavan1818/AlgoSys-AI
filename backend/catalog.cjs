const {buildSync} = require("esbuild");
const {outputFiles} = buildSync({
  stdin: {contents: `import {topics} from "./src/mock/topics";
    import {assessments} from "./src/mock/assessments";
    import {problems} from "./src/mock/problems";
    module.exports = {topics, assessments, problems};`, resolveDir: require("path").resolve(__dirname, "..")},
  bundle:true, platform:"node", write:false
});
const data = {};
new Function("module",outputFiles[0].text)(data);
require("fs").writeFileSync(__dirname+"/api/catalog.json",JSON.stringify(data.exports,null,2));
