// Video listesi. `npm run yeni -- <ad>` bu dosyaya satır ekler; elle de eklenebilir.
import type React from "react";
import * as ornek from "./ornek";

export const VIDEOLAR: Record<string, { Bilesen: React.FC; toplam: number }> = {
  "ornek": ornek,
};
