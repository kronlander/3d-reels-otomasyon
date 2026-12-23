// Python araçlarını uv ile çalıştırır: uv, Python'u ve gereken kitaplıkları ilk seferde kendisi indirir.
import path from "node:path";
import { spawnSync } from "node:child_process";
import { KOK, uv, hata } from "./ortak.mjs";

const [dosya, ...arg] = process.argv.slice(2), u = uv();
if (!u) hata("uv kurulu değil. `npm run kontrol` kurulum komutunu gösterir.");
const r = spawnSync(u, ["run", "--no-project", "--script", path.join(KOK, "scripts", dosya), ...arg], { cwd: KOK, stdio: "inherit", env: { ...process.env, PYTHONUTF8: "1" } });
process.exit(r.status ?? 1);
